"""
Thread Detail API

Endpoints to fetch thread details and analyze thread insights.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Literal, Optional
import logging

from app.models.thread import (
    ThreadDetailResponse,
    ThreadDetailRequest,
)
from app.services.threads import get_thread_adapter
from app.services.analytics.thread_insights import get_thread_insights_service

logger = logging.getLogger(__name__)


router = APIRouter(prefix="/api/threads", tags=["Thread Detail"])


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


@router.get(
    "/{source}/{item_id}/insights",
    summary="Get thread insights",
    description="Analyze thread comments for sentiment, keywords, and AI summary"
)
async def get_thread_insights(
    source: Literal["reddit", "hackernews", "producthunt"],
    item_id: str,
    max_comments: int = Query(default=100, ge=1, le=500, description="Maximum comments to fetch"),
    max_depth: int = Query(default=10, ge=1, le=20, description="Maximum comment tree depth"),
    include_summary: bool = Query(default=True, description="Generate AI summary (requires >= 10 comments)"),
):
    """
    Analyze thread for insights.

    **Returns:**
    - Sentiment breakdown (positive, neutral, negative counts)
    - Top keywords extracted from comments
    - AI-generated summary (if >= 10 comments and include_summary=true)

    **Process:**
    1. Fetch thread using existing adapter
    2. Analyze sentiment across all comments
    3. Extract keywords from comment corpus
    4. Generate AI summary (optional, if enough comments)
    """
    try:
        logger.info(f"Fetching thread insights: {source}/{item_id}")

        # Fetch thread
        adapter = get_thread_adapter(source)
        thread = await adapter.fetch_thread(
            item_id=item_id,
            max_comments=max_comments,
            max_depth=max_depth
        )

        logger.info(f"Thread fetched: {thread.total_comments_loaded} comments")

        # Analyze insights
        insights_service = get_thread_insights_service()
        insights = await insights_service.analyze_thread(
            thread,
            include_summary=include_summary
        )

        logger.info(f"Insights generated successfully")

        return {
            "success": True,
            "insights": insights.to_dict(),
            "message": f"Analyzed {insights.comment_count} comments"
        }

    except ValueError as e:
        logger.error(f"Thread not found: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Insights generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate insights: {str(e)}"
        )
