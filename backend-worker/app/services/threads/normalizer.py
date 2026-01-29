"""
Thread Normalizer

Utilities for building comment trees and formatting thread data.
Shared across all source adapters.
"""

from datetime import datetime, timezone
from typing import List, Dict, Optional, Any

from app.models.thread import CommentNode


def build_comment_tree(
    flat_comments: List[Dict[str, Any]],
    id_field: str = "id",
    parent_field: str = "parent_id",
    root_parent_value: Optional[str] = None
) -> List[CommentNode]:
    """
    Build a nested comment tree from a flat list of comments.
    
    This is a source-agnostic utility. Each adapter maps its comments
    to the expected dict format before calling this.
    
    Expected dict format:
    {
        "id": str,
        "author": str,
        "content": str,
        "score": int,
        "created_at": datetime,
        "parent_id": Optional[str],  # None or root_parent_value for top-level
        "is_author_op": bool,
        "is_deleted": bool
    }
    
    Args:
        flat_comments: List of comment dicts
        id_field: Key for comment ID
        parent_field: Key for parent ID
        root_parent_value: Value indicating a root comment (e.g., None, "t3_xxx")
        
    Returns:
        List of top-level CommentNode with nested children
    """
    # Build lookup maps
    nodes: Dict[str, CommentNode] = {}
    children_map: Dict[str, List[str]] = {}
    
    for comment in flat_comments:
        comment_id = str(comment.get(id_field, ""))
        parent_id = comment.get(parent_field)
        
        # Normalize parent_id
        if parent_id == root_parent_value:
            parent_id = None
        else:
            parent_id = str(parent_id) if parent_id else None
        
        # Create node
        node = CommentNode(
            id=comment_id,
            author=comment.get("author", "unknown"),
            content=comment.get("content", ""),
            score=comment.get("score", 0),
            created_at=comment.get("created_at", datetime.now(timezone.utc)),
            parent_id=parent_id,
            depth=0,
            is_author_op=comment.get("is_author_op", False),
            is_deleted=comment.get("is_deleted", False),
            children=[]
        )
        nodes[comment_id] = node
        
        # Track parent-child relationships
        if parent_id:
            if parent_id not in children_map:
                children_map[parent_id] = []
            children_map[parent_id].append(comment_id)
    
    # Build tree structure
    root_nodes: List[CommentNode] = []
    
    def attach_children(node: CommentNode, depth: int):
        node.depth = depth
        child_ids = children_map.get(node.id, [])
        for child_id in child_ids:
            if child_id in nodes:
                child_node = nodes[child_id]
                attach_children(child_node, depth + 1)
                node.children.append(child_node)
    
    # Find root nodes (no parent or parent not in nodes)
    for node in nodes.values():
        if node.parent_id is None or node.parent_id not in nodes:
            attach_children(node, 0)
            root_nodes.append(node)
    
    return root_nodes


def format_relative_date(dt: datetime) -> str:
    """
    Format datetime as relative time for recent dates, full date otherwise.
    
    Examples:
        - "just now" (< 1 minute)
        - "5 minutes ago"
        - "2 hours ago"
        - "1 day ago"
        - "3 weeks ago"
        - "Jan 15, 2024" (> 3 months)
    """
    now = datetime.now(timezone.utc)
    
    # Ensure dt is timezone-aware
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    
    diff = now - dt
    seconds = diff.total_seconds()
    
    if seconds < 60:
        return "just now"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif seconds < 604800:  # 7 days
        days = int(seconds / 86400)
        return f"{days} day{'s' if days != 1 else ''} ago"
    elif seconds < 2592000:  # ~30 days
        weeks = int(seconds / 604800)
        return f"{weeks} week{'s' if weeks != 1 else ''} ago"
    elif seconds < 7776000:  # ~90 days
        months = int(seconds / 2592000)
        return f"{months} month{'s' if months != 1 else ''} ago"
    else:
        # Full date for older content
        return dt.strftime("%b %d, %Y")


def format_score_label(score: int, source: str) -> str:
    """Format score with source-appropriate label."""
    if source == "reddit":
        return f"{score} points"
    elif source == "hackernews":
        return f"{score} points"
    elif source == "producthunt":
        return f"{score} upvotes"
    else:
        return str(score)


def sanitize_html(content: str) -> str:
    """
    Basic HTML sanitization for comment content.
    
    Allows safe tags, removes potentially dangerous ones.
    For production, consider using bleach library.
    """
    # For now, just strip script tags (basic protection)
    import re
    content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
    content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL | re.IGNORECASE)
    content = re.sub(r'on\w+="[^"]*"', '', content)  # Remove event handlers
    return content
