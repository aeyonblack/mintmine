"""
Shopify App Store review scraper.
Simple and creative approach to collecting app reviews.
"""

import json
import re
from datetime import datetime
from typing import List, Optional
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup


class ShopifyReview:
    """Simple review data structure"""
    def __init__(
        self,
        rating: int,
        text: str,
        author: str,
        date: str,
        helpful_count: int = 0
    ):
        self.rating = rating
        self.text = text
        self.author = author
        self.date = date
        self.helpful_count = helpful_count
        self.scraped_at = datetime.utcnow().isoformat()

    def to_dict(self):
        return {
            "rating": self.rating,
            "text": self.text,
            "author": self.author,
            "date": self.date,
            "helpful_count": self.helpful_count,
            "scraped_at": self.scraped_at
        }


class ShopifyAppScraper:
    """
    Scrapes reviews from Shopify App Store.

    Example URLs:
    - https://apps.shopify.com/judge-me
    - https://apps.shopify.com/privy
    """

    BASE_URL = "https://apps.shopify.com"

    def __init__(self):
        self.client = httpx.Client(
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            },
            follow_redirects=True,
            timeout=30.0
        )

    def extract_app_slug(self, url_or_slug: str) -> str:
        """
        Extract app slug from URL or return slug as-is.

        Examples:
        - "https://apps.shopify.com/judge-me" -> "judge-me"
        - "judge-me" -> "judge-me"
        """
        if url_or_slug.startswith("http"):
            parsed = urlparse(url_or_slug)
            return parsed.path.strip("/")
        return url_or_slug.strip("/")

    def get_app_url(self, slug: str) -> str:
        """Build full app URL from slug"""
        return f"{self.BASE_URL}/{slug}"

    def scrape_app_page(self, url_or_slug: str) -> dict:
        """
        Scrape basic app info and reviews from app page.

        Returns:
        {
            "app_name": str,
            "app_slug": str,
            "app_url": str,
            "rating": float,
            "review_count": int,
            "reviews": List[ShopifyReview]
        }
        """
        slug = self.extract_app_slug(url_or_slug)
        app_url = self.get_app_url(slug)

        print(f"[Scraper] Fetching: {app_url}")

        response = self.client.get(app_url)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Extract app name
        app_name = self._extract_app_name(soup)

        # Extract rating and count
        rating, review_count = self._extract_rating_info(soup)

        # Extract reviews
        reviews = self._extract_reviews(soup)

        return {
            "app_name": app_name,
            "app_slug": slug,
            "app_url": app_url,
            "rating": rating,
            "review_count": review_count,
            "reviews": [r.to_dict() for r in reviews],
            "scraped_at": datetime.utcnow().isoformat()
        }

    def _extract_app_name(self, soup: BeautifulSoup) -> str:
        """Extract app name from page"""
        # Try h1 first
        h1 = soup.find("h1")
        if h1:
            return h1.get_text(strip=True)

        # Try title tag
        title = soup.find("title")
        if title:
            text = title.get_text(strip=True)
            # Remove " - Shopify App Store" suffix
            return text.split(" - ")[0]

        return "Unknown App"

    def _extract_rating_info(self, soup: BeautifulSoup) -> tuple[float, int]:
        """
        Extract overall rating and review count.

        Returns: (rating, review_count)
        """
        # Look for rating text like "4.9 out of 5 stars"
        rating_elem = soup.find(string=re.compile(r"\d+\.\d+ out of 5 stars"))
        rating = 0.0
        if rating_elem:
            match = re.search(r"(\d+\.\d+) out of 5 stars", rating_elem)
            if match:
                rating = float(match.group(1))

        # Look for review count like "1,234 reviews"
        count_elem = soup.find(string=re.compile(r"\d+[,\d]* reviews?"))
        count = 0
        if count_elem:
            match = re.search(r"([\d,]+) reviews?", count_elem)
            if match:
                count_str = match.group(1).replace(",", "")
                count = int(count_str)

        return rating, count

    def _extract_reviews(self, soup: BeautifulSoup) -> List[ShopifyReview]:
        """
        Extract individual reviews from page.

        Note: This is a simplified version. Shopify reviews might be:
        - Loaded via JavaScript
        - Paginated
        - Behind an API

        For now, we'll extract what we can from the HTML.
        """
        reviews = []

        # Look for review containers
        # Shopify uses various class names, try common patterns
        review_containers = soup.find_all(
            "div",
            class_=re.compile(r"review|Review", re.I)
        )

        for container in review_containers:
            review = self._parse_review_container(container)
            if review:
                reviews.append(review)

        # If no reviews found in HTML, they're likely loaded via JS
        if not reviews:
            print("[Scraper] No reviews found in HTML - may need API access")

        return reviews

    def _parse_review_container(self, container: BeautifulSoup) -> Optional[ShopifyReview]:
        """Parse a single review container"""
        try:
            # Extract rating (look for stars or numeric rating)
            rating = self._extract_review_rating(container)

            # Extract review text
            text = self._extract_review_text(container)

            # Extract author
            author = self._extract_review_author(container)

            # Extract date
            date = self._extract_review_date(container)

            if rating and text:
                return ShopifyReview(
                    rating=rating,
                    text=text,
                    author=author or "Anonymous",
                    date=date or "Unknown"
                )
        except Exception as e:
            print(f"[Scraper] Error parsing review: {e}")

        return None

    def _extract_review_rating(self, container: BeautifulSoup) -> Optional[int]:
        """Extract rating from review container"""
        # Look for aria-label like "5 out of 5 stars"
        rating_elem = container.find(attrs={"aria-label": re.compile(r"\d+ out of 5 stars")})
        if rating_elem:
            match = re.search(r"(\d+) out of 5 stars", rating_elem["aria-label"])
            if match:
                return int(match.group(1))

        # Look for star icons
        stars = container.find_all(class_=re.compile(r"star.*filled|filled.*star", re.I))
        if stars:
            return len(stars)

        return None

    def _extract_review_text(self, container: BeautifulSoup) -> Optional[str]:
        """Extract review text"""
        # Look for paragraph or text content
        text_elem = container.find("p")
        if text_elem:
            return text_elem.get_text(strip=True)

        # Fallback: get all text
        text = container.get_text(strip=True)
        if len(text) > 20:  # Minimum text length
            return text

        return None

    def _extract_review_author(self, container: BeautifulSoup) -> Optional[str]:
        """Extract review author"""
        # Look for author name (common patterns)
        author_elem = container.find(class_=re.compile(r"author|reviewer|name", re.I))
        if author_elem:
            return author_elem.get_text(strip=True)

        return None

    def _extract_review_date(self, container: BeautifulSoup) -> Optional[str]:
        """Extract review date"""
        # Look for time element
        time_elem = container.find("time")
        if time_elem and time_elem.get("datetime"):
            return time_elem["datetime"]

        # Look for date pattern in text
        date_elem = container.find(string=re.compile(r"\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2}"))
        if date_elem:
            return date_elem.strip()

        return None

    def save_to_json(self, data: dict, filename: str = "reviews.json"):
        """Save scraped data to JSON file"""
        with open(filename, "w") as f:
            json.dump(data, f, indent=2)
        print(f"[Scraper] Saved to {filename}")

    def close(self):
        """Close HTTP client"""
        self.client.close()


# Convenience function
def scrape_shopify_app(url_or_slug: str, save_file: Optional[str] = None) -> dict:
    """
    Scrape a Shopify app and optionally save to file.

    Usage:
        data = scrape_shopify_app("judge-me")
        data = scrape_shopify_app("https://apps.shopify.com/privy", save_file="privy.json")
    """
    scraper = ShopifyAppScraper()
    try:
        data = scraper.scrape_app_page(url_or_slug)

        if save_file:
            scraper.save_to_json(data, save_file)

        return data
    finally:
        scraper.close()


if __name__ == "__main__":
    # Test scraper
    import sys

    if len(sys.argv) > 1:
        app = sys.argv[1]
    else:
        app = "judge-me"  # Default test app

    print(f"Testing scraper with: {app}")
    data = scrape_shopify_app(app, save_file=f"{app.replace('/', '_')}_reviews.json")

    print(f"\nResults:")
    print(f"App: {data['app_name']}")
    print(f"Rating: {data['rating']} ({data['review_count']} reviews)")
    print(f"Scraped {len(data['reviews'])} reviews from HTML")
