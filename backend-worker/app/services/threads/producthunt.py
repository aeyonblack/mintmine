"""
ProductHunt Thread Adapter

Fetches PH products and comments, normalizes to ThreadDetail.
"""

from datetime import datetime, timezone
from typing import List, Dict, Any

from app.models.thread import ThreadDetail, ThreadPost, CommentNode
from app.services.threads.base import ThreadAdapter
from app.services.threads.normalizer import build_comment_tree, sanitize_html
from app.services.miners.producthunt_miner import ProductHuntMiner


class ProductHuntThreadAdapter(ThreadAdapter):
    """Adapter for fetching ProductHunt threads."""
    
    @property
    def source_name(self) -> str:
        return "producthunt"
    
    async def fetch_thread(
        self,
        item_id: str,
        max_comments: int = 100,
        max_depth: int = 10
    ) -> ThreadDetail:
        """
        Fetch ProductHunt product and comments by ID or slug.
        
        Args:
            item_id: PH post ID or slug
            max_comments: Maximum comments to fetch
            max_depth: Maximum nesting depth (PH comments are flat)
        """
        miner = ProductHuntMiner()
        
        try:
            # Determine if item_id is numeric ID or slug
            is_numeric = item_id.isdigit()
            
            # Fetch product with comments
            if is_numeric:
                result = miner.get_post_with_comments(post_id=item_id, comment_limit=max_comments)
            else:
                result = miner.get_post_with_comments(slug=item_id, comment_limit=max_comments)
            
            if not result or not result.get("post"):
                raise ValueError(f"Product not found: {item_id}")
            
            raw_post = result["post"]
            post = self._normalize_post(raw_post)
            
            # PH comments are typically flat, but we normalize anyway
            raw_comments = result.get("comments", [])
            flat_comments = [self._normalize_comment(c, post.author) for c in raw_comments]
            
            # PH doesn't have nested comments, so tree will be flat
            comments = build_comment_tree(
                flat_comments,
                id_field="id",
                parent_field="parent_id",
                root_parent_value=None
            )
            
            return ThreadDetail(
                id=str(raw_post.get("id", item_id)),
                source="producthunt",
                post=post,
                comments=comments,
                total_comments_loaded=len(raw_comments)
            )
            
        finally:
            miner.close()
    
    def _normalize_post(self, raw: Dict[str, Any]) -> ThreadPost:
        """Convert PH product to normalized ThreadPost."""
        created_at_str = raw.get("created_at", "")
        try:
            created_at = datetime.fromisoformat(created_at_str.replace("Z", "+00:00"))
        except:
            created_at = datetime.now(timezone.utc)
        
        # PH posts have makers (creators)
        makers = raw.get("makers", [])
        author = makers[0] if makers else "ProductHunt User"
        
        return ThreadPost(
            id=str(raw.get("id", "")),
            title=raw.get("name", ""),
            content=sanitize_html(raw.get("description", "") or raw.get("tagline", "")),
            author=author,
            url=raw.get("url", ""),
            score=raw.get("votes_count", 0),
            comment_count=raw.get("comments_count", 0),
            created_at=created_at,
            metadata={
                "tagline": raw.get("tagline", ""),
                "website": raw.get("website", ""),
                "thumbnail_url": raw.get("thumbnail_url", ""),
                "topics": raw.get("topics", []),
                "makers": makers,
            }
        )
    
    def _normalize_comment(self, raw: Dict[str, Any], op_author: str) -> Dict[str, Any]:
        """Convert PH comment to normalized dict for tree building."""
        created_at_str = raw.get("created_at", "")
        try:
            created_at = datetime.fromisoformat(created_at_str.replace("Z", "+00:00"))
        except:
            created_at = datetime.now(timezone.utc)
        
        author = raw.get("author", "unknown")
        
        return {
            "id": str(raw.get("comment_id", raw.get("id", ""))),
            "author": author,
            "content": sanitize_html(raw.get("body", "")),
            "score": raw.get("votes_count", 0),
            "created_at": created_at,
            "parent_id": None,  # PH comments are typically flat
            "is_author_op": author.lower() == op_author.lower(),
            "is_deleted": False
        }
