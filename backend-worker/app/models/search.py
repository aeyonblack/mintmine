"""
Unified Search Models

Normalized data structures for cross-platform search results.
These models provide a consistent interface regardless of the source.
"""

from datetime import datetime
from math import ceil
from typing import Optional, Literal, Dict
from pydantic import BaseModel, Field, model_validator

SEARCH_DEPTH_OPTIONS_BY_TIME_RANGE: dict[str, tuple[int, ...]] = {
    "day": (50,),
    "week": (50,),
    "month": (50, 100),
    "3months": (50, 100),
    "6months": (50, 100, 500),
    "year": (50, 100, 500),
    "all": (50, 100, 500),
}

SEARCH_FETCH_BUFFER_BY_TIME_RANGE: dict[str, float] = {
    "day": 1.0,
    "week": 1.0,
    "month": 1.15,
    "3months": 1.25,
    "6months": 1.4,
    "year": 1.5,
    "all": 1.5,
}


def allowed_search_depths_for_time_range(time_range: str) -> tuple[int, ...]:
    return SEARCH_DEPTH_OPTIONS_BY_TIME_RANGE.get(time_range, (50, 100, 500))


def compute_fetch_limit_per_source(
    *,
    result_limit: int,
    source_count: int,
    time_range: str,
) -> int:
    normalized_source_count = max(source_count, 1)
    base_limit = ceil(result_limit / normalized_source_count)
    multiplier = SEARCH_FETCH_BUFFER_BY_TIME_RANGE.get(time_range, 1.0)
    buffered_limit = ceil(base_limit * multiplier)
    return max(25, min(buffered_limit, 500))


class Engagement(BaseModel):
    """Engagement metrics normalized across platforms."""
    upvotes: int = 0
    comments: int = 0
    score: Optional[float] = None  # Calculated relevance score


class NormalizedResult(BaseModel):
    """
    A search result normalized across all platforms.
    
    This is the canonical format for results from Reddit, HN, 
    Google Play, App Store, and Product Hunt.
    """
    id: str = Field(description="Unique ID in format: {source}-{source_id}")
    source: str = Field(description="Platform identifier: reddit, hackernews, etc.")
    source_id: str = Field(description="Original ID from the source platform")
    
    result_type: Literal["post", "comment", "review", "story", "product"] = Field(
        description="Type of content"
    )
    
    title: str
    content: str
    url: Optional[str] = None
    author: str
    date: datetime
    
    engagement: Engagement
    
    # Source-specific metadata (subreddit, app_name, rating, etc.)
    metadata: dict = Field(default_factory=dict)


class SearchFilters(BaseModel):
    """Optional filters for search refinement."""
    subreddits: list[str] = Field(default_factory=list)
    time_range: Literal["day", "week", "month", "3months", "6months", "year", "all"] = "week"
    sort: Literal["relevance", "date", "engagement"] = "relevance"
    limit_per_source: int = Field(default=100, ge=1, le=500)
    result_limit: int = Field(default=50, ge=1, le=500)
    num_expanded_queries: int = Field(
        default=1, 
        ge=1,
        description="Number of query variations (used for overfetch budget calculation)"
    )

    @model_validator(mode='after')
    def validate_result_limit(self) -> 'SearchFilters':
        allowed_limits = allowed_search_depths_for_time_range(self.time_range)
        if self.result_limit not in allowed_limits:
            allowed_str = ", ".join(str(limit) for limit in allowed_limits)
            raise ValueError(
                f"result_limit={self.result_limit} is not allowed for time_range={self.time_range}. "
                f"Allowed values: {allowed_str}."
            )
        return self


class AppMetadata(BaseModel):
    """Metadata for app lookup results (used in Search -> Select -> Scrape flow)."""
    id: str = Field(description="Store-specific app ID (e.g., 'com.obsidian', '155799')")
    title: str
    developer: str
    icon: str
    source: Literal["googleplay", "appstore"]
    score: float = 0.0
    ratings_count: int = 0


class UnifiedSearchRequest(BaseModel):
    """Request to search across multiple platforms."""
    query: str = Field(min_length=0, max_length=500, description="Search query or topics (semicolon-separated). Can be empty for review mining when targets are specified.")
    sources: list[str] = Field(
        min_length=1,
        description="Platforms to search: reddit, hackernews, googleplay, appstore, producthunt"
    )
    mode: Literal["keyword", "conversation", "review_mining"] = "keyword"
    profile: Literal["balanced", "competitor_spy", "problem_hunter"] = Field(
        default="balanced",
        description="Search profile for Hybrid mode: balanced (50/50), competitor_spy (80% keyword), problem_hunter (70% semantic)"
    )
    targets: Optional[Dict[str, str]] = Field(
        default=None,
        description="Explicit app IDs to scrape, keyed by source. Example: {'googleplay': 'com.obsidian', 'appstore': '155799'}"
    )
    filters: Optional[SearchFilters] = None

    @model_validator(mode='after')
    def validate_query_or_targets(self) -> 'UnifiedSearchRequest':
        """Ensure that if query is empty, targets must be provided (for review mining)."""
        if not self.query.strip() and not self.targets:
            raise ValueError(
                "Either 'query' must be non-empty or 'targets' must be specified. "
                "For review mining without topic filters, provide targets with an empty query."
            )
        return self

    def get_filters(self) -> SearchFilters:
        """Return filters with defaults applied."""
        return self.filters or SearchFilters()



class SourceResult(BaseModel):
    """
    Internal: Results from a single source with metadata.
    Used during aggregation, not sent in final response.
    """
    source: str
    success: bool
    results: list[NormalizedResult] = Field(default_factory=list)
    count: int = 0
    error: Optional[str] = None
    timing_ms: int = 0


class SourceMetadata(BaseModel):
    """
    Public: Summary of source execution for observability.
    Does NOT contain the full results list to avoid redundancy.
    """
    source: str
    success: bool
    fetched_count: int = Field(description="Raw results fetched from source (before filtering)")
    final_count: int = Field(default=0, description="Results that made it to final list (after filtering)")
    error: Optional[str] = None
    timing_ms: int


class UnifiedSearchResponse(BaseModel):
    """Response containing aggregated results from all sources."""
    success: bool
    query: str
    total_results: int
    results: list[NormalizedResult]
    sources_queried: list[str]
    source_breakdown: list[SourceMetadata]
    timing_ms: int
    message: str = ""
