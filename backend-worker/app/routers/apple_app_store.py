"""
FastAPI router for Apple App Store mining.
"""

from fastapi import APIRouter, HTTPException

from app.models.apple_app_store import (
    SearchRequest,
    SearchResponse,
    AppDetailsRequest,
    AppDetailsResponse,
    ReviewsRequest,
    ReviewsResponse,
    AppleAppStoreSearchResult,
    AppleAppStoreAppModel,
    AppleAppStoreReviewModel
)
from app.services.miners.apple_app_store_miner import AppleAppStoreMiner

router = APIRouter(prefix="/api/apple-app-store", tags=["apple-app-store"])


@router.post("/search", response_model=SearchResponse)
async def search_apps(request: SearchRequest):
    """
    Search for apps on Apple App Store.

    - **query**: What to search for (e.g., "invoicing app", "email marketing")
    - **limit**: Max results (1-100)

    Returns list of apps with basic info (title, rating, price, etc.)
    """
    try:
        miner = AppleAppStoreMiner()
        results = miner.search(query=request.query, limit=request.limit)

        # Convert to Pydantic models
        apps = [AppleAppStoreSearchResult(**app) for app in results]

        return SearchResponse(
            success=True,
            query=request.query,
            total_results=len(apps),
            apps=apps,
            message=f"Found {len(apps)} apps"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to search Apple App Store: {str(e)}"
        )


@router.post("/app", response_model=AppDetailsResponse)
async def get_app_details(request: AppDetailsRequest):
    """
    Get detailed information about a specific app.

    - **app_id**: Apple App Store app ID (numeric, e.g., '375380948')

    Returns complete app details including description, ratings, developer info, etc.
    """
    try:
        miner = AppleAppStoreMiner()
        app = miner.get_app_details(request.app_id)

        if not app:
            return AppDetailsResponse(
                success=False,
                error=f"App not found: {request.app_id}",
                message="App not found"
            )

        # Convert to Pydantic model
        app_model = AppleAppStoreAppModel(**app.to_dict())

        return AppDetailsResponse(
            success=True,
            app=app_model,
            message=f"Successfully fetched app: {app_model.name}"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch app details: {str(e)}"
        )


@router.post("/reviews", response_model=ReviewsResponse)
async def get_app_reviews(request: ReviewsRequest):
    """
    Get reviews for a specific app.

    - **app_id**: Apple App Store app ID
    - **count**: Number of reviews (1-500)
    - **high_intent_only**: Only return feature requests/complaints

    Returns app reviews with sentiment analysis and high-intent detection.
    """
    try:
        miner = AppleAppStoreMiner()
        reviews = miner.get_reviews(
            app_id=request.app_id,
            count=request.count
        )

        # Filter by high intent if requested
        if request.high_intent_only:
            reviews = [r for r in reviews if r.is_high_intent]

        # Convert to Pydantic models
        review_models = [AppleAppStoreReviewModel(**r.to_dict()) for r in reviews]

        # Count high-intent reviews
        high_intent_count = sum(1 for r in review_models if r.is_high_intent)

        return ReviewsResponse(
            success=True,
            app_id=request.app_id,
            total_reviews=len(review_models),
            high_intent_count=high_intent_count,
            reviews=review_models,
            message=f"Found {len(review_models)} reviews ({high_intent_count} high-intent)"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch reviews: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """Health check for Apple App Store miner"""
    return {"status": "ok", "service": "apple-app-store-miner"}
