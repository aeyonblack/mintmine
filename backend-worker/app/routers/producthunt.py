"""
FastAPI router for Product Hunt mining.
"""

from fastapi import APIRouter, HTTPException

from app.models.producthunt import (
    SearchPostsRequest,
    SearchPostsResponse,
    GetPostRequest,
    GetPostResponse,
    GetCommentsRequest,
    GetCommentsResponse,
    PostWithCommentsRequest,
    PostWithCommentsResponse,
    ProductHuntPostModel,
    ProductHuntCommentModel
)
from app.services.miners.producthunt_miner import ProductHuntMiner

router = APIRouter(prefix="/api/producthunt", tags=["producthunt"])


@router.post("/search", response_model=SearchPostsResponse)
async def search_posts(request: SearchPostsRequest):
    """
    Search for posts on Product Hunt.

    - **query**: Search query (optional, returns all if None)
    - **featured**: Only return featured posts
    - **order**: Order by VOTES, RANKING, NEWEST, or FEATURED_AT
    - **limit**: Max results (API limit is 20)

    Returns list of posts matching the search criteria.

    **Note:** Requires PRODUCTHUNT_API_TOKEN environment variable.
    Get token at: https://www.producthunt.com/v2/oauth/applications
    """
    try:
        miner = ProductHuntMiner()
        posts = miner.search_posts(
            query=request.query,
            featured=request.featured,
            order=request.order,
            limit=request.limit
        )
        miner.close()

        # Convert to Pydantic models
        post_models = [ProductHuntPostModel(**p.to_dict()) for p in posts]

        return SearchPostsResponse(
            success=True,
            total_results=len(post_models),
            posts=post_models,
            message=f"Found {len(post_models)} posts"
        )

    except ValueError as e:
        # API token error
        raise HTTPException(
            status_code=401,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to search Product Hunt: {str(e)}"
        )


@router.post("/post", response_model=GetPostResponse)
async def get_post(request: GetPostRequest):
    """
    Get detailed information about a specific post.

    - **post_id**: Product Hunt post ID (optional)
    - **slug**: Product Hunt post slug (optional)

    At least one of post_id or slug must be provided.

    Returns complete post details including votes, comments, makers, and topics.

    **Note:** Requires PRODUCTHUNT_API_TOKEN environment variable.
    """
    try:
        miner = ProductHuntMiner()
        post = miner.get_post(post_id=request.post_id, slug=request.slug)
        miner.close()

        if not post:
            return GetPostResponse(
                success=False,
                error="Post not found",
                message="Post not found"
            )

        # Convert to Pydantic model
        post_model = ProductHuntPostModel(**post.to_dict())

        return GetPostResponse(
            success=True,
            post=post_model,
            message=f"Successfully fetched post: {post_model.name}"
        )

    except ValueError as e:
        # API token or validation error
        raise HTTPException(
            status_code=401 if "token" in str(e).lower() else 400,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch post: {str(e)}"
        )


@router.post("/comments", response_model=GetCommentsResponse)
async def get_comments(request: GetCommentsRequest):
    """
    Get comments for a specific post.

    - **post_id**: Product Hunt post ID
    - **limit**: Max comments (API complexity limit is ~20)
    - **high_intent_only**: Only return high-intent comments

    Returns post comments with sentiment analysis and high-intent detection.

    **Note:** Due to API complexity limits, only top-level comments are fetched.
    **Note:** Requires PRODUCTHUNT_API_TOKEN environment variable.
    """
    try:
        miner = ProductHuntMiner()
        comments = miner.get_comments(
            post_id=request.post_id,
            limit=request.limit
        )
        miner.close()

        # Filter by high intent if requested
        if request.high_intent_only:
            comments = [c for c in comments if c.is_high_intent]

        # Convert to Pydantic models
        comment_models = [ProductHuntCommentModel(**c.to_dict()) for c in comments]

        # Count high-intent comments
        high_intent_count = sum(1 for c in comment_models if c.is_high_intent)

        return GetCommentsResponse(
            success=True,
            post_id=request.post_id,
            total_comments=len(comment_models),
            high_intent_count=high_intent_count,
            comments=comment_models,
            message=f"Found {len(comment_models)} comments ({high_intent_count} high-intent)"
        )

    except ValueError as e:
        # API token error
        raise HTTPException(
            status_code=401,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch comments: {str(e)}"
        )


@router.post("/post-with-comments", response_model=PostWithCommentsResponse)
async def get_post_with_comments(request: PostWithCommentsRequest):
    """
    Get a post with its comments in one request.

    - **post_id**: Product Hunt post ID (optional)
    - **slug**: Product Hunt post slug (optional)
    - **comment_limit**: Max comments to return

    At least one of post_id or slug must be provided.

    Returns complete post and comments data.

    **Note:** Requires PRODUCTHUNT_API_TOKEN environment variable.
    """
    try:
        miner = ProductHuntMiner()

        # Get post
        post = miner.get_post(post_id=request.post_id, slug=request.slug)
        if not post:
            miner.close()
            return PostWithCommentsResponse(
                success=False,
                message="Post not found"
            )

        # Get comments
        comments = miner.get_comments(post.post_id, limit=request.comment_limit)
        miner.close()

        # Convert to Pydantic models
        post_model = ProductHuntPostModel(**post.to_dict())
        comment_models = [ProductHuntCommentModel(**c.to_dict()) for c in comments]

        # Count high-intent comments
        high_intent_count = sum(1 for c in comment_models if c.is_high_intent)

        return PostWithCommentsResponse(
            success=True,
            post=post_model,
            comments=comment_models,
            high_intent_count=high_intent_count,
            message=f"Found {len(comment_models)} comments ({high_intent_count} high-intent)"
        )

    except ValueError as e:
        # API token or validation error
        raise HTTPException(
            status_code=401 if "token" in str(e).lower() else 400,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch post with comments: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """Health check for Product Hunt miner"""
    return {"status": "ok", "service": "producthunt-miner"}
