"""
Chrome Web Store miner.
Extract extension details and reviews from Chrome Web Store.
"""

import re
import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from urllib.parse import quote

import httpx
from bs4 import BeautifulSoup


@dataclass
class ChromeWebStoreReview:
    """Chrome Web Store review data"""
    review_id: str
    username: str
    rating: int
    text: str
    date: str
    helpful_count: int = 0
    is_high_intent: bool = False
    sentiment: Optional[str] = None

    def to_dict(self):
        return {
            "review_id": self.review_id,
            "username": self.username,
            "rating": self.rating,
            "text": self.text,
            "date": self.date,
            "helpful_count": self.helpful_count,
            "is_high_intent": self.is_high_intent,
            "sentiment": self.sentiment
        }


@dataclass
class ChromeWebStoreExtension:
    """Chrome Web Store extension data"""
    extension_id: str
    name: str
    description: str
    developer: str
    developer_email: Optional[str]
    developer_website: Optional[str]
    category: str
    rating: float
    rating_count: int
    user_count: str
    price: str
    icon_url: str
    screenshots: List[str]
    version: str
    last_updated: str
    size: Optional[str]
    permissions: List[str]
    featured: bool = False

    def to_dict(self):
        return {
            "extension_id": self.extension_id,
            "name": self.name,
            "description": self.description,
            "developer": self.developer,
            "developer_email": self.developer_email,
            "developer_website": self.developer_website,
            "category": self.category,
            "rating": self.rating,
            "rating_count": self.rating_count,
            "user_count": self.user_count,
            "price": self.price,
            "icon_url": self.icon_url,
            "screenshots": self.screenshots,
            "version": self.version,
            "last_updated": self.last_updated,
            "size": self.size,
            "permissions": self.permissions,
            "featured": self.featured
        }


