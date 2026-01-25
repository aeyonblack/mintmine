"""
Keyword Analytics

Deterministic keyword extraction + categorization with transparent scoring.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from app.models.analytics import KeywordStat, KeywordAnalyticsResponse
from app.models.search import NormalizedResult
from app.services.semantic_layer import get_semantic_layer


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
    # For "all" or None, use a short window for trend stability,
    # but mark note to be transparent.
    return 30


def _categorize_keyword(term: str) -> str:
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
    # Relative change threshold for stability
    change = (current_count - previous_count) / max(previous_count, 1)
    if change > 0.15:
        return "up"
    if change < -0.15:
        return "down"
    return "stable"


@dataclass
class _TermStats:
    term: str
    tfidf_score: float
    doc_freq: int
    current_count: int
    previous_count: int


class KeywordAnalytics:
    """
    Keyword extraction and scoring.

    Outputs:
      - count: document frequency
      - relevance: semantic similarity to query (0-100)
      - trend: change between current and previous window
      - category: rule-based classification
    """

    def __init__(self):
        self.semantic = get_semantic_layer()

    def analyze(
        self,
        results: List[NormalizedResult],
        query: str,
        time_range: Optional[str] = None,
        limit: int = 30,
    ) -> KeywordAnalyticsResponse:
        if not results:
            return KeywordAnalyticsResponse(keywords=[], window_days=_time_window_days(time_range), note="No results.")

        texts = [_safe_text(r) for r in results if _safe_text(r)]
        if not texts:
            return KeywordAnalyticsResponse(keywords=[], window_days=_time_window_days(time_range), note="No text content.")

        window_days = _time_window_days(time_range)
        note = ""
        if time_range in (None, "all"):
            note = "Trend window uses recent 30 days for stability."

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1,
            max_features=1000,
        )
        tfidf = vectorizer.fit_transform(texts)
        terms = np.array(vectorizer.get_feature_names_out())
        scores = np.asarray(tfidf.sum(axis=0)).ravel()

        # Top terms by TF-IDF sum
        top_idx = np.argsort(scores)[::-1][: max(limit * 3, limit)]
        top_terms = terms[top_idx]
        top_scores = scores[top_idx]

        term_stats = []
        now = datetime.now(timezone.utc)
        current_start = now - timedelta(days=window_days)
        previous_start = current_start - timedelta(days=window_days)

        # Precompute docs by window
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

        for term, score in zip(top_terms, top_scores):
            term_lower = term.lower()
            # Doc frequency from TF-IDF matrix
            term_col = vectorizer.vocabulary_.get(term)
            if term_col is None:
                continue
            doc_freq = int((tfidf[:, term_col] > 0).sum())

            # Count in current/previous windows
            current_count = sum(1 for t in current_docs if term_lower in t)
            previous_count = sum(1 for t in previous_docs if term_lower in t)

            term_stats.append(_TermStats(
                term=term,
                tfidf_score=float(score),
                doc_freq=doc_freq,
                current_count=current_count,
                previous_count=previous_count,
            ))

        # Compute relevance
        relevance_scores = self._compute_relevance_scores(query, [t.term for t in term_stats])

        keywords: List[KeywordStat] = []
        for term_stat, relevance in zip(term_stats, relevance_scores):
            keywords.append(KeywordStat(
                id=self._slugify(term_stat.term),
                word=term_stat.term,
                count=term_stat.doc_freq,
                relevance=relevance,
                trend=_trend_from_counts(term_stat.current_count, term_stat.previous_count),
                category=_categorize_keyword(term_stat.term),
            ))

        # Final sort by count then relevance
        keywords.sort(key=lambda k: (k.count, k.relevance), reverse=True)
        return KeywordAnalyticsResponse(
            keywords=keywords[:limit],
            window_days=window_days,
            note=note,
        )

    def _compute_relevance_scores(self, query: str, terms: List[str]) -> List[float]:
        if not query.strip() or not terms:
            return [60.0] * len(terms)

        try:
            model = self.semantic.get_model("minilm")
            query_emb = model.encode([query], convert_to_numpy=True, normalize_embeddings=True)
            term_emb = model.encode(terms, convert_to_numpy=True, normalize_embeddings=True)
            sims = np.dot(query_emb, term_emb.T)[0]
            # Scale to 0-100
            return [float(max(0.0, min(100.0, s * 100))) for s in sims]
        except Exception:
            return [60.0] * len(terms)

    def _slugify(self, text: str) -> str:
        words = _WORD_BOUNDARY.findall(text.lower())
        return "-".join(words)[:60] or "keyword"


_keyword_analytics: Optional[KeywordAnalytics] = None


def get_keyword_analytics() -> KeywordAnalytics:
    global _keyword_analytics
    if _keyword_analytics is None:
        _keyword_analytics = KeywordAnalytics()
    return _keyword_analytics
