"""
Apple App Store Source Adapter

Same pattern as Google Play: search apps, aggregate reviews.
"""

from datetime import datetime
from typing import List
from app.services.adapters.base import SourceAdapter
from app.services.miners.apple_app_store_miner import AppleAppStoreMiner
from app.models.search import NormalizedResult, SearchFilters, Engagement


class AppleAppStoreAdapter(SourceAdapter):
    """Adapter for Apple App Store reviews."""
    
    MAX_APPS = 3
    REVIEWS_PER_APP = 30
    
    @property
    def source_name(self) -> str:
        return "appstore"
    
    async def search(
        self, 
        query: str, 
        filters: SearchFilters,
        target_id: str = None,
    ) -> List[NormalizedResult]:
        miner = AppleAppStoreMiner()
        results: List[NormalizedResult] = []
        
        # Targeted scraping: If target_id is provided, skip search
        if target_id:
            app_details = miner.get_app_details(target_id)
            app_name = app_details.name if app_details else target_id
            app_icon = app_details.icon_url if app_details else None

            # Fetch exactly the number of reviews requested
            print(f"[AppleAppStoreAdapter] Fetching {filters.limit_per_source} most recent reviews for {app_name}")
            reviews = miner.get_reviews(app_id=target_id, count=filters.limit_per_source)
            print(f"[AppleAppStoreAdapter] Retrieved {len(reviews)} reviews")

            for review in reviews:
                results.append(self._to_normalized(review, app_name, app_icon))
            return results
        
        # Default behavior: Search for apps, then scrape reviews
        apps = miner.search(query=query, limit=self.MAX_APPS)

        for app_info in apps[:self.MAX_APPS]:
            app_id = app_info.get("appId") or app_info.get("trackId") or app_info.get("app_id")
            app_name = app_info.get("title") or app_info.get("trackName", "Unknown App")
            app_icon = app_info.get("icon")

            if not app_id:
                continue

            reviews = miner.get_reviews(
                app_id=str(app_id),
                count=self.REVIEWS_PER_APP
            )

            for review in reviews:
                results.append(self._to_normalized(review, app_name, app_icon))
                
                if len(results) >= filters.limit_per_source:
                    break
            
            if len(results) >= filters.limit_per_source:
                break
        
        return results
    
    def _to_normalized(self, review, app_name: str, app_icon: str = None) -> NormalizedResult:
        """Convert AppleAppStoreReview to NormalizedResult."""
        review_dict = review.to_dict()

        # Parse date
        date_str = review_dict.get("date", "")
        try:
            date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            date = datetime.now()

        metadata = {
            "app_name": app_name,
            "rating": review_dict.get("rating", 0),
            "is_high_intent": review_dict.get("is_high_intent", False),
            "sentiment": review_dict.get("sentiment")
        }

        # Include app icon if available
        if app_icon:
            metadata["app_icon"] = app_icon

        return NormalizedResult(
            id=f"appstore-{review_dict['review_id']}",
            source="appstore",
            source_id=review_dict["review_id"],
            result_type="review",
            title=review_dict.get("title", f"{app_name} Review"),
            content=review_dict.get("text", ""),  # to_dict() returns 'text', not 'content'
            url=None,
            author=review_dict.get("username", "Anonymous"),  # to_dict() returns 'username', not 'author'
            date=date,
            engagement=Engagement(
                upvotes=review_dict.get("vote_count", 0),
                comments=0
            ),
            metadata=metadata
        )

