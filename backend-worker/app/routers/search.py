"""
Unified Search Router

Single endpoint for cross-platform search.
Thin layer - delegates to SearchOrchestrator.
"""

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.models.search import UnifiedSearchRequest, UnifiedSearchResponse
from app.services.search_orchestrator import SearchOrchestrator
from app.services.adapters import AdapterRegistry


router = APIRouter(prefix="/api", tags=["search"])


@router.post("/search", response_model=UnifiedSearchResponse)
async def unified_search(request: UnifiedSearchRequest):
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
    orchestrator = SearchOrchestrator()
    return await orchestrator.search(request)


@router.post("/search/stream")
async def stream_search(request: UnifiedSearchRequest):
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
    orchestrator = SearchOrchestrator()
    
    async def event_generator():
        async for event in orchestrator.stream_search(request):
            yield event.to_sse()
    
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
