"""
Google Play Source Adapter

For Google Play, we implement the "category search" pattern:
1. Search for apps matching the query
2. Collect reviews from top apps
3. Return reviews tagged with app context
"""

from datetime import datetime
from typing import List
from app.services.adapters.base import SourceAdapter
from app.services.miners.google_play_miner import GooglePlayMiner
from app.models.search import NormalizedResult, SearchFilters, Engagement


class GooglePlayAdapter(SourceAdapter):
    """Adapter for Google Play reviews via GooglePlayMiner."""
    
    MAX_APPS = 3  # Limit apps to search reviews for (balance speed vs coverage)
    REVIEWS_PER_APP = 30  # Reviews per app
    
    @property
    def source_name(self) -> str:
        return "googleplay"
    
    async def search(
        self, 
        query: str, 
        filters: SearchFilters,
        target_id: str = None,
    ) -> List[NormalizedResult]:
        miner = GooglePlayMiner()
        results: List[NormalizedResult] = []
        
        # Targeted scraping: If target_id is provided, skip search
        if target_id:
            app_details = miner.get_app_details(target_id)
            app_name = app_details.title if app_details else target_id
            app_icon = app_details.icon_url if app_details else None

            # Fetch exactly the number of reviews requested
            print(f"[GooglePlayAdapter] Fetching {filters.limit_per_source} most recent reviews for {app_name}")
            reviews = miner.get_reviews(app_id=target_id, count=filters.limit_per_source)
            print(f"[GooglePlayAdapter] Retrieved {len(reviews)} reviews")

            for review in reviews:
                results.append(self._to_normalized(review, app_name, app_icon))
            return results
        
        # Default behavior: Search for apps, then scrape reviews
        apps = miner.search(query=query, limit=self.MAX_APPS)

        for app_info in apps[:self.MAX_APPS]:
            app_id = app_info.get("appId")
            app_name = app_info.get("title", "Unknown App")
            app_icon = app_info.get("icon")

            if not app_id:
                continue

            reviews = miner.get_reviews(
                app_id=app_id,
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
        """Convert GooglePlayReview to NormalizedResult."""
        review_dict = review.to_dict()

        # Parse date
        date_str = review_dict.get("date", "")
        try:
            date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            date = datetime.now()

        metadata = {
            "app_name": app_name,
            "rating": review_dict["rating"],
            "is_high_intent": review_dict.get("is_high_intent", False),
            "sentiment": review_dict.get("sentiment"),
            "app_version": review_dict.get("app_version")
        }

        # Include app icon if available
        if app_icon:
            metadata["app_icon"] = app_icon

        return NormalizedResult(
            id=f"googleplay-{review_dict['review_id']}",
            source="googleplay",
            source_id=review_dict["review_id"],
            result_type="review",
            title=f"{app_name} Review ({review_dict['rating']}★)",
            content=review_dict["text"],
            url=None,
            author=review_dict["username"],
            date=date,
            engagement=Engagement(
                upvotes=review_dict.get("thumbs_up", 0),
                comments=0
            ),
            metadata=metadata
        )
