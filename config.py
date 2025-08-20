import os

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configuration class for the Social Media RAG system"""

    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = "gpt-3.5-turbo"

    # Twitter/X API Configuration
    TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "")
    TWITTER_API_KEY = os.getenv("TWITTER_API_KEY", "")
    TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET", "")
    TWITTER_ACCESS_TOKEN = os.getenv("TWITTER_ACCESS_TOKEN", "")
    TWITTER_ACCESS_TOKEN_SECRET = os.getenv("TWITTER_ACCESS_TOKEN_SECRET", "")

    # Reddit API Configuration
    REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID", "")
    REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET", "")
    REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "SocialMediaRAG/1.0")

    # Instagram Configuration (using web scraping as fallback)
    INSTAGRAM_USERNAME = os.getenv("INSTAGRAM_USERNAME", "")
    INSTAGRAM_PASSWORD = os.getenv("INSTAGRAM_PASSWORD", "")

    # Database Configuration
    CHROMA_PERSIST_DIRECTORY = "./chroma_db"
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
    MONGODB_DB = "social_media_rag"

    # Trend Detection Configuration
    TREND_DETECTION_THRESHOLD = 0.7
    MIN_MENTIONS_FOR_TREND = 10
    TREND_ANALYSIS_WINDOW_HOURS = 24

    # Content Processing Configuration
    MAX_CONTENT_LENGTH = 1000
    BATCH_SIZE = 100
    UPDATE_INTERVAL_MINUTES = 15

    # RAG Configuration
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 50
    TOP_K_RESULTS = 5
    SIMILARITY_THRESHOLD = 0.7

    # UI Configuration
    STREAMLIT_THEME = "light"
    PAGE_TITLE = "Social Media RAG - Trend Analysis"
    PAGE_ICON = "📊"

    @classmethod
    def validate_config(cls):
        """Validate that required configuration is present"""
        required_env = [
            "OPENAI_API_KEY",
            "TWITTER_BEARER_TOKEN",
            "REDDIT_CLIENT_ID",
            "REDDIT_CLIENT_SECRET",
        ]

        # Validate against the current process environment to reflect runtime state
        missing = [name for name in required_env if not os.getenv(name)]
        if missing:
            raise ValueError(f"Missing required configuration: {', '.join(missing)}")
        return True
