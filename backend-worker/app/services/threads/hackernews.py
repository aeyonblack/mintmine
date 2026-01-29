"""
HackerNews Thread Adapter

Fetches HN stories and comments, normalizes to ThreadDetail.
"""

from datetime import datetime, timezone
from typing import List, Dict, Any

from app.models.thread import ThreadDetail, ThreadPost, CommentNode
from app.services.threads.base import ThreadAdapter
from app.services.threads.normalizer import build_comment_tree, sanitize_html
from app.services.miners.hackernews_miner import HackerNewsMiner


class HackerNewsThreadAdapter(ThreadAdapter):
    """Adapter for fetching HackerNews threads."""
    
    @property
    def source_name(self) -> str:
        return "hackernews"
    
    async def fetch_thread(
        self,
        item_id: str,
        max_comments: int = 100,
        max_depth: int = 10
    ) -> ThreadDetail:
        """
        Fetch HackerNews story and comments by story ID.
        
        Args:
            item_id: HN story ID (e.g., "8863")
            max_comments: Maximum comments to fetch
            max_depth: Maximum nesting depth
        """
        story_id = int(item_id)
        
        miner = HackerNewsMiner()
        
        try:
            # Fetch story
            story = miner.get_story(story_id)
            
            if not story:
                raise ValueError(f"Story not found: {story_id}")
            
            # Normalize post
            post = self._normalize_story(story)
            
            # Fetch and normalize comments
            raw_comments = miner.get_comments(
                story_id=story_id,
                limit=max_comments,
                depth=max_depth
            )
            
            flat_comments = [self._normalize_comment(c, post.author) for c in raw_comments]
            comments = build_comment_tree(
                flat_comments,
                id_field="id",
                parent_field="parent_id",
                root_parent_value=str(story_id)
            )
            
            return ThreadDetail(
                id=str(story_id),
                source="hackernews",
                post=post,
                comments=comments,
                total_comments_loaded=len(raw_comments)
            )
            
        finally:
            miner.close()
    
    def _normalize_story(self, story) -> ThreadPost:
        """Convert HN story to normalized ThreadPost."""
        created_at = datetime.fromtimestamp(story.time, tz=timezone.utc)
        
        return ThreadPost(
            id=str(story.story_id),
            title=story.title,
            content=sanitize_html(story.text or ""),
            author=story.author,
            url=story.url,
            score=story.score,
            comment_count=story.descendants,
            created_at=created_at,
            metadata={
                "type": story.type,
                "hn_url": f"https://news.ycombinator.com/item?id={story.story_id}",
            }
        )
    
    def _normalize_comment(self, comment, op_author: str) -> Dict[str, Any]:
        """Convert HN comment to normalized dict for tree building."""
        created_at = datetime.fromtimestamp(comment.time, tz=timezone.utc)
        author = comment.author
        
        # Parent ID: if parent is the story, treat as root
        parent_id = str(comment.parent_id) if comment.parent_id != comment.story_id else None
        
        return {
            "id": str(comment.comment_id),
            "author": author,
            "content": sanitize_html(comment.text),
            "score": 0,  # HN doesn't expose comment scores
            "created_at": created_at,
            "parent_id": parent_id,
            "is_author_op": author.lower() == op_author.lower(),
            "is_deleted": False
        }
