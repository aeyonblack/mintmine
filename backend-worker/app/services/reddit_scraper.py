"""
General-purpose Reddit scraper.
Mine conversations about anything using Reddit's API.
"""

import re
from datetime import datetime, timedelta
from typing import List, Optional, Literal
from dataclasses import dataclass

import httpx


@dataclass
class RedditPost:
    """Reddit post data"""
    id: str
    title: str
    body: str
    author: str
    subreddit: str
    score: int
    num_comments: int
    url: str
    created_utc: str
    permalink: str
    is_high_intent: bool = False
    sentiment: Optional[str] = None

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "body": self.body,
            "author": self.author,
            "subreddit": self.subreddit,
            "score": self.score,
            "num_comments": self.num_comments,
            "url": self.url,
            "created_utc": self.created_utc,
            "permalink": f"https://reddit.com{self.permalink}",
            "is_high_intent": self.is_high_intent,
            "sentiment": self.sentiment
        }


@dataclass
class RedditCommentData:
    """Reddit comment data"""
    id: str
    body: str
    author: str
    score: int
    created_utc: str
    permalink: str
    is_high_intent: bool = False

    def to_dict(self):
        return {
            "id": self.id,
            "body": self.body,
            "author": self.author,
            "score": self.score,
            "created_utc": self.created_utc,
            "permalink": f"https://reddit.com{self.permalink}",
            "is_high_intent": self.is_high_intent
        }


class RedditMiner:
    """
    General-purpose Reddit miner.
    Search and extract conversations about any topic.
    """

    # High-intent keywords (looking for/need/recommend)
    HIGH_INTENT_PATTERNS = [
        r'\blooking for\b',
        r'\bneed\b.*\btool\b',
        r'\brecommend\b',
        r'\bsuggestions?\b',
        r'\bwhat.*should i use\b',
        r'\bwhat.*do you use\b',
        r'\bbest.*for\b',
        r'\balternative to\b',
        r'\bhelp.*find\b',
        r'\banyone know\b',
        r'\bshould i get\b',
    ]

    def __init__(self):
        """
        Initialize Reddit miner using public JSON API.
        No authentication required!
        """
        self.client = httpx.Client(
            headers={
                "User-Agent": "MintMine Reddit Miner v1.0 (contact@mintmine.dev)"
            },
            timeout=30.0
        )
        self.base_url = "https://www.reddit.com"
        print("[RedditMiner] Initialized (no auth required)")

    def search(
        self,
        query: str,
        subreddit: str = "all",
        time_filter: Literal["hour", "day", "week", "month", "year", "all"] = "month",
        sort: Literal["relevance", "hot", "top", "new", "comments"] = "relevance",
        limit: int = 100,
        high_intent_only: bool = False
    ) -> List[RedditPost]:
        """
        Search Reddit for a query using public JSON API.

        Args:
            query: Search terms (e.g., "invoicing tool", "email marketing")
            subreddit: Subreddit to search (default: "all")
            time_filter: Time period to search
            sort: How to sort results
            limit: Max results to return
            high_intent_only: Only return high-intent posts

        Returns:
            List of RedditPost objects
        """
        print(f"[RedditMiner] Searching r/{subreddit} for: '{query}'")
        print(f"[RedditMiner] Filters: time={time_filter}, sort={sort}, limit={limit}")

        # Build search URL
        url = f"{self.base_url}/r/{subreddit}/search.json"

        params = {
            "q": query,
            "sort": sort,
            "t": time_filter,
            "limit": min(limit, 100),  # Reddit API max is 100
            "restrict_sr": "on"
        }

        # Fetch results
        response = self.client.get(url, params=params)
        response.raise_for_status()

        data = response.json()

        posts = []
        for child in data["data"]["children"]:
            post_data = child["data"]
            post = self._parse_json_post(post_data)

            # Filter by high intent if requested
            if high_intent_only and not post.is_high_intent:
                continue

            posts.append(post)

        print(f"[RedditMiner] Found {len(posts)} posts")
        if high_intent_only:
            high_intent_count = sum(1 for p in posts if p.is_high_intent)
            print(f"[RedditMiner] High-intent posts: {high_intent_count}")

        return posts

    def get_post_comments(
        self,
        post_id: str,
        limit: int = 50,
        high_intent_only: bool = False
    ) -> List[RedditCommentData]:
        """
        Get comments from a specific post using JSON API.

        Args:
            post_id: Reddit post ID
            limit: Max comments to return
            high_intent_only: Only return high-intent comments

        Returns:
            List of RedditCommentData objects
        """
        print(f"[RedditMiner] Fetching comments for post: {post_id}")

        # Get post details to find subreddit
        url = f"{self.base_url}/comments/{post_id}.json"

        response = self.client.get(url, params={"limit": limit})
        response.raise_for_status()

        data = response.json()

        comments = []
        # data[1] contains comments (data[0] is the post itself)
        if len(data) > 1:
            for child in data[1]["data"]["children"]:
                if child["kind"] == "t1":  # t1 = comment
                    comment_data = child["data"]
                    comment = self._parse_json_comment(comment_data)

                    # Filter by high intent if requested
                    if high_intent_only and not comment.is_high_intent:
                        continue

                    comments.append(comment)

        print(f"[RedditMiner] Found {len(comments)} comments")
        return comments

    def search_subreddit_posts(
        self,
        subreddit: str,
        sort: Literal["hot", "new", "top", "rising"] = "hot",
        time_filter: Literal["hour", "day", "week", "month", "year", "all"] = "week",
        limit: int = 50
    ) -> List[RedditPost]:
        """
        Get recent posts from a subreddit (no search query) using JSON API.

        Useful for monitoring specific communities.
        """
        print(f"[RedditMiner] Fetching {sort} posts from r/{subreddit}")

        # Build URL
        url = f"{self.base_url}/r/{subreddit}/{sort}.json"

        params = {
            "limit": min(limit, 100),
            "t": time_filter if sort == "top" else "all"
        }

        response = self.client.get(url, params=params)
        response.raise_for_status()

        data = response.json()

        posts = []
        for child in data["data"]["children"]:
            post_data = child["data"]
            posts.append(self._parse_json_post(post_data))

        print(f"[RedditMiner] Found {len(posts)} posts")
        return posts

    def _parse_json_post(self, data: dict) -> RedditPost:
        """Parse JSON post data into RedditPost"""
        # Check for high intent
        text = f"{data.get('title', '')} {data.get('selftext', '')}".lower()
        is_high_intent = self._is_high_intent(text)

        # Basic sentiment
        sentiment = self._detect_sentiment(text)

        return RedditPost(
            id=data.get("id", ""),
            title=data.get("title", ""),
            body=data.get("selftext", ""),
            author=data.get("author", "[deleted]"),
            subreddit=data.get("subreddit", ""),
            score=data.get("score", 0),
            num_comments=data.get("num_comments", 0),
            url=data.get("url", ""),
            created_utc=datetime.fromtimestamp(data.get("created_utc", 0)).isoformat(),
            permalink=data.get("permalink", ""),
            is_high_intent=is_high_intent,
            sentiment=sentiment
        )

    def _parse_json_comment(self, data: dict) -> RedditCommentData:
        """Parse JSON comment data into RedditCommentData"""
        body = data.get("body", "")
        is_high_intent = self._is_high_intent(body.lower())

        return RedditCommentData(
            id=data.get("id", ""),
            body=body,
            author=data.get("author", "[deleted]"),
            score=data.get("score", 0),
            created_utc=datetime.fromtimestamp(data.get("created_utc", 0)).isoformat(),
            permalink=data.get("permalink", ""),
            is_high_intent=is_high_intent
        )

    def _is_high_intent(self, text: str) -> bool:
        """Check if text contains high-intent signals"""
        for pattern in self.HIGH_INTENT_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False

    def _detect_sentiment(self, text: str) -> Optional[str]:
        """
        Basic sentiment detection.
        Returns: "positive", "negative", or "neutral"
        """
        # Simple keyword-based sentiment
        positive_words = ['great', 'awesome', 'love', 'best', 'excellent', 'amazing', 'perfect']
        negative_words = ['bad', 'terrible', 'hate', 'worst', 'awful', 'sucks', 'broken', 'issue']

        text_lower = text.lower()

        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)

        if pos_count > neg_count:
            return "positive"
        elif neg_count > pos_count:
            return "negative"
        else:
            return "neutral"


