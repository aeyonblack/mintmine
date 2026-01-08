#!/usr/bin/env python3
"""
Find real Shopify apps to test with.
"""

import httpx

def check_app_exists(slug: str) -> bool:
    """Check if an app exists"""
    url = f"https://apps.shopify.com/{slug}"
    try:
        response = httpx.get(url, follow_redirects=True, timeout=10)
        exists = response.status_code == 200 and "Oh no!" not in response.text
        status = "✅" if exists else "❌"
        print(f"{status} {slug:40} - {response.status_code}")
        return exists
    except Exception as e:
        print(f"❌ {slug:40} - Error: {e}")
        return False

if __name__ == "__main__":
    # Test various popular Shopify app names
    test_apps = [
        # Email & Marketing
        "klaviyo",
        "mailchimp",
        "omnisend",
        "privy",

        # Reviews
        "loox-photo-reviews",
        "judge-me",
        "yotpo-product-reviews-photos",

        # Loyalty & Rewards
        "smile-io",
        "swell",

        # Customer Support
        "tidio-live-chat",
        "gorgias",

        # Upsells & Recommendations
        "frequently-bought-together",
        "also-bought",

        # Inventory & Shipping
        "shipstation",
        "aftership-tracking",

        # Popular ones from docs
        "product-reviews",
        "subscription",
    ]

    print("\n" + "="*60)
    print("Checking which apps exist on Shopify App Store...")
    print("="*60 + "\n")

    valid_apps = []
    for app in test_apps:
        if check_app_exists(app):
            valid_apps.append(app)

    print("\n" + "="*60)
    print(f"Found {len(valid_apps)} valid apps:")
    print("="*60)
    for app in valid_apps:
        print(f"  - {app}")
    print()
