#!/usr/bin/env python3
"""
Social Media RAG - Demo Script
This script demonstrates the key features of the Social Media RAG system
"""

import os
import sys
from datetime import datetime, timedelta

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_models import (
    PlatformType,
    SocialMediaPost,
)
from rag_system import RAGSystem
from trend_detection import TrendDetectionEngine


def create_sample_data():
    """Create sample social media posts for demonstration"""
    print("📱 Creating sample social media posts...")

    sample_posts = [
        SocialMediaPost(
            platform=PlatformType.TWITTER,
            author_username="tech_enthusiast",
            author_display_name="Tech Enthusiast",
            content="Amazing breakthrough in AI technology! The new GPT-5 model shows incredible capabilities. #AI #Technology #Innovation #GPT5",
            created_at=datetime.now() - timedelta(hours=2),
            likes=1250,
            shares=450,
            comments=89,
            hashtags=["AI", "Technology", "Innovation", "GPT5"],
            sentiment_score=0.8,
        ),
        SocialMediaPost(
            platform=PlatformType.REDDIT,
            author_username="science_lover",
            author_display_name="Science Lover",
            content="Just read about the latest quantum computing developments. This could revolutionize everything we know about computing! #QuantumComputing #Science #Technology",
            created_at=datetime.now() - timedelta(hours=1),
            likes=890,
            shares=120,
            comments=156,
            hashtags=["QuantumComputing", "Science", "Technology"],
            sentiment_score=0.9,
        ),
        SocialMediaPost(
            platform=PlatformType.TWITTER,
            author_username="news_aggregator",
            author_display_name="News Aggregator",
            content="Breaking: Major tech companies announce collaboration on AI safety standards. This is a game-changer for the industry! #AISafety #TechNews #Collaboration",
            created_at=datetime.now() - timedelta(hours=3),
            likes=2100,
            shares=780,
            comments=234,
            hashtags=["AISafety", "TechNews", "Collaboration"],
            sentiment_score=0.7,
        ),
        SocialMediaPost(
            platform=PlatformType.REDDIT,
            author_username="climate_activist",
            author_display_name="Climate Activist",
            content="New study shows alarming climate change data. We need immediate action to address this crisis. #ClimateChange #Environment #Activism",
            created_at=datetime.now() - timedelta(hours=4),
            likes=650,
            shares=200,
            comments=89,
            hashtags=["ClimateChange", "Environment", "Activism"],
            sentiment_score=-0.3,
        ),
        SocialMediaPost(
            platform=PlatformType.TWITTER,
            author_username="space_explorer",
            author_display_name="Space Explorer",
            content="Incredible images from the James Webb Space Telescope! The universe is more beautiful than we imagined. #Space #JWST #Astronomy #Science",
            created_at=datetime.now() - timedelta(hours=5),
            likes=1800,
            shares=600,
            comments=120,
            hashtags=["Space", "JWST", "Astronomy", "Science"],
            sentiment_score=0.95,
        ),
    ]

    print(f"✅ Created {len(sample_posts)} sample posts")
    return sample_posts


def demonstrate_trend_detection(posts):
    """Demonstrate trend detection capabilities"""
    print("\n🔍 Demonstrating trend detection...")

    engine = TrendDetectionEngine()

    # Detect trending topics
    trends = engine.detect_trending_topics(posts)
    print(f"✅ Detected {len(trends)} trending topics:")

    for i, trend in enumerate(trends[:5], 1):
        print(f"  {i}. {trend.topic} ({trend.mention_count} mentions)")
        print(f"     Category: {trend.category}")
        print(f"     Viral: {'🔥 Yes' if trend.is_viral else '❌ No'}")
        print(f"     Engagement Score: {trend.engagement_score:.1f}")
        print()

    # Detect viral content
    viral_posts = engine.detect_viral_content(posts, threshold=0.6)
    print(f"🔥 Found {len(viral_posts)} viral posts")

    # Detect social movements
    movements = engine.detect_social_movements(posts)
    print(f"🌍 Detected {len(movements)} potential social movements")

    return trends


