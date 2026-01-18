"""
Apple App Store miner.
Extract app details and reviews from Apple App Store.
"""

import re
from datetime import datetime
from typing import List, Optional
from dataclasses import dataclass

from itunes_app_scraper.scraper import AppStoreScraper
from app_store_web_scraper import AppStoreEntry


@dataclass
class AppleAppStoreReview:
    """Apple App Store review data"""
    review_id: str
    username: str
    rating: int
    text: str
    title: str
    date: str
    is_edited: bool
    is_high_intent: bool = False
    sentiment: Optional[str] = None

    def to_dict(self):
        return {
            "review_id": self.review_id,
            "username": self.username,
            "rating": self.rating,
            "text": self.text,
            "title": self.title,
            "date": self.date,
            "is_edited": self.is_edited,
            "is_high_intent": self.is_high_intent,
            "sentiment": self.sentiment
        }


@dataclass
class AppleAppStoreApp:
    """Apple App Store app data"""
    app_id: str
    name: str
    description: str
    developer: str
    developer_url: Optional[str]
    category: str
    rating: float
    ratings_count: int
    price: float
    currency: str
    icon_url: str
    screenshots: List[str]
    version: str
    release_date: str
    bundle_id: str

    def to_dict(self):
        return {
            "app_id": self.app_id,
            "name": self.name,
            "description": self.description,
            "developer": self.developer,
            "developer_url": self.developer_url,
            "category": self.category,
            "rating": self.rating,
            "ratings_count": self.ratings_count,
            "price": self.price,
            "currency": self.currency,
            "icon_url": self.icon_url,
            "screenshots": self.screenshots,
            "version": self.version,
            "release_date": self.release_date,
            "bundle_id": self.bundle_id
        }


