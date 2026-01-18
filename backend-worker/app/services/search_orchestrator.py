"""
Search Orchestrator

Coordinates parallel searches across multiple sources.
Single responsibility: execute searches and aggregate results.
"""

import asyncio
import hashlib
import time
from typing import Dict, List, Set, Type

from app.models.search import (
    UnifiedSearchRequest,
    UnifiedSearchResponse,
    NormalizedResult,
    SourceResult,
    SourceMetadata,
    SearchFilters,
)
from app.services.adapters import (
    SourceAdapter,
    RedditAdapter,
    HackerNewsAdapter,
    GooglePlayAdapter,
    AppleAppStoreAdapter,
    ProductHuntAdapter,
)
from app.lib.result_filter import ResultFilter, FilteredResults
from app.services.semantic_layer import get_semantic_layer


class AdapterRegistry:
    """
    Registry mapping source names to their adapter classes.
    Follows Open/Closed principle - add new sources by registering, not modifying.
    """
    
    _adapters: Dict[str, Type[SourceAdapter]] = {
        "reddit": RedditAdapter,
        "hackernews": HackerNewsAdapter,
        "googleplay": GooglePlayAdapter,
        "appstore": AppleAppStoreAdapter,
        "producthunt": ProductHuntAdapter,
    }
    
    @classmethod
    def get(cls, source_name: str) -> SourceAdapter | None:
        """Get adapter instance for a source."""
        adapter_class = cls._adapters.get(source_name)
        return adapter_class() if adapter_class else None
    
    @classmethod
    def available_sources(cls) -> List[str]:
        """List all available source names."""
        return list(cls._adapters.keys())


class SearchOrchestrator:
    """
    Orchestrates parallel search using intention-aware pipelines.
    
    Delegates execution to specific strategies:
    - KeywordPipeline: Precision-focused (keyword mode)
    - HybridPipeline: Discovery-focused (conversation/hybrid mode)
    """
    
    def __init__(self):
        # Initialize pipelines
        from app.services.search.pipelines import KeywordPipeline, HybridPipeline
        
        self.pipelines = {
            "keyword": KeywordPipeline(),
            "conversation": HybridPipeline(), # Default conversation to Hybrid RRF
            "hybrid": HybridPipeline(),
        }
    
    async def search(self, request: UnifiedSearchRequest) -> UnifiedSearchResponse:
        """
        Execute search using the appropriate pipeline for the request mode.
        """
        # Select pipeline based on mode
        mode = request.mode if request.mode in self.pipelines else "keyword"
        pipeline = self.pipelines[mode]
        
        # Execute
        try:
            return await pipeline.execute(request)
        except Exception as e:
            # Fallback error handling
            return UnifiedSearchResponse(
                success=False,
                query=request.query,
                total_results=0,
                results=[],
                sources_queried=request.sources,
                source_breakdown=[],
                timing_ms=0,
                message=f"Search failed: {str(e)}"
            )

