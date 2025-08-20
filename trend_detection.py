import logging
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import nltk
import numpy as np
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from config import Config
from data_models import (
    PlatformType,
    SocialMediaPost,
    Trend,
)

# Download required NLTK data (best-effort). Some environments use updated resource names.
for pkg in ("punkt", "punkt_tab", "stopwords", "wordnet"):
    try:
        nltk.download(pkg, quiet=True)
    except Exception:
        pass

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TrendDetectionEngine:
    """Advanced trend detection engine using multiple algorithms"""

    def __init__(self):
        self.stop_words = set(stopwords.words("english"))
        self.lemmatizer = WordNetLemmatizer()
        self.vectorizer = TfidfVectorizer(
            max_features=1000, stop_words="english", ngram_range=(1, 2)
        )
        self.trends_history = []
        self.post_clusters = {}

    def preprocess_text(self, text: str) -> str:
        """Preprocess text for analysis"""
        if not text:
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove URLs
        text = re.sub(r"http\S+|www\S+|https\S+", "", text, flags=re.MULTILINE)

        # Remove special characters but keep hashtags and mentions
        text = re.sub(r"[^\w\s#@]", " ", text)

        # Remove extra whitespace
        text = " ".join(text.split())

        return text

    def extract_keywords(self, text: str, top_k: int = 10) -> List[str]:
        """Extract top keywords from text"""
        processed_text = self.preprocess_text(text)

        # Tokenize and remove stop words (fallback to regex if NLTK models missing)
        try:
            tokens = word_tokenize(processed_text)
        except LookupError:
            tokens = re.findall(r"[A-Za-z#@][A-Za-z0-9_#@]+", processed_text)
        tokens = [
            token
            for token in tokens
            if token.lower() not in self.stop_words and len(token) > 2
        ]

        # Lemmatize tokens
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens]

        # Count frequency
        word_freq = Counter(tokens)

        # Return top k keywords
        return [word for word, freq in word_freq.most_common(top_k)]

    def calculate_engagement_score(self, post: SocialMediaPost) -> float:
        """Calculate engagement score for a post"""
        # Weighted engagement formula
        likes_weight = 1.0
        shares_weight = 2.0  # Shares are more valuable
        comments_weight = 1.5  # Comments indicate discussion
        views_weight = 0.1  # Views are less valuable

        engagement_score = (
            post.likes * likes_weight
            + post.shares * shares_weight
            + post.comments * comments_weight
            + post.views * views_weight
        )

        # Normalize by time (recent posts get higher scores)
        time_factor = self._calculate_time_factor(post.created_at)
        engagement_score *= time_factor

        return engagement_score

    def _calculate_time_factor(self, post_time: datetime) -> float:
        """Calculate time factor for engagement scoring"""
        now = datetime.now()
        hours_old = (now - post_time).total_seconds() / 3600

        # Exponential decay: newer posts get higher scores
        if hours_old < 1:
            return 2.0
        elif hours_old < 24:
            return 1.5
        elif hours_old < 168:  # 1 week
            return 1.0
        else:
            return 0.5

    def detect_trending_topics(
        self,
        posts: List[SocialMediaPost],
        min_mentions: int = None,
        time_window_hours: int = None,
    ) -> List[Trend]:
        """Detect trending topics from social media posts"""
        if min_mentions is None:
            min_mentions = Config.MIN_MENTIONS_FOR_TREND

        if time_window_hours is None:
            time_window_hours = Config.TREND_ANALYSIS_WINDOW_HOURS

        logger.info(f"Detecting trends from {len(posts)} posts")

        # Filter posts by time window
        cutoff_time = datetime.now() - timedelta(hours=time_window_hours)
        recent_posts = [post for post in posts if post.created_at >= cutoff_time]

        # Extract all hashtags and keywords
        all_hashtags = []
        all_keywords = []

        for post in recent_posts:
            all_hashtags.extend(post.hashtags)
            all_keywords.extend(self.extract_keywords(post.content, top_k=5))

        # Count frequencies
        hashtag_counts = Counter(all_hashtags)
        keyword_counts = Counter(all_keywords)

        # Find trending hashtags
        trending_hashtags = []
        for hashtag, count in hashtag_counts.items():
            if count >= min_mentions:
                trending_hashtags.append((hashtag, count))

        # Find trending keywords
        trending_keywords = []
        for keyword, count in keyword_counts.items():
            if count >= min_mentions:
                trending_keywords.append((keyword, count))

        # Sort by frequency
        trending_hashtags.sort(key=lambda x: x[1], reverse=True)
        trending_keywords.sort(key=lambda x: x[1], reverse=True)

        # Create Trend objects
        trends = []

        # Process hashtag trends
        for hashtag, count in trending_hashtags[:20]:  # Top 20
            trend = self._create_trend_from_hashtag(hashtag, count, recent_posts)
            if trend:
                trends.append(trend)

        # Process keyword trends
        for keyword, count in trending_keywords[:20]:  # Top 20
            trend = self._create_trend_from_keyword(keyword, count, recent_posts)
            if trend:
                trends.append(trend)

        # Merge similar trends
        trends = self._merge_similar_trends(trends)

        # Calculate additional metrics
        for trend in trends:
            self._calculate_trend_metrics(trend, recent_posts)

        logger.info(f"Detected {len(trends)} trending topics")
        return trends

    def _create_trend_from_hashtag(
        self, hashtag: str, count: int, posts: List[SocialMediaPost]
    ) -> Optional[Trend]:
        """Create a Trend object from a hashtag"""
        # Find posts containing this hashtag
        related_posts = [post for post in posts if hashtag in post.hashtags]

        if not related_posts:
            return None

        # Extract content for description
        content_samples = [post.content[:100] for post in related_posts[:5]]
        description = f"Trending hashtag {hashtag} with {count} mentions. Content includes: {' '.join(content_samples)}"

        # Calculate sentiment distribution
        sentiment_counts = Counter(
            [post.sentiment.value for post in related_posts if post.sentiment]
        )

        # Calculate platform distribution
        platform_counts = Counter(
            [post.platform.value for post in related_posts if post.platform]
        )

        trend = Trend(
            topic=hashtag,
            description=description,
            hashtags=[hashtag],
            mention_count=count,
            related_posts=[post.id for post in related_posts],
            sentiment_distribution=dict(sentiment_counts),
            platform_distribution=dict(platform_counts),
            first_seen=min(post.created_at for post in related_posts),
            last_updated=max(post.created_at for post in related_posts),
        )

        return trend

    def _create_trend_from_keyword(
        self, keyword: str, count: int, posts: List[SocialMediaPost]
    ) -> Optional[Trend]:
        """Create a Trend object from a keyword"""
        # Find posts containing this keyword
        related_posts = []
        for post in posts:
            if keyword.lower() in post.content.lower():
                related_posts.append(post)

        if not related_posts:
            return None

        # Extract content for description
        content_samples = [post.content[:100] for post in related_posts[:5]]
        description = f"Trending keyword '{keyword}' with {count} mentions. Content includes: {' '.join(content_samples)}"

        # Calculate sentiment distribution
        sentiment_counts = Counter(
            [post.sentiment.value for post in related_posts if post.sentiment]
        )

        # Calculate platform distribution
        platform_counts = Counter(
            [post.platform.value for post in related_posts if post.platform]
        )

        trend = Trend(
            topic=keyword,
            description=description,
            keywords=[keyword],
            mention_count=count,
            related_posts=[post.id for post in related_posts],
            sentiment_distribution=dict(sentiment_counts),
            platform_distribution=dict(platform_counts),
            first_seen=min(post.created_at for post in related_posts),
            last_updated=max(post.created_at for post in related_posts),
        )

        return trend

    def _merge_similar_trends(self, trends: List[Trend]) -> List[Trend]:
        """Merge similar trends to avoid duplicates"""
        if len(trends) <= 1:
            return trends

        # Create TF-IDF vectors for trend descriptions
        descriptions = [trend.description for trend in trends]
        tfidf_matrix = self.vectorizer.fit_transform(descriptions)

        # Calculate similarity matrix
        similarity_matrix = cosine_similarity(tfidf_matrix)

        # Find similar trends
        merged_trends = []
        used_indices = set()

        for i in range(len(trends)):
            if i in used_indices:
                continue

            similar_trends = [trends[i]]
            used_indices.add(i)

            for j in range(i + 1, len(trends)):
                if j in used_indices:
                    continue

                if similarity_matrix[i][j] > 0.8:  # High similarity threshold
                    similar_trends.append(trends[j])
                    used_indices.add(j)

            # Merge similar trends
            if len(similar_trends) > 1:
                merged_trend = self._merge_trend_list(similar_trends)
                merged_trends.append(merged_trend)
            else:
                merged_trends.append(similar_trends[0])

        return merged_trends

    def _merge_trend_list(self, trends: List[Trend]) -> Trend:
        """Merge a list of similar trends into one"""
        if len(trends) == 1:
            return trends[0]

        # Combine all data
        combined_topic = " + ".join([trend.topic for trend in trends])
        combined_description = " | ".join([trend.description for trend in trends])
        combined_hashtags = list(
            set([tag for trend in trends for tag in trend.hashtags])
        )
        combined_keywords = list(set([kw for trend in trends for kw in trend.keywords]))

        # Sum counts
        total_mentions = sum(trend.mention_count for trend in trends)

        # Combine related posts
        all_related_posts = list(
            set([post_id for trend in trends for post_id in trend.related_posts])
        )

        # Combine sentiment distributions
        combined_sentiment = defaultdict(int)
        for trend in trends:
            for sentiment, count in trend.sentiment_distribution.items():
                combined_sentiment[sentiment] += count

        # Combine platform distributions
        combined_platform = defaultdict(int)
        for trend in trends:
            for platform, count in trend.platform_distribution.items():
                combined_platform[platform] += count

        # Find earliest and latest times
        first_seen = min(trend.first_seen for trend in trends)
        last_updated = max(trend.last_updated for trend in trends)

        merged_trend = Trend(
            topic=combined_topic,
            description=combined_description,
            hashtags=combined_hashtags,
            keywords=combined_keywords,
            mention_count=total_mentions,
            related_posts=all_related_posts,
            sentiment_distribution=dict(combined_sentiment),
            platform_distribution=dict(combined_platform),
            first_seen=first_seen,
            last_updated=last_updated,
        )

        return merged_trend

    def _calculate_trend_metrics(self, trend: Trend, posts: List[SocialMediaPost]):
        """Calculate additional metrics for a trend"""
        # Calculate engagement score
        related_posts = [post for post in posts if post.id in trend.related_posts]
        if related_posts:
            engagement_scores = [
                self.calculate_engagement_score(post) for post in related_posts
            ]
            trend.engagement_score = np.mean(engagement_scores)

        # Calculate growth rate
        if len(self.trends_history) > 0:
            # Find previous mention count for this trend
            previous_count = 0
            for historical_trend in self.trends_history:
                if historical_trend.topic == trend.topic:
                    previous_count = historical_trend.mention_count
                    break

            if previous_count > 0:
                trend.growth_rate = (
                    trend.mention_count - previous_count
                ) / previous_count

        # Calculate velocity (mentions per hour)
        time_span = (trend.last_updated - trend.first_seen).total_seconds() / 3600
        if time_span > 0:
            trend.velocity = trend.mention_count / time_span

        # Determine if viral
        trend.is_viral = (
            trend.mention_count >= 100
            and trend.velocity >= 10
            and trend.growth_rate >= 0.5
        )

        # Categorize trend
        trend.category = self._categorize_trend(trend)

    def _categorize_trend(self, trend: Trend) -> str:
        """Categorize a trend based on content and keywords"""
        content_lower = trend.description.lower()

        # Define category keywords
        categories = {
            "Technology": ["ai", "tech", "software", "app", "digital", "innovation"],
            "Politics": [
                "election",
                "vote",
                "government",
                "policy",
                "democrat",
                "republican",
            ],
            "Entertainment": ["movie", "celebrity", "music", "tv", "show", "actor"],
            "Sports": ["game", "team", "player", "championship", "league", "score"],
            "Business": ["stock", "market", "company", "ceo", "business", "finance"],
            "Health": ["covid", "vaccine", "health", "medical", "doctor", "hospital"],
            "Education": [
                "school",
                "university",
                "student",
                "teacher",
                "education",
                "learning",
            ],
        }

        for category, keywords in categories.items():
            if any(keyword in content_lower for keyword in keywords):
                return category

        return "General"

    def detect_viral_content(
        self, posts: List[SocialMediaPost], threshold: float = None
    ) -> List[SocialMediaPost]:
        """Detect viral content based on engagement and velocity"""
        if threshold is None:
            threshold = Config.TREND_DETECTION_THRESHOLD

        viral_posts = []

        for post in posts:
            engagement_score = self.calculate_engagement_score(post)

            # Normalize engagement score (0-1 scale)
            normalized_score = min(
                engagement_score / 1000, 1.0
            )  # Cap at 1000 engagement

            if normalized_score >= threshold:
                viral_posts.append(post)

        # Sort by engagement score
        viral_posts.sort(key=lambda x: self.calculate_engagement_score(x), reverse=True)

        return viral_posts

    def detect_social_movements(
        self, posts: List[SocialMediaPost]
    ) -> List[Dict[str, Any]]:
        """Detect social movements and cultural phenomena"""
        movements = []

        # Group posts by time and content similarity
        time_bins = self._create_time_bins(posts, bin_size_hours=6)

        for time_bin, bin_posts in time_bins.items():
            if len(bin_posts) < 5:  # Need minimum posts for movement detection
                continue

            # Analyze content patterns
            content_patterns = self._analyze_content_patterns(bin_posts)

            # Check for movement indicators
            if self._is_social_movement(content_patterns, bin_posts):
                movement = {
                    "time_period": time_bin,
                    "posts": bin_posts,
                    "patterns": content_patterns,
                    "movement_type": self._classify_movement_type(content_patterns),
                    "confidence": self._calculate_movement_confidence(
                        content_patterns, bin_posts
                    ),
                }
                movements.append(movement)

        return movements

    def _create_time_bins(
        self, posts: List[SocialMediaPost], bin_size_hours: int = 6
    ) -> Dict[datetime, List[SocialMediaPost]]:
        """Create time bins for temporal analysis"""
        bins = defaultdict(list)

        for post in posts:
            # Round to nearest bin
            bin_time = post.created_at.replace(
                hour=(post.created_at.hour // bin_size_hours) * bin_size_hours,
                minute=0,
                second=0,
                microsecond=0,
            )
            bins[bin_time].append(post)

        return dict(bins)

    def _analyze_content_patterns(self, posts: List[SocialMediaPost]) -> Dict[str, Any]:
        """Analyze content patterns in a group of posts"""
        # Extract common themes
        all_content = " ".join([post.content for post in posts])
        keywords = self.extract_keywords(all_content, top_k=20)

        # Analyze sentiment distribution
        sentiment_counts = Counter(
            [post.sentiment.value for post in posts if post.sentiment]
        )

        # Analyze hashtag patterns
        all_hashtags = [tag for post in posts for tag in post.hashtags]
        hashtag_counts = Counter(all_hashtags)

        # Analyze engagement patterns
        engagement_scores = [self.calculate_engagement_score(post) for post in posts]

        return {
            "keywords": keywords,
            "sentiment_distribution": dict(sentiment_counts),
            "hashtag_patterns": dict(hashtag_counts),
            "engagement_stats": {
                "mean": np.mean(engagement_scores),
                "std": np.std(engagement_scores),
                "total": sum(engagement_scores),
            },
        }

    def _is_social_movement(
        self, patterns: Dict[str, Any], posts: List[SocialMediaPost]
    ) -> bool:
        """Determine if content patterns indicate a social movement"""
        # Check for high engagement
        if patterns["engagement_stats"]["mean"] < 50:
            return False

        # Check for consistent sentiment
        sentiment_dist = patterns["sentiment_distribution"]
        if len(sentiment_dist) > 0:
            dominant_sentiment = max(sentiment_dist.values())
            if dominant_sentiment < len(posts) * 0.6:  # Need 60% consistency
                return False

        # Check for hashtag coordination
        hashtag_patterns = patterns["hashtag_patterns"]
        if len(hashtag_patterns) > 0:
            top_hashtag_count = max(hashtag_patterns.values())
            if top_hashtag_count < len(posts) * 0.3:  # Need 30% hashtag usage
                return False

        return True

    def _classify_movement_type(self, patterns: Dict[str, Any]) -> str:
        """Classify the type of social movement"""
        keywords = [kw.lower() for kw in patterns["keywords"]]

        # Define movement type keywords
        movement_types = {
            "Protest": ["protest", "rally", "march", "demonstration", "activism"],
            "Awareness": ["awareness", "education", "information", "spread"],
            "Support": ["support", "solidarity", "community", "help", "aid"],
            "Celebration": ["celebration", "victory", "success", "achievement"],
            "Memorial": ["memorial", "remember", "honor", "tribute"],
        }

        for movement_type, type_keywords in movement_types.items():
            if any(kw in keywords for kw in type_keywords):
                return movement_type

        return "General"

    def _calculate_movement_confidence(
        self, patterns: Dict[str, Any], posts: List[SocialMediaPost]
    ) -> float:
        """Calculate confidence score for movement detection"""
        confidence = 0.0

        # Engagement confidence (0-0.4)
        engagement_score = patterns["engagement_stats"]["mean"]
        if engagement_score > 100:
            confidence += 0.4
        elif engagement_score > 50:
            confidence += 0.2

        # Sentiment consistency (0-0.3)
        sentiment_dist = patterns["sentiment_distribution"]
        if len(sentiment_dist) > 0:
            dominant_sentiment = max(sentiment_dist.values())
            consistency = dominant_sentiment / len(posts)
            confidence += consistency * 0.3

        # Hashtag coordination (0-0.3)
        hashtag_patterns = patterns["hashtag_patterns"]
        if len(hashtag_patterns) > 0:
            top_hashtag_count = max(hashtag_patterns.values())
            coordination = top_hashtag_count / len(posts)
            confidence += coordination * 0.3

        return min(confidence, 1.0)

    def update_trends_history(self, trends: List[Trend]):
        """Update trends history for growth rate calculations"""
        self.trends_history.extend(trends)

        # Keep only recent trends (last 7 days)
        cutoff_time = datetime.now() - timedelta(days=7)
        self.trends_history = [
            trend for trend in self.trends_history if trend.last_updated >= cutoff_time
        ]


# Example usage and testing
if __name__ == "__main__":
    # Create sample posts for testing
    from datetime import datetime, timedelta

    sample_posts = [
        SocialMediaPost(
            platform=PlatformType.TWITTER,
            content="Amazing new AI breakthrough! #AI #Tech #Innovation",
            created_at=datetime.now() - timedelta(hours=2),
            likes=150,
            shares=50,
            comments=25,
            hashtags=["AI", "Tech", "Innovation"],
        ),
        SocialMediaPost(
            platform=PlatformType.REDDIT,
            content="Check out this incredible AI development",
            created_at=datetime.now() - timedelta(hours=1),
            likes=200,
            shares=30,
            comments=40,
            hashtags=["AI", "Development"],
        ),
    ]

    # Test trend detection
    engine = TrendDetectionEngine()
    trends = engine.detect_trending_topics(sample_posts)

    print(f"Detected {len(trends)} trends:")
    for trend in trends:
        print(f"- {trend.topic}: {trend.mention_count} mentions")

    # Test viral content detection
    viral_posts = engine.detect_viral_content(sample_posts)
    print(f"Found {len(viral_posts)} viral posts")

    # Test social movement detection
    movements = engine.detect_social_movements(sample_posts)
    print(f"Detected {len(movements)} potential social movements")
