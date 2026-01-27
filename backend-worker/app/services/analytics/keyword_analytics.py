"""
Keyword Analytics using KeyBERT

Simple keyword extraction leveraging BERT embeddings for semantic relevance.
"""
from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple

from app.models.analytics import KeywordStat, KeywordAnalyticsResponse
from app.models.search import NormalizedResult
from app.services.analytics.keybert_extractor import extract_keywords_async

logger = logging.getLogger(__name__)

_WORD_BOUNDARY = re.compile(r"\b[a-z0-9][a-z0-9\-]{2,}\b", re.IGNORECASE)


def _safe_text(result: NormalizedResult) -> str:
    return f"{result.title} {result.content}".strip()


def _time_window_days(time_range: Optional[str]) -> int:
    if time_range == "day":
        return 1
    if time_range == "week":
        return 7
    if time_range == "month":
        return 30
    if time_range == "3months":
        return 90
    if time_range == "6months":
        return 180
    if time_range == "year":
        return 365
    return 30


def _categorize_keyword(term: str) -> str:
    """Simple rule-based categorization."""
    term_lower = term.lower()

    pain_keywords = [
        "bug", "slow", "crash", "error", "issue", "problem", "broken",
        "expensive", "pricing", "price", "support", "confus", "hard",
        "difficult", "annoy", "hate", "doesn't", "cannot", "can't",
    ]
    feature_keywords = [
        "feature", "add", "support", "integrat", "api", "export", "import",
        "dark mode", "sync", "notification", "mobile", "offline", "custom",
        "dashboard", "report", "automation", "workflow", "template",
    ]
    competitor_keywords = [
        "alternative", "vs", "versus", "compare", "instead", "switch", "migrate",
    ]

    if any(k in term_lower for k in competitor_keywords):
        return "competitor"
    if any(k in term_lower for k in pain_keywords):
        return "pain"
    if any(k in term_lower for k in feature_keywords):
        return "feature"
    return "general"


def _trend_from_counts(current_count: int, previous_count: int) -> str:
    if previous_count == 0 and current_count == 0:
        return "stable"
    if previous_count == 0 and current_count > 0:
        return "up"
    if current_count == 0 and previous_count > 0:
        return "down"
    change = (current_count - previous_count) / max(previous_count, 1)
    if change > 0.15:
        return "up"
    if change < -0.15:
        return "down"
    return "stable"


class KeywordAnalytics:
    """
    KeyBERT-based keyword extraction.

    Extracts semantically relevant keywords (1-3 word phrases) and scores by:
    - Frequency: How many documents contain the keyword
    - Relevance: KeyBERT's semantic similarity score (0-100)
    - Trend: Change over time window
    - Category: Rule-based (pain/feature/competitor/general)
    """

    def __init__(self):
        pass

    async def analyze(
        self,
        results: List[NormalizedResult],
        query: str,
        time_range: Optional[str] = None,
        limit: int = 50,  # Increased to show more keywords
    ) -> KeywordAnalyticsResponse:
        """
        Extract keywords using KeyBERT.

        Args:
            results: Search results to analyze
            query: User's search query (unused in KeyBERT, but kept for API compat)
            time_range: Time window for trend analysis
            limit: Max keywords to return

        Returns:
            KeywordAnalyticsResponse with ranked keywords
        """
        if not results:
            return KeywordAnalyticsResponse(
                keywords=[],
                window_days=_time_window_days(time_range),
                note="No results."
            )

        texts = [_safe_text(r) for r in results if _safe_text(r)]
        if not texts:
            return KeywordAnalyticsResponse(
                keywords=[],
                window_days=_time_window_days(time_range),
                note="No text content."
            )

        window_days = _time_window_days(time_range)
        note = ""
        if time_range in (None, "all"):
            note = "Trend window uses recent 30 days for stability."

        # Extract keywords: keyword → (frequency, combined_score)
        # Uses KeyBERT + GPT for high-intent keyword extraction
        logger.info(f"Extracting keywords from {len(texts)} texts")

        keyword_data = await extract_keywords_async(
            texts,
            top_n=20,  # More keywords per doc for better cross-doc frequency
            ngram_range=(1, 2),  # 1-2 word phrases only (better frequency)
            context_summary=query,
            use_gpt=True  # GPT filtering with 15s timeout, falls back to heuristics
        )

        logger.info(f"Extracted {len(keyword_data)} unique keywords")

        if not keyword_data:
            return KeywordAnalyticsResponse(
                keywords=[],
                window_days=window_days,
                note="No keywords extracted."
            )

        # Compute trends
        now = datetime.now(timezone.utc)
        current_start = now - timedelta(days=window_days)
        previous_start = current_start - timedelta(days=window_days)

        current_docs = []
        previous_docs = []
        for r in results:
            text = _safe_text(r).lower()
            if not text:
                continue
            dt = r.date
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            if dt >= current_start:
                current_docs.append(text)
            elif previous_start <= dt < current_start:
                previous_docs.append(text)

        # Build KeywordStats
        keywords: List[KeywordStat] = []
        for keyword, (frequency, combined_score) in keyword_data.items():
            keyword_lower = keyword.lower()

            # Count in time windows
            current_count = sum(1 for text in current_docs if keyword_lower in text)
            previous_count = sum(1 for text in previous_docs if keyword_lower in text)

            # combined_score is already 0-1 (balances frequency, relevance, intent)
            # Scale to 0-100 for display
            relevance_score = int(combined_score * 100)

            keywords.append(KeywordStat(
                id=self._slugify(keyword),
                word=keyword,
                count=frequency,
                relevance=relevance_score,
                trend=_trend_from_counts(current_count, previous_count),
                category=_categorize_keyword(keyword),
            ))

        # Sort by frequency then relevance
        keywords.sort(key=lambda k: (k.count, k.relevance), reverse=True)

        logger.info(
            f"Extracted {len(keywords)} keywords from {len(texts)} documents"
        )

        return KeywordAnalyticsResponse(
            keywords=keywords[:limit],
            window_days=window_days,
            note=note,
        )

    def _slugify(self, text: str) -> str:
        words = _WORD_BOUNDARY.findall(text.lower())
        return "-".join(words)[:60] or "keyword"


_keyword_analytics: Optional[KeywordAnalytics] = None


def get_keyword_analytics() -> KeywordAnalytics:
    global _keyword_analytics
    if _keyword_analytics is None:
        _keyword_analytics = KeywordAnalytics()
    return _keyword_analytics
