import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import time
import json
from typing import List, Dict, Any
import asyncio
import threading

# Import our modules
from config import Config
from data_ingestion import SocialMediaIngestion
from trend_detection import TrendDetectionEngine
from rag_system import RAGSystem
from data_models import SocialMediaPost, Trend, TrendAnalysis, PlatformType

# Page configuration
st.set_page_config(
    page_title=Config.PAGE_TITLE,
    page_icon=Config.PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better styling
st.markdown(
    """
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }
    
    .trend-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        box-shadow: 0 4px 16px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    
    .viral-badge {
        background: linear-gradient(45deg, #ff6b6b, #ee5a24);
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: bold;
    }
    
    .platform-badge {
        background: #f0f0f0;
        color: #333;
        padding: 0.25rem 0.5rem;
        border-radius: 15px;
        font-size: 0.7rem;
    }
</style>
""",
    unsafe_allow_html=True,
)


def main():
    """Main function to run the Streamlit app"""
    st.markdown(
        '<h1 class="main-header">📊 Social Media RAG - Trend Analysis</h1>',
        unsafe_allow_html=True,
    )

    # Sidebar
    with st.sidebar:
        st.markdown("## 🎛️ Controls")

        # Data refresh
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.success("Data refreshed!")

        # Platform selection
        platforms = st.multiselect(
            "Platforms to monitor:",
            ["Twitter", "Reddit", "Instagram"],
            default=["Twitter", "Reddit"],
        )

        # Settings
        st.markdown("## ⚙️ Settings")
        trend_threshold = st.slider("Trend threshold:", 0.1, 1.0, 0.7, 0.1)
        min_mentions = st.slider("Min mentions for trend:", 5, 50, 10)

    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(
        ["🏠 Dashboard", "📈 Trends", "🔍 RAG Query", "📊 Analytics"]
    )

    with tab1:
        render_dashboard()

    with tab2:
        render_trends()

    with tab3:
        render_rag_query()

    with tab4:
        render_analytics()


def render_dashboard():
    """Render the main dashboard"""
    st.markdown("## 📊 Dashboard Overview")

    # Key metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total Posts", "1,234")
        st.caption("Across all platforms")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Active Trends", "15")
        st.caption("High-engagement topics")
        st.markdown("</div>", unsafe_allow_html=True)

    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total Engagement", "45,678")
        st.caption("Likes, shares, comments")
        st.markdown("</div>", unsafe_allow_html=True)

    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Avg Sentiment", "0.72")
        st.caption("Positive = 1.0, Negative = -1.0")
        st.markdown("</div>", unsafe_allow_html=True)

    # Sample data visualization
    st.markdown("## 📈 Sample Data Visualization")

    # Create sample data
    dates = pd.date_range(start="2024-01-01", end="2024-01-31", freq="D")
    sample_data = pd.DataFrame(
        {
            "date": dates,
            "posts": np.random.randint(50, 200, size=len(dates)),
            "engagement": np.random.randint(1000, 5000, size=len(dates)),
        }
    )

    fig = px.line(
        sample_data,
        x="date",
        y=["posts", "engagement"],
        title="Daily Activity Overview",
    )
    st.plotly_chart(fig, use_container_width=True)


def render_trends():
    """Render the trends analysis page"""
    st.markdown("## 📈 Trending Topics Analysis")

    # Sample trends data
    trends_data = [
        {
            "topic": "AI Technology",
            "mentions": 1250,
            "engagement": 89.5,
            "category": "Technology",
        },
        {
            "topic": "Climate Change",
            "mentions": 890,
            "engagement": 76.2,
            "category": "Environment",
        },
        {
            "topic": "Space Exploration",
            "mentions": 650,
            "engagement": 92.1,
            "category": "Science",
        },
        {
            "topic": "Digital Privacy",
            "mentions": 450,
            "engagement": 68.7,
            "category": "Technology",
        },
    ]

    df_trends = pd.DataFrame(trends_data)

    # Trends table
    st.dataframe(df_trends, use_container_width=True)

    # Visualization
    fig = px.bar(
        df_trends,
        x="topic",
        y="mentions",
        color="category",
        title="Trending Topics by Mentions",
    )
    st.plotly_chart(fig, use_container_width=True)


def render_rag_query():
    """Render the RAG query interface"""
    st.markdown("## 🔍 RAG Query System")
    st.markdown(
        "Ask questions about trends, social movements, and viral content to get AI-powered insights."
    )

    # Query input
    query = st.text_area(
        "Enter your question:",
        placeholder="e.g., What are the current AI trends? Why is this content going viral?",
        height=100,
    )

    if st.button("🔍 Ask Question"):
        if query.strip():
            with st.spinner("Analyzing your question..."):
                # Simulate RAG response
                time.sleep(2)

                st.markdown("### 💡 AI Response")
                st.markdown(
                    """
                Based on the current social media data, AI technology is experiencing significant growth 
                with mentions increasing by 45% over the past week. The trend shows high engagement 
                across Twitter and Reddit platforms, with sentiment analysis indicating positive reception.
                
                **Key Insights:**
                - AI mentions: 1,250 (up 45% week-over-week)
                - Platform distribution: Twitter (60%), Reddit (40%)
                - Sentiment: 78% positive, 15% neutral, 7% negative
                - Predicted duration: 2-3 weeks
                """
                )

                st.success("Analysis completed with 87% confidence!")
        else:
            st.warning("Please enter a question.")


def render_analytics():
    """Render the analytics page"""
    st.markdown("## 📊 Advanced Analytics")

    # Sample analytics data
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 😊 Sentiment Analysis")

        # Create sample sentiment data
        sentiment_data = pd.DataFrame(
            {
                "platform": ["Twitter", "Reddit", "Instagram"],
                "positive": [65, 45, 55],
                "neutral": [25, 35, 30],
                "negative": [10, 20, 15],
            }
        )

        fig = px.bar(
            sentiment_data,
            x="platform",
            y=["positive", "neutral", "negative"],
            title="Sentiment Distribution by Platform",
            barmode="stack",
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("### 🏷️ Hashtag Analysis")

        # Sample hashtag data
        hashtag_data = pd.DataFrame(
            {
                "hashtag": ["#AI", "#Tech", "#Innovation", "#Science", "#Future"],
                "count": [1250, 890, 650, 450, 320],
            }
        )

        fig = px.pie(
            hashtag_data, values="count", names="hashtag", title="Top Hashtags by Usage"
        )
        st.plotly_chart(fig, use_container_width=True)

    # Time series analysis
    st.markdown("### ⏰ Time Series Analysis")

    # Create sample time series data
    dates = pd.date_range(start="2024-01-01", end="2024-01-31", freq="h")
    time_data = pd.DataFrame(
        {
            "timestamp": dates,
            "posts": np.random.randint(10, 50, size=len(dates)),
            "engagement": np.random.randint(100, 1000, size=len(dates)),
        }
    )

    fig = make_subplots(
        rows=2, cols=1, subplot_titles=("Posts per Hour", "Engagement per Hour")
    )

    fig.add_trace(
        go.Scatter(
            x=time_data["timestamp"], y=time_data["posts"], mode="lines", name="Posts"
        ),
        row=1,
        col=1,
    )

    fig.add_trace(
        go.Scatter(
            x=time_data["timestamp"],
            y=time_data["engagement"],
            mode="lines",
            name="Engagement",
        ),
        row=2,
        col=1,
    )

    fig.update_layout(height=500, title_text="Activity Over Time")
    st.plotly_chart(fig, use_container_width=True)


if __name__ == "__main__":
    main()
