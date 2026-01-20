"""
Hacker News Source Adapter

Wraps the existing HackerNewsMiner to conform to SourceAdapter interface.
"""

from datetime import datetime
from typing import List
from app.services.adapters.base import SourceAdapter
from app.services.hackernews_miner import HackerNewsMiner
from app.models.search import NormalizedResult, SearchFilters, Engagement


class HackerNewsAdapter(SourceAdapter):
    """Adapter for Hacker News search via HackerNewsMiner."""
    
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
        
        try:
            result = miner.search_stories(
                query=query,
                sort_by_date=filters.sort == "date",
                hits_per_page=filters.limit_per_source
            )
            
            hits = result.get("hits", [])
            return [self._to_normalized(hit) for hit in hits]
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