class AppleAppStoreMiner:
    """
    Apple App Store miner.
    Extract app details and reviews without authentication.
    """

    # High-intent keywords for reviews (same as Google Play)
    HIGH_INTENT_PATTERNS = [
        r'\blooking for\b',
        r'\bneed\b',
        r'\bwish\b.*\bhad\b',
        r'\bwould be great if\b',
        r'\bplease add\b',
        r'\brequest\b.*\bfeature\b',
        r'\bfeature request\b',
        r'\bshould have\b',
        r'\bmissing\b',
        r'\bwhy doesn\'t\b',
        r'\bcan\'t find\b',
    ]

    def __init__(self, country: str = 'us'):
        """
        Initialize Apple App Store miner.

        Args:
            country: Two-letter country code (default: 'us')
        """
        self.country = country
        self.scraper = AppStoreScraper()
        print(f"[AppleAppStoreMiner] Initialized for {country}")

    def search(self, query: str, limit: int = 50) -> List[dict]:
        """
        Search for apps on Apple App Store.

        Args:
            query: Search query (e.g., "invoicing app")
            limit: Max results to return (default: 50)

        Returns:
            List of app IDs matching the query
        """
        print(f"[AppleAppStoreMiner] Searching for: '{query}'")

        try:
            app_ids = self.scraper.get_app_ids_for_query(
                query,
                country=self.country,
                lang='en'
            )

            # Limit results
            app_ids = app_ids[:limit]

            # Get details for each app
            results = []
            for app_id in app_ids:
                try:
                    details = self.scraper.get_app_details(app_id, country=self.country)
                    if details:
                        # Extract basic info for search results
                        # iTunes API returns 'trackName', not 'name'
                        results.append({
                            'appId': str(app_id),
                            'title': details.get('trackName', details.get('name', '')),
                            'developer': details.get('artistName', ''),
                            'icon': details.get('artworkUrl512', ''),
                            'score': details.get('averageUserRating', 0.0),
                            'scoreText': f"{details.get('averageUserRating', 0.0):.1f}",
                            'price': details.get('price', 0.0),
                            'free': details.get('price', 0.0) == 0.0,
                            'userRatingCount': details.get('userRatingCount', 0)
                        })
                except Exception as e:
                    print(f"[AppleAppStoreMiner] Error fetching details for {app_id}: {e}")
                    continue

            print(f"[AppleAppStoreMiner] Found {len(results)} apps")
            return results

        except Exception as e:
            print(f"[AppleAppStoreMiner] Search error: {e}")
            return []

    def get_app_details(self, app_id: str) -> Optional[AppleAppStoreApp]:
        """
        Get detailed information about an app.

        Args:
            app_id: Apple App Store app ID (numeric)

        Returns:
            AppleAppStoreApp object or None if error
        """
        print(f"[AppleAppStoreMiner] Fetching app details: {app_id}")

        try:
            data = self.scraper.get_app_details(app_id, country=self.country)

            if not data:
                return None

            # Parse screenshots
            screenshots = []
            for i in range(10):  # Try up to 10 screenshots
                screenshot_key = f'screenshotUrls'
                if screenshot_key in data and isinstance(data[screenshot_key], list):
                    screenshots = data[screenshot_key]
                    break

            app = AppleAppStoreApp(
                app_id=str(app_id),
                name=data.get('trackName', data.get('name', '')),
                description=data.get('description', ''),
                developer=data.get('artistName', ''),
                developer_url=data.get('artistViewUrl'),
                category=data.get('primaryGenreName', ''),
                rating=data.get('averageUserRating', 0.0),
                ratings_count=data.get('userRatingCount', 0),
                price=data.get('price', 0.0),
                currency=data.get('currency', 'USD'),
                icon_url=data.get('artworkUrl512', data.get('artworkUrl100', '')),
                screenshots=screenshots,
                version=data.get('version', ''),
                release_date=data.get('releaseDate', ''),
                bundle_id=data.get('bundleId', '')
            )

            print(f"[AppleAppStoreMiner] App: {app.name} ({app.rating}⭐, {app.ratings_count:,} ratings)")
            return app

        except Exception as e:
            print(f"[AppleAppStoreMiner] Error fetching app: {e}")
            return None

    def get_reviews(
        self,
        app_id: str,
        count: int = 100
    ) -> List[AppleAppStoreReview]:
        """
        Get reviews for an app.

        Args:
            app_id: Apple App Store app ID
            count: Number of reviews to fetch (default: 100)

        Returns:
            List of AppleAppStoreReview objects
        """
        print(f"[AppleAppStoreMiner] Fetching reviews for app: {app_id}")
        print(f"[AppleAppStoreMiner] Count: {count}")

        try:
            # Initialize AppStoreEntry for this app
            app_entry = AppStoreEntry(
                app_id=int(app_id),
                country=self.country
            )

            # Fetch reviews
            reviews = []
            for review_data in app_entry.reviews():
                review = self._parse_review(review_data)
                reviews.append(review)

                # Stop if we've reached the requested count
                if len(reviews) >= count:
                    break

            print(f"[AppleAppStoreMiner] Fetched {len(reviews)} reviews")

            # Count high-intent reviews
            high_intent_count = sum(1 for r in reviews if r.is_high_intent)
            if high_intent_count > 0:
                print(f"[AppleAppStoreMiner] High-intent reviews: {high_intent_count}")

            return reviews

        except Exception as e:
            print(f"[AppleAppStoreMiner] Error fetching reviews: {e}")
            return []

    def _parse_review(self, review) -> AppleAppStoreReview:
        """Parse review data from app-store-web-scraper"""
        # app-store-web-scraper returns AppReview objects with attributes
        text = review.content if hasattr(review, 'content') else ''
        title = review.title if hasattr(review, 'title') else ''

        # Check for high intent (feature requests, complaints)
        is_high_intent = self._is_high_intent(text + ' ' + title)

        # Detect sentiment
        rating = review.rating if hasattr(review, 'rating') else 3
        sentiment = self._detect_sentiment(text + ' ' + title, rating)

        # Parse date
        review_date = review.date if hasattr(review, 'date') else datetime.now()
        if isinstance(review_date, datetime):
            review_date = review_date.isoformat()
        else:
            review_date = str(review_date)

        # Get review ID
        review_id = str(review.id) if hasattr(review, 'id') else f"unknown_{review_date}"

        # Get username
        username = review.user_name if hasattr(review, 'user_name') else 'Anonymous'

        return AppleAppStoreReview(
            review_id=review_id,
            username=username,
            rating=rating,
            text=text,
            title=title,
            date=review_date,
            is_edited=False,  # app-store-web-scraper doesn't provide this
            is_high_intent=is_high_intent,
            sentiment=sentiment
        )

    def _is_high_intent(self, text: str) -> bool:
        """Check if review contains high-intent signals (feature requests, etc.)"""
        text_lower = text.lower()
        for pattern in self.HIGH_INTENT_PATTERNS:
            if re.search(pattern, text_lower):
                return True
        return False

    def _detect_sentiment(self, text: str, rating: int) -> str:
        """
        Detect sentiment from review text and rating.

        Returns: "positive", "negative", or "neutral"
        """
        # Simple keyword-based sentiment
        positive_words = ['great', 'awesome', 'love', 'best', 'excellent', 'amazing', 'perfect', 'fantastic']
        negative_words = ['bad', 'terrible', 'hate', 'worst', 'awful', 'sucks', 'broken', 'issue', 'bug', 'crash']

        text_lower = text.lower()

        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)

        # Use rating as primary signal
        if rating >= 4:
            return "positive"
        elif rating <= 2:
            return "negative"
        else:
            # For 3-star reviews, use keywords
            if pos_count > neg_count:
                return "positive"
            elif neg_count > pos_count:
                return "negative"
            else:
                return "neutral"


