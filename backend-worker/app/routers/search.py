"""
Unified Search Router

Single endpoint for cross-platform search.
Thin layer - delegates to SearchOrchestrator.
"""

from fastapi import APIRouter, HTTPException

from app.models.search import UnifiedSearchRequest, UnifiedSearchResponse
from app.services.search_orchestrator import SearchOrchestrator, AdapterRegistry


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


@router.get("/search/sources")
async def list_sources():
    """List all available search sources."""
    return {
        "sources": AdapterRegistry.available_sources(),
        "total": len(AdapterRegistry.available_sources())
    }
