"""
Feature Analytics

Extract feature request clusters and map them to stable categories.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import List, Optional

import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import TfidfVectorizer

from app.models.analytics import FeatureRequestStat, FeatureAnalyticsResponse
from app.models.search import NormalizedResult
from app.services.semantic_layer import get_semantic_layer


_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")

_FEATURE_PATTERNS = [
    r"\bfeature request\b",
    r"\bplease add\b",
    r"\bwould be great\b",
    r"\bwould love\b",
    r"\bcan you add\b",
    r"\bshould have\b",
    r"\bmissing\b",
    r"\bneed\b.*\bfeature\b",
    r"\badd\b.*\bsupport\b",
    r"\bintegration\b",
    r"\bexport\b",
    r"\bapi\b",
    r"\bnotifications?\b",
    r"\bmobile\b",
    r"\boffline\b",
]

_CATEGORY_TAXONOMY = [
    "UI & Design",
    "Performance",
    "Integrations",
    "Automation",
    "Notifications",
    "Pricing",
    "Onboarding",
    "Data & Export",
    "Platform & Mobile",
    "Security & Privacy",
    "Collaboration",
    "Reporting",
    "AI & Smart Features",
    "Other",
]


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


def _slugify(text: str) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return text[:60] or "feature"


@dataclass
class _Span:
    text: str
    date: datetime


class FeatureAnalytics:
    def __init__(self):
        self.semantic = get_semantic_layer()

    def analyze(
        self,
        results: List[NormalizedResult],
        query: str,
        time_range: Optional[str] = None,
        limit: int = 24,
    ) -> FeatureAnalyticsResponse:
        if not results:
            return FeatureAnalyticsResponse(features=[], window_days=_time_window_days(time_range), note="No results.")

        spans = self._extract_feature_spans(results)
        if not spans:
            return FeatureAnalyticsResponse(features=[], window_days=_time_window_days(time_range), note="No feature requests detected.")

        window_days = _time_window_days(time_range)
        note = ""
        if time_range in (None, "all"):
            note = "Trend window uses recent 30 days for stability."

        clusters = self._cluster_spans([s.text for s in spans])
        features = self._build_feature_stats(spans, clusters, window_days)

        # Sort by count descending and trim
        features.sort(key=lambda f: f.count, reverse=True)
        return FeatureAnalyticsResponse(features=features[:limit], window_days=window_days, note=note)

    def _extract_feature_spans(self, results: List[NormalizedResult]) -> List[_Span]:
        spans: List[_Span] = []
        for r in results:
            text = (r.content or r.title or "").strip()
            if not text:
                continue
            sentences = _SENTENCE_SPLIT.split(text)
            for s in sentences:
                s_clean = s.strip()
                if len(s_clean) < 8:
                    continue
                if self._is_feature_request(s_clean):
                    dt = r.date
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    spans.append(_Span(text=s_clean, date=dt))
        return spans

    def _is_feature_request(self, text: str) -> bool:
        lowered = text.lower()
        for pattern in _FEATURE_PATTERNS:
            if re.search(pattern, lowered):
                return True
        return False

    def _cluster_spans(self, texts: List[str]) -> List[int]:
        if len(texts) <= 1:
            return [0 for _ in texts]

        model = self.semantic.get_model("minilm")
        embeddings = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)

        # Agglomerative clustering with cosine distance
        clustering = AgglomerativeClustering(
            n_clusters=None,
            distance_threshold=0.4,
            metric="cosine",
            linkage="average",
        )
        labels = clustering.fit_predict(embeddings)
        return labels.tolist()

    def _build_feature_stats(
        self,
        spans: List[_Span],
        labels: List[int],
        window_days: int,
    ) -> List[FeatureRequestStat]:
        now = datetime.now(timezone.utc)
        current_start = now - timedelta(days=window_days)
        previous_start = current_start - timedelta(days=window_days)

        # Group spans by cluster
        clusters: dict[int, List[_Span]] = {}
        for span, label in zip(spans, labels):
            clusters.setdefault(label, []).append(span)

        features: List[FeatureRequestStat] = []
        for label, cluster_spans in clusters.items():
            texts = [s.text for s in cluster_spans]
            title = self._label_cluster(texts)
            category = self._map_to_category(title)

            current_count = sum(1 for s in cluster_spans if s.date >= current_start)
            previous_count = sum(1 for s in cluster_spans if previous_start <= s.date < current_start)
            growth = self._growth_percent(current_count, previous_count)

            examples = texts[:3]
            features.append(FeatureRequestStat(
                id=_slugify(title),
                title=title,
                count=len(cluster_spans),
                growth=growth,
                category=category,
                examples=examples,
            ))

        return features

    def _label_cluster(self, texts: List[str]) -> str:
        if not texts:
            return "Feature request"

        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=50)
        tfidf = vectorizer.fit_transform(texts)
        terms = np.array(vectorizer.get_feature_names_out())
        scores = np.asarray(tfidf.sum(axis=0)).ravel()
        if scores.size == 0:
            return "Feature request"
        top_term = terms[int(np.argmax(scores))]
        return top_term.title()

    def _map_to_category(self, title: str) -> str:
        try:
            model = self.semantic.get_model("minilm")
            title_emb = model.encode([title], convert_to_numpy=True, normalize_embeddings=True)
            cat_emb = model.encode(_CATEGORY_TAXONOMY, convert_to_numpy=True, normalize_embeddings=True)
            sims = np.dot(title_emb, cat_emb.T)[0]
            best_idx = int(np.argmax(sims))
            best = _CATEGORY_TAXONOMY[best_idx]
            # Require a minimal similarity to avoid odd mapping
            if sims[best_idx] < 0.25:
                return "Other"
            return best
        except Exception:
            return "Other"

    def _growth_percent(self, current: int, previous: int) -> int:
        if previous == 0 and current == 0:
            return 0
        if previous == 0 and current > 0:
            return 100
        return int(round(((current - previous) / max(previous, 1)) * 100))


_feature_analytics: Optional[FeatureAnalytics] = None


def get_feature_analytics() -> FeatureAnalytics:
    global _feature_analytics
    if _feature_analytics is None:
        _feature_analytics = FeatureAnalytics()
    return _feature_analytics