# Convenience functions
def search_apple_app_store(query: str, limit: int = 50) -> List[dict]:
    """
    Quick search function.

    Usage:
        apps = search_apple_app_store("invoicing app", limit=20)
    """
    miner = AppleAppStoreMiner()
    return miner.search(query, limit=limit)


def get_app_reviews(app_id: str, count: int = 100) -> List[dict]:
    """
    Quick review fetch function.

    Usage:
        reviews = get_app_reviews("375380948", count=50)
    """
    miner = AppleAppStoreMiner()
    reviews = miner.get_reviews(app_id, count=count)
    return [r.to_dict() for r in reviews]


if __name__ == "__main__":
    # Test the miner
    import sys
    import json

    print(f"\n{'='*60}")
    print(f"Testing Apple App Store Miner")
    print(f"{'='*60}\n")

    miner = AppleAppStoreMiner()

    # Search for apps
    print("Searching for 'freshbooks'...")
    search_results = miner.search("freshbooks", limit=3)

    if search_results:
        first_app = search_results[0]
        app_id = first_app['appId']

        print(f"\n📱 Testing with first result:")
        print(f"  ID: {app_id}")
        print(f"  Name: {first_app['title']}")

        # Get app details
        app = miner.get_app_details(app_id)

        if app:
            print(f"\n📱 App Details:")
            print(f"  Title: {app.name}")
            print(f"  Developer: {app.developer}")
            print(f"  Rating: {app.rating}⭐ ({app.ratings_count:,} ratings)")
            print(f"  Category: {app.category}")
            print(f"  Price: ${app.price} ({app.currency})")
            print(f"  Version: {app.version}")

            # Get reviews
            print(f"\n📝 Fetching reviews...")
            reviews = miner.get_reviews(app_id, count=20)

            print(f"\n{'='*60}")
            print(f"Recent Reviews:")
            print(f"{'='*60}\n")

            for i, review in enumerate(reviews[:5], 1):
                print(f"{i}. {'⭐' * review.rating}")
                print(f"   User: {review.username}")
                print(f"   Date: {review.date[:10] if len(review.date) >= 10 else review.date}")
                print(f"   High-Intent: {'✅' if review.is_high_intent else '❌'}")
                print(f"   Sentiment: {review.sentiment}")
                print(f"   Title: {review.title}")
                print(f"   Text: {review.text[:150]}...")
                print()

            # Save to JSON
            output_file = f"apple_app_store_{app_id}_reviews.json"
            with open(output_file, "w") as f:
                json.dump([r.to_dict() for r in reviews], f, indent=2)

            print(f"✅ Saved {len(reviews)} reviews to {output_file}")
            print()
