"""
Thread Detail API

Endpoint to fetch full thread details with nested comments.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Literal

from app.models.thread import (
    ThreadDetailResponse,
    ThreadDetailRequest,
)
from app.services.threads import get_thread_adapter


router = APIRouter(prefix="/threads", tags=["Thread Detail"])


@router.get(
    "/{source}/{item_id}",
    response_model=ThreadDetailResponse,
    summary="Get thread detail",
    description="Fetch full post/story with nested comments from any supported source."
)
async def get_thread_detail(
    source: Literal["reddit", "hackernews", "producthunt"],
    item_id: str,
    max_comments: int = Query(default=100, ge=1, le=500, description="Maximum comments to fetch"),
    max_depth: int = Query(default=10, ge=1, le=20, description="Maximum comment tree depth"),
):
    """
    Fetch thread detail by source and item ID.
    
    **Sources:**
    - `reddit`: Use Reddit post ID (e.g., "1abc123" or "t3_1abc123")
    - `hackernews`: Use HN story ID (e.g., "8863")
    - `producthunt`: Use PH post ID or slug (e.g., "cursor-2")
    
    **Response:**
    - Full post content with metadata
    - Nested comment tree preserving parent-child relationships
    - Comments sorted by source's default order
    """
    try:
        adapter = get_thread_adapter(source)
        thread = await adapter.fetch_thread(
            item_id=item_id,
            max_comments=max_comments,
            max_depth=max_depth
        )
        
        return ThreadDetailResponse(
            success=True,
            thread=thread,
            message=f"Loaded {thread.total_comments_loaded} comments"
        )
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        return ThreadDetailResponse(
            success=False,
            thread=None,
            error=str(e),
            message=f"Failed to fetch thread: {str(e)}"
        )
