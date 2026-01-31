"""
Thread Insights Service

Analyzes thread comments for sentiment distribution and keyword extraction.
Reuses existing SentimentAnalyzer and KeywordAnalytics infrastructure.

Key Features:
- Sentiment analysis on all comments
- Keyword extraction from comment corpus
- AI-generated summary (optional, >= 10 comments)
"""

import logging
from typing import List, Optional
from datetime import datetime

from app.models.thread import ThreadDetail, CommentNode
from app.models.search import NormalizedResult, Engagement
from app.models.analytics import KeywordStat
from app.services.analytics.sentiment_analyzer import SentimentAnalyzer
from app.services.analytics.keyword_analytics import get_keyword_analytics
from app.services.ai_summarizer import summarize_thread, generate_fallback_summary

logger = logging.getLogger(__name__)


class SentimentBreakdown:
    """Sentiment distribution for thread comments."""
    def __init__(self):
        self.positive: int = 0
        self.neutral: int = 0
        self.negative: int = 0

    def to_dict(self):
        return {
            "positive": self.positive,
            "neutral": self.neutral,
            "negative": self.negative,
        }


class ThreadInsights:
    """Complete thread insights response."""
    def __init__(
        self,
        sentiment: SentimentBreakdown,
        keywords: List[KeywordStat],
        ai_summary: Optional[str],
        comment_count: int,
    ):
        self.sentiment = sentiment
        self.keywords = keywords
        self.ai_summary = ai_summary
        self.comment_count = comment_count
        self.fetched_at = datetime.now()

    def to_dict(self):
        return {
            "sentiment": self.sentiment.to_dict(),
            "keywords": [kw.dict() for kw in self.keywords],
            "ai_summary": self.ai_summary,
            "comment_count": self.comment_count,
            "fetched_at": self.fetched_at.isoformat(),
        }


