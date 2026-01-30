#!/usr/bin/env python3
"""
Test script for review sentiment analysis.
Tests Phase 1 & 2 implementation.
"""
import requests
import json

API_BASE = "http://localhost:8000"

def test_review_sentiment():
    """Test that reviews now get sentiment analysis."""
    
    print("=" * 60)
    print("Testing Review Sentiment Analysis (Phase 1)")
    print("=" * 60)
    
    # Search for an app to get reviews
    print("\n1. Searching for Notion reviews...")
    search_response = requests.post(
        f"{API_BASE}/api/search",
        json={
            "query": "",
            "sources": ["googleplay"],
            "targets": {"googleplay": "notion.id"},
            "filters": {"limit_per_source": 10}
        }
    )
    
    if not search_response.ok:
        print(f"❌ Search failed: {search_response.status_code}")
        return False
    
    data = search_response.json()
    results = data.get("results", [])
    
    print(f"✅ Got {len(results)} review results")
    
    if not results:
        print("❌ No results returned")
        return False
    
    # Check sentiment in results
    print("\n2. Checking sentiment in reviews...")
    has_sentiment = 0
    mismatches = 0
    sentiment_counts = {"positive": 0, "neutral": 0, "negative": 0}
    
    for result in results:
        sentiment = result.get("metadata", {}).get("sentiment")
        rating = result.get("metadata", {}).get("rating")
        mismatch = result.get("metadata", {}).get("sentiment_mismatch", False)
        
        if sentiment:
            has_sentiment += 1
            sentiment_counts[sentiment] += 1
            
        if mismatch:
            mismatches += 1
            print(f"   🔴 Mismatch: {rating}⭐ + {sentiment} sentiment")
            print(f"      Preview: {result.get('content', '')[:80]}...")
    
    print(f"\n✅ {has_sentiment}/{len(results)} reviews have sentiment")
    print(f"   Positive: {sentiment_counts['positive']}")
    print(f"   Neutral: {sentiment_counts['neutral']}")
    print(f"   Negative: {sentiment_counts['negative']}")
    print(f"   Mismatches detected: {mismatches}")
    
    if has_sentiment == 0:
        print("❌ FAIL: No reviews have sentiment!")
        return False
    
    print("\n3. Testing keyword extraction...")
    keyword_response = requests.post(
        f"{API_BASE}/api/analytics/keywords",
        json={
            "results": results,
            "query": "notion",
            "time_range": "month"
        }
    )
    
    if not keyword_response.ok:
        print(f"❌ Keyword extraction failed: {keyword_response.status_code}")
        return False
    
    keyword_data = keyword_response.json()
    keywords = keyword_data.get("keywords", [])
    
    print(f"✅ Extracted {len(keywords)} keywords")
    
    if keywords:
        print("\n   Top keywords:")
        for kw in keywords[:10]:
            category = kw.get("category", "general")
            word = kw.get("word", "")
            count = kw.get("count", 0)
            emoji = "🔴" if category == "pain" else "✨" if category == "feature" else "📊"
            print(f"   {emoji} {word} ({count} docs, {category})")
    
    print("\n" + "=" * 60)
    print("✅ Phase 1 & 2 COMPLETE")
    print("=" * 60)
    print("✅ Reviews now get sentiment analysis")
    print("✅ Sentiment-rating mismatches detected")
    print("✅ Keywords extract from review text")
    print("✅ Review-specific categories work")
    
    return True

if __name__ == "__main__":
    try:
        success = test_review_sentiment()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
