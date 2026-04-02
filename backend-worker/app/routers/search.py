"""
Unified Search Router

Single endpoint for cross-platform search.
Thin layer - delegates to SearchOrchestrator.
"""

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.lib.user_context import resolve_user_context
from app.models.search import UnifiedSearchRequest, UnifiedSearchResponse
from app.models.user import User
from app.services.search_orchestrator import SearchOrchestrator
from app.services.adapters import AdapterRegistry
from app.services.billing.catalog import UsageMetricKey
from app.services.billing.entitlements import enforce_search_request
from app.services.billing.usage_audit import record_metered_usage


router = APIRouter(prefix="/api", tags=["search"])


def _get_request_user(db: Session, request: Request) -> User:
    user_ctx = resolve_user_context(request)
    user = db.query(User).filter(User.id == user_ctx.user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/search", response_model=UnifiedSearchResponse)
async def unified_search(payload: UnifiedSearchRequest, request: Request, db: Session = Depends(get_db)):
    """
    Search across multiple platforms in parallel.
    
    **Sources available:**
    - `reddit` - Reddit posts
    - `hackernews` - Hacker News stories
    - `googleplay` - Google Play reviews (aggregates from top matching apps)
    - `appstore` - Apple App Store reviews
    - `producthunt` - Product Hunt posts
    
    **Example:**
    ```json
    {
      "query": "project management tools",
      "sources": ["reddit", "hackernews"],
      "filters": {
        "time_range": "week",
        "limit_per_source": 50
      }
    }
    ```
    
    Returns normalized results with consistent format across all sources.
    """
    user = _get_request_user(db, request)
    search_request = payload.get_filters()
    entitlements = enforce_search_request(
        db,
        user,
        mode=payload.mode,
        sources=payload.sources,
        time_range=search_request.time_range,
        result_limit=search_request.result_limit,
        limit_per_source=search_request.limit_per_source,
    )

    orchestrator = SearchOrchestrator()
    response = await orchestrator.search(payload)
    if response.success and entitlements.subscription is not None and entitlements.plan is not None:
        record_metered_usage(
            db,
            subscription=entitlements.subscription,
            plan=entitlements.plan,
            metric_key=UsageMetricKey.SEARCH_REQUESTS,
            event_name="search.manual",
            metadata={
                "mode": payload.mode,
                "sources": payload.sources,
                "time_range": search_request.time_range,
                "result_limit": search_request.result_limit,
                "streaming": False,
            },
        )
        db.commit()
    return response


@router.post("/search/stream")
async def stream_search(payload: UnifiedSearchRequest, request: Request, db: Session = Depends(get_db)):
    """
    Stream search progress in real-time.
    
    Returns Server-Sent Events (SSE) with progress updates:
    - `source_start`: A source adapter started searching
    - `source_complete`: A source adapter finished
    - `processing`: Post-fetch processing phase
    - `result`: Final search results
    
    **Usage with JavaScript:**
    ```javascript
    const response = await fetch('/api/search/stream', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: '...', sources: ['reddit'] })
    });
    
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      const events = decoder.decode(value).split('\\n\\n');
      // Parse and handle each event
    }
    ```
    """
    user = _get_request_user(db, request)
    search_request = payload.get_filters()
    entitlements = enforce_search_request(
        db,
        user,
        mode=payload.mode,
        sources=payload.sources,
        time_range=search_request.time_range,
        result_limit=search_request.result_limit,
        limit_per_source=search_request.limit_per_source,
    )
    orchestrator = SearchOrchestrator()
    
    async def event_generator():
        saw_result = False
        async for event in orchestrator.stream_search(payload):
            if event.type.value == "result":
                saw_result = True
            yield event.to_sse()
        if saw_result and entitlements.subscription is not None and entitlements.plan is not None:
            record_metered_usage(
                db,
                subscription=entitlements.subscription,
                plan=entitlements.plan,
                metric_key=UsageMetricKey.SEARCH_REQUESTS,
                event_name="search.manual",
                metadata={
                    "mode": payload.mode,
                    "sources": payload.sources,
                    "time_range": search_request.time_range,
                    "result_limit": search_request.result_limit,
                    "streaming": True,
                },
            )
            db.commit()
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable buffering in nginx
        }
    )


@router.get("/search/sources")
async def list_sources():
    """List all available search sources."""
    return {
        "sources": AdapterRegistry.available_sources(),
        "total": len(AdapterRegistry.available_sources())
    }
