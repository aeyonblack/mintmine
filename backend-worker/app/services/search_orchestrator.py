"""
Search Orchestrator

Coordinates parallel searches across multiple sources.
Single responsibility: execute searches and aggregate results.
"""

from app.models.search import (
    UnifiedSearchRequest,
    UnifiedSearchResponse,
)
from app.services.adapters import AdapterRegistry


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

