"""
Hybrid Deterministic Keyword Analytics.

Uses KeyBERT + TF-IDF + exact counts for metric-accurate keyword extraction.
All metrics are deterministic and mathematically precise.
"""
from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta, timezone
from typing import List, Optional

from app.models.analytics import KeywordStat, KeywordAnalyticsResponse
from app.models.search import NormalizedResult
from app.services.analytics.keybert_extractor import extract_keywords_async
from app.services.analytics.keyword_trend_service import aggregate_keyword_trends

logger = logging.getLogger(__name__)

_WORD_BOUNDARY = re.compile(r"\b[a-z0-9][a-z0-9\-]{2,}\b", re.IGNORECASE)


def _safe_text(result: NormalizedResult) -> str:
    """Extract searchable text from result (title + content)."""
    return f"{result.title} {result.content}".strip()


def _time_window_days(time_range: Optional[str]) -> int:
    """Convert time range string to days."""
    mapping = {
        "day": 1,
        "week": 7,
        "month": 30,
        "3months": 90,
        "6months": 180,
        "year": 365,
    }
    return mapping.get(time_range, 30)


def _categorize_keyword(term: str) -> str:
    """
    Rule-based keyword categorization.

    Categories:
    - pain: Problems, bugs, complaints
    - feature: Feature requests, capabilities
    - competitor: Comparisons, alternatives
    - general: Everything else
    """
    term_lower = term.lower()

    pain_indicators = [
        "bug", "slow", "crash", "error", "issue", "problem", "broken",
        "expensive", "pricing", "price", "support", "confus", "hard",
        "difficult", "annoy", "hate", "doesn't", "cannot", "can't",
        "frustrat", "fail", "missing", "lack", "poor", "terrible",
        # Review-specific pain points
        "battery", "drain", "freeze", "lag", "glitch", "won't", "stuck",
        "uninstall", "waste", "useless", "awful", "worst", "horrible",
        "refund", "disappointed", "unusable", "unstable",
    ]
    feature_indicators = [
        " feature", "add", "support", "integrat", "api", "export", "import",
        "dark mode", "sync", "notification", "mobile", "offline", "custom",
        "dashboard", "report", "automation", "workflow", "template",
        "plugin", "extension", "shortcut", "setting", "option",
        # Review-specific feature requests
        "widget", "theme", "share", "backup", "restore", "edit", "delete",
        "search", "filter", "sort", "folder", "tag", "category",
    ]
    competitor_indicators = [
        "alternative", "vs", "versus", "compare", "instead", "switch",
        "migrate", "competitor", "replacement", "better than",
    ]

    if any(k in term_lower for k in competitor_indicators):
        return "competitor"
    if any(k in term_lower for k in pain_indicators):
        return "pain"
    if any(k in term_lower for k in feature_indicators):
        return "feature"
    return "general"


def _compute_trend(current_count: int, previous_count: int) -> str:
    """
    Compute trend direction from counts in two time windows.

    Returns: "up", "down", or "stable"
    """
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


def _slugify(text: str) -> str:
    """Create URL-safe slug from text."""
    words = _WORD_BOUNDARY.findall(text.lower())
    return "-".join(words)[:60] or "keyword"


class KeywordAnalytics:
    """
    Hybrid deterministic keyword extraction and analytics.

    Metrics:
    - Frequency: Exact integer count (regex word boundaries)
    - Relevance: 0-100 score (semantic + TF-IDF + position weighted)
    - Trend: Direction based on time window comparison
    - Category: Rule-based classification
    """

    async def analyze(
        self,
        results: List[NormalizedResult],
        query: str,
        time_range: Optional[str] = None,
        limit: int = 35,
    ) -> KeywordAnalyticsResponse:
        """
        Extract and analyze keywords from search results.

        Args:
            results: Search results to analyze
            query: User's search query (for context, not used in extraction)
            time_range: Time window for trend analysis
            limit: Maximum keywords to return

        Returns:
            KeywordAnalyticsResponse with ranked, categorized keywords
        """
        if not results:
            return KeywordAnalyticsResponse(
                keywords=[],
                window_days=_time_window_days(time_range),
                note="No results to analyze."
            )

        # Extract text from results
        texts = [_safe_text(r) for r in results]
        texts = [t for t in texts if t and len(t.strip()) > 10]

        if not texts:
            return KeywordAnalyticsResponse(
                keywords=[],
                window_days=_time_window_days(time_range),
                note="No text content to analyze."
            )

        window_days = _time_window_days(time_range)
        note = ""
        if time_range in (None, "all"):
            note = "Trend analysis uses 30-day window for stability."

        logger.info("Extracting keywords from %d documents", len(texts))

        # Extract keywords using hybrid deterministic method
        keyword_items = await extract_keywords_async(
            texts,
            top_n=0,  # Use max_keywords instead
            ngram_range=(1, 2),
            max_texts=100,
            max_keywords=max(limit * 2, 100),  # Get more for filtering
        )

        logger.info("Extracted %d candidate keywords", len(keyword_items))

        if not keyword_items:
            return KeywordAnalyticsResponse(
                keywords=[],
                window_days=window_days,
                note="No keywords extracted from content."
            )

        # Compute time windows for trend analysis
        now = datetime.now(timezone.utc)
        current_start = now - timedelta(days=window_days)
        previous_start = current_start - timedelta(days=window_days)

        # Split documents into time windows for trend analysis
        current_docs: List[str] = []
        previous_docs: List[str] = []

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

        # Build KeywordStat objects
        keywords: List[KeywordStat] = []

        for item in keyword_items:
            keyword = str(item.get("keyword", "")).strip()
            if not keyword:
                continue

            keyword_lower = keyword.lower()

            # Extract metrics from extractor output
            doc_frequency = int(item.get("doc_frequency", 0))
            total_occurrences = int(item.get("total_occurrences", 0))
            relevance_score_raw = float(item.get("relevance_score", 0.0))

            # Scale relevance to 0-100 for UI display
            relevance_score = int(round(relevance_score_raw * 100))

            # Count in time windows for trend
            current_count = sum(1 for text in current_docs if keyword_lower in text)
            previous_count = sum(1 for text in previous_docs if keyword_lower in text)

            keywords.append(KeywordStat(
                id=_slugify(keyword),
                word=keyword,
                count=doc_frequency,  # Unique documents containing keyword
                relevance=relevance_score,
                trend=_compute_trend(current_count, previous_count),
                category=_categorize_keyword(keyword),
                total_occurrences=total_occurrences,  # Total mentions for tooltip
                timeline=[],
            ))

        # Sort by frequency (primary), relevance (secondary)
        keywords.sort(key=lambda k: (k.count, k.relevance), reverse=True)

        # Apply limit
        keywords = keywords[:limit]

        logger.info(
            "Keyword analysis complete: %d keywords from %d documents",
            len(keywords),
            len(texts),
        )

        trend_keywords = [k.word for k in keywords]
        keyword_trends = aggregate_keyword_trends(trend_keywords, results)

        return KeywordAnalyticsResponse(
            keywords=keywords,
            window_days=window_days,
            note=note,
            keyword_trends=keyword_trends,
        )


# Singleton instance
_keyword_analytics: Optional[KeywordAnalytics] = None


def get_keyword_analytics() -> KeywordAnalytics:
    """Get singleton KeywordAnalytics instance."""
    global _keyword_analytics
    if _keyword_analytics is None:
        _keyword_analytics = KeywordAnalytics()
    return _keyword_analytics