def demonstrate_rag_system(posts, trends):
    """Demonstrate RAG system capabilities"""
    print("\n🤖 Demonstrating RAG system...")

    try:
        rag_system = RAGSystem()
        print("✅ RAG system initialized successfully")

        # Add data to the system
        rag_system.add_posts_to_database(posts)
        rag_system.add_trends_to_database(trends)
        print("✅ Data added to vector database")

        # Test queries
        test_queries = [
            "What are the current AI trends?",
            "Why is climate change content getting attention?",
            "What's happening with space exploration?",
            "How are people reacting to tech news?",
        ]

        print("\n💬 Testing RAG queries:")
        for query in test_queries:
            print(f"\nQ: {query}")
            try:
                result = rag_system.query_system(query)
                print(f"A: {result.generated_response[:200]}...")
                print(f"   Confidence: {result.confidence_score:.2f}")
            except Exception as e:
                print(f"   Error: {e}")

    except Exception as e:
        print(f"⚠️  RAG system demo limited: {e}")
        print("   This is expected without proper API keys")


def demonstrate_analytics(posts):
    """Demonstrate analytics capabilities"""
    print("\n📊 Demonstrating analytics...")

    # Platform distribution
    platform_counts = {}
    for post in posts:
        platform = post.platform.value
        platform_counts[platform] = platform_counts.get(platform, 0) + 1

    print("📱 Platform Distribution:")
    for platform, count in platform_counts.items():
        print(f"  {platform}: {count} posts")

    # Sentiment analysis
    positive_posts = [p for p in posts if p.sentiment_score and p.sentiment_score > 0]
    negative_posts = [p for p in posts if p.sentiment_score and p.sentiment_score < 0]
    neutral_posts = [p for p in posts if p.sentiment_score and p.sentiment_score == 0]

    print("\n😊 Sentiment Analysis:")
    print(f"  Positive: {len(positive_posts)} posts")
    print(f"  Negative: {len(negative_posts)} posts")
    print(f"  Neutral: {len(neutral_posts)} posts")

    # Engagement analysis
    total_engagement = sum(p.likes + p.shares + p.comments + p.views for p in posts)
    avg_engagement = total_engagement / len(posts)

    print("\n📈 Engagement Analysis:")
    print(f"  Total Engagement: {total_engagement:,}")
    print(f"  Average per Post: {avg_engagement:.1f}")

    # Top hashtags
    hashtag_counts = {}
    for post in posts:
        for hashtag in post.hashtags:
            hashtag_counts[hashtag] = hashtag_counts.get(hashtag, 0) + 1

    print("\n🏷️  Top Hashtags:")
    sorted_hashtags = sorted(hashtag_counts.items(), key=lambda x: x[1], reverse=True)
    for hashtag, count in sorted_hashtags[:5]:
        print(f"  #{hashtag}: {count} mentions")


def main():
    """Main demo function"""
    print("=" * 60)
    print("🚀 Social Media RAG - System Demo")
    print("=" * 60)
    print()

    try:
        # Step 1: Create sample data
        posts = create_sample_data()

        # Step 2: Demonstrate trend detection
        trends = demonstrate_trend_detection(posts)

        # Step 3: Demonstrate RAG system
        demonstrate_rag_system(posts, trends)

        # Step 4: Demonstrate analytics
        demonstrate_analytics(posts)

        print("\n" + "=" * 60)
        print("🎉 Demo completed successfully!")
        print("=" * 60)
        print()
        print("Next steps:")
        print("1. Set up your API keys in .env file")
        print("2. Run: streamlit run streamlit_app.py")
        print("3. Access the web interface at http://localhost:8501")
        print()
        print("For more information, see README.md")

    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        print("\nThis might be due to missing dependencies or configuration.")
        print("Please ensure all requirements are installed and try again.")
        sys.exit(1)


if __name__ == "__main__":
    main()