class ChromeWebStoreMiner:
    """
    Chrome Web Store miner.
    Extract extension details and reviews without authentication.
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
        r'\bdoesn\'t work\b',
        r'\bnot working\b',
        r'\bbroken\b',
    ]

    def __init__(self):
        """Initialize Chrome Web Store miner."""
        self.client = httpx.Client(
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
            },
            timeout=30.0,
            follow_redirects=True
        )
        self.base_url = "https://chromewebstore.google.com"
        print(f"[ChromeWebStoreMiner] Initialized")

    def search(self, query: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Search for extensions on Chrome Web Store.

        Args:
            query: Search query (e.g., "CRM extension")
            limit: Max results to return (default: 50)

        Returns:
            List of extension dicts with basic info
        """
        print(f"[ChromeWebStoreMiner] Searching for: '{query}'")

        try:
            # Chrome Web Store search URL
            search_url = f"{self.base_url}/search/{quote(query)}"

            response = self.client.get(search_url)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # Parse search results - look for links with class q6LNgd
            results = []
            extension_links = soup.select('a.q6LNgd[href*="/detail/"]')

            print(f"[ChromeWebStoreMiner] Found {len(extension_links)} extension links")

            for link in extension_links[:limit * 2]:  # Get more initially
                try:
                    # Extract extension ID from URL
                    href = link.get('href', '')
                    # Pattern: ./detail/extension-name/extensionid
                    extension_id_match = re.search(r'/detail/[^/]+/([a-z]+)', href)
                    if not extension_id_match:
                        continue

                    extension_id = extension_id_match.group(1)

                    # Get title from nearby p.GzKZcb element (sibling or parent structure)
                    parent = link.parent
                    title_elem = parent.select_one('p.GzKZcb') if parent else None
                    title = title_elem.text.strip() if title_elem else "Unknown"

                    results.append({
                        'extensionId': extension_id,
                        'title': title,
                        'developer': 'Unknown',
                        'icon': '',
                        'rating': 0.0,
                        'ratingCount': 0,
                        'userCount': 'Unknown',
                        'price': 'Free',
                        'featured': False
                    })

                    if len(results) >= limit:
                        break

                except Exception as e:
                    print(f"[ChromeWebStoreMiner] Error parsing search result: {e}")
                    continue

            # Fetch details for each extension
            detailed_results = []
            for result in results[:limit]:
                try:
                    details = self.get_extension_details(result['extensionId'])
                    if details:
                        detailed_results.append({
                            'extensionId': details.extension_id,
                            'title': details.name,
                            'developer': details.developer,
                            'icon': details.icon_url,
                            'rating': details.rating,
                            'ratingCount': details.rating_count,
                            'userCount': details.user_count,
                            'price': details.price,
                            'featured': details.featured
                        })
                except Exception as e:
                    print(f"[ChromeWebStoreMiner] Error fetching details for {result['extensionId']}: {e}")
                    continue

            print(f"[ChromeWebStoreMiner] Found {len(detailed_results)} extensions with details")
            return detailed_results

        except Exception as e:
            print(f"[ChromeWebStoreMiner] Search error: {e}")
            import traceback
            traceback.print_exc()
            return []

    def get_extension_details(self, extension_id: str) -> Optional[ChromeWebStoreExtension]:
        """
        Get detailed information about an extension.

        Args:
            extension_id: Chrome Web Store extension ID

        Returns:
            ChromeWebStoreExtension object or None if error
        """
        print(f"[ChromeWebStoreMiner] Fetching extension details: {extension_id}")

        try:
            # Chrome Web Store detail page URL
            url = f"{self.base_url}/detail/{extension_id}"

            response = self.client.get(url)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # Extract extension name (new selector: h1.Pa2dE)
            name_elem = soup.select_one('h1.Pa2dE')
            name = name_elem.text.strip() if name_elem else "Unknown Extension"

            # Extract description (look for meta description or og:description)
            desc_elem = soup.select_one('meta[name="description"]')
            if not desc_elem:
                desc_elem = soup.select_one('meta[property="og:description"]')
            description = desc_elem.get('content', '') if desc_elem else ""

            # Extract developer (look for developer link)
            developer = "Unknown Developer"
            dev_link = soup.find('a', href=lambda x: x and '/search/' in x and 'by=' in x)
            if dev_link:
                developer = dev_link.text.strip()

            # Extract rating (new selector: span.Vq0ZA contains the rating number)
            rating = 0.0
            rating_elem = soup.select_one('span.Vq0ZA')
            if rating_elem:
                try:
                    rating = float(rating_elem.text.strip())
                except:
                    pass

            # Extract rating count (look for aria-label with pattern)
            rating_count = 0
            rating_container = soup.select_one('span.GvZmud')
            if rating_container:
                aria_label = rating_container.get('aria-label', '')
                # Extract from "Average rating X out of 5 stars. Y ratings"
                if aria_label:
                    parts = aria_label.split('.')
                    if len(parts) > 1:
                        count_text = parts[1].strip()
                        rating_match = re.search(r'([\d,]+)', count_text)
                        if rating_match:
                            rating_count = int(rating_match.group(1).replace(',', ''))

            # Extract user count (check meta or search for user count text)
            user_count = "Unknown"
            # Try to find in page text
            text_content = soup.get_text()
            user_match = re.search(r'([\d,]+\+?\s*(?:million|thousand|hundred)?\s*users?)', text_content, re.IGNORECASE)
            if user_match:
                user_count = user_match.group(1).strip()

            # Extract category
            category = "Unknown"
            # Look for breadcrumb or category links
            category_links = soup.find_all('a', href=lambda x: x and '/category/' in x)
            if category_links:
                category = category_links[-1].text.strip()

            # Extract icon URL (og:image meta tag)
            icon_url = ""
            icon_elem = soup.select_one('meta[property="og:image"]')
            if icon_elem:
                icon_url = icon_elem.get('content', '')

            # Extract version and last updated
            version = "Unknown"
            last_updated = "Unknown"
            # These are typically in specific sections, search for keywords
            if 'Version' in text_content:
                version_match = re.search(r'Version\s+([\d.]+)', text_content)
                if version_match:
                    version = version_match.group(1)

            if 'Updated' in text_content:
                updated_match = re.search(r'Updated\s+([A-Za-z]+\s+\d+,\s+\d+)', text_content)
                if updated_match:
                    last_updated = updated_match.group(1)

            # Extract size
            size = None
            size_match = re.search(r'Size\s+([\d.]+\s*[KMG]B)', text_content)
            if size_match:
                size = size_match.group(1)

            # Extract developer info
            developer_email = None
            developer_website = None

            # Look for mailto links
            email_links = soup.find_all('a', href=lambda x: x and 'mailto:' in x)
            if email_links:
                developer_email = email_links[0].get('href', '').replace('mailto:', '')

            # Look for website links
            og_url = soup.select_one('meta[property="og:url"]')
            website_links = soup.find_all('a', href=lambda x: x and x.startswith('http') and 'chromewebstore.google.com' not in x)
            if website_links:
                developer_website = website_links[0].get('href', '')

            # Extract screenshots (look for images)
            screenshots = []
            img_elements = soup.find_all('img', src=lambda x: x and ('googleusercontent.com' in x or 'gstatic.com' in x))
            for img in img_elements[:5]:  # Limit to first 5
                src = img.get('src', '')
                if src and 'icon' not in src.lower() and len(src) > 50:
                    screenshots.append(src)

            # Extract permissions (look for permission-related text)
            permissions = []
            # This is complex and may require more specific parsing

            # Price (most extensions are free)
            price = "Free"
            if 'price' in text_content.lower() or '$' in text_content:
                price_match = re.search(r'\$[\d.]+', text_content)
                if price_match:
                    price = price_match.group(0)

            extension = ChromeWebStoreExtension(
                extension_id=extension_id,
                name=name,
                description=description,
                developer=developer,
                developer_email=developer_email,
                developer_website=developer_website,
                category=category,
                rating=rating,
                rating_count=rating_count,
                user_count=user_count,
                price=price,
                icon_url=icon_url,
                screenshots=screenshots,
                version=version,
                last_updated=last_updated,
                size=size,
                permissions=permissions,
                featured=False
            )

            print(f"[ChromeWebStoreMiner] Extension: {extension.name} ({extension.rating}⭐, {extension.user_count} users)")
            return extension

        except Exception as e:
            print(f"[ChromeWebStoreMiner] Error fetching extension: {e}")
            import traceback
            traceback.print_exc()
            return None

    def get_reviews(
        self,
        extension_id: str,
        count: int = 100
    ) -> List[ChromeWebStoreReview]:
        """
        Get reviews for an extension.

        Args:
            extension_id: Chrome Web Store extension ID
            count: Number of reviews to fetch (default: 100)

        Returns:
            List of ChromeWebStoreReview objects
        """
        print(f"[ChromeWebStoreMiner] Fetching reviews for extension: {extension_id}")
        print(f"[ChromeWebStoreMiner] Count: {count}")

        try:
            # Reviews are loaded dynamically via JavaScript
            # We'll use the detail page and try to extract available reviews
            url = f"{self.base_url}/detail/{extension_id}/reviews"

            response = self.client.get(url)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            reviews = []
            review_elems = soup.select('.ba-bc-Xb-K')

            for review_elem in review_elems[:count]:
                try:
                    # Extract username
                    username_elem = review_elem.select_one('.ba-Eb-Nf')
                    username = username_elem.text.strip() if username_elem else "Anonymous"

                    # Extract rating
                    rating = 5  # Default
                    rating_elem = review_elem.select_one('.rsw-stars')
                    if rating_elem:
                        rating_match = re.search(r'(\d+)', rating_elem.get('aria-label', ''))
                        if rating_match:
                            rating = int(rating_match.group(1))

                    # Extract review text
                    text_elem = review_elem.select_one('.ba-Eb-ba')
                    text = text_elem.text.strip() if text_elem else ""

                    # Extract date
                    date_elem = review_elem.select_one('.ba-Eb-Nf')
                    date = "Unknown"
                    if date_elem:
                        date_text = date_elem.get('title', '')
                        if date_text:
                            date = date_text

                    # Extract helpful count
                    helpful_count = 0
                    helpful_elem = review_elem.select_one('.ba-Eb-H-sb')
                    if helpful_elem:
                        helpful_match = re.search(r'(\d+)', helpful_elem.text)
                        if helpful_match:
                            helpful_count = int(helpful_match.group(1))

                    # Generate review ID
                    review_id = f"{extension_id}_{username}_{date}"

                    # Check for high intent
                    is_high_intent = self._is_high_intent(text)

                    # Detect sentiment
                    sentiment = self._detect_sentiment(text, rating)

                    review = ChromeWebStoreReview(
                        review_id=review_id,
                        username=username,
                        rating=rating,
                        text=text,
                        date=date,
                        helpful_count=helpful_count,
                        is_high_intent=is_high_intent,
                        sentiment=sentiment
                    )

                    reviews.append(review)

                except Exception as e:
                    print(f"[ChromeWebStoreMiner] Error parsing review: {e}")
                    continue

            print(f"[ChromeWebStoreMiner] Fetched {len(reviews)} reviews")

            # Count high-intent reviews
            high_intent_count = sum(1 for r in reviews if r.is_high_intent)
            if high_intent_count > 0:
                print(f"[ChromeWebStoreMiner] High-intent reviews: {high_intent_count}")

            return reviews

        except Exception as e:
            print(f"[ChromeWebStoreMiner] Error fetching reviews: {e}")
            return []

    def scan_opportunities(
        self,
        query: Optional[str] = None,
        category: Optional[str] = None,
        min_users: int = 10000,
        max_rating: float = 3.5,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Scan for market opportunities (low-rated extensions with high user counts).

        Args:
            query: Search query to scan
            category: Category to scan
            min_users: Minimum user count
            max_rating: Maximum rating to consider
            limit: Max opportunities to return

        Returns:
            List of opportunity dicts
        """
        print(f"[ChromeWebStoreMiner] Scanning for opportunities...")

        # Get extensions to analyze
        if query:
            extensions = self.search(query, limit=limit * 2)
        else:
            # Default search for popular extensions
            extensions = self.search("productivity", limit=limit * 2)

        opportunities = []

        for ext_data in extensions:
            try:
                # Parse user count
                user_count_str = ext_data.get('userCount', '0')
                user_count_num = self._parse_user_count(user_count_str)

                rating = ext_data.get('rating', 0.0)

                # Check if it's an opportunity
                if user_count_num >= min_users and rating <= max_rating and rating > 0:
                    opportunity_type = "low_rating_high_users"
                    opportunity_score = (user_count_num / 100000) * (5 - rating)
                    reason = f"High user count ({user_count_str}) but low rating ({rating:.1f}⭐)"

                    opportunities.append({
                        'extension': ext_data,
                        'opportunity_score': opportunity_score,
                        'opportunity_type': opportunity_type,
                        'reason': reason,
                        'rating': rating,
                        'user_count': user_count_str,
                        'last_updated': None  # Would need to fetch from detail page
                    })

            except Exception as e:
                print(f"[ChromeWebStoreMiner] Error analyzing extension: {e}")
                continue

        # Sort by opportunity score
        opportunities.sort(key=lambda x: x['opportunity_score'], reverse=True)

        print(f"[ChromeWebStoreMiner] Found {len(opportunities[:limit])} opportunities")
        return opportunities[:limit]

    def _parse_user_count(self, user_count_str: str) -> int:
        """Parse user count string to number (e.g., '10,000+' -> 10000)"""
        try:
            # Remove non-numeric characters except digits
            cleaned = re.sub(r'[^\d]', '', user_count_str)
            if cleaned:
                return int(cleaned)
        except:
            pass
        return 0

    def _is_high_intent(self, text: str) -> bool:
        """Check if review contains high-intent signals"""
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
        positive_words = ['great', 'awesome', 'love', 'best', 'excellent', 'amazing', 'perfect', 'fantastic', 'helpful']
        negative_words = ['bad', 'terrible', 'hate', 'worst', 'awful', 'sucks', 'broken', 'issue', 'bug', 'crash', 'useless']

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
def search_chrome_web_store(query: str, limit: int = 50) -> List[Dict]:
    """
    Quick search function.

    Usage:
        extensions = search_chrome_web_store("CRM extension", limit=20)
    """
    miner = ChromeWebStoreMiner()
    return miner.search(query, limit=limit)


def get_extension_reviews(extension_id: str, count: int = 100) -> List[Dict]:
    """
    Quick review fetch function.

    Usage:
        reviews = get_extension_reviews("nmmhkkegccagdldgiimedpiccmgmieda", count=50)
    """
    miner = ChromeWebStoreMiner()
    reviews = miner.get_reviews(extension_id, count=count)
    return [r.to_dict() for r in reviews]


def scan_for_opportunities(query: str = "productivity", limit: int = 20) -> List[Dict]:
    """
    Quick opportunity scan function.

    Usage:
        opportunities = scan_for_opportunities("CRM", limit=10)
    """
    miner = ChromeWebStoreMiner()
    return miner.scan_opportunities(query=query, limit=limit)
