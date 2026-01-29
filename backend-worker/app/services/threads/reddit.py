"""
Reddit Thread Adapter

Fetches Reddit posts and comments, normalizes to ThreadDetail.
"""

from datetime import datetime, timezone
from typing import List, Dict, Any

from app.models.thread import ThreadDetail, ThreadPost, CommentNode
from app.services.threads.base import ThreadAdapter
from app.services.threads.normalizer import build_comment_tree, sanitize_html
from app.services.miners.reddit_scraper import RedditMiner


class RedditThreadAdapter(ThreadAdapter):
    """Adapter for fetching Reddit threads."""
    
    @property
    def source_name(self) -> str:
        return "reddit"
    
    async def fetch_thread(
        self,
        item_id: str,
        max_comments: int = 100,
        max_depth: int = 10
    ) -> ThreadDetail:
        """
        Fetch Reddit post and comments by post ID.
        
        Args:
            item_id: Reddit post ID (e.g., "1abc123" or "t3_1abc123")
            max_comments: Maximum comments to fetch
            max_depth: Maximum nesting depth
        """
        # Clean post ID (remove t3_ prefix if present)
        post_id = item_id.replace("t3_", "")
        
        miner = RedditMiner()
        
        # Fetch the post with comments
        post_data = miner.get_post_with_comments(
            post_id=post_id,
            comment_limit=max_comments,
            comment_depth=max_depth
        )
        
        if not post_data or not post_data.get("post"):
            raise ValueError(f"Post not found: {post_id}")
        
        # Normalize post
        raw_post = post_data["post"]
        post = self._normalize_post(raw_post)
        
        # Normalize and build comment tree
        raw_comments = post_data.get("comments", [])
        flat_comments = [self._normalize_comment(c, post.author) for c in raw_comments]
        comments = build_comment_tree(
            flat_comments,
            id_field="id",
            parent_field="parent_id",
            root_parent_value=None
        )
        
        return ThreadDetail(
            id=post_id,
            source="reddit",
            post=post,
            comments=comments,
            total_comments_loaded=len(raw_comments)
        )
    
    def _normalize_post(self, raw: Dict[str, Any]) -> ThreadPost:
        """Convert Reddit post to normalized ThreadPost."""
        created_utc = raw.get("created_utc", 0)
        if isinstance(created_utc, str):
            created_at = datetime.fromisoformat(created_utc.replace("Z", "+00:00"))
        else:
            created_at = datetime.fromtimestamp(created_utc, tz=timezone.utc)
        
        return ThreadPost(
            id=str(raw.get("id", "")),
            title=raw.get("title", ""),
            content=sanitize_html(raw.get("body", "") or raw.get("selftext", "") or ""),
            author=raw.get("author", "unknown"),
            url=raw.get("url", ""),
            score=raw.get("score", 0),
            comment_count=raw.get("num_comments", 0),
            created_at=created_at,
            metadata={
                "subreddit": raw.get("subreddit", ""),
                "permalink": raw.get("permalink", ""),
                "is_self": raw.get("is_self", True),
                "upvote_ratio": raw.get("upvote_ratio", 1.0),
            }
        )
    
    def _normalize_comment(self, raw: Dict[str, Any], op_author: str) -> Dict[str, Any]:
        """Convert Reddit comment to normalized dict for tree building."""
        created_utc = raw.get("created_utc", 0)
        if isinstance(created_utc, str):
            created_at = datetime.fromisoformat(created_utc.replace("Z", "+00:00"))
        else:
            created_at = datetime.fromtimestamp(created_utc, tz=timezone.utc)
        
        author = raw.get("author", "unknown")
        
        # Parse parent_id - Reddit uses t1_ prefix for comments, t3_ for posts
        parent_id = raw.get("parent_id", "")
        if parent_id.startswith("t3_"):
            # Parent is the post, so this is a top-level comment
            parent_id = None
        elif parent_id.startswith("t1_"):
            # Parent is another comment
            parent_id = parent_id.replace("t1_", "")
        
        return {
            "id": str(raw.get("id", "")),
            "author": author,
            "content": sanitize_html(raw.get("body", "")),
            "score": raw.get("score", 0),
            "created_at": created_at,
            "parent_id": parent_id,
            "is_author_op": author.lower() == op_author.lower(),
            "is_deleted": raw.get("author") == "[deleted]" or raw.get("body") == "[deleted]"
        }
