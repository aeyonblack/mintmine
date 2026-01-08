#!/usr/bin/env python3
"""
Simple test script for Shopify scraper.
"""

from app.services.shopify_scraper import scrape_shopify_app

def test_app(slug: str):
    """Test scraping an app"""
    print(f"\n{'='*60}")
    print(f"Testing: {slug}")
    print(f"{'='*60}")

    try:
        data = scrape_shopify_app(slug)

        print(f"\n✅ Success!")
        print(f"  App Name: {data['app_name']}")
        print(f"  URL: {data['app_url']}")
        print(f"  Rating: {data['rating']} ⭐")
        print(f"  Review Count: {data['review_count']}")
        print(f"  Reviews Scraped: {len(data['reviews'])}")

        if data['reviews']:
            print(f"\n  Sample Review:")
            review = data['reviews'][0]
            print(f"    Rating: {review['rating']} ⭐")
            print(f"    Author: {review['author']}")
            print(f"    Text: {review['text'][:100]}...")
        else:
            print(f"\n  ⚠️  No reviews found in HTML (likely loaded via JavaScript)")
            print(f"  Note: Shopify reviews are often loaded dynamically")
            print(f"  Next step: Use Shopify API or browser automation")

    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    import sys

    # Test with command line arg or default apps
    if len(sys.argv) > 1:
        apps = sys.argv[1:]
    else:
        apps = ["privy", "klaviyo-email-marketing-sms"]

    for app in apps:
        test_app(app)

    print(f"\n{'='*60}")
    print("Test complete!")
    print(f"{'='*60}\n")
