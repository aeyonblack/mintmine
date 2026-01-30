"""
Product Hunt Source Adapter

Wraps the existing ProductHuntMiner.
"""

from datetime import datetime, timedelta, timezone
from typing import List
from app.services.adapters.base import SourceAdapter
from app.services.miners.producthunt_miner import ProductHuntMiner
from app.models.search import NormalizedResult, SearchFilters, Engagement


class ProductHuntAdapter(SourceAdapter):
    """Adapter for Product Hunt posts via ProductHuntMiner (Algolia)."""
    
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
            
            # Use time_range filtering
            time_range = filters.time_range if filters.time_range else "all"
            
            posts = miner.search_posts(
                query=query,
                limit=min(filters.limit_per_source, 100),
                time_range=time_range
            )
            
            miner.close()
            return [self._to_normalized(post) for post in posts]
            
        except Exception as e:
            print(f"[ProductHuntAdapter] Error: {e}")
            return []
    
    def _to_normalized(self, post) -> NormalizedResult:
        """Convert ProductHuntPost to NormalizedResult."""
        post_dict = post.to_dict()
        
        # Parse date from created_at or posted_timestamp
        date = None
        
        # Try ISO string first
        date_str = post_dict.get("created_at", "")
        if date_str:
            try:
                date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                pass
        
        # Fallback to timestamp
        if not date and post_dict.get("posted_timestamp"):
            try:
                date = datetime.fromtimestamp(post_dict["posted_timestamp"], tz=timezone.utc)
            except:
                pass
        
        # Final fallback
        if not date:
            date = datetime.now(timezone.utc)
        
        return NormalizedResult(
            id=f"producthunt-{post_dict['post_id']}",
            source="producthunt",
            source_id=str(post_dict["post_id"]),
            result_type="product",
            title=post_dict["name"],
            content=post_dict.get("tagline", ""),
            url=post_dict.get("url", ""),
            author=post_dict.get("maker_name", "Unknown"),
            date=date,
            engagement=Engagement(
                upvotes=post_dict.get("votes_count", 0),
                comments=post_dict.get("comments_count", 0)
            ),
            metadata={
                "tagline": post_dict.get("tagline"),
                "description": post_dict.get("description"),
                "topics": post_dict.get("topics", []),
                "thumbnail_url": post_dict.get("thumbnail_url"),
                "website": post_dict.get("website"),
                "slug": post_dict.get("slug")
            }
        )
