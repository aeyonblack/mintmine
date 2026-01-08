"""
Playwright-based browser scraper for Shopify app reviews.
Handles JavaScript-rendered content.
"""

import asyncio
import re
from datetime import datetime
from typing import List, Optional
from urllib.parse import urlparse

from playwright.async_api import async_playwright, Page, Browser, TimeoutError as PlaywrightTimeout


class ShopifyBrowserScraper:
    """
    Browser-based scraper using Playwright.
    Handles JavaScript-rendered reviews that HTML scraper can't see.
    """

    BASE_URL = "https://apps.shopify.com"

    def __init__(self, headless: bool = True):
        self.headless = headless
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None

    def extract_app_slug(self, url_or_slug: str) -> str:
        """Extract app slug from URL or return slug as-is"""
        if url_or_slug.startswith("http"):
            parsed = urlparse(url_or_slug)
            return parsed.path.strip("/")
        return url_or_slug.strip("/")

    def get_app_url(self, slug: str) -> str:
        """Build full app URL from slug"""
        return f"{self.BASE_URL}/{slug}"

    async def scrape_app_page(self, url_or_slug: str) -> dict:
        """
        Scrape app page with full JavaScript rendering.

        Returns:
        {
            "app_name": str,
            "app_slug": str,
            "app_url": str,
            "rating": float,
            "review_count": int,
            "reviews": List[dict]
        }
        """
        slug = self.extract_app_slug(url_or_slug)
        app_url = self.get_app_url(slug)

        print(f"[BrowserScraper] Launching browser for: {app_url}")

        async with async_playwright() as p:
            # Launch browser
            self.browser = await p.chromium.launch(headless=self.headless)
            self.page = await self.browser.new_page()

            # Set user agent to look like a real browser
            await self.page.set_extra_http_headers({
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            })

            try:
                # Navigate to page
                print(f"[BrowserScraper] Navigating to page...")
                await self.page.goto(app_url, wait_until="domcontentloaded", timeout=60000)

                # Wait for content to load
                print(f"[BrowserScraper] Waiting for content to load...")
                await self.page.wait_for_timeout(3000)  # Give JS time to render

                # Extract data
                app_name = await self._extract_app_name()
                rating, review_count = await self._extract_rating_info()
                reviews = await self._extract_reviews()

                return {
                    "app_name": app_name,
                    "app_slug": slug,
                    "app_url": app_url,
                    "rating": rating,
                    "review_count": review_count,
                    "reviews": reviews,
                    "scraped_at": datetime.utcnow().isoformat(),
                    "method": "browser"
                }

            finally:
                await self.browser.close()

    async def _extract_app_name(self) -> str:
        """Extract app name from page"""
        try:
            # Try h1 first
            name = await self.page.locator("h1").first.text_content(timeout=5000)
            if name:
                return name.strip()
        except:
            pass

        try:
            # Try title tag
            title = await self.page.title()
            if title:
                # Remove " - Shopify App Store" suffix
                return title.split(" - ")[0].strip()
        except:
            pass

        return "Unknown App"

    async def _extract_rating_info(self) -> tuple[float, int]:
        """Extract overall rating and review count"""
        rating = 0.0
        count = 0

        try:
            # Look for rating text using various selectors
            rating_text = await self.page.locator("text=/\\d+\\.\\d+ out of 5 stars/").first.text_content(timeout=5000)
            if rating_text:
                match = re.search(r"(\d+\\.\\d+) out of 5 stars", rating_text)
                if match:
                    rating = float(match.group(1))
        except:
            print("[BrowserScraper] Could not find rating text")

        try:
            # Look for review count
            count_text = await self.page.locator("text=/\\d+[,\\d]* reviews?/i").first.text_content(timeout=5000)
            if count_text:
                match = re.search(r"([\\d,]+) reviews?", count_text, re.I)
                if match:
                    count_str = match.group(1).replace(",", "")
                    count = int(count_str)
        except:
            print("[BrowserScraper] Could not find review count")

        return rating, count

    async def _extract_reviews(self) -> List[dict]:
        """
        Extract individual reviews from page.
        Uses JavaScript evaluation to get review data directly from DOM.
        """
        print(f"[BrowserScraper] Extracting reviews...")

        try:
            # Wait for reviews section to load
            await self.page.wait_for_selector("[class*='review' i], [data-review], .review-listing", timeout=10000)
        except PlaywrightTimeout:
            print("[BrowserScraper] Reviews section not found - may not have reviews loaded")
            return []

        # Scroll to load more reviews if paginated
        await self._scroll_to_load_reviews()

        # Extract reviews using JavaScript
        reviews = await self.page.evaluate("""
            () => {
                const reviews = [];

                // Try multiple selector patterns
                const selectors = [
                    '[class*="review-item" i]',
                    '[class*="review-card" i]',
                    '[class*="review-listing" i] > div',
                    '[data-review]',
                    '.review',
                    '[class*="review" i]'
                ];

                let reviewElements = [];
                for (const selector of selectors) {
                    reviewElements = document.querySelectorAll(selector);
                    if (reviewElements.length > 0) {
                        console.log(`Found ${reviewElements.length} reviews with selector: ${selector}`);
                        break;
                    }
                }

                reviewElements.forEach((element) => {
                    try {
                        // Extract rating
                        let rating = 0;
                        const ratingElem = element.querySelector('[aria-label*="star" i], [class*="rating" i]');
                        if (ratingElem) {
                            const ariaLabel = ratingElem.getAttribute('aria-label') || '';
                            const ratingMatch = ariaLabel.match(/(\\d+) out of 5 stars/);
                            if (ratingMatch) {
                                rating = parseInt(ratingMatch[1]);
                            } else {
                                // Count filled stars
                                const stars = element.querySelectorAll('[class*="star" i][class*="fill" i], .star.filled');
                                rating = stars.length;
                            }
                        }

                        // Extract text
                        let text = '';
                        const textElem = element.querySelector('[class*="review-text" i], [class*="review-body" i], p');
                        if (textElem) {
                            text = textElem.textContent.trim();
                        } else {
                            // Fallback: get all text but filter out metadata
                            const allText = element.textContent.trim();
                            if (allText.length > 20) {
                                text = allText;
                            }
                        }

                        // Extract author
                        let author = 'Anonymous';
                        const authorElem = element.querySelector('[class*="author" i], [class*="reviewer" i], [class*="name" i]');
                        if (authorElem) {
                            author = authorElem.textContent.trim();
                        }

                        // Extract date
                        let date = 'Unknown';
                        const timeElem = element.querySelector('time');
                        if (timeElem) {
                            date = timeElem.getAttribute('datetime') || timeElem.textContent.trim();
                        } else {
                            const dateElem = element.querySelector('[class*="date" i]');
                            if (dateElem) {
                                date = dateElem.textContent.trim();
                            }
                        }

                        // Only add if we have at least rating and text
                        if (rating > 0 && text.length > 10) {
                            reviews.push({
                                rating: rating,
                                text: text,
                                author: author,
                                date: date,
                                helpful_count: 0,
                                scraped_at: new Date().toISOString()
                            });
                        }
                    } catch (err) {
                        console.error('Error parsing review:', err);
                    }
                });

                return reviews;
            }
        """)

        print(f"[BrowserScraper] Extracted {len(reviews)} reviews")
        return reviews

    async def _scroll_to_load_reviews(self):
        """Scroll page to trigger lazy-loading of reviews"""
        print("[BrowserScraper] Scrolling to load reviews...")

        try:
            # Scroll down in increments
            for _ in range(3):
                await self.page.evaluate("window.scrollBy(0, window.innerHeight)")
                await self.page.wait_for_timeout(1000)

            # Scroll back up
            await self.page.evaluate("window.scrollTo(0, 0)")
            await self.page.wait_for_timeout(500)
        except Exception as e:
            print(f"[BrowserScraper] Scroll error (non-critical): {e}")

    async def close(self):
        """Close browser if open"""
        if self.browser:
            await self.browser.close()


