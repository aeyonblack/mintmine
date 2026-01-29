"""
Unified Search Models

Normalized data structures for cross-platform search results.
These models provide a consistent interface regardless of the source.
"""

from datetime import datetime
from typing import Optional, Literal, Dict
from pydantic import BaseModel, Field, model_validator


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
    num_expanded_queries: int = Field(
        default=1, 
        ge=1,
        description="Number of query variations (used for overfetch budget calculation)"
    )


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
