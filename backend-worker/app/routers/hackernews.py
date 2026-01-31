"""
FastAPI router for Hacker News mining.
"""

from fastapi import APIRouter, HTTPException

from app.models.hackernews import (
    SearchRequest,
    SearchResponse,
    StoryRequest,
    StoryResponse,
    CommentsRequest,
    CommentsResponse,
    TopStoriesRequest,
    TopStoriesResponse,
    StoryWithCommentsRequest,
    StoryWithCommentsResponse,
    HackerNewsSearchHit,
    HackerNewsStoryModel,
    HackerNewsCommentModel
)
from app.services.miners.hackernews_miner import HackerNewsMiner

router = APIRouter(prefix="/api/hackernews", tags=["hackernews"])


@router.post("/search", response_model=SearchResponse)
async def search_stories(request: SearchRequest):
    """
    Search for stories on Hacker News.

    - **query**: Search query string
    - **tags**: Filter by tags (e.g., ["story", "show_hn", "ask_hn"])
    - **sort_by_date**: Sort by date instead of relevance
    - **page**: Page number (0-indexed)
    - **hits_per_page**: Results per page (1-1000)

    Returns list of stories matching the search criteria.
    """
    try:
        miner = HackerNewsMiner()
        result = miner.search_stories(
            query=request.query,
            tags=request.tags,
            sort_by_date=request.sort_by_date,
            page=request.page,
            hits_per_page=request.hits_per_page
        )
        miner.close()

        # Convert to Pydantic models
        hits = []
        for hit in result.get("hits", []):
            try:
                hits.append(HackerNewsSearchHit(**hit))
            except Exception as e:
                print(f"Error parsing hit: {e}")
                continue

        return SearchResponse(
            success=True,
            query=request.query,
            total_results=result.get("nbHits", 0),
            page=result.get("page", 0),
            total_pages=result.get("nbPages", 0),
            hits=hits,
            message=f"Found {len(hits)} results on page {request.page}"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to search Hacker News: {str(e)}"
        )


@router.post("/story", response_model=StoryResponse)
async def get_story(request: StoryRequest):
    """
    Get detailed information about a specific story.

    - **story_id**: Hacker News story ID

    Returns complete story details including title, URL, score, and comment count.
    """
    try:
        miner = HackerNewsMiner()
        story = miner.get_story(request.story_id)
        miner.close()

        if not story:
            return StoryResponse(
                success=False,
                error=f"Story not found: {request.story_id}",
                message="Story not found"
            )

        # Convert to Pydantic model
        story_model = HackerNewsStoryModel(**story.to_dict())

        return StoryResponse(
            success=True,
            story=story_model,
            message=f"Successfully fetched story: {story_model.title}"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch story: {str(e)}"
        )


@router.post("/comments", response_model=CommentsResponse)
async def get_comments(request: CommentsRequest):
    """
    Get comments for a specific story.

    - **story_id**: Hacker News story ID
    - **limit**: Maximum number of comments to return
    - **depth**: Comment tree depth to traverse (1 = top-level only)
    - **high_intent_only**: Only return high-intent comments

    Returns story comments with sentiment analysis and high-intent detection.
    """
    try:
        miner = HackerNewsMiner()
        comments = miner.get_comments(
            story_id=request.story_id,
            limit=request.limit,
            depth=request.depth
        )
        miner.close()

        # Filter by high intent if requested
        if request.high_intent_only:
            comments = [c for c in comments if c.is_high_intent]

        # Convert to Pydantic models
        comment_models = [HackerNewsCommentModel(**c.to_dict()) for c in comments]

        # Count high-intent comments
        high_intent_count = sum(1 for c in comment_models if c.is_high_intent)

        return CommentsResponse(
            success=True,
            story_id=request.story_id,
            total_comments=len(comment_models),
            high_intent_count=high_intent_count,
            comments=comment_models,
            message=f"Found {len(comment_models)} comments ({high_intent_count} high-intent)"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch comments: {str(e)}"
        )


@router.post("/story-with-comments", response_model=StoryWithCommentsResponse)
async def get_story_with_comments(request: StoryWithCommentsRequest):
    """
    Get a story with its comments in one request.

    - **story_id**: Hacker News story ID
    - **comment_limit**: Maximum number of comments to return
    - **comment_depth**: Comment tree depth to traverse

    Returns complete story and comments data.
    """
    try:
        miner = HackerNewsMiner()

        # Get story
        story = miner.get_story(request.story_id)
        if not story:
            miner.close()
            return StoryWithCommentsResponse(
                success=False,
                message="Story not found"
            )

        # Get comments
        comments = miner.get_comments(
            story_id=request.story_id,
            limit=request.comment_limit,
            depth=request.comment_depth
        )
        miner.close()

        # Convert to Pydantic models
        story_model = HackerNewsStoryModel(**story.to_dict())
        comment_models = [HackerNewsCommentModel(**c.to_dict()) for c in comments]

        # Count high-intent comments
        high_intent_count = sum(1 for c in comment_models if c.is_high_intent)

        return StoryWithCommentsResponse(
            success=True,
            story=story_model,
            comments=comment_models,
            high_intent_count=high_intent_count,
            message=f"Found {len(comment_models)} comments ({high_intent_count} high-intent)"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch story with comments: {str(e)}"
        )


@router.post("/top-stories", response_model=TopStoriesResponse)
async def get_top_stories(request: TopStoriesRequest):
    """
    Get IDs of current top stories.

    - **limit**: Number of story IDs to return (1-500)

    Returns list of story IDs currently on the front page.
    """
    try:
        miner = HackerNewsMiner()
        story_ids = miner.get_top_stories(limit=request.limit)
        miner.close()

        return TopStoriesResponse(
            success=True,
            story_ids=story_ids,
            message=f"Found {len(story_ids)} top stories"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch top stories: {str(e)}"
        )


@router.post("/new-stories", response_model=TopStoriesResponse)
async def get_new_stories(request: TopStoriesRequest):
    """
    Get IDs of newest stories.

    - **limit**: Number of story IDs to return (1-500)

    Returns list of newest story IDs.
    """
    try:
        miner = HackerNewsMiner()
        story_ids = miner.get_new_stories(limit=request.limit)
        miner.close()

        return TopStoriesResponse(
            success=True,
            story_ids=story_ids,
            message=f"Found {len(story_ids)} new stories"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch new stories: {str(e)}"
        )


@router.post("/best-stories", response_model=TopStoriesResponse)
async def get_best_stories(request: TopStoriesRequest):
    """
    Get IDs of best stories.

    - **limit**: Number of story IDs to return (1-500)

    Returns list of best story IDs.
    """
    try:
        miner = HackerNewsMiner()
        story_ids = miner.get_best_stories(limit=request.limit)
        miner.close()

        return TopStoriesResponse(
            success=True,
            story_ids=story_ids,
            message=f"Found {len(story_ids)} best stories"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch best stories: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """Health check for Hacker News miner"""
    return {"status": "ok", "service": "hackernews-miner"}
