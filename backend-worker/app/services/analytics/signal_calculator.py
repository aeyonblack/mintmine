"""
Signal Strength Calculator

Computes signal strength scores (0-100) for search results based on:
- Engagement (50%): Platform-specific upvotes + comments
- Recency (30%): Time decay from publish date
- Sentiment Intensity (20%): Emotional strength of content

Higher scores indicate stronger signals (viral content, recent pain points, etc.)
"""

import logging
import math
from datetime import datetime, timezone
from typing import Literal

from app.models.search import NormalizedResult

logger = logging.getLogger(__name__)

SentimentLabel = Literal["positive", "neutral", "negative"]


class SignalStrengthCalculator:
    """
    Calculate signal strength scores for search results.

    Signal = 50% engagement + 30% recency + 20% sentiment intensity

    Usage:
        calculator = SignalStrengthCalculator()
        score = calculator.calculate(result)  # Returns 0-100
    """

    # Platform-specific engagement benchmarks (90th percentile)
    # Format: {source: (upvote_weight, comment_weight, max_raw_score)}
    PLATFORM_BENCHMARKS = {
        "reddit": {
            "upvote_weight": 1.0,
            "comment_weight": 3.0,
            "max_raw_score": 500,  # 90th percentile for viral posts
        },
        "hackernews": {
            "upvote_weight": 1.0,
            "comment_weight": 2.5,
            "max_raw_score": 300,  # HN has lower engagement overall
        },
        "producthunt": {
            "upvote_weight": 1.0,
            "comment_weight": 2.0,
            "max_raw_score": 200,
        },
        "googleplay": {
            "upvote_weight": 0.0,  # No upvotes
            "comment_weight": 0.0,  # Reviews use rating-based scoring
            "max_raw_score": 100,
        },
        "appstore": {
            "upvote_weight": 0.0,
            "comment_weight": 0.0,
            "max_raw_score": 100,
        },
    }

    # Default for unknown sources
    DEFAULT_BENCHMARK = {
        "upvote_weight": 1.0,
        "comment_weight": 2.0,
        "max_raw_score": 200,
    }

    # Recency decay rate (exponential decay constant)
    RECENCY_DECAY_RATE = 0.025  # Half-life ~28 days

    # Sentiment intensity weights
    SENTIMENT_WEIGHTS = {
        "positive": 12,  # Moderate signal (enthusiasm)
        "neutral": 5,    # Low signal (factual)
        "negative": 20,  # High signal (pain points, complaints)
    }

    def calculate(self, result: NormalizedResult) -> float:
        """
        Calculate signal strength for a result.

        Args:
            result: Normalized search result

        Returns:
            Signal strength score (0-100)
        """
        try:
            # Component scores
            engagement_score = self._calculate_engagement_score(result)
            recency_score = self._calculate_recency_score(result)
            sentiment_score = self._calculate_sentiment_score(result)

            # Weighted sum
            total_score = (
                0.50 * engagement_score +
                0.30 * recency_score +
                0.20 * sentiment_score
            )

            # Ensure bounds
            return max(0.0, min(100.0, total_score))

        except Exception as e:
            logger.error(f"Signal calculation failed for {result.id}: {e}")
            return 50.0  # Default to middle score on error

    def _calculate_engagement_score(self, result: NormalizedResult) -> float:
        """
        Calculate engagement component (0-50 points).

        For discussions (Reddit/HN/PH): weighted upvotes + comments
        For app reviews: rating-based scoring
        """
        source = result.source.lower()
        benchmark = self.PLATFORM_BENCHMARKS.get(source, self.DEFAULT_BENCHMARK)

        # Special handling for app store reviews
        if source in {"googleplay", "appstore"}:
            return self._calculate_review_engagement(result)

        # Calculate raw engagement score
        upvotes = result.engagement.upvotes
        comments = result.engagement.comments

        raw_score = (
            upvotes * benchmark["upvote_weight"] +
            comments * benchmark["comment_weight"]
        )

        # Normalize using log scale (diminishing returns for viral posts)
        # log(1 + x) ensures smooth scaling from 0 upward
        max_raw = benchmark["max_raw_score"]

        if raw_score <= 0:
            normalized = 0.0
        else:
            # Log-normalize: 0 at raw_score=0, 50 at raw_score=max_raw
            normalized = 50 * (math.log(1 + raw_score) / math.log(1 + max_raw))

        return min(50.0, normalized)

    def _calculate_review_engagement(self, result: NormalizedResult) -> float:
        """
        Calculate engagement for app store reviews based on rating.

        Low ratings (1-2★) = high pain signal
        Mid ratings (3★) = moderate signal
        High ratings (4-5★) = moderate signal (enthusiasm)
        """
        rating = result.metadata.get("rating", 3)

        # Convert rating to engagement score
        # 1-2★ = 40-50 points (strong pain signal)
        # 3★ = 25 points (neutral)
        # 4-5★ = 30-35 points (positive but less urgent)
        if rating <= 2:
            return 40.0 + (2 - rating) * 10  # 50 for 1★, 40 for 2★
        elif rating == 3:
            return 25.0
        else:  # 4-5★
            return 30.0 + (rating - 4) * 5  # 30 for 4★, 35 for 5★

    def _calculate_recency_score(self, result: NormalizedResult) -> float:
        """
        Calculate recency component (0-30 points).

        Uses exponential decay: 30 × e^(-0.025 × days_old)
        - Today: 30 points
        - 28 days ago: 15 points (half-life)
        - 90 days ago: 3 points
        - 365 days ago: 0.1 points
        """
        try:
            now = datetime.now(timezone.utc)
            result_date = result.date

            # Ensure datetime is timezone-aware
            if result_date.tzinfo is None:
                result_date = result_date.replace(tzinfo=timezone.utc)

            # Calculate age in days
            days_old = (now - result_date).total_seconds() / 86400

            # Exponential decay
            score = 30.0 * math.exp(-self.RECENCY_DECAY_RATE * days_old)

            return max(0.0, min(30.0, score))

        except Exception as e:
            logger.error(f"Recency calculation failed: {e}")
            return 15.0  # Default to mid-range

    def _calculate_sentiment_score(self, result: NormalizedResult) -> float:
        """
        Calculate sentiment intensity component (0-20 points).

        Negative sentiment = highest signal (20 pts) - pain points
        Positive sentiment = moderate signal (12 pts) - enthusiasm
        Neutral sentiment = low signal (5 pts) - informational
        """
        sentiment = result.metadata.get("sentiment", "neutral")

        return self.SENTIMENT_WEIGHTS.get(
            sentiment,
            self.SENTIMENT_WEIGHTS["neutral"]
        )


# Singleton instance for reuse
_signal_calculator: SignalStrengthCalculator | None = None


def get_signal_calculator() -> SignalStrengthCalculator:
    """Get or create the singleton SignalStrengthCalculator instance."""
    global _signal_calculator
    if _signal_calculator is None:
        _signal_calculator = SignalStrengthCalculator()
    return _signal_calculator
