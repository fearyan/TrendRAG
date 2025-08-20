import unittest
import sys
import os
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_models import (
    SocialMediaPost,
    Trend,
    TrendAnalysis,
    PlatformType,
    ContentType,
    SentimentType,
)
from data_ingestion import SocialMediaIngestion
from trend_detection import TrendDetectionEngine
from rag_system import RAGSystem
from config import Config


class TestDataModels(unittest.TestCase):
    """Test data models and their functionality"""

    def setUp(self):
        """Set up test data"""
        self.sample_post = SocialMediaPost(
            platform=PlatformType.TWITTER,
            author_username="test_user",
            author_display_name="Test User",
            content="This is a test post #test #demo",
            hashtags=["test", "demo"],
            mentions=["user1", "user2"],
            likes=100,
            shares=50,
            comments=25,
            sentiment_score=0.8,
        )

        self.sample_trend = Trend(
            topic="Test Trend",
            description="A test trend for testing",
            hashtags=["test", "trend"],
            mention_count=150,
            engagement_score=85.5,
            category="Technology",
        )

        self.sample_analysis = TrendAnalysis(
            trend_id="test_trend_id",
            cultural_context="Test cultural context",
            potential_impact="High impact expected",
            predicted_duration="2-3 weeks",
        )

    def test_social_media_post_creation(self):
        """Test SocialMediaPost creation and properties"""
        self.assertEqual(self.sample_post.author_username, "test_user")
        self.assertEqual(self.sample_post.platform, PlatformType.TWITTER)
        self.assertEqual(len(self.sample_post.hashtags), 2)
        self.assertEqual(self.sample_post.sentiment_score, 0.8)

    def test_post_to_dict_conversion(self):
        """Test post to dictionary conversion"""
        post_dict = self.sample_post.to_dict()
        self.assertIsInstance(post_dict, dict)
        self.assertEqual(post_dict["author_username"], "test_user")
        self.assertEqual(post_dict["platform"], "twitter")

    def test_trend_creation(self):
        """Test Trend creation and properties"""
        self.assertEqual(self.sample_trend.topic, "Test Trend")
        self.assertEqual(self.sample_trend.mention_count, 150)
        self.assertEqual(self.sample_trend.category, "Technology")

    def test_trend_to_dict_conversion(self):
        """Test trend to dictionary conversion"""
        trend_dict = self.sample_trend.to_dict()
        self.assertIsInstance(trend_dict, dict)
        self.assertEqual(trend_dict["topic"], "Test Trend")
        self.assertEqual(trend_dict["category"], "Technology")

    def test_analysis_creation(self):
        """Test TrendAnalysis creation and properties"""
        self.assertEqual(self.sample_analysis.trend_id, "test_trend_id")
        self.assertEqual(self.sample_analysis.cultural_context, "Test cultural context")
        self.assertEqual(self.sample_analysis.predicted_duration, "2-3 weeks")


class TestDataIngestion(unittest.TestCase):
    """Test data ingestion functionality"""

    def setUp(self):
        """Set up test data"""
        self.ingestion = SocialMediaIngestion()

    @patch("data_ingestion.tweepy.Client")
    def test_twitter_client_setup(self, mock_tweepy):
        """Test Twitter client setup"""
        # Mock successful setup
        mock_client = Mock()
        mock_tweepy.return_value = mock_client

        # Test with valid credentials
        with patch.dict("os.environ", {"TWITTER_BEARER_TOKEN": "test_token"}):
            ingestion = SocialMediaIngestion()
            # Should not raise an exception

    def test_content_filtering(self):
        """Test content filtering functionality"""
        # Create test posts
        posts = [
            SocialMediaPost(
                platform=PlatformType.TWITTER,
                content="Good content with engagement",
                likes=100,
                shares=50,
                comments=25,
            ),
            SocialMediaPost(
                platform=PlatformType.TWITTER,
                content="Spam content",
                likes=1,
                shares=0,
                comments=0,
            ),
        ]

        # Filter posts
        filtered = self.ingestion.filter_content(posts, min_engagement=10)

        # Should filter out low-engagement posts
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0].content, "Good content with engagement")

    def test_trending_topics_extraction(self):
        """Test trending topics extraction"""
        topics = self.ingestion.get_trending_topics()
        self.assertIsInstance(topics, list)
        # Should return some trending topics (even if empty)


