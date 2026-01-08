"""
Google Play Store miner.
Extract app details and reviews from Google Play Store.
"""

import re
from datetime import datetime
from typing import List, Optional, Literal
from dataclasses import dataclass

from google_play_scraper import app as get_app
from google_play_scraper import reviews as get_reviews
from google_play_scraper import search as search_apps
from google_play_scraper import Sort


@dataclass
class GooglePlayReview:
    """Google Play review data"""
    review_id: str
    username: str
    rating: int
    text: str
    date: str
    thumbs_up: int
    reply_text: Optional[str]
    reply_date: Optional[str]
    app_version: Optional[str]
    is_high_intent: bool = False
    sentiment: Optional[str] = None

    def to_dict(self):
        return {
            "review_id": self.review_id,
            "username": self.username,
            "rating": self.rating,
            "text": self.text,
            "date": self.date,
            "thumbs_up": self.thumbs_up,
            "reply_text": self.reply_text,
            "reply_date": self.reply_date,
            "app_version": self.app_version,
            "is_high_intent": self.is_high_intent,
            "sentiment": self.sentiment
        }


@dataclass
class GooglePlayApp:
    """Google Play app data"""
    app_id: str
    title: str
    description: str
    summary: str
    developer: str
    developer_email: Optional[str]
    developer_website: Optional[str]
    category: str
    rating: float
    ratings_count: int
    installs: str
    price: float
    free: bool
    version: str
    released: str
    updated: str
    icon_url: str
    screenshots: List[str]
    video_url: Optional[str]

    def to_dict(self):
        return {
            "app_id": self.app_id,
            "title": self.title,
            "description": self.description,
            "summary": self.summary,
            "developer": self.developer,
            "developer_email": self.developer_email,
            "developer_website": self.developer_website,
            "category": self.category,
            "rating": self.rating,
            "ratings_count": self.ratings_count,
            "installs": self.installs,
            "price": self.price,
            "free": self.free,
            "version": self.version,
            "released": self.released,
            "updated": self.updated,
            "icon_url": self.icon_url,
            "screenshots": self.screenshots,
            "video_url": self.video_url
        }


