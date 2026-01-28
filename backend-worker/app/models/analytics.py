"""
Analytics Models

Structured outputs for keyword maps and feature category insights.
"""
from datetime import date
from typing import List, Literal, Optional
from pydantic import BaseModel, Field
from app.models.search import NormalizedResult


KeywordCategory = Literal["feature", "pain", "general", "competitor"]
TrendDirection = Literal["up", "down", "stable"]


class TimelinePoint(BaseModel):
    """Single point in keyword timeline."""
    date: date
    count: int  # Document frequency for this time period


class KeywordStat(BaseModel):
    id: str
    word: str
    count: int  # Document frequency: unique documents containing keyword
    relevance: float = Field(ge=0, le=100)
    trend: TrendDirection
    category: KeywordCategory
    total_occurrences: int = 0  # Total mentions across all documents (for tooltip)
    timeline: List[TimelinePoint] = Field(default_factory=list)  # Temporal trend data


class FeatureRequestStat(BaseModel):
    id: str
    title: str
    count: int
    growth: int  # percentage change
    category: Optional[str] = None
    examples: List[str] = Field(default_factory=list)


class KeywordAnalyticsRequest(BaseModel):
    query: str = ""
    results: List[NormalizedResult]
    time_range: Optional[Literal["day", "week", "month", "3months", "6months", "year", "all"]] = None


class FeatureAnalyticsRequest(BaseModel):
    query: str = ""
    results: List[NormalizedResult]
    time_range: Optional[Literal["day", "week", "month", "3months", "6months", "year", "all"]] = None


class KeywordAnalyticsResponse(BaseModel):
    keywords: List[KeywordStat]
    window_days: int
    note: str = ""


class FeatureAnalyticsResponse(BaseModel):
    features: List[FeatureRequestStat]
    window_days: int
    note: str = ""