class TestTrendDetection(unittest.TestCase):
    """Test trend detection functionality"""

    def setUp(self):
        """Set up test data"""
        self.engine = TrendDetectionEngine()

        # Create sample posts
        self.sample_posts = [
            SocialMediaPost(
                platform=PlatformType.TWITTER,
                content="AI is amazing! #AI #Technology #Innovation",
                created_at=datetime.now() - timedelta(hours=1),
                likes=200,
                shares=80,
                comments=40,
                hashtags=["AI", "Technology", "Innovation"],
            ),
            SocialMediaPost(
                platform=PlatformType.REDDIT,
                content="Check out this AI breakthrough",
                created_at=datetime.now() - timedelta(hours=2),
                likes=150,
                shares=60,
                comments=30,
                hashtags=["AI", "Breakthrough"],
            ),
        ]

    def test_text_preprocessing(self):
        """Test text preprocessing functionality"""
        test_text = "This is a TEST text with #hashtag and @mention"
        processed = self.engine.preprocess_text(test_text)

        self.assertIn("test", processed.lower())
        self.assertIn("hashtag", processed)
        self.assertIn("mention", processed)

    def test_keyword_extraction(self):
        """Test keyword extraction"""
        test_text = "Artificial Intelligence is transforming technology and innovation"
        keywords = self.engine.extract_keywords(test_text, top_k=5)

        self.assertIsInstance(keywords, list)
        self.assertLessEqual(len(keywords), 5)
        # Should extract meaningful keywords

    def test_engagement_score_calculation(self):
        """Test engagement score calculation"""
        post = self.sample_posts[0]
        score = self.engine.calculate_engagement_score(post)

        self.assertIsInstance(score, float)
        self.assertGreater(score, 0)
        # Higher engagement should result in higher score

    def test_trend_detection(self):
        """Test trend detection from posts"""
        trends = self.engine.detect_trending_topics(self.sample_posts)

        self.assertIsInstance(trends, list)
        # Should detect trends from hashtags and keywords

    def test_viral_content_detection(self):
        """Test viral content detection"""
        viral_posts = self.engine.detect_viral_content(self.sample_posts, threshold=0.5)

        self.assertIsInstance(viral_posts, list)
        # Should identify high-engagement posts as viral


class TestRAGSystem(unittest.TestCase):
    """Test RAG system functionality"""

    def setUp(self):
        """Set up test data"""
        # Mock ChromaDB to avoid actual database operations
        with patch("rag_system.chromadb.PersistentClient"):
            self.rag_system = RAGSystem()

        self.sample_query = "What are the current AI trends?"

    def test_system_initialization(self):
        """Test RAG system initialization"""
        self.assertIsNotNone(self.rag_system)
        # Should initialize without errors

    @patch("rag_system.openai.ChatCompletion.create")
    def test_contextual_response_generation(self, mock_openai):
        """Test contextual response generation"""
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "AI trends are growing rapidly."
        mock_openai.return_value = mock_response

        # Test response generation
        response = self.rag_system.generate_contextual_response(self.sample_query)

        self.assertIsInstance(response, str)
        self.assertIn("AI trends", response)

    def test_template_response_fallback(self):
        """Test template response when OpenAI is not available"""
        # Test without OpenAI client
        self.rag_system.openai_client = None

        response = self.rag_system.generate_contextual_response(self.sample_query)

        self.assertIsInstance(response, str)
        self.assertIn("AI", response)

    def test_query_processing(self):
        """Test complete query processing"""
        # Mock search results
        with patch.object(self.rag_system, "search_posts") as mock_search:
            mock_search.return_value = [{"document": "Sample AI content"}]

            result = self.rag_system.query_system(self.sample_query)

            self.assertIsInstance(result, object)  # RAGQuery object
            self.assertEqual(result.query_text, self.sample_query)


class TestConfiguration(unittest.TestCase):
    """Test configuration functionality"""

    def test_config_validation(self):
        """Test configuration validation"""
        # Test with missing required fields
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(ValueError):
                Config.validate_config()

    def test_config_defaults(self):
        """Test configuration default values"""
        # Test default values
        self.assertEqual(Config.CHUNK_SIZE, 500)
        self.assertEqual(Config.TOP_K_RESULTS, 5)
        self.assertEqual(Config.TREND_DETECTION_THRESHOLD, 0.7)


class TestIntegration(unittest.TestCase):
    """Test system integration"""

    def setUp(self):
        """Set up test data"""
        self.sample_posts = [
            SocialMediaPost(
                platform=PlatformType.TWITTER,
                content="AI breakthrough! #AI #Tech",
                created_at=datetime.now(),
                likes=100,
                shares=50,
                comments=25,
                hashtags=["AI", "Tech"],
            )
        ]

    def test_end_to_end_workflow(self):
        """Test complete end-to-end workflow"""
        # This test would require more complex mocking
        # For now, just test that components can work together
        try:
            # Initialize components
            ingestion = SocialMediaIngestion()
            trend_engine = TrendDetectionEngine()

            # Test that components can be created
            self.assertIsNotNone(ingestion)
            self.assertIsNotNone(trend_engine)

        except Exception as e:
            self.fail(f"End-to-end workflow failed: {e}")


def run_tests():
    """Run all tests"""
    # Create test suite
    test_suite = unittest.TestSuite()

    # Add test classes
    test_classes = [
        TestDataModels,
        TestDataIngestion,
        TestTrendDetection,
        TestRAGSystem,
        TestConfiguration,
        TestIntegration,
    ]

    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)

    # Print summary
    print(f"\n{'='*50}")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"{'='*50}")

    return result.wasSuccessful()


if __name__ == "__main__":
    # Run tests
    success = run_tests()

    # Exit with appropriate code
    sys.exit(0 if success else 1)
