"""
Apps Router

Endpoints for app discovery and selection.
Used for the "Search -> Select -> Scrape" workflow.
"""

from typing import List
from fastapi import APIRouter, Query

from app.models.search import AppMetadata
from app.services.miners.google_play_miner import GooglePlayMiner
from app.services.miners.apple_app_store_miner import AppleAppStoreMiner

router = APIRouter(prefix="/api/apps", tags=["apps"])


@router.get("/search", response_model=List[AppMetadata])
async def search_apps(
    query: str = Query(..., min_length=1, max_length=200),
    sources: List[str] = Query(default=["googleplay", "appstore"]),
    limit: int = Query(default=5, ge=1, le=20),
) -> List[AppMetadata]:
    """
    Search for apps across Google Play and App Store.
    
    Returns app metadata for user selection (icons, titles, IDs).
    This is the first step in "Search -> Select -> Scrape".
    """
    results: List[AppMetadata] = []
    
    # Google Play
    if "googleplay" in sources:
        try:
            gp_miner = GooglePlayMiner()
            gp_apps = gp_miner.search(query, limit=limit)
            for app in gp_apps:
                results.append(AppMetadata(
                    id=app.get("appId", ""),
                    title=app.get("title", ""),
                    developer=app.get("developer", ""),
                    icon=app.get("icon", ""),
                    source="googleplay",
                    score=app.get("score", 0.0),
                    ratings_count=app.get("ratings", 0),
                ))
        except Exception as e:
            print(f"[AppsRouter] Google Play error: {e}")
    
    # App Store
    if "appstore" in sources:
        try:
            as_miner = AppleAppStoreMiner()
            as_apps = as_miner.search(query, limit=limit)
            for app in as_apps:
                results.append(AppMetadata(
                    id=app.get("appId", ""),
                    title=app.get("title", ""),
                    developer=app.get("developer", ""),
                    icon=app.get("icon", ""),
                    source="appstore",
                    score=app.get("score", 0.0),
                    ratings_count=app.get("userRatingCount", 0),
                ))
        except Exception as e:
            print(f"[AppsRouter] App Store error: {e}")
    
    return results