class ThreadInsightsService:
    """Service for analyzing thread comments."""

    def __init__(self):
        self.sentiment_analyzer = SentimentAnalyzer()
        self.keyword_analyzer = get_keyword_analytics()

    async def analyze_thread(
        self,
        thread: ThreadDetail,
        include_summary: bool = True,
    ) -> ThreadInsights:
        """
        Analyze thread comments for insights.

        Steps:
        1. Flatten comment tree into list
        2. Analyze sentiment for each comment
        3. Extract keywords from all comments
        4. Generate AI summary (if >= 10 comments)

        Args:
            thread: ThreadDetail object with post and comments
            include_summary: Whether to generate AI summary

        Returns:
            ThreadInsights with sentiment, keywords, and summary
        """
        logger.info(f"Analyzing thread {thread.id} from {thread.source}")

        # Step 1: Flatten comment tree
        flat_comments = self._flatten_comments(thread.comments)
        logger.info(f"Flattened {len(flat_comments)} comments")

        if len(flat_comments) == 0:
            # No comments, return empty insights
            return ThreadInsights(
                sentiment=SentimentBreakdown(),
                keywords=[],
                ai_summary=None,
                comment_count=0,
            )

        # Step 2: Analyze sentiment
        sentiment = await self._analyze_sentiment(flat_comments, thread.source)

        # Step 3: Extract keywords
        keywords = await self._extract_keywords(flat_comments, thread)

        # Step 4: Generate summary (if enough comments)
        ai_summary = None
        if include_summary and len(flat_comments) >= 10:
            ai_summary = await self._generate_summary(
                flat_comments,
                keywords,
                sentiment,
            )

        logger.info(
            f"Thread insights complete: {len(flat_comments)} comments, "
            f"{len(keywords)} keywords, summary={ai_summary is not None}"
        )

        return ThreadInsights(
            sentiment=sentiment,
            keywords=keywords,
            ai_summary=ai_summary,
            comment_count=len(flat_comments),
        )

    def _flatten_comments(self, comments: List[CommentNode]) -> List[CommentNode]:
        """
        Recursively flatten nested comment tree into flat list.

        Args:
            comments: List of top-level CommentNode objects

        Returns:
            Flat list of all comments (including nested children)
        """
        result: List[CommentNode] = []

        for comment in comments:
            result.append(comment)
            if comment.children:
                result.extend(self._flatten_comments(comment.children))

        return result

    async def _analyze_sentiment(
        self,
        comments: List[CommentNode],
        source: str,
    ) -> SentimentBreakdown:
        """
        Analyze sentiment for all comments using existing SentimentAnalyzer.

        Args:
            comments: List of CommentNode objects
            source: Source platform (reddit, hackernews, producthunt)

        Returns:
            SentimentBreakdown with counts
        """
        breakdown = SentimentBreakdown()

        # Extract comment texts (filter out deleted/empty)
        texts = [
            comment.content
            for comment in comments
            if comment.content and not comment.is_deleted
        ]

        if not texts:
            return breakdown

        try:
            # Batch analyze using existing sentiment analyzer
            sentiments = self.sentiment_analyzer.analyze_batch(texts, source)

            # Count sentiment distribution
            for sentiment in sentiments:
                if sentiment == "positive":
                    breakdown.positive += 1
                elif sentiment == "negative":
                    breakdown.negative += 1
                else:
                    breakdown.neutral += 1

            logger.info(
                f"Sentiment analysis: {breakdown.positive} pos, "
                f"{breakdown.neutral} neu, {breakdown.negative} neg"
            )

        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")

        return breakdown

    async def _extract_keywords(
        self,
        comments: List[CommentNode],
        thread: ThreadDetail,
    ) -> List[KeywordStat]:
        """
        Extract keywords from comments using existing keyword analytics.

        Converts comments to NormalizedResult format to reuse existing infrastructure.

        Args:
            comments: List of CommentNode objects
            thread: ThreadDetail for context

        Returns:
            List of KeywordStat objects
        """
        try:
            # Convert comments to NormalizedResult format
            results = []
            for comment in comments:
                if not comment.content or comment.is_deleted:
                    continue

                result = NormalizedResult(
                    id=comment.id,
                    source=thread.source,
                    source_id=comment.id,
                    result_type="comment",
                    title="",  # Comments don't have titles
                    content=comment.content,
                    url="",  # No direct URL for comments
                    author=comment.author,
                    date=comment.created_at,
                    engagement=Engagement(
                        upvotes=comment.score,
                        comments=0,
                    ),
                    metadata={},
                )
                results.append(result)

            if not results:
                return []

            # Use existing keyword analytics
            response = await self.keyword_analyzer.analyze(
                results=results,
                query=thread.post.title,  # Use post title as context
                time_range=None,
            )

            logger.info(f"Extracted {len(response.keywords)} keywords")
            return response.keywords

        except Exception as e:
            logger.error(f"Keyword extraction failed: {e}")
            return []

    async def _generate_summary(
        self,
        comments: List[CommentNode],
        keywords: List[KeywordStat],
        sentiment: SentimentBreakdown,
    ) -> Optional[str]:
        """
        Generate AI summary of thread discussion.

        Args:
            comments: List of CommentNode objects
            keywords: Extracted keywords for context
            sentiment: Sentiment breakdown for context

        Returns:
            Summary string, or fallback template if AI fails
        """
        try:
            # Extract comment texts
            comment_texts = [
                comment.content
                for comment in comments
                if comment.content and not comment.is_deleted
            ]

            # Extract keyword words for context
            keyword_words = [kw.word for kw in keywords[:5]]

            # Sentiment counts for context
            sentiment_counts = sentiment.to_dict()

            # Try AI summarization
            ai_summary = await summarize_thread(
                comments_text=comment_texts,
                keywords=keyword_words,
                sentiment_counts=sentiment_counts,
            )

            if ai_summary:
                return ai_summary

            # Fallback to template summary
            logger.info("Using fallback summary template")
            return generate_fallback_summary(
                comment_count=len(comments),
                keywords=keyword_words,
                sentiment_counts=sentiment_counts,
            )

        except Exception as e:
            logger.error(f"Summary generation failed: {e}")
            return None


# Singleton instance
_insights_service: Optional[ThreadInsightsService] = None


def get_thread_insights_service() -> ThreadInsightsService:
    """Get or create the thread insights service singleton."""
    global _insights_service
    if _insights_service is None:
        _insights_service = ThreadInsightsService()
    return _insights_service
