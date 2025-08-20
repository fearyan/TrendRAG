import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class PlatformType(Enum):
    """Enum for social media platforms"""

    TWITTER = "twitter"
    REDDIT = "reddit"
    INSTAGRAM = "instagram"


class ContentType(Enum):
    """Enum for content types"""

    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    LINK = "link"
    POLL = "poll"


class SentimentType(Enum):
    """Enum for sentiment analysis results"""

    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"


@dataclass
class SocialMediaPost:
    """Data model for social media posts"""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    platform: PlatformType = None
    platform_post_id: str = ""
    author_id: str = ""
    author_username: str = ""
    author_display_name: str = ""
    content: str = ""
    content_type: ContentType = ContentType.TEXT
    url: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    # Engagement metrics
    likes: int = 0
    shares: int = 0
    comments: int = 0
    views: int = 0

    # Analysis results
    sentiment: SentimentType = SentimentType.NEUTRAL
    sentiment_score: float = 0.0
    keywords: List[str] = field(default_factory=list)
    hashtags: List[str] = field(default_factory=list)
    mentions: List[str] = field(default_factory=list)

    # Metadata
    language: str = "en"
    location: Optional[str] = None
    is_verified: bool = False
    is_retweet: bool = False
    is_reply: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage"""
        return {
            "id": self.id,
            "platform": self.platform.value if self.platform else None,
            "platform_post_id": self.platform_post_id,
            "author_id": self.author_id,
            "author_username": self.author_username,
            "author_display_name": self.author_display_name,
            "content": self.content,
            "content_type": self.content_type.value if self.content_type else None,
            "url": self.url,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "likes": self.likes,
            "shares": self.shares,
            "comments": self.comments,
            "views": self.views,
            "sentiment": self.sentiment.value if self.sentiment else None,
            "sentiment_score": self.sentiment_score,
            "keywords": self.keywords,
            "hashtags": self.hashtags,
            "mentions": self.mentions,
            "language": self.language,
            "location": self.location,
            "is_verified": self.is_verified,
            "is_retweet": self.is_retweet,
            "is_reply": self.is_reply,
        }


@dataclass
class Trend:
    """Data model for trending topics"""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    topic: str = ""
    description: str = ""
    keywords: List[str] = field(default_factory=list)
    hashtags: List[str] = field(default_factory=list)

    # Trend metrics
    mention_count: int = 0
    engagement_score: float = 0.0
    growth_rate: float = 0.0
    velocity: float = 0.0  # mentions per hour

    # Time tracking
    first_seen: datetime = field(default_factory=datetime.now)
    last_updated: datetime = field(default_factory=datetime.now)
    peak_time: Optional[datetime] = None

    # Related content
    related_posts: List[str] = field(default_factory=list)  # post IDs
    top_influencers: List[str] = field(default_factory=list)  # usernames

    # Analysis
    sentiment_distribution: Dict[str, int] = field(default_factory=dict)
    platform_distribution: Dict[str, int] = field(default_factory=dict)
    category: Optional[str] = None
    is_viral: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage"""
        return {
            "id": self.id,
            "topic": self.topic,
            "description": self.description,
            "keywords": self.keywords,
            "hashtags": self.hashtags,
            "mention_count": self.mention_count,
            "engagement_score": self.engagement_score,
            "growth_rate": self.growth_rate,
            "velocity": self.velocity,
            "first_seen": self.first_seen.isoformat(),
            "last_updated": self.last_updated.isoformat(),
            "peak_time": self.peak_time.isoformat() if self.peak_time else None,
            "related_posts": self.related_posts,
            "top_influencers": self.top_influencers,
            "sentiment_distribution": self.sentiment_distribution,
            "platform_distribution": self.platform_distribution,
            "category": self.category,
            "is_viral": self.is_viral,
        }


@dataclass
class TrendAnalysis:
    """Data model for trend analysis results"""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    trend_id: str = ""
    analysis_timestamp: datetime = field(default_factory=datetime.now)

    # Context and insights
    cultural_context: str = ""
    historical_precedents: List[str] = field(default_factory=list)
    related_events: List[str] = field(default_factory=list)

    # Impact analysis
    potential_impact: str = ""
    audience_demographics: Dict[str, Any] = field(default_factory=dict)
    geographic_spread: List[str] = field(default_factory=list)

    # Predictions
    predicted_duration: str = ""
    predicted_peak: Optional[datetime] = None
    risk_factors: List[str] = field(default_factory=list)

    # Recommendations
    action_items: List[str] = field(default_factory=list)
    monitoring_priority: str = "medium"  # low, medium, high, critical

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage"""
        return {
            "id": self.id,
            "trend_id": self.trend_id,
            "analysis_timestamp": self.analysis_timestamp.isoformat(),
            "cultural_context": self.cultural_context,
            "historical_precedents": self.historical_precedents,
            "related_events": self.related_events,
            "potential_impact": self.potential_impact,
            "audience_demographics": self.audience_demographics,
            "geographic_spread": self.geographic_spread,
            "predicted_duration": self.predicted_duration,
            "predicted_peak": (
                self.predicted_peak.isoformat() if self.predicted_peak else None
            ),
            "risk_factors": self.risk_factors,
            "action_items": self.action_items,
            "monitoring_priority": self.monitoring_priority,
        }


@dataclass
class RAGQuery:
    """Data model for RAG queries"""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    query_text: str = ""
    query_timestamp: datetime = field(default_factory=datetime.now)

    # Results
    retrieved_documents: List[Dict[str, Any]] = field(default_factory=list)
    generated_response: str = ""
    confidence_score: float = 0.0

    # Metadata
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    query_type: str = "general"  # trend, context, analysis, etc.

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage"""
        return {
            "id": self.id,
            "query_text": self.query_text,
            "query_timestamp": self.query_timestamp.isoformat(),
            "retrieved_documents": self.retrieved_documents,
            "generated_response": self.generated_response,
            "confidence_score": self.confidence_score,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "query_type": self.query_type,
        }