class GooglePlayMiner:
    """
    Google Play Store miner.
    Extract app details and reviews without authentication.
    """

    # High-intent keywords for reviews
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

    def __init__(self, country: str = 'us', language: str = 'en'):
        """
        Initialize Google Play miner.

        Args:
            country: Country code (default: 'us')
            language: Language code (default: 'en')
        """
        self.country = country
        self.language = language
        print(f"[GooglePlayMiner] Initialized for {country}/{language}")

    def search(
        self,
        query: str,
        limit: int = 50
    ) -> List[dict]:
        """
        Search for apps on Google Play.

        Args:
            query: Search query (e.g., "invoicing app")
            limit: Max results to return (default: 50)

        Returns:
            List of app dictionaries with basic info
        """
        print(f"[GooglePlayMiner] Searching for: '{query}'")

        try:
            results = search_apps(
                query,
                lang=self.language,
                country=self.country,
                n_hits=limit
            )

            print(f"[GooglePlayMiner] Found {len(results)} apps")
            return results

        except Exception as e:
            print(f"[GooglePlayMiner] Search error: {e}")
            return []

    def get_app_details(self, app_id: str) -> Optional[GooglePlayApp]:
        """
        Get detailed information about an app.

        Args:
            app_id: Google Play app ID (e.g., 'com.freshbooks.andromeda')

        Returns:
            GooglePlayApp object or None if error
        """
        print(f"[GooglePlayMiner] Fetching app details: {app_id}")

        try:
            data = get_app(
                app_id,
                lang=self.language,
                country=self.country
            )

            app = GooglePlayApp(
                app_id=data.get('appId', app_id),
                title=data.get('title', ''),
                description=data.get('description', ''),
                summary=data.get('summary', ''),
                developer=data.get('developer', ''),
                developer_email=data.get('developerEmail'),
                developer_website=data.get('developerWebsite'),
                category=data.get('genre', ''),
                rating=data.get('score', 0.0),
                ratings_count=data.get('ratings', 0),
                installs=data.get('installs', '0'),
                price=data.get('price', 0.0),
                free=data.get('free', True),
                version=data.get('version', ''),
                released=data.get('released', ''),
                updated=data.get('updated', ''),
                icon_url=data.get('icon', ''),
                screenshots=data.get('screenshots', []),
                video_url=data.get('video')
            )

            print(f"[GooglePlayMiner] App: {app.title} ({app.rating}⭐, {app.installs} installs)")
            return app

        except Exception as e:
            print(f"[GooglePlayMiner] Error fetching app: {e}")
            return None

    def get_reviews(
        self,
        app_id: str,
        sort: Literal["newest", "most_relevant", "rating"] = "newest",
        count: int = 100,
        filter_score: Optional[int] = None
    ) -> List[GooglePlayReview]:
        """
        Get reviews for an app.

        Args:
            app_id: Google Play app ID
            sort: Sort order (newest/most_relevant/rating)
            count: Number of reviews to fetch (default: 100, max: ~3000)
            filter_score: Filter by rating (1-5), None for all

        Returns:
            List of GooglePlayReview objects
        """
        print(f"[GooglePlayMiner] Fetching reviews for: {app_id}")
        print(f"[GooglePlayMiner] Sort: {sort}, Count: {count}, Filter: {filter_score or 'all'}")

        # Map sort parameter
        sort_map = {
            "newest": Sort.NEWEST,
            "most_relevant": Sort.MOST_RELEVANT,
            "rating": Sort.RATING
        }

        try:
            result, _ = get_reviews(
                app_id,
                lang=self.language,
                country=self.country,
                sort=sort_map.get(sort, Sort.NEWEST),
                count=count,
                filter_score_with=filter_score
            )

            reviews = []
            for review_data in result:
                review = self._parse_review(review_data)
                reviews.append(review)

            print(f"[GooglePlayMiner] Fetched {len(reviews)} reviews")

            # Count high-intent reviews
            high_intent_count = sum(1 for r in reviews if r.is_high_intent)
            if high_intent_count > 0:
                print(f"[GooglePlayMiner] High-intent reviews: {high_intent_count}")

            return reviews

        except Exception as e:
            print(f"[GooglePlayMiner] Error fetching reviews: {e}")
            return []

    def _parse_review(self, data: dict) -> GooglePlayReview:
        """Parse review data from google-play-scraper"""
        text = data.get('content', '')

        # Check for high intent (feature requests, complaints)
        is_high_intent = self._is_high_intent(text)

        # Detect sentiment
        sentiment = self._detect_sentiment(text, data.get('score', 3))

        # Parse dates
        review_date = data.get('at')
        if review_date:
            review_date = review_date.isoformat()
        else:
            review_date = datetime.now().isoformat()

        reply_date = data.get('replyContent') and data.get('repliedAt')
        if reply_date:
            reply_date = reply_date.isoformat()

        return GooglePlayReview(
            review_id=data.get('reviewId', ''),
            username=data.get('userName', 'Anonymous'),
            rating=data.get('score', 0),
            text=text,
            date=review_date,
            thumbs_up=data.get('thumbsUpCount', 0),
            reply_text=data.get('replyContent'),
            reply_date=reply_date,
            app_version=data.get('reviewCreatedVersion'),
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
def search_google_play(query: str, limit: int = 50) -> List[dict]:
    """
    Quick search function.

    Usage:
        apps = search_google_play("invoicing app", limit=20)
    """
    miner = GooglePlayMiner()
    return miner.search(query, limit=limit)


def get_app_reviews(app_id: str, count: int = 100, sort: str = "newest") -> List[dict]:
    """
    Quick review fetch function.

    Usage:
        reviews = get_app_reviews("com.freshbooks.andromeda", count=50)
    """
    miner = GooglePlayMiner()
    reviews = miner.get_reviews(app_id, sort=sort, count=count)
    return [r.to_dict() for r in reviews]


if __name__ == "__main__":
    # Test the miner
    import sys
    import json

    if len(sys.argv) > 1:
        app_id = sys.argv[1]
    else:
        app_id = "com.freshbooks.andromeda"  # FreshBooks

    print(f"\n{'='*60}")
    print(f"Testing Google Play Miner")
    print(f"{'='*60}\n")

    miner = GooglePlayMiner()

    # Get app details
    app = miner.get_app_details(app_id)

    if app:
        print(f"\n📱 App Details:")
        print(f"  Title: {app.title}")
        print(f"  Developer: {app.developer}")
        print(f"  Rating: {app.rating}⭐ ({app.ratings_count:,} ratings)")
        print(f"  Installs: {app.installs}")
        print(f"  Category: {app.category}")
        print(f"  Price: ${app.price} ({'Free' if app.free else 'Paid'})")
        print(f"  Version: {app.version}")

        # Get reviews
        print(f"\n📝 Fetching reviews...")
        reviews = miner.get_reviews(app_id, count=20, sort="newest")

        print(f"\n{'='*60}")
        print(f"Recent Reviews:")
        print(f"{'='*60}\n")

        for i, review in enumerate(reviews[:5], 1):
            print(f"{i}. {'⭐' * review.rating}")
            print(f"   User: {review.username}")
            print(f"   Date: {review.date[:10]}")
            print(f"   High-Intent: {'✅' if review.is_high_intent else '❌'}")
            print(f"   Sentiment: {review.sentiment}")
            print(f"   Text: {review.text[:150]}...")
            if review.reply_text:
                print(f"   → Developer Reply: {review.reply_text[:100]}...")
            print()

        # Save to JSON
        output_file = f"{app_id.replace('.', '_')}_reviews.json"
        with open(output_file, "w") as f:
            json.dump([r.to_dict() for r in reviews], f, indent=2)

        print(f"✅ Saved {len(reviews)} reviews to {output_file}")
        print()