# Convenience function
async def scrape_shopify_app_browser(url_or_slug: str) -> dict:
    """
    Scrape a Shopify app using browser automation.

    Usage:
        data = await scrape_shopify_app_browser("privy")
    """
    scraper = ShopifyBrowserScraper(headless=True)
    try:
        return await scraper.scrape_app_page(url_or_slug)
    finally:
        await scraper.close()


if __name__ == "__main__":
    # Test scraper
    import sys

    async def test():
        if len(sys.argv) > 1:
            app = sys.argv[1]
        else:
            app = "privy"

        print(f"\n{'='*60}")
        print(f"Testing Browser Scraper with: {app}")
        print(f"{'='*60}\n")

        data = await scrape_shopify_app_browser(app)

        print(f"\n✅ Results:")
        print(f"App: {data['app_name']}")
        print(f"Rating: {data['rating']} ⭐ ({data['review_count']} total reviews)")
        print(f"Scraped {len(data['reviews'])} reviews from page")

        if data['reviews']:
            print(f"\n📝 Sample Reviews:")
            for i, review in enumerate(data['reviews'][:3], 1):
                print(f"\n  Review {i}:")
                print(f"    Rating: {review['rating']} ⭐")
                print(f"    Author: {review['author']}")
                print(f"    Date: {review['date']}")
                print(f"    Text: {review['text'][:100]}...")

        print(f"\n{'='*60}\n")

    asyncio.run(test())