# Convenience function
def search_reddit(
    query: str,
    subreddit: str = "all",
    limit: int = 50,
    high_intent_only: bool = False
) -> List[dict]:
    """
    Quick search function.

    Usage:
        results = search_reddit("invoicing tool", limit=20)
    """
    miner = RedditMiner()
    posts = miner.search(query, subreddit=subreddit, limit=limit, high_intent_only=high_intent_only)
    return [p.to_dict() for p in posts]


if __name__ == "__main__":
    # Test the miner
    import sys
    import json

    query = sys.argv[1] if len(sys.argv) > 1 else "email marketing"
    subreddit = sys.argv[2] if len(sys.argv) > 2 else "all"

    print(f"\n{'='*60}")
    print(f"Testing Reddit Miner")
    print(f"{'='*60}\n")

    miner = RedditMiner()

    # Search
    posts = miner.search(
        query=query,
        subreddit=subreddit,
        time_filter="week",
        limit=10,
        high_intent_only=False
    )

    print(f"\n{'='*60}")
    print(f"Results for: '{query}' in r/{subreddit}")
    print(f"{'='*60}\n")

    for i, post in enumerate(posts[:5], 1):
        print(f"{i}. [{post.subreddit}] {post.title}")
        print(f"   Author: u/{post.author} | Score: {post.score} | Comments: {post.num_comments}")
        print(f"   High Intent: {'✅' if post.is_high_intent else '❌'} | Sentiment: {post.sentiment}")
        print(f"   URL: {post.permalink}")
        if post.body:
            print(f"   Body: {post.body[:100]}...")
        print()

    # Save to JSON
    output_file = f"{query.replace(' ', '_')}_reddit.json"
    with open(output_file, "w") as f:
        json.dump([p.to_dict() for p in posts], f, indent=2)

    print(f"✅ Saved {len(posts)} posts to {output_file}")
    print()
