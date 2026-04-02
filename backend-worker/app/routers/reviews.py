"""
Reviews Router

Paginated review fetching for review mining mode.
Supports cursor-based pagination for Google Play and App Store.
"""

from typing import Optional, Literal
from fastapi import APIRouter, Query, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.lib.user_context import resolve_user_context
from app.models.search import NormalizedResult
from app.models.user import User
from app.services.miners.google_play_miner import GooglePlayMiner
from app.services.miners.apple_app_store_miner import AppleAppStoreMiner
from app.services.adapters.googleplay import GooglePlayAdapter
from app.services.adapters.appstore import AppleAppStoreAdapter
from app.services.billing.catalog import UsageMetricKey
from app.services.billing.entitlements import enforce_reviews_request
from app.services.billing.usage_audit import record_metered_usage

router = APIRouter(prefix="/api/reviews", tags=["reviews"])


class PaginatedReviewsResponse(BaseModel):
    """Response for paginated reviews."""
    reviews: list[NormalizedResult]
    next_cursor: Optional[str] = Field(
        None,
        description="Cursor for next page. None if no more reviews available."
    )
    has_more: bool = Field(description="Whether more reviews are available")
    total_fetched: int = Field(description="Number of reviews in this response")


def _get_request_user(db: Session, request: Request) -> User:
    user_ctx = resolve_user_context(request)
    user = db.query(User).filter(User.id == user_ctx.user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("", response_model=PaginatedReviewsResponse)
async def get_reviews(
    app_id: str = Query(..., description="App ID (e.g., 'com.openai.chatgpt' or '6448311069')"),
    source: Literal["googleplay", "appstore"] = Query(..., description="App store source"),
    limit: int = Query(default=50, ge=1, le=200, description="Reviews per page"),
    cursor: Optional[str] = Query(None, description="Pagination cursor from previous response"),
    request: Request = None,
    db: Session = Depends(get_db),
) -> PaginatedReviewsResponse:
    """
    Fetch paginated reviews for a specific app.

    **Usage:**
    1. Initial request: `GET /api/reviews?app_id=X&source=googleplay&limit=100`
    2. Next page: `GET /api/reviews?app_id=X&source=googleplay&limit=50&cursor=ABC`
    3. Continue until `has_more=false`

    **Cursor format:**
    - Google Play: continuation token from google-play-scraper
    - App Store: offset-based (internal tracking)
    """
    print(f"[ReviewsRouter] Fetching {limit} reviews for {app_id} ({source})")
    user = _get_request_user(db, request)
    entitlements = enforce_reviews_request(db, user, source=source)

    try:
        if source == "googleplay":
            response = await _fetch_googleplay_reviews(app_id, limit, cursor)
        elif source == "appstore":
            response = await _fetch_appstore_reviews(app_id, limit, cursor)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported source: {source}")
        if entitlements.subscription is not None and entitlements.plan is not None:
            record_metered_usage(
                db,
                subscription=entitlements.subscription,
                plan=entitlements.plan,
                metric_key=UsageMetricKey.SEARCH_REQUESTS,
                event_name="search.reviews_page",
                metadata={
                    "source": source,
                    "app_id": app_id,
                    "limit": limit,
                    "cursor": bool(cursor),
                },
            )
            db.commit()
        return response
    except Exception as e:
        print(f"[ReviewsRouter] Error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch reviews: {str(e)}")


async def _fetch_googleplay_reviews(
    app_id: str,
    limit: int,
    cursor: Optional[str]
) -> PaginatedReviewsResponse:
    """Fetch Google Play reviews with continuation token."""
    from google_play_scraper import reviews, Sort
    import pickle
    import base64

    # Deserialize cursor if provided
    continuation_token_obj = None
    if cursor:
        try:
            continuation_token_obj = pickle.loads(base64.b64decode(cursor))
        except Exception as e:
            print(f"[ReviewsRouter] Failed to deserialize cursor: {e}")
            continuation_token_obj = None

    # Google Play API uses continuation_token for pagination
    result, continuation_token = reviews(
        app_id,
        lang='en',
        country='us',
        sort=Sort.NEWEST,
        count=limit,
        continuation_token=continuation_token_obj  # None for first request
    )

    print(f"[ReviewsRouter] Google Play: fetched {len(result)} reviews, continuation={continuation_token is not None}")

    # Use adapter to normalize reviews
    adapter = GooglePlayAdapter()
    miner = GooglePlayMiner()

    # Get app name and icon for normalization
    try:
        app_details = miner.get_app_details(app_id)
        app_name = app_details.title if app_details else app_id
        app_icon = app_details.icon_url if app_details else None
    except:
        app_name = app_id
        app_icon = None

    # Convert raw reviews to GooglePlayReview objects then normalize
    normalized_reviews = []
    for raw_review in result:
        try:
            gp_review = miner._parse_review(raw_review)
            normalized = adapter._to_normalized(gp_review, app_name, app_icon)
            normalized_reviews.append(normalized)
        except Exception as e:
            print(f"[ReviewsRouter] Failed to parse review: {e}")
            continue

    # Serialize continuation token for next request
    next_cursor = None
    if continuation_token is not None:
        try:
            next_cursor = base64.b64encode(pickle.dumps(continuation_token)).decode('utf-8')
        except Exception as e:
            print(f"[ReviewsRouter] Failed to serialize continuation token: {e}")

    return PaginatedReviewsResponse(
        reviews=normalized_reviews,
        next_cursor=next_cursor,
        has_more=continuation_token is not None,
        total_fetched=len(normalized_reviews)
    )


async def _fetch_appstore_reviews(
    app_id: str,
    limit: int,
    cursor: Optional[str]
) -> PaginatedReviewsResponse:
    """
    Fetch App Store reviews with pagination.

    Note: App Store scraper doesn't support native pagination cursors,
    so we fetch reviews and slice them. This is less efficient but works.
    For production, consider caching or streaming approach.
    """
    # Parse cursor as offset (default to 0)
    offset = int(cursor) if cursor else 0

    print(f"[ReviewsRouter] App Store: offset={offset}, limit={limit}")

    # Use miner and adapter
    adapter = AppleAppStoreAdapter()
    miner = AppleAppStoreMiner()

    # Get app name and icon for normalization
    try:
        app_details = miner.get_app_details(app_id)
        app_name = app_details.name if app_details else app_id
        app_icon = app_details.icon_url if app_details else None
    except Exception as e:
        print(f"[ReviewsRouter] Failed to get app details: {e}")
        app_name = app_id
        app_icon = None

    # Fetch reviews using miner (it handles the scraping internally)
    # We need to fetch offset + limit reviews to get the right slice
    fetch_count = offset + limit

    try:
        all_reviews = miner.get_reviews(app_id, count=fetch_count)

        # Slice to get only the requested page
        paginated_reviews = all_reviews[offset:offset + limit]

        print(f"[ReviewsRouter] App Store: fetched {len(all_reviews)} total, returning {len(paginated_reviews)} (offset={offset})")

        # Convert to normalized format
        normalized_reviews = []
        for review in paginated_reviews:
            try:
                normalized = adapter._to_normalized(review, app_name, app_icon)
                normalized_reviews.append(normalized)
            except Exception as e:
                print(f"[ReviewsRouter] Failed to normalize review: {e}")
                continue

        # Calculate next cursor
        next_offset = offset + len(paginated_reviews)
        # For App Store, we don't know total count easily, so we check if we got fewer than requested
        has_more = len(paginated_reviews) == limit  # If we got full batch, assume more available
        next_cursor = str(next_offset) if has_more else None

        return PaginatedReviewsResponse(
            reviews=normalized_reviews,
            next_cursor=next_cursor,
            has_more=has_more,
            total_fetched=len(normalized_reviews)
        )
    except Exception as e:
        print(f"[ReviewsRouter] Error fetching App Store reviews: {e}")
        raise
