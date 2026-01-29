"""
Thread Detail Models

Normalized schema for thread detail view across all sources (Reddit, HackerNews, ProductHunt).
Provides a single unified contract for the frontend regardless of source.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field


class CommentNode(BaseModel):
    """
    Normalized comment node with tree structure support.
    
    Each comment can have children, enabling recursive rendering
    of nested discussion threads.
    """
    id: str
    author: str
    content: str = ""  # HTML content (sanitized)
    score: int = 0
    created_at: datetime
    parent_id: Optional[str] = None
    depth: int = 0
    children: List["CommentNode"] = Field(default_factory=list)
    
    # Optional metadata
    is_author_op: bool = False  # Is this the original poster?
    is_deleted: bool = False


class ThreadPost(BaseModel):
    """
    The original post/story at the top of the thread.
    """
    id: str
    title: str
    content: str = ""  # Body text (may be HTML)
    author: str
    url: Optional[str] = None  # External link if any
    score: int = 0
    comment_count: int = 0
    created_at: datetime
    
    # Source-specific metadata
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ThreadDetail(BaseModel):
    """
    Complete thread detail with post and nested comments.
    
    This is the primary response model for the /api/threads/{source}/{id} endpoint.
    Frontend uses this single schema regardless of source.
    """
    # Identification
    id: str
    source: Literal["reddit", "hackernews", "producthunt"]
    
    # The main post
    post: ThreadPost
    
    # Nested comment tree (top-level comments with children)
    comments: List[CommentNode] = Field(default_factory=list)
    
    # Summary stats
    total_comments_loaded: int = 0
    
    # Request metadata
    fetched_at: datetime = Field(default_factory=datetime.now)


class ThreadDetailRequest(BaseModel):
    """Request to fetch thread detail."""
    source: Literal["reddit", "hackernews", "producthunt"]
    item_id: str
    max_comments: int = Field(default=100, ge=1, le=500)
    max_depth: int = Field(default=10, ge=1, le=20)


class ThreadDetailResponse(BaseModel):
    """API response wrapper for thread detail."""
    success: bool
    thread: Optional[ThreadDetail] = None
    error: Optional[str] = None
    message: str = ""


# Enable forward reference for recursive CommentNode
CommentNode.model_rebuild()
