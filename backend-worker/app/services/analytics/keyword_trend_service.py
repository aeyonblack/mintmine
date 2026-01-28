"""
Keyword Trends Aggregation

Post-processing aggregation that maps keyword occurrences to timestamps.
This runs after keyword extraction to build time-series data for charts.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Literal, Tuple

from app.models.analytics import KeywordTrendPoint
from app.models.search import NormalizedResult

Granularity = Literal["hour", "day", "week"]


def _safe_text(result: NormalizedResult) -> str:
    return f"{result.title} {result.content}".strip()


def _normalize_dt(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _floor_dt(dt: datetime, granularity: Granularity) -> datetime:
    if granularity == "hour":
        return dt.replace(minute=0, second=0, microsecond=0)
    if granularity == "day":
        return dt.replace(hour=0, minute=0, second=0, microsecond=0)
    return dt.replace(hour=0, minute=0, second=0, microsecond=0)


def _select_granularity(min_dt: datetime, max_dt: datetime) -> Granularity:
    range_days = max(1, (max_dt - min_dt).days + 1)
    if range_days <= 2:
        return "hour"
    if range_days <= 60:
        return "day"
    return "week"


def _build_buckets(
    start: datetime,
    end: datetime,
    granularity: Granularity,
) -> Tuple[List[datetime], timedelta]:
    if granularity == "hour":
        step = timedelta(hours=1)
    elif granularity == "day":
        step = timedelta(days=1)
    else:
        step = timedelta(days=7)

    total_seconds = max(0, (end - start).total_seconds())
    bucket_count = int(total_seconds // step.total_seconds()) + 1
    buckets = [start + i * step for i in range(bucket_count)]
    return buckets, step


def _keyword_pattern(keyword: str) -> re.Pattern:
    escaped = re.escape(keyword.lower()).replace(r"\ ", r"\s+")
    return re.compile(r"\b" + escaped + r"\b")


def aggregate_keyword_trends(
    keywords: List[str],
    results: List[NormalizedResult],
) -> Dict[str, List[KeywordTrendPoint]]:
    """
    Aggregate keyword occurrences over time.

    Args:
        keywords: Keyword strings to track
        results: Search results with timestamps

    Returns:
        Dict mapping keyword -> list of KeywordTrendPoint
    """
    if not keywords or not results:
        return {}

    normalized_dates = [_normalize_dt(r.date) for r in results if r.date]
    if not normalized_dates:
        return {}

    min_dt = min(normalized_dates)
    max_dt = max(normalized_dates)
    granularity = _select_granularity(min_dt, max_dt)
    start = _floor_dt(min_dt, granularity)
    end = _floor_dt(max_dt, granularity)

    buckets, step = _build_buckets(start, end, granularity)
    if not buckets:
        return {}

    patterns = {kw: _keyword_pattern(kw) for kw in keywords if kw}
    bucket_counts: Dict[str, List[int]] = {
        kw: [0 for _ in buckets] for kw in patterns.keys()
    }

    step_seconds = step.total_seconds()

    for result in results:
        text = _safe_text(result).lower()
        if not text:
            continue
        dt = _normalize_dt(result.date)
        idx = int((dt - start).total_seconds() // step_seconds)
        if idx < 0 or idx >= len(buckets):
            continue

        for keyword, pattern in patterns.items():
            matches = pattern.findall(text)
            if matches:
                bucket_counts[keyword][idx] += len(matches)

    trends: Dict[str, List[KeywordTrendPoint]] = {}
    for keyword, counts in bucket_counts.items():
        series: List[KeywordTrendPoint] = []
        for idx, count in enumerate(counts):
            series.append(KeywordTrendPoint(date=buckets[idx], count=count))
        trends[keyword] = series

    return trends
