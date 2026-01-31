#!/usr/bin/env python3
"""
Test Thread Insights API

Tests the new /threads/{source}/{item_id}/insights endpoint
"""
import sys
import os
sys.path.insert(0, '/Users/tanyaradzwamasvita/source/mintmine/backend-worker')

import asyncio
import requests
import json

API_BASE = "http://localhost:8000"


def test_thread_insights():
    """Test thread insights endpoint with a real Reddit thread."""

    print("=" * 60)
    print("Testing Thread Insights API")
    print("=" * 60)

    # Test with a popular Reddit thread (r/programming)
    # Using a well-known post about programming
    print("\n1. Testing with Reddit thread...")

    # Example Reddit post ID (replace with actual ID)
    source = "reddit"
    item_id = "1abc123"  # Replace with real post ID

    url = f"{API_BASE}/threads/{source}/{item_id}/insights"
    params = {
        "max_comments": 50,
        "include_summary": True
    }

    print(f"   Requesting: {url}")
    print(f"   Params: {params}")

    try:
        response = requests.get(url, params=params, timeout=30)

        if response.status_code == 200:
            data = response.json()

            if data.get("success"):
                insights = data.get("insights", {})

                print("\n✅ Insights Generated Successfully!")
                print(f"\n📊 Sentiment Breakdown:")
                sentiment = insights.get("sentiment", {})
                print(f"   Positive: {sentiment.get('positive', 0)}")
                print(f"   Neutral:  {sentiment.get('neutral', 0)}")
                print(f"   Negative: {sentiment.get('negative', 0)}")

                print(f"\n🔑 Top Keywords:")
                keywords = insights.get("keywords", [])
                for i, kw in enumerate(keywords[:10], 1):
                    category_emoji = {
                        "pain": "🔴",
                        "feature": "✨",
                        "competitor": "🏢",
                        "general": "📊"
                    }.get(kw.get("category", "general"), "📊")

                    print(f"   {i}. {category_emoji} {kw.get('word')} "
                          f"(count: {kw.get('count')}, "
                          f"relevance: {kw.get('relevance')}%, "
                          f"category: {kw.get('category')})")

                print(f"\n📝 AI Summary:")
                summary = insights.get("ai_summary")
                if summary:
                    print(f"   {summary}")
                else:
                    print("   (No summary generated)")

                print(f"\n📈 Stats:")
                print(f"   Comment Count: {insights.get('comment_count', 0)}")
                print(f"   Fetched At: {insights.get('fetched_at', 'N/A')}")

                return True
            else:
                print(f"\n❌ API returned success=false")
                print(f"   Error: {data.get('error', 'Unknown error')}")
                return False

        else:
            print(f"\n❌ HTTP Error {response.status_code}")
            print(f"   Response: {response.text}")
            return False

    except requests.exceptions.Timeout:
        print("\n⏱️  Request timed out (insights generation can take 10-30 seconds)")
        return False
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_hackernews_thread():
    """Test with a Hacker News thread."""

    print("\n" + "=" * 60)
    print("Testing with Hacker News Thread")
    print("=" * 60)

    # Use a popular HN story (e.g., "Show HN: ...")
    source = "hackernews"
    item_id = "8863"  # Replace with actual HN story ID

    url = f"{API_BASE}/threads/{source}/{item_id}/insights"
    params = {
        "max_comments": 30,
        "include_summary": True
    }

    print(f"   Requesting: {url}")

    try:
        response = requests.get(url, params=params, timeout=30)

        if response.status_code == 200:
            data = response.json()

            if data.get("success"):
                insights = data.get("insights", {})
                print(f"\n✅ HN Insights Generated!")
                print(f"   Comments analyzed: {insights.get('comment_count', 0)}")
                print(f"   Keywords extracted: {len(insights.get('keywords', []))}")
                print(f"   Summary: {'Yes' if insights.get('ai_summary') else 'No'}")
                return True

        print(f"❌ Failed: {response.status_code}")
        return False

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    print("\n🚀 Thread Insights API Test")
    print("Make sure the backend server is running on http://localhost:8000\n")

    # Run tests
    success = test_thread_insights()

    # Optional: test HN
    # success = test_hackernews_thread() and success

    print("\n" + "=" * 60)
    if success:
        print("✅ ALL TESTS PASSED")
    else:
        print("❌ SOME TESTS FAILED")
    print("=" * 60)

    exit(0 if success else 1)
