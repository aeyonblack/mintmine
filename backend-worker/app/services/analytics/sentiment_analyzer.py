"""
Sentiment Analyzer

Uses Cardiff NLP's Twitter RoBERTa model for sentiment classification.
Pre-trained on social media content (perfect for Reddit/HN/ProductHunt).

Model: cardiffnlp/twitter-roberta-base-sentiment-latest (125MB)
"""

import logging
from typing import Literal, List, Optional
from functools import lru_cache

logger = logging.getLogger(__name__)

# Type alias for sentiment labels
SentimentLabel = Literal["positive", "neutral", "negative"]

# Content sources that should have sentiment analysis
ANALYZABLE_SOURCES = {"reddit", "hackernews", "producthunt"}


class SentimentAnalyzer:
    """
    Sentiment analysis for social media content.

    Uses RoBERTa model trained specifically on Twitter/social content
    for accurate sentiment detection in informal text.

    Usage:
        analyzer = SentimentAnalyzer()
        sentiment = analyzer.analyze("This is amazing!", "reddit")
        sentiments = analyzer.analyze_batch(texts, "hackernews")
    """

    MODEL_NAME = "cardiffnlp/twitter-roberta-base-sentiment-latest"

    def __init__(self):
        """Initialize analyzer with lazy model loading."""
        self._pipeline = None

    @property
    def pipeline(self):
        """Lazy-load the sentiment analysis pipeline."""
        if self._pipeline is None:
            try:
                from transformers import pipeline
                logger.info(f"Loading sentiment model: {self.MODEL_NAME}")
                self._pipeline = pipeline(
                    "sentiment-analysis",
                    model=self.MODEL_NAME,
                    device=-1,  # Use CPU (more stable for production)
                    top_k=None,  # Return all scores
                )
                logger.info(f"Sentiment model {self.MODEL_NAME} loaded successfully")
            except ImportError as e:
                logger.error("transformers library not installed")
                raise ImportError(
                    "transformers is required for sentiment analysis. "
                    "Install with: pip install transformers torch"
                ) from e
            except Exception as e:
                logger.error(f"Failed to load sentiment model: {e}")
                raise
        return self._pipeline

    def analyze(self, text: str, source: str) -> SentimentLabel:
        """
        Analyze sentiment of a single text.

        Args:
            text: Content to analyze
            source: Content source (reddit, hackernews, producthunt, etc.)

        Returns:
            Sentiment label: "positive", "neutral", or "negative"
        """
        # Skip analysis for non-social sources (e.g., app stores)
        if source.lower() not in ANALYZABLE_SOURCES:
            return "neutral"

        if not text or not text.strip():
            return "neutral"

        try:
            # Truncate to first 512 tokens (model limit)
            truncated_text = self._truncate_text(text)

            # Get predictions
            results = self.pipeline(
                truncated_text,
                truncation=True,
                max_length=512,
            )

            # Extract highest scoring label
            if results and isinstance(results, list) and len(results) > 0:
                # results[0] is list of {label, score} dicts
                prediction = max(results[0], key=lambda x: x["score"])
                return self._normalize_label(prediction["label"])

            return "neutral"

        except Exception as e:
            logger.error(f"Sentiment analysis failed for text: {e}")
            return "neutral"

    def analyze_batch(self, texts: List[str], source: str) -> List[SentimentLabel]:
        """
        Analyze sentiment for multiple texts (10x faster than individual calls).

        Args:
            texts: List of content to analyze
            source: Content source

        Returns:
            List of sentiment labels in same order as input
        """
        # Skip analysis for non-social sources
        if source.lower() not in ANALYZABLE_SOURCES:
            return ["neutral"] * len(texts)

        if not texts:
            return []

        try:
            # Truncate all texts
            truncated_texts = [self._truncate_text(t) for t in texts]

            # Batch prediction
            results = self.pipeline(
                truncated_texts,
                batch_size=8,
                truncation=True,
                max_length=512,
                padding=True,
            )

            # Extract labels
            sentiments = []
            for result in results:
                if result and isinstance(result, list) and len(result) > 0:
                    prediction = max(result, key=lambda x: x["score"])
                    sentiments.append(self._normalize_label(prediction["label"]))
                else:
                    sentiments.append("neutral")

            return sentiments

        except Exception as e:
            logger.error(f"Batch sentiment analysis failed: {e}")
            return ["neutral"] * len(texts)

    def _truncate_text(self, text: str, max_length: int = 512) -> str:
        """
        Truncate text to fit model's token limit.

        Approximates 512 tokens as ~400 words (conservative estimate).
        """
        if not text:
            return ""

        words = text.split()
        if len(words) <= 400:
            return text

        # Keep first 400 words
        return " ".join(words[:400])

    def _normalize_label(self, label: str) -> SentimentLabel:
        """
        Normalize model output labels to our standard format.

        Cardiff model outputs: "positive", "neutral", "negative"
        (already matches our format, but keep for robustness)
        """
        label_lower = label.lower()

        if "pos" in label_lower:
            return "positive"
        elif "neg" in label_lower:
            return "negative"
        else:
            return "neutral"


# Singleton instance for reuse across searches
_sentiment_analyzer: Optional[SentimentAnalyzer] = None


def get_sentiment_analyzer() -> SentimentAnalyzer:
    """Get or create the singleton SentimentAnalyzer instance."""
    global _sentiment_analyzer
    if _sentiment_analyzer is None:
        _sentiment_analyzer = SentimentAnalyzer()
    return _sentiment_analyzer
