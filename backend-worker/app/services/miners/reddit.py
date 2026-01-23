import httpx
from typing import List, Optional
from datetime import datetime
import asyncio

from app.models.validation import Post, SourceSummary


class RedditService:
    def __init__(self):
        self.base_url = "https://www.reddit.com"
        self.headers = {
            "User-Agent": "MintMine/1.0 (Validation Tool; contact@mintmine.dev)"
        }
        self.default_subreddits = [
            "SaaS",
            "startups",
            "Entrepreneur",
            "smallbusiness",
            "webdev",
            "programming",
            "indiehackers",
            "freelance",
        ]

    async def search(
        self,
        query: str,
        subreddits: Optional[List[str]] = None,
        limit: int = 25,
        time_filter: str = "month"
    ) -> tuple[List[Post], List[SourceSummary]]:
        """Search Reddit for relevant posts across multiple subreddits."""

        subreddits = subreddits or self.default_subreddits
        all_posts: List[Post] = []
        sources: List[SourceSummary] = []

        async with httpx.AsyncClient(timeout=30.0) as client:
            tasks = [
                self._search_subreddit(client, sub, query, limit, time_filter)
                for sub in subreddits
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            for sub, result in zip(subreddits, results):
                if isinstance(result, Exception):
                    continue
                posts = result
                if posts:
                    all_posts.extend(posts)
                    sources.append(SourceSummary(name=f"r/{sub}", count=len(posts)))

        # Sort by upvotes
        all_posts.sort(key=lambda p: p.upvotes, reverse=True)

        return all_posts, sources

    async def _search_subreddit(
        self,
        client: httpx.AsyncClient,
        subreddit: str,
        query: str,
        limit: int,
        time_filter: str
    ) -> List[Post]:
        """Search a single subreddit."""

        url = f"{self.base_url}/r/{subreddit}/search.json"
        params = {
            "q": query,
            "sort": "relevance",
            "t": time_filter,
            "limit": limit,
            "restrict_sr": "true"
        }

        try:
            response = await client.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            data = response.json()

            posts = []
            for child in data.get("data", {}).get("children", []):
                post_data = child.get("data", {})
                post = self._parse_post(post_data)
                if post:
                    posts.append(post)

            return posts

        except Exception:
            return []

    def _parse_post(self, data: dict) -> Optional[Post]:
        """Parse raw Reddit post data into Post model."""

        try:
            return Post(
                id=data.get("id", ""),
                subreddit=data.get("subreddit_name_prefixed", f"r/{data.get('subreddit', '')}"),
                title=data.get("title", ""),
                text=data.get("selftext", ""),
                upvotes=data.get("ups", 0),
                url=f"https://reddit.com{data.get('permalink', '')}",
                created_at=data.get("created_utc", 0)
            )
        except Exception:
            return None

    def get_time_ago(self, timestamp: float) -> str:
        """Convert Unix timestamp to human-readable time ago."""

        now = datetime.utcnow()
        dt = datetime.utcfromtimestamp(timestamp)
        diff = now - dt

        if diff.days > 30:
            months = diff.days // 30
            return f"{months} month{'s' if months > 1 else ''} ago"
        elif diff.days > 0:
            return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours > 1 else ''} ago"
        else:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes > 1 else ''} ago"


reddit_service = RedditService()
