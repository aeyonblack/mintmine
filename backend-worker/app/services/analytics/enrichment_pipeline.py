"""
Enrichment Pipeline

Post-search processing to add sentiment analysis and signal strength
to normalized results. Integrates into search pipelines after deduplication.

Flow:
1. Separate app reviews from discussion content
2. Analyze sentiment for discussions (Reddit/HN/ProductHunt)
3. Calculate signal strength for all results
4. Modify results in-place with metadata
"""

import logging
from typing import List

from app.models.search import NormalizedResult
from app.services.analytics.sentiment_analyzer import get_sentiment_analyzer
from app.services.analytics.signal_calculator import get_signal_calculator

logger = logging.getLogger(__name__)


class EnrichmentPipeline:
    """
    Enriches search results with sentiment and signal strength.

    Usage:
        pipeline = EnrichmentPipeline()
        enriched = pipeline.enrich(results)
    """

    # All sources that should have sentiment analysis
    # Reviews benefit from sentiment analysis because star rating ≠ text sentiment
    # A 5-star review can have negative text ("Great app BUT crashes constantly")
    SENTIMENT_SOURCES = {"reddit", "hackernews", "producthunt", "googleplay", "appstore"}

    def __init__(self):
        """Initialize pipeline with analyzer and calculator."""
        self._sentiment_analyzer = None
        self._signal_calculator = None

    @property
    def sentiment_analyzer(self):
        """Lazy-load sentiment analyzer."""
        if self._sentiment_analyzer is None:
            self._sentiment_analyzer = get_sentiment_analyzer()
        return self._sentiment_analyzer

    @property
    def signal_calculator(self):
        """Lazy-load signal calculator."""
        if self._signal_calculator is None:
            self._signal_calculator = get_signal_calculator()
        return self._signal_calculator

    def enrich(self, results: List[NormalizedResult]) -> List[NormalizedResult]:
        """
        Enrich results with sentiment and signal strength.

        Modifies results in-place:
        - metadata["sentiment"] = "positive" | "neutral" | "negative"
        - engagement.score = 0-100 signal strength

        Args:
            results: List of normalized results to enrich

        Returns:
            Same list with enriched data (modified in-place)
        """
        if not results:
            return results

        logger.info(f"Enriching {len(results)} results with sentiment and signal")

        try:
            # Step 1: Add sentiment to all content (batch processing)
            self._add_sentiment(results)
            
            # Step 1.5: Detect sentiment-rating mismatches for reviews
            self._detect_sentiment_mismatches(results)

            # Step 2: Calculate signal strength for all results
            self._add_signal_strength(results)

            logger.info(f"Enrichment complete for {len(results)} results")

        except Exception as e:
            logger.error(f"Enrichment pipeline failed: {e}", exc_info=True)
            # Don't fail the search - return results as-is

        return results

    def _add_sentiment(self, results: List[NormalizedResult]) -> None:
        """
        Add sentiment analysis to all results.

        Batches all analyzable results for efficient processing.
        Now includes app reviews - star ratings don't capture text sentiment nuance.
        """
        # Separate results by whether they need sentiment analysis
        to_analyze = []
        indices = []

        for idx, result in enumerate(results):
            source = result.source.lower()

            # Skip if already has sentiment
            if "sentiment" in result.metadata:
                continue

            # Only analyze discussion content
            if source in self.SENTIMENT_SOURCES:
                to_analyze.append(result)
                indices.append(idx)

        if not to_analyze:
            logger.debug("No results require sentiment analysis")
            return

        logger.info(f"Analyzing sentiment for {len(to_analyze)} discussion results")

        try:
            # Extract texts and source (assume same source for batch)
            texts = [self._get_text_for_sentiment(r) for r in to_analyze]
            source = to_analyze[0].source  # Use first result's source

            # Batch analyze
            sentiments = self.sentiment_analyzer.analyze_batch(texts, source)

            # Assign back to results
            for i, sentiment in enumerate(sentiments):
                idx = indices[i]
                results[idx].metadata["sentiment"] = sentiment

            logger.debug(f"Sentiment distribution: {self._count_sentiments(sentiments)}")

        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            # Set all to neutral as fallback
            for idx in indices:
                results[idx].metadata["sentiment"] = "neutral"

    def _detect_sentiment_mismatches(self, results: List[NormalizedResult]) -> None:
        """
        Detect mismatches between star rating and text sentiment for app reviews.
        
        Flags cases like:
        - 5-star review with negative text ("Great app BUT crashes constantly")
        - 1-star review with positive text ("Love this! Would be 5 stars if...")
        
        Adds metadata flag: sentiment_mismatch = True
        """
        review_sources = {"googleplay", "appstore"}
        mismatch_count = 0
        
        for result in results:
            source = result.source.lower()
            
            # Only check review sources
            if source not in review_sources:
                continue
                
            # Need both rating and sentiment
            if "rating" not in result.metadata or "sentiment" not in result.metadata:
                continue
                
            rating = result.metadata.get("rating")
            sentiment = result.metadata.get("sentiment")
            
            # Validate rating is a number
            if not isinstance(rating, (int, float)):
                continue
            
            # Detect mismatches
            # High rating (4-5 stars) + negative sentiment
            if rating >= 4 and sentiment == "negative":
                result.metadata["sentiment_mismatch"] = True
                mismatch_count += 1
            # Low rating (1-2 stars) + positive sentiment    
            elif rating <= 2 and sentiment == "positive":
                result.metadata["sentiment_mismatch"] = True
                mismatch_count += 1
        
        if mismatch_count > 0:
            logger.info(f"Detected {mismatch_count} sentiment-rating mismatches in reviews")


    def _add_signal_strength(self, results: List[NormalizedResult]) -> None:
        """
        Calculate and add signal strength scores to all results.

        Signal strength depends on:
        - Engagement (upvotes, comments, rating)
        - Recency (time decay)
        - Sentiment intensity (from metadata if present)
        """
        logger.info(f"Calculating signal strength for {len(results)} results")

        for result in results:
            try:
                score = self.signal_calculator.calculate(result)
                result.engagement.score = round(score, 1)

            except Exception as e:
                logger.error(f"Signal calculation failed for {result.id}: {e}")
                result.engagement.score = 50.0  # Default middle score

    def _get_text_for_sentiment(self, result: NormalizedResult) -> str:
        """
        Extract text for sentiment analysis.

        Prioritizes content over title for more accurate sentiment.
        """
        # Use content if available (more representative)
        if result.content and result.content.strip():
            return result.content

        # Fallback to title
        return result.title

    def _count_sentiments(self, sentiments: List[str]) -> dict:
        """Count sentiment distribution for logging."""
        counts = {"positive": 0, "neutral": 0, "negative": 0}
        for sentiment in sentiments:
            counts[sentiment] = counts.get(sentiment, 0) + 1
        return counts


# Singleton instance
_enrichment_pipeline: EnrichmentPipeline | None = None


def get_enrichment_pipeline() -> EnrichmentPipeline:
    """Get or create the singleton EnrichmentPipeline instance."""
    global _enrichment_pipeline
    if _enrichment_pipeline is None:
        _enrichment_pipeline = EnrichmentPipeline()
    return _enrichment_pipeline
