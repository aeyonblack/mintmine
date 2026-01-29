"""
Hacker News Source Adapter

Wraps the existing HackerNewsMiner to conform to SourceAdapter interface.
"""

from datetime import datetime, timedelta
from typing import List
from app.services.adapters.base import SourceAdapter
from app.services.miners.hackernews_miner import HackerNewsMiner
from app.models.search import NormalizedResult, SearchFilters, Engagement
from app.lib.yield_validator import YieldValidator
from app.lib.pagination import TimeRangePaginationStrategy, PaginationConfig


class HackerNewsAdapter(SourceAdapter):
    """Adapter for Hacker News search via HackerNewsMiner."""
    
    # Map time_range to timedelta for calculating cutoff timestamp
    TIME_RANGE_MAP = {
        "day": timedelta(days=1),
        "week": timedelta(weeks=1),
        "month": timedelta(days=30),
        "3months": timedelta(days=90),
        "6months": timedelta(days=180),
        "year": timedelta(days=365),
        "all": None,  # No filter
    }
    
    @property
    def source_name(self) -> str:
        return "hackernews"
    
    async def search(
        self, 
        query: str, 
        filters: SearchFilters,
        target_id: str = None,
    ) -> List[NormalizedResult]:
        miner = HackerNewsMiner()
        
        # Calculate timestamp cutoff from time_range
        created_after = None
        time_delta = self.TIME_RANGE_MAP.get(filters.time_range)
        if time_delta:
            cutoff_time = datetime.now() - time_delta
            created_after = int(cutoff_time.timestamp())
        
        # Calculate pagination plan using strategy
        pagination_plan = self._calculate_pagination_plan(filters)
        
        # Since pipeline distributes limit across queries, this adapter call handles exactly 1 query
        # Use the first (and only) page count from the plan
        pages_for_this_query = pagination_plan.pages_per_query[0] if pagination_plan.pages_per_query else 1
        
        print(f"[HackerNewsAdapter] Pagination: {pages_for_this_query} pages (multiplier: {pagination_plan.overfetch_multiplier}x)")
        
        try:
            # Use paginated search if multiple pages needed
            if pages_for_this_query > 1:
                hits = miner.search_paginated(
                    query=query,
                    sort_by_date=filters.sort == "date",
                    pages=pages_for_this_query,
                    hits_per_page=100,
                    created_after_timestamp=created_after
                )
            else:
                # Single page - use original method
                result = miner.search_stories(
                    query=query,
                    sort_by_date=filters.sort == "date",
                    hits_per_page=filters.limit_per_source,
                    created_after_timestamp=created_after
                )
                hits = result.get("hits", [])
            
            normalized = [self._to_normalized(hit) for hit in hits]
            
            # Validate yield with lower threshold than Reddit
            yield_validator = YieldValidator(threshold=0.6)
            yield_result = yield_validator.validate(
                results=normalized,
                requested=filters.limit_per_source,
                context=f"HackerNews ({filters.time_range})"
            )
            
            if yield_result.warning:
                print(f"[HackerNewsAdapter] {yield_result.warning}")
            
            return normalized
        finally:
            miner.close()
    
    def _calculate_pagination_plan(self, filters: SearchFilters):
        """
        Calculate pagination plan using TimeRangePaginationStrategy.
        
        IMPORTANT: Pipeline already distributes limit_per_source across expanded queries.
        Each adapter call handles ONE query, so num_parallel_queries=1.
        Do NOT use filters.num_expanded_queries here - that causes double distribution.
        """
        # Custom multipliers for HN (lower than Reddit's 4.0/2.5)
        strategy = TimeRangePaginationStrategy({
            "3months": 3.0,  # HN has less content than Reddit
            "6months": 2.0,
        })
        
        config = PaginationConfig(
            requested_limit=filters.limit_per_source,  # Already distributed by pipeline
            page_size=100,
            time_range=filters.time_range,
            num_parallel_queries=1,  # This adapter call = 1 query (not filters.num_expanded_queries!)
            max_pages=3
        )
        
        plan = strategy.calculate(config)
        return plan
    
    def _to_normalized(self, hit: dict) -> NormalizedResult:
        """Convert Algolia search hit to NormalizedResult."""
        story_id = hit.get("objectID", hit.get("story_id", ""))
        created_at = hit.get("created_at_i", 0)
        
        return NormalizedResult(
            id=f"hackernews-{story_id}",
            source="hackernews",
            source_id=str(story_id),
            result_type="story",
            title=hit.get("title", "") or hit.get("story_title", "") or "",
            content=hit.get("story_text", "") or hit.get("comment_text", "") or "",
            url=hit.get("url", "") or f"https://news.ycombinator.com/item?id={story_id}",
            author=hit.get("author", "unknown"),
            date=datetime.fromtimestamp(created_at) if created_at else datetime.now(),
            engagement=Engagement(
                upvotes=hit.get("points", 0) or 0,
                comments=hit.get("num_comments", 0) or 0
            ),
            metadata={
                "story_id": story_id,
                "tags": hit.get("_tags", [])
            }
        )
