import logging
import re
import time
from datetime import datetime
from typing import List

import praw
import tweepy

from config import Config
from data_models import ContentType, PlatformType, SocialMediaPost

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SocialMediaIngestion:
    """Main class for ingesting social media data from multiple platforms"""

    def __init__(self):
        self.twitter_client = None
        self.reddit_client = None
        self.setup_clients()

    def setup_clients(self):
        """Initialize API clients for different platforms"""
        try:
            # Setup Twitter client
            if Config.TWITTER_BEARER_TOKEN:
                self.twitter_client = tweepy.Client(
                    bearer_token=Config.TWITTER_BEARER_TOKEN,
                    consumer_key=Config.TWITTER_API_KEY,
                    consumer_secret=Config.TWITTER_API_SECRET,
                    access_token=Config.TWITTER_ACCESS_TOKEN,
                    access_token_secret=Config.TWITTER_ACCESS_TOKEN_SECRET,
                    wait_on_rate_limit=True,
                )
                logger.info("Twitter client initialized successfully")

            # Setup Reddit client
            if Config.REDDIT_CLIENT_ID and Config.REDDIT_CLIENT_SECRET:
                self.reddit_client = praw.Reddit(
                    client_id=Config.REDDIT_CLIENT_ID,
                    client_secret=Config.REDDIT_CLIENT_SECRET,
                    user_agent=Config.REDDIT_USER_AGENT,
                )
                logger.info("Reddit client initialized successfully")

        except Exception as e:
            logger.error(f"Error setting up clients: {e}")

    def ingest_twitter_data(
        self, query: str = None, max_results: int = 100
    ) -> List[SocialMediaPost]:
        """Ingest data from Twitter/X"""
        posts = []

        if not self.twitter_client:
            logger.warning("Twitter client not available")
            return posts

        try:
            # Use trending topics if no query provided
            if not query:
                query = "trending OR viral OR popular"

            # Search tweets
            tweets = self.twitter_client.search_recent_tweets(
                query=query,
                max_results=min(max_results, 100),
                tweet_fields=[
                    "created_at",
                    "author_id",
                    "public_metrics",
                    "entities",
                    "lang",
                ],
                user_fields=["username", "name", "verified"],
                expansions=["author_id", "entities.mentions.username"],
            )

            if not tweets.data:
                return posts

            # Get user information
            users = {user.id: user for user in tweets.includes.get("users", [])}

            for tweet in tweets.data:
                user = users.get(tweet.author_id)

                # Extract hashtags and mentions
                hashtags = []
                mentions = []
                if tweet.entities and "hashtags" in tweet.entities:
                    hashtags = [tag["tag"] for tag in tweet.entities["hashtags"]]
                if tweet.entities and "mentions" in tweet.entities:
                    mentions = [
                        mention["username"] for mention in tweet.entities["mentions"]
                    ]

                # Create post object
                post = SocialMediaPost(
                    platform=PlatformType.TWITTER,
                    platform_post_id=str(tweet.id),
                    author_id=tweet.author_id,
                    author_username=user.username if user else "",
                    author_display_name=user.name if user else "",
                    content=tweet.text,
                    url=f"https://twitter.com/user/status/{tweet.id}",
                    created_at=tweet.created_at,
                    likes=tweet.public_metrics.get("like_count", 0),
                    shares=tweet.public_metrics.get("retweet_count", 0),
                    comments=tweet.public_metrics.get("reply_count", 0),
                    views=tweet.public_metrics.get("impression_count", 0),
                    language=tweet.lang or "en",
                    is_verified=user.verified if user else False,
                    hashtags=hashtags,
                    mentions=mentions,
                )

                posts.append(post)

        except Exception as e:
            logger.error(f"Error ingesting Twitter data: {e}")

        return posts

    def ingest_reddit_data(
        self, subreddits: List[str] = None, max_posts: int = 100
    ) -> List[SocialMediaPost]:
        """Ingest data from Reddit"""
        posts = []

        if not self.reddit_client:
            logger.warning("Reddit client not available")
            return posts

        if not subreddits:
            subreddits = ["popular", "trending", "viral", "all"]

        try:
            for subreddit_name in subreddits:
                try:
                    subreddit = self.reddit_client.subreddit(subreddit_name)

                    # Get hot posts
                    for submission in subreddit.hot(
                        limit=min(max_posts // len(subreddits), 25)
                    ):
                        # Extract hashtags and mentions
                        hashtags = re.findall(
                            r"#\w+", submission.title + " " + submission.selftext
                        )
                        mentions = re.findall(
                            r"@\w+", submission.title + " " + submission.selftext
                        )

                        # Determine content type
                        content_type = ContentType.TEXT
                        if submission.is_video:
                            content_type = ContentType.VIDEO
                        elif submission.is_self:
                            content_type = ContentType.TEXT
                        elif submission.url:
                            content_type = ContentType.LINK

                        post = SocialMediaPost(
                            platform=PlatformType.REDDIT,
                            platform_post_id=str(submission.id),
                            author_id=(
                                str(submission.author.id) if submission.author else ""
                            ),
                            author_username=(
                                submission.author.name
                                if submission.author
                                else "[deleted]"
                            ),
                            author_display_name=(
                                submission.author.name
                                if submission.author
                                else "[deleted]"
                            ),
                            content=submission.title + "\n\n" + submission.selftext,
                            content_type=content_type,
                            url=f"https://reddit.com{submission.permalink}",
                            created_at=datetime.fromtimestamp(submission.created_utc),
                            likes=submission.score,
                            comments=submission.num_comments,
                            hashtags=hashtags,
                            mentions=mentions,
                        )

                        posts.append(post)

                except Exception as e:
                    logger.error(f"Error processing subreddit {subreddit_name}: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error ingesting Reddit data: {e}")

        return posts

    def ingest_instagram_data(
        self, hashtags: List[str] = None, max_posts: int = 50
    ) -> List[SocialMediaPost]:
        """Ingest data from Instagram (using web scraping as fallback)"""
        posts = []

        if not hashtags:
            hashtags = ["trending", "viral", "popular"]

        try:
            for hashtag in hashtags:
                # Note: Instagram scraping requires more sophisticated approaches
                # This is a simplified version for demonstration
                logger.info(
                    f"Instagram scraping for #{hashtag} would require additional setup"
                )

                # Placeholder for actual Instagram data
                # In production, you'd use Instagram's API or advanced web scraping

        except Exception as e:
            logger.error(f"Error ingesting Instagram data: {e}")

        return posts

    def ingest_all_platforms(
        self, max_posts_per_platform: int = 100
    ) -> List[SocialMediaPost]:
        """Ingest data from all available platforms"""
        all_posts = []

        logger.info("Starting data ingestion from all platforms...")

        # Twitter ingestion
        try:
            twitter_posts = self.ingest_twitter_data(max_results=max_posts_per_platform)
            all_posts.extend(twitter_posts)
            logger.info(f"Ingested {len(twitter_posts)} posts from Twitter")
        except Exception as e:
            logger.error(f"Twitter ingestion failed: {e}")

        # Reddit ingestion
        try:
            reddit_posts = self.ingest_reddit_data(max_posts=max_posts_per_platform)
            all_posts.extend(reddit_posts)
            logger.info(f"Ingested {len(reddit_posts)} posts from Reddit")
        except Exception as e:
            logger.error(f"Reddit ingestion failed: {e}")

        # Instagram ingestion
        try:
            instagram_posts = self.ingest_instagram_data(
                max_posts=max_posts_per_platform
            )
            all_posts.extend(instagram_posts)
            logger.info(f"Ingested {len(instagram_posts)} posts from Instagram")
        except Exception as e:
            logger.error(f"Instagram ingestion failed: {e}")

        logger.info(f"Total posts ingested: {len(all_posts)}")
        return all_posts

    def get_trending_topics(self, platform: PlatformType = None) -> List[str]:
        """Get trending topics from specified platform or all platforms"""
        trending_topics = []

        try:
            if platform == PlatformType.TWITTER or platform is None:
                if self.twitter_client:
                    # Get Twitter trending topics
                    # Note: Twitter API v2 doesn't provide trending topics directly
                    # This would require additional API calls or external services
                    trending_topics.extend(["#AI", "#Tech", "#News", "#Trending"])

            if platform == PlatformType.REDDIT or platform is None:
                if self.reddit_client:
                    # Get Reddit trending topics
                    try:
                        trending = self.reddit_client.subreddit("popular").hot(limit=10)
                        for post in trending:
                            trending_topics.append(post.title[:50])
                    except Exception as e:
                        logger.error(f"Error getting Reddit trends: {e}")

        except Exception as e:
            logger.error(f"Error getting trending topics: {e}")

        return trending_topics[:20]  # Limit to top 20

    def filter_content(
        self,
        posts: List[SocialMediaPost],
        min_engagement: int = 10,
        min_length: int = 20,
        exclude_keywords: List[str] = None,
    ) -> List[SocialMediaPost]:
        """Filter posts based on quality criteria"""
        if exclude_keywords is None:
            exclude_keywords = ["spam", "bot", "fake"]

        filtered_posts = []

        for post in posts:
            # Check engagement
            total_engagement = post.likes + post.shares + post.comments + post.views

            # Check content length
            if len(post.content) < min_length:
                continue

            # Check for excluded keywords
            content_lower = post.content.lower()
            if any(keyword.lower() in content_lower for keyword in exclude_keywords):
                continue

            # Check engagement threshold
            if total_engagement >= min_engagement:
                filtered_posts.append(post)

        return filtered_posts

    def rate_limit_handler(self, platform: PlatformType):
        """Handle rate limiting for different platforms"""
        if platform == PlatformType.TWITTER:
            time.sleep(60)  # Twitter rate limit: 300 requests per 15 minutes
        elif platform == PlatformType.REDDIT:
            time.sleep(1)  # Reddit rate limit: 60 requests per minute
        elif platform == PlatformType.INSTAGRAM:
            time.sleep(5)  # Instagram rate limit: 200 requests per hour


# Example usage and testing
if __name__ == "__main__":
    ingestion = SocialMediaIngestion()

    # Test data ingestion
    posts = ingestion.ingest_all_platforms(max_posts_per_platform=50)
    print(f"Total posts ingested: {len(posts)}")

    # Test filtering
    filtered_posts = ingestion.filter_content(posts, min_engagement=5)
    print(f"Filtered posts: {len(filtered_posts)}")

    # Test trending topics
    trends = ingestion.get_trending_topics()
    print(f"Trending topics: {trends[:5]}")
