"""
Product Hunt Source Adapter

Wraps the existing ProductHuntMiner.
"""

from datetime import datetime
from typing import List
from app.services.adapters.base import SourceAdapter
from app.services.miners.producthunt_miner import ProductHuntMiner
from app.models.search import NormalizedResult, SearchFilters, Engagement


class ProductHuntAdapter(SourceAdapter):
    """Adapter for Product Hunt posts via ProductHuntMiner."""
    
    @property
    def source_name(self) -> str:
        return "producthunt"
    
    async def search(
        self, 
        query: str, 
        filters: SearchFilters,
        target_id: str = None,
    ) -> List[NormalizedResult]:
        try:
            miner = ProductHuntMiner()
            
            posts = miner.search_posts(
                query=query,
                limit=min(filters.limit_per_source, 20)  # PH API limit
            )
            
            miner.close()
            return [self._to_normalized(post) for post in posts]
            
        except ValueError:
            # API token not configured - return empty
            return []
    
    def _to_normalized(self, post) -> NormalizedResult:
        """Convert ProductHuntPost to NormalizedResult."""
        post_dict = post.to_dict()
        
        # Parse date
        date_str = post_dict.get("featured_at", post_dict.get("created_at", ""))
        try:
            date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            date = datetime.now()
        
        return NormalizedResult(
            id=f"producthunt-{post_dict['post_id']}",
            source="producthunt",
            source_id=str(post_dict["post_id"]),
            result_type="product",
            title=post_dict["name"],
            content=post_dict.get("tagline", "") + "\n\n" + post_dict.get("description", ""),
            url=post_dict.get("url"),
            author=post_dict.get("maker_names", ["Unknown"])[0] if post_dict.get("maker_names") else "Unknown",
            date=date,
            engagement=Engagement(
                upvotes=post_dict.get("votes_count", 0),
                comments=post_dict.get("comments_count", 0)
            ),
            metadata={
                "tagline": post_dict.get("tagline"),
                "topics": post_dict.get("topics", []),
                "thumbnail_url": post_dict.get("thumbnail_url"),
                "website": post_dict.get("website")
            }
        )
