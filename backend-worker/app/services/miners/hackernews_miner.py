"""
Hacker News miner.
Extract stories, comments, and discussions from Hacker News.
Uses both the official Firebase API and Algolia Search API.
"""

import re
from datetime import datetime
from typing import List, Optional, Literal
from dataclasses import dataclass

import httpx


# API Endpoints
FIREBASE_API_BASE = "https://hacker-news.firebaseio.com/v0"
ALGOLIA_API_BASE = "https://hn.algolia.com/api/v1"


@dataclass
class HackerNewsComment:
    """Hacker News comment data"""
    comment_id: int
    author: str
    text: str
    time: int
    parent_id: int
    story_id: int
    is_high_intent: bool = False
    sentiment: Optional[str] = None

    def to_dict(self):
        return {
            "comment_id": self.comment_id,
            "author": self.author,
            "text": self.text,
            "time": self.time,
            "parent_id": self.parent_id,
            "story_id": self.story_id,
            "is_high_intent": self.is_high_intent,
            "sentiment": self.sentiment
        }


@dataclass
class HackerNewsStory:
    """Hacker News story data"""
    story_id: int
    title: str
    url: Optional[str]
    text: Optional[str]
    author: str
    score: int
    time: int
    descendants: int  # comment count
    type: str  # story, job, poll
    kids: List[int]  # comment IDs

    def to_dict(self):
        return {
            "story_id": self.story_id,
            "title": self.title,
            "url": self.url,
            "text": self.text,
            "author": self.author,
            "score": self.score,
            "time": self.time,
            "descendants": self.descendants,
            "type": self.type,
            "kids": self.kids
        }


