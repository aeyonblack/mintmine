#!/usr/bin/env python3
"""
Inspect a Shopify app page to understand its structure.
"""

import asyncio
from playwright.async_api import async_playwright

async def inspect_app(slug: str):
    """Inspect app page and save screenshot + HTML"""
    url = f"https://apps.shopify.com/{slug}"

    print(f"\n{'='*60}")
    print(f"Inspecting: {url}")
    print(f"{'='*60}\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # Navigate
        print("Loading page...")
        await page.goto(url, wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(3000)

        # Take screenshot
        screenshot_path = f"{slug}_screenshot.png"
        await page.screenshot(path=screenshot_path, full_page=True)
        print(f"✅ Screenshot saved: {screenshot_path}")

        # Save HTML
        html_path = f"{slug}_page.html"
        html = await page.content()
        with open(html_path, "w") as f:
            f.write(html)
        print(f"✅ HTML saved: {html_path}")

        # Try to find review-related elements
        print(f"\n{'='*60}")
        print("Searching for review elements...")
        print(f"{'='*60}\n")

        # Get all elements with "review" in class
        review_count = await page.locator('[class*="review" i]').count()
        print(f"Elements with 'review' in class: {review_count}")

        # Get all elements with "rating" in class
        rating_count = await page.locator('[class*="rating" i]').count()
        print(f"Elements with 'rating' in class: {rating_count}")

        # Try to get page title and h1
        title = await page.title()
        print(f"\nPage title: {title}")

        try:
            h1 = await page.locator("h1").first.text_content(timeout=2000)
            print(f"H1: {h1}")
        except:
            print("No H1 found")

        # Look for any text containing "reviews"
        reviews_text = await page.evaluate("""
            () => {
                const elements = Array.from(document.querySelectorAll('*'));
                const matches = elements.filter(el =>
                    el.textContent && el.textContent.toLowerCase().includes('review')
                );
                return matches.slice(0, 5).map(el => ({
                    tag: el.tagName,
                    class: el.className,
                    text: el.textContent.substring(0, 100)
                }));
            }
        """)

        print(f"\nElements containing 'review':")
        for i, elem in enumerate(reviews_text, 1):
            print(f"  {i}. <{elem['tag']}> class='{elem['class'][:50]}'")
            print(f"     Text: {elem['text'][:80]}...")

        await browser.close()

        print(f"\n{'='*60}")
        print("Inspection complete!")
        print(f"{'='*60}\n")

if __name__ == "__main__":
    import sys

    app = sys.argv[1] if len(sys.argv) > 1 else "omnisend"
    asyncio.run(inspect_app(app))
