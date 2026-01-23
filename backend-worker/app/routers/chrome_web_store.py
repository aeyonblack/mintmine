"""
FastAPI router for Chrome Web Store mining.
"""

from fastapi import APIRouter, HTTPException

from app.models.chrome_web_store import (
    SearchRequest,
    SearchResponse,
    ExtensionDetailsRequest,
    ExtensionDetailsResponse,
    ReviewsRequest,
    ReviewsResponse,
    OpportunityScanRequest,
    OpportunityScanResponse,
    ChromeWebStoreSearchResult,
    ChromeWebStoreExtensionModel,
    ChromeWebStoreReviewModel,
    ChromeWebStoreOpportunity
)
from app.services.miners.chrome_web_store_miner import ChromeWebStoreMiner

router = APIRouter(prefix="/api/chrome-web-store", tags=["chrome-web-store"])


@router.post("/search", response_model=SearchResponse)
async def search_extensions(request: SearchRequest):
    """
    Search for extensions on Chrome Web Store.

    - **query**: What to search for (e.g., "CRM extension", "productivity tool")
    - **limit**: Max results (1-100)

    Returns list of extensions with basic info (title, rating, user count, etc.)
    """
    try:
        miner = ChromeWebStoreMiner()
        results = miner.search(query=request.query, limit=request.limit)

        # Convert to Pydantic models
        extensions = [ChromeWebStoreSearchResult(**ext) for ext in results]

        return SearchResponse(
            success=True,
            query=request.query,
            total_results=len(extensions),
            extensions=extensions,
            message=f"Found {len(extensions)} extensions"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to search Chrome Web Store: {str(e)}"
        )


@router.post("/extension", response_model=ExtensionDetailsResponse)
async def get_extension_details(request: ExtensionDetailsRequest):
    """
    Get detailed information about a specific extension.

    - **extension_id**: Chrome Web Store extension ID

    Returns complete extension details including description, ratings, developer info, etc.
    """
    try:
        miner = ChromeWebStoreMiner()
        extension = miner.get_extension_details(request.extension_id)

        if not extension:
            return ExtensionDetailsResponse(
                success=False,
                error=f"Extension not found: {request.extension_id}",
                message="Extension not found"
            )

        # Convert to Pydantic model
        extension_model = ChromeWebStoreExtensionModel(**extension.to_dict())

        return ExtensionDetailsResponse(
            success=True,
            extension=extension_model,
            message=f"Successfully fetched extension: {extension_model.name}"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch extension details: {str(e)}"
        )


@router.post("/reviews", response_model=ReviewsResponse)
async def get_extension_reviews(request: ReviewsRequest):
    """
    Get reviews for a specific extension.

    - **extension_id**: Chrome Web Store extension ID
    - **count**: Number of reviews (1-500)
    - **high_intent_only**: Only return feature requests/complaints

    Returns extension reviews with sentiment analysis and high-intent detection.
    """
    try:
        miner = ChromeWebStoreMiner()
        reviews = miner.get_reviews(
            extension_id=request.extension_id,
            count=request.count
        )

        # Filter by high intent if requested
        if request.high_intent_only:
            reviews = [r for r in reviews if r.is_high_intent]

        # Convert to Pydantic models
        review_models = [ChromeWebStoreReviewModel(**r.to_dict()) for r in reviews]

        # Count high-intent reviews
        high_intent_count = sum(1 for r in review_models if r.is_high_intent)

        return ReviewsResponse(
            success=True,
            extension_id=request.extension_id,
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


@router.post("/opportunities", response_model=OpportunityScanResponse)
async def scan_opportunities(request: OpportunityScanRequest):
    """
    Scan for market opportunities in Chrome Web Store.

    Finds extensions with:
    - High user counts but low ratings (dissatisfied market)
    - Feature request patterns in reviews
    - Potentially abandoned extensions

    - **query**: Search query to scan (optional)
    - **category**: Category to scan (optional)
    - **min_users**: Minimum user count threshold
    - **max_rating**: Maximum rating to consider as opportunity
    - **limit**: Max opportunities to return

    Returns ranked list of market opportunities with analysis.
    """
    try:
        miner = ChromeWebStoreMiner()
        opportunities = miner.scan_opportunities(
            query=request.query,
            category=request.category,
            min_users=request.min_users,
            max_rating=request.max_rating,
            limit=request.limit
        )

        # Convert to Pydantic models
        opportunity_models = [ChromeWebStoreOpportunity(**opp) for opp in opportunities]

        return OpportunityScanResponse(
            success=True,
            total_opportunities=len(opportunity_models),
            opportunities=opportunity_models,
            message=f"Found {len(opportunity_models)} market opportunities"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to scan opportunities: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """Health check for Chrome Web Store miner"""
    return {"status": "ok", "service": "chrome-web-store-miner"}
