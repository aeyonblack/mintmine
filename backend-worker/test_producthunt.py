#!/usr/bin/env python3
"""
Test Product Hunt API directly
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, '/Users/tanyaradzwamasvita/source/mintmine/backend-worker')

from app.services.miners.producthunt_miner import ProductHuntMiner
import json

print("=" * 60)
print("Testing Product Hunt Miner")
print("=" * 60)

miner = ProductHuntMiner()

print("\nTest 1: Search for 'AI productivity'...")
try:
    posts = miner.search_posts(
        query="AI productivity",
        limit=5
    )
    
    print(f"\nFound {len(posts)} posts")
    
    if posts:
        print("\nFirst post:")
        print(json.dumps(posts[0].to_dict(), indent=2))
    else:
        print("\n⚠️  No posts found - checking API connection...")
        
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

finally:
    miner.close()

print("\n" + "=" * 60)