class HackerNewsMiner:
    """
    Hacker News miner.
    Extract stories, comments, and discussions using official APIs.
    """

    # High-intent keywords (same pattern as other miners)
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
        r'\balternative to\b',
        r'\bbetter than\b',
    ]

    def __init__(self):
        """Initialize Hacker News miner."""
        self.client = httpx.Client(timeout=30.0)
        print("[HackerNewsMiner] Initialized")

    def search_stories(
        self,
        query: str,
        tags: Optional[List[str]] = None,
        sort_by_date: bool = False,
        page: int = 0,
        hits_per_page: int = 100,  # Increased from 20 to 100
        created_after_timestamp: Optional[int] = None
    ) -> dict:
        """
        Search for stories on Hacker News using Algolia API.

        Args:
            query: Search query string
            tags: Filter by tags (e.g., ["story", "show_hn", "ask_hn"])
            sort_by_date: Sort by date instead of relevance
            page: Page number (0-indexed)
            hits_per_page: Results per page (max 1000)
            created_after_timestamp: Unix timestamp - only return results created after this time

        Returns:
            Dictionary with search results
        """
        print(f"[HackerNewsMiner] Searching for: '{query}'")

        endpoint = "search_by_date" if sort_by_date else "search"
        url = f"{ALGOLIA_API_BASE}/{endpoint}"

        params = {
            "query": query,
            "page": page,
            "hitsPerPage": hits_per_page
        }

        if tags:
            params["tags"] = ",".join(tags)
        
        # Add date filtering via numericFilters
        if created_after_timestamp:
            params["numericFilters"] = f"created_at_i>{created_after_timestamp}"
            print(f"[HackerNewsMiner] Filtering: created_at_i > {created_after_timestamp}")

        try:
            response = self.client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            print(f"[HackerNewsMiner] Found {data.get('nbHits', 0)} total results")
            print(f"[HackerNewsMiner] Returning {len(data.get('hits', []))} results on page {page}")

            return data

        except Exception as e:
            print(f"[HackerNewsMiner] Search error: {e}")
            return {"hits": [], "nbHits": 0, "page": 0, "nbPages": 0}

    def search_paginated(
        self,
        query: str,
        tags: Optional[List[str]] = None,
        sort_by_date: bool = False,
        pages: int = 1,
        hits_per_page: int = 100,
        created_after_timestamp: Optional[int] = None
    ) -> List[dict]:
        """
        Search HackerNews with pagination support.
        
        Fetches multiple pages of results using Algolia's page parameter.
        
        Args:
            query: Search query string
            tags: Filter by tags
            sort_by_date: Sort by date instead of relevance
            pages: Number of pages to fetch
            hits_per_page: Results per page (max 1000)
            created_after_timestamp: Unix timestamp filter
            
        Returns:
            List of all hits from all pages
        """
        print(f"[HackerNewsMiner] Paginated search for: '{query}'")
        print(f"[HackerNewsMiner] Pages: {pages}, hits_per_page: {hits_per_page}")
        
        endpoint = "search_by_date" if sort_by_date else "search"
        url = f"{ALGOLIA_API_BASE}/{endpoint}"
        
        all_hits = []
        
        for page_num in range(pages):
            params = {
                "query": query,
                "page": page_num,
                "hitsPerPage": hits_per_page
            }
            
            if tags:
                params["tags"] = ",".join(tags)
            
            if created_after_timestamp:
                params["numericFilters"] = f"created_at_i>{created_after_timestamp}"
            
            try:
                response = self.client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                page_hits = data.get("hits", [])
                all_hits.extend(page_hits)
                
                print(f"[HackerNewsMiner] Page {page_num + 1}/{pages}: {len(page_hits)} hits (total: {len(all_hits)})")
                
                # Stop if no more results
                if not page_hits or page_num >= data.get("nbPages", 0) - 1:
                    print(f"[HackerNewsMiner] No more results, stopped at page {page_num + 1}")
                    break
                    
            except Exception as e:
                print(f"[HackerNewsMiner] Page {page_num + 1} failed: {e}")
                break
        
        print(f"[HackerNewsMiner] Paginated search complete: {len(all_hits)} total hits")
        return all_hits


    def get_story(self, story_id: int) -> Optional[HackerNewsStory]:
        """
        Get a specific story by ID using Firebase API.

        Args:
            story_id: Hacker News item ID

        Returns:
            HackerNewsStory object or None if not found
        """
        print(f"[HackerNewsMiner] Fetching story: {story_id}")

        try:
            url = f"{FIREBASE_API_BASE}/item/{story_id}.json"
            response = self.client.get(url)
            response.raise_for_status()
            data = response.json()

            if not data or data.get("type") not in ["story", "job", "poll"]:
                return None

            story = HackerNewsStory(
                story_id=data.get("id", story_id),
                title=data.get("title", ""),
                url=data.get("url"),
                text=data.get("text"),
                author=data.get("by", "unknown"),
                score=data.get("score", 0),
                time=data.get("time", 0),
                descendants=data.get("descendants", 0),
                type=data.get("type", "story"),
                kids=data.get("kids", [])
            )

            print(f"[HackerNewsMiner] Story: {story.title} ({story.score} points, {story.descendants} comments)")
            return story

        except Exception as e:
            print(f"[HackerNewsMiner] Error fetching story: {e}")
            return None

    def get_comments(
        self,
        story_id: int,
        limit: Optional[int] = None,
        depth: int = 2
    ) -> List[HackerNewsComment]:
        """
        Get comments for a story.

        Args:
            story_id: Story ID to fetch comments for
            limit: Maximum number of comments to return (None = all)
            depth: How deep to traverse comment tree (1 = top-level only, 2 = replies to top-level, etc.)

        Returns:
            List of HackerNewsComment objects
        """
        print(f"[HackerNewsMiner] Fetching comments for story: {story_id}")

        # First get the story to get comment IDs
        story = self.get_story(story_id)
        if not story or not story.kids:
            print("[HackerNewsMiner] No comments found")
            return []

        comments = []
        self._fetch_comments_recursive(story.kids, story_id, comments, limit, depth, current_depth=1)

        print(f"[HackerNewsMiner] Fetched {len(comments)} comments")

        # Count high-intent comments
        high_intent_count = sum(1 for c in comments if c.is_high_intent)
        if high_intent_count > 0:
            print(f"[HackerNewsMiner] High-intent comments: {high_intent_count}")

        return comments

    def _fetch_comments_recursive(
        self,
        comment_ids: List[int],
        story_id: int,
        comments: List[HackerNewsComment],
        limit: Optional[int],
        max_depth: int,
        current_depth: int
    ):
        """Recursively fetch comments and their children."""
        if limit and len(comments) >= limit:
            return

        if current_depth > max_depth:
            return

        for comment_id in comment_ids:
            if limit and len(comments) >= limit:
                break

            try:
                url = f"{FIREBASE_API_BASE}/item/{comment_id}.json"
                response = self.client.get(url)
                response.raise_for_status()
                data = response.json()

                if not data or data.get("type") != "comment":
                    continue

                # Skip deleted/dead comments
                if data.get("deleted") or data.get("dead"):
                    continue

                text = data.get("text", "")
                if not text:
                    continue

                # Parse comment
                comment = self._parse_comment(data, story_id)
                comments.append(comment)

                # Recursively fetch child comments
                kids = data.get("kids", [])
                if kids and current_depth < max_depth:
                    self._fetch_comments_recursive(
                        kids, story_id, comments, limit, max_depth, current_depth + 1
                    )

            except Exception as e:
                print(f"[HackerNewsMiner] Error fetching comment {comment_id}: {e}")
                continue

    def _parse_comment(self, data: dict, story_id: int) -> HackerNewsComment:
        """Parse comment data from Firebase API."""
        text = data.get("text", "")

        # Remove HTML tags for analysis
        text_clean = re.sub(r'<[^>]+>', '', text)

        # Check for high intent
        is_high_intent = self._is_high_intent(text_clean)

        # Detect sentiment
        sentiment = self._detect_sentiment(text_clean)

        return HackerNewsComment(
            comment_id=data.get("id", 0),
            author=data.get("by", "unknown"),
            text=text,
            time=data.get("time", 0),
            parent_id=data.get("parent", 0),
            story_id=story_id,
            is_high_intent=is_high_intent,
            sentiment=sentiment
        )

    def get_top_stories(self, limit: int = 50) -> List[int]:
        """
        Get IDs of current top stories.

        Args:
            limit: Number of story IDs to return

        Returns:
            List of story IDs
        """
        try:
            url = f"{FIREBASE_API_BASE}/topstories.json"
            response = self.client.get(url)
            response.raise_for_status()
            story_ids = response.json()
            return story_ids[:limit]
        except Exception as e:
            print(f"[HackerNewsMiner] Error fetching top stories: {e}")
            return []

    def get_new_stories(self, limit: int = 50) -> List[int]:
        """
        Get IDs of newest stories.

        Args:
            limit: Number of story IDs to return

        Returns:
            List of story IDs
        """
        try:
            url = f"{FIREBASE_API_BASE}/newstories.json"
            response = self.client.get(url)
            response.raise_for_status()
            story_ids = response.json()
            return story_ids[:limit]
        except Exception as e:
            print(f"[HackerNewsMiner] Error fetching new stories: {e}")
            return []

    def get_best_stories(self, limit: int = 50) -> List[int]:
        """
        Get IDs of best stories.

        Args:
            limit: Number of story IDs to return

        Returns:
            List of story IDs
        """
        try:
            url = f"{FIREBASE_API_BASE}/beststories.json"
            response = self.client.get(url)
            response.raise_for_status()
            story_ids = response.json()
            return story_ids[:limit]
        except Exception as e:
            print(f"[HackerNewsMiner] Error fetching best stories: {e}")
            return []

    def _is_high_intent(self, text: str) -> bool:
        """Check if text contains high-intent signals."""
        text_lower = text.lower()
        for pattern in self.HIGH_INTENT_PATTERNS:
            if re.search(pattern, text_lower):
                return True
        return False

    def _detect_sentiment(self, text: str) -> str:
        """
        Detect sentiment from text.

        Returns: "positive", "negative", or "neutral"
        """
        positive_words = ['great', 'awesome', 'love', 'best', 'excellent', 'amazing', 'perfect', 'fantastic', 'thanks', 'helpful']
        negative_words = ['bad', 'terrible', 'hate', 'worst', 'awful', 'sucks', 'broken', 'issue', 'problem', 'disappointed']

        text_lower = text.lower()

        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)

        if pos_count > neg_count:
            return "positive"
        elif neg_count > pos_count:
            return "negative"
        else:
            return "neutral"

    def close(self):
        """Close HTTP client."""
        self.client.close()


