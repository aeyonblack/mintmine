"""
Analytics Router

Provides keyword map and feature category analytics.
"""
from fastapi import APIRouter, HTTPException

from app.models.analytics import (
    KeywordAnalyticsRequest,
    KeywordAnalyticsResponse,
    FeatureAnalyticsRequest,
    FeatureAnalyticsResponse,
)
from app.services.analytics.keyword_analytics import get_keyword_analytics
from app.services.analytics.feature_analytics import get_feature_analytics

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.post("/keywords", response_model=KeywordAnalyticsResponse)
async def keywords_analytics(request: KeywordAnalyticsRequest):
    import logging
    logger = logging.getLogger(__name__)

    try:
        logger.info(f"Keyword analytics request: {len(request.results)} results, query='{request.query[:50]}'")

        analyzer = get_keyword_analytics()
        result = await analyzer.analyze(
            results=request.results,
            query=request.query,
            time_range=request.time_range,
        )

        logger.info(f"Keyword analytics complete: {len(result.keywords)} keywords")
        return result
    except Exception as e:
        logger.error(f"Keyword analytics failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Keyword analytics failed: {str(e)}")


@router.post("/features", response_model=FeatureAnalyticsResponse)
async def features_analytics(request: FeatureAnalyticsRequest):
    try:
        analyzer = get_feature_analytics()
        return analyzer.analyze(
            results=request.results,
            query=request.query,
            time_range=request.time_range,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Feature analytics failed: {str(e)}")
