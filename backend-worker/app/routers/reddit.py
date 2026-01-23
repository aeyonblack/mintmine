"""
FastAPI router for Reddit mining.
"""

from fastapi import APIRouter, HTTPException

from app.models.reddit import (
    RedditSearchRequest,
    RedditSearchResponse,
    SubredditRequest,
    CommentsRequest,
    CommentsResponse,
    RedditPostModel,
    RedditCommentModel
)
from app.services.miners.reddit_scraper import RedditMiner

router = APIRouter(prefix="/api/reddit", tags=["reddit"])


@router.post("/search", response_model=RedditSearchResponse)
async def search_reddit(request: RedditSearchRequest):
    """
    Search Reddit for any topic.

    - **query**: What to search for (e.g., "invoicing tool", "email marketing")
    - **subreddit**: Which subreddit (default: "all")
    - **time_filter**: Time period (hour/day/week/month/year/all)
    - **sort**: How to sort (relevance/hot/top/new/comments)
    - **limit**: Max results (1-500)
    - **high_intent_only**: Filter for high-intent posts only

    Returns posts with metadata, sentiment, and high-intent detection.
    """
    try:
        miner = RedditMiner()

        posts = miner.search(
            query=request.query,
            subreddit=request.subreddit,
            time_filter=request.time_filter,
            sort=request.sort,
            limit=request.limit,
            high_intent_only=request.high_intent_only
        )

        # Convert to Pydantic models
        post_models = [RedditPostModel(**p.to_dict()) for p in posts]

        # Count high-intent posts
        high_intent_count = sum(1 for p in post_models if p.is_high_intent)

        return RedditSearchResponse(
            success=True,
            query=request.query,
            subreddit=request.subreddit,
            total_results=len(post_models),
            high_intent_count=high_intent_count,
            posts=post_models,
            message=f"Found {len(post_models)} posts ({high_intent_count} high-intent)"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to search Reddit: {str(e)}"
        )


@router.post("/subreddit", response_model=RedditSearchResponse)
async def get_subreddit_posts(request: SubredditRequest):
    """
    Get recent posts from a specific subreddit (no search query).

    - **subreddit**: Subreddit name (e.g., "SaaS", "Entrepreneur")
    - **sort**: How to sort (hot/new/top/rising)
    - **time_filter**: Time period for "top" sort
    - **limit**: Max posts (1-100)

    Useful for monitoring specific communities.
    """
    try:
        miner = RedditMiner()

        posts = miner.search_subreddit_posts(
            subreddit=request.subreddit,
            sort=request.sort,
            time_filter=request.time_filter,
            limit=request.limit
        )

        # Convert to Pydantic models
        post_models = [RedditPostModel(**p.to_dict()) for p in posts]

        # Count high-intent posts
        high_intent_count = sum(1 for p in post_models if p.is_high_intent)

        return RedditSearchResponse(
            success=True,
            query=f"{request.sort} posts",
            subreddit=request.subreddit,
            total_results=len(post_models),
            high_intent_count=high_intent_count,
            posts=post_models,
            message=f"Found {len(post_models)} posts from r/{request.subreddit}"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch subreddit posts: {str(e)}"
        )


@router.post("/comments", response_model=CommentsResponse)
async def get_post_comments(request: CommentsRequest):
    """
    Get comments from a specific Reddit post.

    - **post_id**: Reddit post ID
    - **limit**: Max comments (1-200)
    - **high_intent_only**: Filter for high-intent comments only

    Returns all comments from the post.
    """
    try:
        miner = RedditMiner()

        comments = miner.get_post_comments(
            post_id=request.post_id,
            limit=request.limit,
            high_intent_only=request.high_intent_only
        )

        # Convert to Pydantic models
        comment_models = [RedditCommentModel(**c.to_dict()) for c in comments]

        return CommentsResponse(
            success=True,
            post_id=request.post_id,
            total_comments=len(comment_models),
            comments=comment_models,
            message=f"Found {len(comment_models)} comments"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch comments: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """Health check for Reddit miner"""
    return {"status": "ok", "service": "reddit-miner"}