# Convenience functions
def search_hackernews(query: str, limit: int = 20) -> List[dict]:
    """
    Quick search function.

    Usage:
        stories = search_hackernews("machine learning", limit=10)
    """
    miner = HackerNewsMiner()
    result = miner.search_stories(query, hits_per_page=limit)
    miner.close()
    return result.get("hits", [])


def get_story_with_comments(story_id: int, comment_limit: int = 50) -> dict:
    """
    Quick function to get story with comments.

    Usage:
        data = get_story_with_comments(8863, comment_limit=20)
    """
    miner = HackerNewsMiner()
    story = miner.get_story(story_id)
    comments = miner.get_comments(story_id, limit=comment_limit)
    miner.close()

    return {
        "story": story.to_dict() if story else None,
        "comments": [c.to_dict() for c in comments]
    }


if __name__ == "__main__":
    # Test the miner
    import json

    print(f"\n{'='*60}")
    print(f"Testing Hacker News Miner")
    print(f"{'='*60}\n")

    miner = HackerNewsMiner()

    # Test 1: Search for stories
    print("Test 1: Search for 'YC startup'...")
    results = miner.search_stories("YC startup", hits_per_page=5)

    if results.get("hits"):
        print(f"\n📰 Top Search Results:")
        for i, hit in enumerate(results["hits"][:3], 1):
            print(f"\n{i}. {hit.get('title', 'No title')}")
            print(f"   Points: {hit.get('points', 0)} | Comments: {hit.get('num_comments', 0)}")
            print(f"   URL: {hit.get('url', 'No URL')}")
            print(f"   Author: {hit.get('author', 'unknown')}")

    # Test 2: Get a specific story with comments
    if results.get("hits"):
        first_story_id = results["hits"][0].get("objectID")
        print(f"\n\nTest 2: Fetching story {first_story_id} with comments...")

        story = miner.get_story(int(first_story_id))
        if story:
            print(f"\n📱 Story Details:")
            print(f"  Title: {story.title}")
            print(f"  Author: {story.author}")
            print(f"  Score: {story.score} points")
            print(f"  Comments: {story.descendants}")
            print(f"  URL: {story.url or 'Text post'}")

            # Get comments
            print(f"\n💬 Fetching comments...")
            comments = miner.get_comments(int(first_story_id), limit=10, depth=2)

            if comments:
                print(f"\n{'='*60}")
                print(f"Sample Comments:")
                print(f"{'='*60}\n")

                for i, comment in enumerate(comments[:5], 1):
                    # Clean text for display
                    text_clean = re.sub(r'<[^>]+>', '', comment.text)
                    print(f"{i}. By: {comment.author}")
                    print(f"   High-Intent: {'✅' if comment.is_high_intent else '❌'}")
                    print(f"   Sentiment: {comment.sentiment}")
                    print(f"   Text: {text_clean[:200]}...")
                    print()

                # Save to JSON
                output = {
                    "story": story.to_dict(),
                    "comments": [c.to_dict() for c in comments]
                }
                output_file = f"hackernews_{first_story_id}_data.json"
                with open(output_file, "w") as f:
                    json.dump(output, f, indent=2)

                print(f"✅ Saved story and {len(comments)} comments to {output_file}")

    # Test 3: Get top stories
    print(f"\n\nTest 3: Get top 5 story IDs...")
    top_ids = miner.get_top_stories(limit=5)
    print(f"Top story IDs: {top_ids}")

    miner.close()
    print()
