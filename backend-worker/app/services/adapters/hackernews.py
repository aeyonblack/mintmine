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
        
        try:
            result = miner.search_stories(
                query=query,
                sort_by_date=filters.sort == "date",
                hits_per_page=filters.limit_per_source,
                created_after_timestamp=created_after
            )
            
            hits = result.get("hits", [])
            normalized = [self._to_normalized(hit) for hit in hits]
            
            # Validate yield with lower threshold than Reddit (HN has inherently lower volume)
            yield_validator = YieldValidator(threshold=0.6)  # 60% vs Reddit's 90%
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
