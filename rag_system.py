import chromadb
from chromadb.config import Settings
import openai
from sentence_transformers import SentenceTransformer
import numpy as np
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import json
import re

from config import Config
from data_models import SocialMediaPost, Trend, TrendAnalysis, RAGQuery, PlatformType
from trend_detection import TrendDetectionEngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGSystem:
    """Retrieval-Augmented Generation system for social media trend analysis"""

    def __init__(self):
        self.setup_components()
        self.trend_engine = TrendDetectionEngine()

    def setup_components(self):
        """Initialize RAG system components"""
        try:
            # Initialize ChromaDB
            self.chroma_client = chromadb.PersistentClient(
                path=Config.CHROMA_PERSIST_DIRECTORY,
                settings=Settings(anonymized_telemetry=False, allow_reset=True),
            )

            # Create or get collections
            self.posts_collection = self.chroma_client.get_or_create_collection(
                name="social_media_posts",
                metadata={"description": "Social media posts for trend analysis"},
            )

            self.trends_collection = self.chroma_client.get_or_create_collection(
                name="trends", metadata={"description": "Trending topics and analysis"}
            )

            self.analysis_collection = self.chroma_client.get_or_create_collection(
                name="trend_analysis",
                metadata={"description": "Detailed trend analysis and context"},
            )

            # Initialize embedding model
            self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

            # Initialize OpenAI client
            if Config.OPENAI_API_KEY:
                openai.api_key = Config.OPENAI_API_KEY
                self.openai_client = openai
            else:
                self.openai_client = None
                logger.warning(
                    "OpenAI API key not provided. LLM features will be limited."
                )

            logger.info("RAG system components initialized successfully")

        except Exception as e:
            logger.error(f"Error setting up RAG components: {e}")
            raise

    def add_posts_to_database(self, posts: List[SocialMediaPost]):
        """Add social media posts to the vector database"""
        if not posts:
            return

        try:
            # Prepare data for ChromaDB
            documents = []
            metadatas = []
            ids = []

            for post in posts:
                # Create document text
                doc_text = self._create_post_document(post)

                # Create metadata
                metadata = {
                    "platform": post.platform.value if post.platform else "unknown",
                    "author_username": post.author_username,
                    "created_at": post.created_at.isoformat(),
                    "likes": post.likes,
                    "shares": post.shares,
                    "comments": post.comments,
                    "sentiment": post.sentiment.value if post.sentiment else "neutral",
                    "hashtags": ",".join(post.hashtags),
                    "mentions": ",".join(post.mentions),
                    "content_type": (
                        post.content_type.value if post.content_type else "text"
                    ),
                }

                documents.append(doc_text)
                metadatas.append(metadata)
                ids.append(post.id)

            # Add to collection
            self.posts_collection.add(documents=documents, metadatas=metadatas, ids=ids)

            logger.info(f"Added {len(posts)} posts to database")

        except Exception as e:
            logger.error(f"Error adding posts to database: {e}")

    def add_trends_to_database(self, trends: List[Trend]):
        """Add trending topics to the vector database"""
        if not trends:
            return

        try:
            # Prepare data for ChromaDB
            documents = []
            metadatas = []
            ids = []

            for trend in trends:
                # Create document text
                doc_text = self._create_trend_document(trend)

                # Create metadata
                metadata = {
                    "topic": trend.topic,
                    "mention_count": trend.mention_count,
                    "engagement_score": trend.engagement_score,
                    "growth_rate": trend.growth_rate,
                    "velocity": trend.velocity,
                    "category": trend.category or "General",
                    "is_viral": trend.is_viral,
                    "first_seen": trend.first_seen.isoformat(),
                    "last_updated": trend.last_updated.isoformat(),
                    "hashtags": ",".join(trend.hashtags),
                    "keywords": ",".join(trend.keywords),
                }

                documents.append(doc_text)
                metadatas.append(metadata)
                ids.append(trend.id)

            # Add to collection
            self.trends_collection.add(
                documents=documents, metadatas=metadatas, ids=ids
            )

            logger.info(f"Added {len(trends)} trends to database")

        except Exception as e:
            logger.error(f"Error adding trends to database: {e}")

    def add_analysis_to_database(self, analyses: List[TrendAnalysis]):
        """Add trend analysis results to the vector database"""
        if not analyses:
            return

        try:
            # Prepare data for ChromaDB
            documents = []
            metadatas = []
            ids = []

            for analysis in analyses:
                # Create document text
                doc_text = self._create_analysis_document(analysis)

                # Create metadata
                metadata = {
                    "trend_id": analysis.trend_id,
                    "analysis_timestamp": analysis.analysis_timestamp.isoformat(),
                    "monitoring_priority": analysis.monitoring_priority,
                    "predicted_duration": analysis.predicted_duration,
                    "geographic_spread": ",".join(analysis.geographic_spread),
                }

                documents.append(doc_text)
                metadatas.append(metadata)
                ids.append(analysis.id)

            # Add to collection
            self.analysis_collection.add(
                documents=documents, metadatas=metadatas, ids=ids
            )

            logger.info(f"Added {len(analyses)} analyses to database")

        except Exception as e:
            logger.error(f"Error adding analyses to database: {e}")

    def _create_post_document(self, post: SocialMediaPost) -> str:
        """Create a document representation of a social media post"""
        doc_parts = [
            f"Content: {post.content}",
            f"Author: {post.author_username}",
            f"Platform: {post.platform.value if post.platform else 'unknown'}",
            f"Hashtags: {', '.join(post.hashtags)}",
            f"Mentions: {', '.join(post.mentions)}",
            f"Engagement: {post.likes} likes, {post.shares} shares, {post.comments} comments",
        ]

        return " | ".join(doc_parts)

    def _create_trend_document(self, trend: Trend) -> str:
        """Create a document representation of a trend"""
        doc_parts = [
            f"Topic: {trend.topic}",
            f"Description: {trend.description}",
            f"Hashtags: {', '.join(trend.hashtags)}",
            f"Keywords: {', '.join(trend.keywords)}",
            f"Category: {trend.category or 'General'}",
            f"Metrics: {trend.mention_count} mentions, {trend.engagement_score:.2f} engagement score",
        ]

        return " | ".join(doc_parts)

    def _create_analysis_document(self, analysis: TrendAnalysis) -> str:
        """Create a document representation of a trend analysis"""
        doc_parts = [
            f"Cultural Context: {analysis.cultural_context}",
            f"Potential Impact: {analysis.potential_impact}",
            f"Historical Precedents: {', '.join(analysis.historical_precedents)}",
            f"Related Events: {', '.join(analysis.related_events)}",
            f"Risk Factors: {', '.join(analysis.risk_factors)}",
            f"Action Items: {', '.join(analysis.action_items)}",
        ]

        return " | ".join(doc_parts)

    def search_posts(
        self, query: str, top_k: int = None, filters: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """Search for relevant social media posts"""
        if top_k is None:
            top_k = Config.TOP_K_RESULTS

        try:
            # Perform search
            results = self.posts_collection.query(
                query_texts=[query], n_results=top_k, where=filters
            )

            # Format results
            formatted_results = []
            for i in range(len(results["documents"][0])):
                result = {
                    "id": results["ids"][0][i],
                    "document": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": (
                        results["distances"][0][i] if "distances" in results else None
                    ),
                }
                formatted_results.append(result)

            return formatted_results

        except Exception as e:
            logger.error(f"Error searching posts: {e}")
            return []

    def search_trends(
        self, query: str, top_k: int = None, filters: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """Search for relevant trends"""
        if top_k is None:
            top_k = Config.TOP_K_RESULTS

        try:
            # Perform search
            results = self.trends_collection.query(
                query_texts=[query], n_results=top_k, where=filters
            )

            # Format results
            formatted_results = []
            for i in range(len(results["documents"][0])):
                result = {
                    "id": results["ids"][0][i],
                    "document": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": (
                        results["distances"][0][i] if "distances" in results else None
                    ),
                }
                formatted_results.append(result)

            return formatted_results

        except Exception as e:
            logger.error(f"Error searching trends: {e}")
            return []

    def search_analysis(
        self, query: str, top_k: int = None, filters: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """Search for relevant trend analysis"""
        if top_k is None:
            top_k = Config.TOP_K_RESULTS

        try:
            # Perform search
            results = self.analysis_collection.query(
                query_texts=[query], n_results=top_k, where=filters
            )

            # Format results
            formatted_results = []
            for i in range(len(results["documents"][0])):
                result = {
                    "id": results["ids"][0][i],
                    "document": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": (
                        results["distances"][0][i] if "distances" in results else None
                    ),
                }
                formatted_results.append(result)

            return formatted_results

        except Exception as e:
            logger.error(f"Error searching analysis: {e}")
            return []

    def generate_contextual_response(
        self, query: str, context_documents: List[Dict[str, Any]] = None
    ) -> str:
        """Generate contextual response using retrieved documents and LLM"""
        try:
            if not context_documents:
                # Search for relevant context
                context_documents = self.search_posts(query, top_k=3)
                context_documents.extend(self.search_trends(query, top_k=2))
                context_documents.extend(self.search_analysis(query, top_k=2))

            if not self.openai_client:
                # Fallback to template-based response
                return self._generate_template_response(query, context_documents)

            # Prepare context for LLM
            context_text = self._prepare_context_for_llm(context_documents)

            # Generate response using OpenAI
            prompt = self._create_llm_prompt(query, context_text)

            response = self.openai_client.ChatCompletion.create(
                model=Config.OPENAI_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a social media trend analyst. Provide insightful, contextual analysis based on the retrieved information.",
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=500,
                temperature=0.7,
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Error generating contextual response: {e}")
            return self._generate_template_response(query, context_documents)

    def _prepare_context_for_llm(self, context_documents: List[Dict[str, Any]]) -> str:
        """Prepare context documents for LLM input"""
        if not context_documents:
            return "No relevant context found."

        context_parts = []
        for i, doc in enumerate(context_documents[:5]):  # Limit to top 5
            context_parts.append(f"Document {i+1}: {doc['document']}")

        return "\n\n".join(context_parts)

    def _create_llm_prompt(self, query: str, context: str) -> str:
        """Create prompt for LLM"""
        return f"""Based on the following context about social media trends and posts, please provide a comprehensive answer to this question:

Question: {query}

Context:
{context}

Please provide:
1. A direct answer to the question
2. Relevant insights from the context
3. Any additional analysis or implications
4. Recommendations if applicable

Answer:"""

    def _generate_template_response(
        self, query: str, context_documents: List[Dict[str, Any]]
    ) -> str:
        """Generate template-based response when LLM is not available"""
        if not context_documents:
            return f"I don't have enough information to answer your question about '{query}'. Please try rephrasing or ask about a different topic."

        # Extract key information from context
        key_points = []
        for doc in context_documents[:3]:
            if "metadata" in doc and doc["metadata"]:
                metadata = doc["metadata"]
                if "topic" in metadata:
                    key_points.append(f"Topic: {metadata['topic']}")
                elif "platform" in metadata:
                    key_points.append(f"Platform: {metadata['platform']}")

        response = f"Based on the available information about '{query}':\n\n"
        if key_points:
            response += "Key findings:\n" + "\n".join(
                f"• {point}" for point in key_points
            )
        else:
            response += "I found some relevant information in our database."

        response += "\n\nFor more detailed analysis, please ensure the OpenAI API is configured."
        return response

    def analyze_trend_context(
        self, trend: Trend, posts: List[SocialMediaPost]
    ) -> TrendAnalysis:
        """Generate comprehensive analysis for a trend"""
        try:
            # Search for related analysis
            existing_analysis = self.search_analysis(
                trend.topic, filters={"trend_id": trend.id}
            )

            if existing_analysis:
                # Update existing analysis
                return self._update_trend_analysis(trend, posts, existing_analysis[0])
            else:
                # Create new analysis
                return self._create_trend_analysis(trend, posts)

        except Exception as e:
            logger.error(f"Error analyzing trend context: {e}")
            return self._create_basic_analysis(trend)

    def _create_trend_analysis(
        self, trend: Trend, posts: List[SocialMediaPost]
    ) -> TrendAnalysis:
        """Create comprehensive trend analysis"""
        # Get related posts
        related_posts = [post for post in posts if post.id in trend.related_posts]

        # Analyze cultural context
        cultural_context = self._analyze_cultural_context(trend, related_posts)

        # Analyze potential impact
        potential_impact = self._analyze_potential_impact(trend, related_posts)

        # Generate predictions
        predicted_duration = self._predict_trend_duration(trend)
        predicted_peak = self._predict_trend_peak(trend)

        # Identify risk factors
        risk_factors = self._identify_risk_factors(trend, related_posts)

        # Generate action items
        action_items = self._generate_action_items(trend, related_posts)

        analysis = TrendAnalysis(
            trend_id=trend.id,
            cultural_context=cultural_context,
            potential_impact=potential_impact,
            predicted_duration=predicted_duration,
            predicted_peak=predicted_peak,
            risk_factors=risk_factors,
            action_items=action_items,
            monitoring_priority=self._determine_monitoring_priority(trend),
        )

        return analysis

    def _update_trend_analysis(
        self,
        trend: Trend,
        posts: List[SocialMediaPost],
        existing_analysis: Dict[str, Any],
    ) -> TrendAnalysis:
        """Update existing trend analysis with new information"""
        # This would involve merging new insights with existing analysis
        # For now, return the existing analysis
        return existing_analysis

    def _create_basic_analysis(self, trend: Trend) -> TrendAnalysis:
        """Create basic analysis when detailed analysis fails"""
        return TrendAnalysis(
            trend_id=trend.id,
            cultural_context=f"Basic analysis of {trend.topic}",
            potential_impact="Impact assessment pending",
            monitoring_priority="medium",
        )

    def _analyze_cultural_context(
        self, trend: Trend, posts: List[SocialMediaPost]
    ) -> str:
        """Analyze cultural context of a trend"""
        # Extract cultural indicators from posts
        cultural_indicators = []

        for post in posts:
            # Analyze hashtags for cultural significance
            for hashtag in post.hashtags:
                if hashtag.lower() in ["culture", "society", "community", "identity"]:
                    cultural_indicators.append(f"Cultural hashtag: {hashtag}")

            # Analyze content for cultural references
            content_lower = post.content.lower()
            if any(
                word in content_lower
                for word in ["culture", "tradition", "heritage", "community"]
            ):
                cultural_indicators.append("Cultural content detected")

        if cultural_indicators:
            return f"This trend shows cultural significance: {'; '.join(cultural_indicators)}"
        else:
            return "This trend appears to be primarily informational or entertainment-focused."

    def _analyze_potential_impact(
        self, trend: Trend, posts: List[SocialMediaPost]
    ) -> str:
        """Analyze potential impact of a trend"""
        # Calculate engagement metrics
        total_engagement = sum(
            post.likes + post.shares + post.comments + post.views for post in posts
        )

        # Analyze sentiment
        sentiment_counts = {}
        for post in posts:
            if post.sentiment:
                sentiment = post.sentiment.value
                sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1

        # Determine impact level
        if total_engagement > 10000:
            impact_level = "high"
        elif total_engagement > 1000:
            impact_level = "medium"
        else:
            impact_level = "low"

        # Analyze sentiment distribution
        if sentiment_counts:
            dominant_sentiment = max(sentiment_counts.items(), key=lambda x: x[1])[0]
            sentiment_analysis = f"Dominant sentiment: {dominant_sentiment}"
        else:
            sentiment_analysis = "Sentiment analysis unavailable"

        return f"This trend has {impact_level} potential impact with {total_engagement} total engagement. {sentiment_analysis}"

    def _predict_trend_duration(self, trend: Trend) -> str:
        """Predict how long a trend will last"""
        # Simple prediction based on velocity and engagement
        if trend.velocity > 50:
            return "Very short (hours to 1 day)"
        elif trend.velocity > 20:
            return "Short (1-3 days)"
        elif trend.velocity > 5:
            return "Medium (3-7 days)"
        else:
            return "Long (1+ weeks)"

    def _predict_trend_peak(self, trend: Trend) -> Optional[datetime]:
        """Predict when a trend will peak"""
        # Simple prediction: peak when velocity starts declining
        if trend.growth_rate < 0:
            return trend.last_updated
        else:
            # Estimate peak based on current growth
            hours_to_peak = trend.mention_count / max(trend.velocity, 1)
            return trend.last_updated + timedelta(hours=hours_to_peak)

    def _identify_risk_factors(
        self, trend: Trend, posts: List[SocialMediaPost]
    ) -> List[str]:
        """Identify potential risk factors for a trend"""
        risk_factors = []

        # Check for negative sentiment
        negative_posts = [
            post
            for post in posts
            if post.sentiment and post.sentiment.value == "negative"
        ]
        if len(negative_posts) > len(posts) * 0.3:
            risk_factors.append("High negative sentiment")

        # Check for controversial content
        controversial_keywords = ["controversy", "scandal", "outrage", "protest"]
        for post in posts:
            if any(
                keyword in post.content.lower() for keyword in controversial_keywords
            ):
                risk_factors.append("Controversial content detected")
                break

        # Check for rapid growth (potential bot activity)
        if trend.velocity > 100:
            risk_factors.append("Unusually high velocity (potential manipulation)")

        return risk_factors

    def _generate_action_items(
        self, trend: Trend, posts: List[SocialMediaPost]
    ) -> List[str]:
        """Generate actionable recommendations for a trend"""
        action_items = []

        # Monitor engagement
        action_items.append("Monitor engagement metrics for unusual patterns")

        # Check for negative sentiment
        negative_posts = [
            post
            for post in posts
            if post.sentiment and post.sentiment.value == "negative"
        ]
        if negative_posts:
            action_items.append("Address negative sentiment and concerns")

        # Viral content monitoring
        if trend.is_viral:
            action_items.append("Prepare for increased scrutiny and potential backlash")

        # Platform-specific actions
        platform_counts = trend.platform_distribution
        if platform_counts.get("twitter", 0) > platform_counts.get("reddit", 0):
            action_items.append("Focus monitoring on Twitter/X platform")
        elif platform_counts.get("reddit", 0) > platform_counts.get("twitter", 0):
            action_items.append("Focus monitoring on Reddit platform")

        return action_items

    def _determine_monitoring_priority(self, trend: Trend) -> str:
        """Determine monitoring priority for a trend"""
        if trend.is_viral and trend.mention_count > 1000:
            return "critical"
        elif trend.mention_count > 500 or trend.velocity > 20:
            return "high"
        elif trend.mention_count > 100:
            return "medium"
        else:
            return "low"

    def query_system(
        self, query_text: str, user_id: str = None, session_id: str = None
    ) -> RAGQuery:
        """Main query interface for the RAG system"""
        try:
            # Create query record
            rag_query = RAGQuery(
                query_text=query_text, user_id=user_id, session_id=session_id
            )

            # Search for relevant documents
            rag_query.retrieved_documents = []
            rag_query.retrieved_documents.extend(self.search_posts(query_text, top_k=3))
            rag_query.retrieved_documents.extend(
                self.search_trends(query_text, top_k=2)
            )
            rag_query.retrieved_documents.extend(
                self.search_analysis(query_text, top_k=2)
            )

            # Generate response
            rag_query.generated_response = self.generate_contextual_response(
                query_text, rag_query.retrieved_documents
            )

            # Calculate confidence score
            rag_query.confidence_score = self._calculate_query_confidence(
                rag_query.retrieved_documents
            )

            return rag_query

        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return RAGQuery(
                query_text=query_text,
                generated_response=f"Error processing your query: {str(e)}",
                confidence_score=0.0,
            )

    def _calculate_query_confidence(
        self, retrieved_documents: List[Dict[str, Any]]
    ) -> float:
        """Calculate confidence score for a query response"""
        if not retrieved_documents:
            return 0.0

        # Calculate average distance (lower is better)
        distances = [doc.get("distance", 1.0) for doc in retrieved_documents]
        avg_distance = np.mean(distances)

        # Convert distance to confidence (0-1 scale)
        # Assuming distances are typically 0-2, with 0 being perfect match
        confidence = max(0.0, 1.0 - (avg_distance / 2.0))

        # Boost confidence based on number of relevant documents
        if len(retrieved_documents) >= 5:
            confidence *= 1.2
        elif len(retrieved_documents) >= 3:
            confidence *= 1.1

        return min(confidence, 1.0)


# Example usage and testing
if __name__ == "__main__":
    # Initialize RAG system
    rag_system = RAGSystem()

    # Test query
    test_query = "What are the current AI trends on social media?"
    result = rag_system.query_system(test_query)

    print(f"Query: {result.query_text}")
    print(f"Response: {result.generated_response}")
    print(f"Confidence: {result.confidence_score:.2f}")
    print(f"Retrieved documents: {len(result.retrieved_documents)}")
