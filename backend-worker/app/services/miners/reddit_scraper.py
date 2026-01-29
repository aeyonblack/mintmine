"""
General-purpose Reddit scraper.
Mine conversations about anything using Reddit's API.
"""

import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List, Optional, Literal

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
    parent_id: Optional[str] = None
    depth: int = 0

    def to_dict(self):
        return {
            "id": self.id,
            "body": self.body,
            "author": self.author,
            "score": self.score,
            "created_utc": self.created_utc,
            "permalink": f"https://reddit.com{self.permalink}",
            "is_high_intent": self.is_high_intent,
            "parent_id": self.parent_id,
            "depth": self.depth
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

    # Pool of realistic browser User-Agents for rotation
    USER_AGENTS = [
        # Chrome on macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        # Chrome on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        # Firefox on macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:123.0) Gecko/20100101 Firefox/123.0",
        # Firefox on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0",
        # Safari on macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
        # Edge on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0",
    ]

    def __init__(self):
        """
        Initialize Reddit miner using public JSON API.
        Uses User-Agent rotation for reliability.
        """
        import random
        self._random = random
        self.base_url = "https://www.reddit.com"
        self._create_client()

    def _create_client(self):
        """Create a new HTTP client with a random User-Agent."""
        ua = self._random.choice(self.USER_AGENTS)
        self.client = httpx.Client(
            headers={
                "User-Agent": ua,
                "Accept": "application/json",
                "Accept-Language": "en-US,en;q=0.9",
            },
            timeout=30.0,
            follow_redirects=True,
        )
        self._current_ua = ua

    def _rotate_user_agent(self):
        """Rotate to a new User-Agent (on 403 or periodically)."""
        self.client.close()
        self._create_client()
        print(f"[RedditMiner] Rotated User-Agent")

    def _request_with_retry(self, url: str, params: dict, max_retries: int = 3):
        """
        Make a request with retry logic and User-Agent rotation.
        
        On 403/429 errors:
        1. Rotate User-Agent
        2. Wait with exponential backoff
        3. Retry up to max_retries times
        """
        import time
        
        for attempt in range(max_retries):
            try:
                # Add small random delay to avoid rate limiting
                if attempt > 0:
                    delay = (2 ** attempt) + self._random.uniform(0.5, 1.5)
                    print(f"[RedditMiner] Retry {attempt + 1}/{max_retries}, waiting {delay:.1f}s...")
                    time.sleep(delay)
                
                response = self.client.get(url, params=params)
                
                if response.status_code == 403 or response.status_code == 429:
                    print(f"[RedditMiner] Got {response.status_code}, rotating User-Agent...")
                    self._rotate_user_agent()
                    continue
                
                response.raise_for_status()
                return response
                
            except httpx.HTTPStatusError as e:
                if e.response.status_code in (403, 429) and attempt < max_retries - 1:
                    self._rotate_user_agent()
                    continue
                raise
        
        raise Exception(f"Failed after {max_retries} retries")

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
        Uses User-Agent rotation and retry logic for reliability.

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

        # Fetch results with retry logic
        response = self._request_with_retry(url, params)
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

    def search_paginated(
        self,
        query: str,
        subreddit: str = "all",
        time_filter: Literal["hour", "day", "week", "month", "year", "all"] = "month",
        sort: Literal["relevance", "hot", "top", "new", "comments"] = "relevance",
        pages: int = 1,
        per_page: int = 100,
        high_intent_only: bool = False
    ) -> List[RedditPost]:
        """
        Search Reddit with pagination support.
        
        Fetches multiple pages of results using Reddit's 'after' token.
        Stops early if no more results are available.

        Args:
            query: Search terms
            subreddit: Subreddit to search (default: "all")
            time_filter: Time period to search
            sort: How to sort results
            pages: Number of pages to fetch (each page = per_page results)
            per_page: Results per page (max 100)
            high_intent_only: Only return high-intent posts

        Returns:
            List of RedditPost objects from all pages
        """
        print(f"[RedditMiner] Paginated search r/{subreddit} for: '{query}'")
        print(f"[RedditMiner] Filters: time={time_filter}, sort={sort}, pages={pages}, per_page={per_page}")

        url = f"{self.base_url}/r/{subreddit}/search.json"
        per_page = min(per_page, 100)  # Reddit API max is 100
        
        all_posts: List[RedditPost] = []
        after_token = None
        
        for page_num in range(pages):
            params = {
                "q": query,
                "sort": sort,
                "t": time_filter,
                "limit": per_page,
                "restrict_sr": "on"
            }
            
            if after_token:
                params["after"] = after_token
            
            try:
                response = self._request_with_retry(url, params)
                data = response.json()
            except Exception as e:
                print(f"[RedditMiner] Page {page_num + 1}/{pages} failed: {e}")
                break
            
            # Parse posts from this page
            page_posts = []
            for child in data["data"]["children"]:
                post_data = child["data"]
                post = self._parse_json_post(post_data)
                
                if high_intent_only and not post.is_high_intent:
                    continue
                
                page_posts.append(post)
            
            all_posts.extend(page_posts)
            
            # Get next page token
            after_token = data["data"].get("after")
            
            print(f"[RedditMiner] Page {page_num + 1}/{pages}: {len(page_posts)} posts (total: {len(all_posts)})")
            
            # Stop early if no more results
            if not after_token:
                print(f"[RedditMiner] No more results available, stopped at page {page_num + 1}")
                break
        
        print(f"[RedditMiner] Paginated search complete: {len(all_posts)} total posts")
        return all_posts


    def _extract_nested_comments(
        self,
        children: List[dict],
        parent_id: Optional[str] = None,
        depth: int = 0,
        high_intent_only: bool = False
    ) -> List[RedditCommentData]:
        """
        Recursively extract comments and their replies.

        Args:
            children: List of comment objects from Reddit API
            parent_id: Parent comment ID (None for top-level)
            depth: Current nesting depth
            high_intent_only: Filter for high-intent comments only

        Returns:
            Flat list of all comments including nested replies
        """
        comments = []

        for child in children:
            if child["kind"] == "t1":  # t1 = comment
                comment_data = child["data"]

                # Parse the comment
                comment = self._parse_json_comment(comment_data, parent_id, depth)

                # Filter by high intent if requested
                if high_intent_only and not comment.is_high_intent:
                    continue

                comments.append(comment)

                # Recursively extract replies if they exist
                replies = comment_data.get("replies")
                if replies and isinstance(replies, dict):
                    # replies is a Listing object with children
                    reply_children = replies.get("data", {}).get("children", [])
                    if reply_children:
                        nested_comments = self._extract_nested_comments(
                            reply_children,
                            parent_id=comment.id,
                            depth=depth + 1,
                            high_intent_only=high_intent_only
                        )
                        comments.extend(nested_comments)

        return comments

    def get_post_comments(
        self,
        post_id: str,
        limit: int = 50,
        high_intent_only: bool = False
    ) -> List[RedditCommentData]:
        """
        Get all comments from a specific post, including nested replies.

        Args:
            post_id: Reddit post ID
            limit: Max top-level comments to fetch (nested replies are always included)
            high_intent_only: Only return high-intent comments

        Returns:
            Flat list of all comments (top-level and nested)
        """
        print(f"[RedditMiner] Fetching comments for post: {post_id}")

        url = f"{self.base_url}/comments/{post_id}.json"

        response = self.client.get(url, params={"limit": limit})
        response.raise_for_status()

        data = response.json()

        comments = []
        # data[1] contains comments (data[0] is the post itself)
        if len(data) > 1:
            children = data[1]["data"]["children"]
            comments = self._extract_nested_comments(
                children,
                parent_id=None,
                depth=0,
                high_intent_only=high_intent_only
            )

        print(f"[RedditMiner] Found {len(comments)} total comments (including nested)")
        return comments

    def get_post_with_comments(
        self,
        post_id: str,
        comment_limit: int = 100,
        comment_depth: int = 10
    ) -> dict:
        """
        Get a post and its comments together.

        Args:
            post_id: Reddit post ID
            comment_limit: Max top-level comments to fetch
            comment_depth: Not used directly (Reddit returns all nested)

        Returns:
            Dictionary with 'post' and 'comments' keys
        """
        print(f"[RedditMiner] Fetching post with comments: {post_id}")

        url = f"{self.base_url}/comments/{post_id}.json"

        response = self._request_with_retry(url, params={"limit": comment_limit})
        response.raise_for_status()

        data = response.json()

        result = {"post": None, "comments": []}

        # data[0] contains the post
        if len(data) > 0:
            post_data = data[0]["data"]["children"][0]["data"]
            result["post"] = {
                "id": post_data.get("id", ""),
                "title": post_data.get("title", ""),
                "body": post_data.get("selftext", ""),
                "author": post_data.get("author", "unknown"),
                "subreddit": post_data.get("subreddit", ""),
                "score": post_data.get("score", 0),
                "num_comments": post_data.get("num_comments", 0),
                "url": post_data.get("url", ""),
                "created_utc": post_data.get("created_utc", 0),
                "permalink": post_data.get("permalink", ""),
                "is_self": post_data.get("is_self", True),
                "upvote_ratio": post_data.get("upvote_ratio", 1.0),
            }

        # data[1] contains comments
        if len(data) > 1:
            children = data[1]["data"]["children"]
            comments = self._extract_comments_with_parent_ids(children, post_id)
            result["comments"] = comments

        print(f"[RedditMiner] Loaded post + {len(result['comments'])} comments")
        return result

    def _extract_comments_with_parent_ids(
        self,
        children: list,
        post_id: str
    ) -> list:
        """
        Extract comments preserving parent IDs for tree building.
        """
        comments = []

        for child in children:
            if child["kind"] != "t1":  # t1 = comment
                continue

            data = child["data"]
            if data.get("author") == "[deleted]":
                continue

            comment = {
                "id": data.get("id", ""),
                "body": data.get("body", ""),
                "author": data.get("author", "unknown"),
                "score": data.get("score", 0),
                "created_utc": data.get("created_utc", 0),
                "permalink": data.get("permalink", ""),
                "parent_id": data.get("parent_id", ""),  # t3_xxx or t1_xxx
            }
            comments.append(comment)

            # Recurse into replies
            replies = data.get("replies", "")
            if isinstance(replies, dict) and "data" in replies:
                nested = self._extract_comments_with_parent_ids(
                    replies["data"]["children"],
                    post_id
                )
                comments.extend(nested)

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
            created_utc=datetime.fromtimestamp(data.get("created_utc", 0), tz=timezone.utc).isoformat(),
            permalink=data.get("permalink", ""),
            is_high_intent=is_high_intent,
            sentiment=sentiment
        )

    def _parse_json_comment(self, data: dict, parent_id: Optional[str] = None, depth: int = 0) -> RedditCommentData:
        """Parse JSON comment data into RedditCommentData"""
        body = data.get("body", "")
        is_high_intent = self._is_high_intent(body.lower())

        return RedditCommentData(
            id=data.get("id", ""),
            body=body,
            author=data.get("author", "[deleted]"),
            score=data.get("score", 0),
            created_utc=datetime.fromtimestamp(data.get("created_utc", 0), tz=timezone.utc).isoformat(),
            permalink=data.get("permalink", ""),
            is_high_intent=is_high_intent,
            parent_id=parent_id,
            depth=depth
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
