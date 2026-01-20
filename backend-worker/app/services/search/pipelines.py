"""
Search Pipelines

Defines distinct strategies for executing search requests based on user intent.
Supports optional progress callbacks for real-time streaming.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional

from app.models.search import (
    UnifiedSearchRequest, 
    UnifiedSearchResponse, 
    NormalizedResult,
    SourceMetadata
)
from app.services.search.fetcher import SourceFetcher
from app.services.search.deduplication import ResultDeduplicator
from app.services.search.fusion import FusionEngine
from app.services.search.streaming import (
    ProgressCallback,
    SearchEventType,
    create_event,
)
from app.lib.result_filter import ResultFilter
from app.services.semantic_layer import get_semantic_layer


class SearchPipeline(ABC):
    """Abstract base class for search execution strategies."""
    
    def __init__(self):
        self.fetcher = SourceFetcher()
        self.deduplicator = ResultDeduplicator()
        self.result_filter = ResultFilter()
        self.semantic = get_semantic_layer()
        self.fusion = FusionEngine()

    @abstractmethod
    async def execute(
        self, 
        request: UnifiedSearchRequest,
        on_progress: Optional[ProgressCallback] = None,
    ) -> UnifiedSearchResponse:
        """Execute the search workflow."""
        pass

    def _build_response(
        self,
        request: UnifiedSearchRequest,
        final_results: List[NormalizedResult],
        source_results: List,
        timing_ms: int,
        metadata: str = ""
    ) -> UnifiedSearchResponse:
        """Helper to construct standard response."""
        final_counts: Dict[str, int] = {}
        for result in final_results:
            final_counts[result.source] = final_counts.get(result.source, 0) + 1
            
        return UnifiedSearchResponse(
            success=True,
            query=request.query,
            total_results=len(final_results),
            results=final_results,
            sources_queried=request.sources,
            source_breakdown=[
                SourceMetadata(
                    source=sr.source,
                    success=sr.success,
                    fetched_count=sr.count,
                    final_count=final_counts.get(sr.source, 0),
                    error=sr.error,
                    timing_ms=sr.timing_ms
                ) for sr in source_results
            ],
            timing_ms=timing_ms,
            message=metadata
        )


class KeywordPipeline(SearchPipeline):
    """
    Classic keyword-dominant pipeline.
    Focuses on text matching and engagement metrics.
    """
    
    async def execute(
        self, 
        request: UnifiedSearchRequest,
        on_progress: Optional[ProgressCallback] = None,
    ) -> UnifiedSearchResponse:
        import time
        start_time = time.time()
        filters = request.get_filters()
        
        # 1. Fetch (with progress callback)
        source_results = await self.fetcher.fetch_all(
            request.query, 
            request.sources, 
            filters,
            targets=request.targets,
            on_progress=on_progress,
        )
        
        # Aggregate
        all_results = []
        for sr in source_results:
            all_results.extend(sr.results)
        
        # Emit processing phase
        if on_progress:
            await on_progress(create_event(
                SearchEventType.PROCESSING,
                message="Deduplicating results..."
            ))
            
        # 2. Deduplicate (Strict)
        all_results = self.deduplicator.deduplicate(all_results)
        
        # 3. Filter (Pattern/Quality)
        target_count = filters.limit_per_source * len(request.sources)
        filtered_result = self.result_filter.filter_with_progressive_relaxation(
            results=all_results,
            query=request.query,
            target_count=target_count
        )
        all_results = filtered_result.results
        
        if on_progress:
            await on_progress(create_event(
                SearchEventType.PROCESSING,
                message="Analyzing for duplicates..."
            ))
        
        # 4. Semantic Deduplication (Remove near-duplicates)
        semantic_result = self.semantic.deduplicate(all_results, threshold=0.90)
        all_results = semantic_result.results
        
        # 5. Sort
        all_results = self._sort_results(all_results, filters.sort)
        
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        # Build metadata message
        msg_parts = [
            f"Found {len(all_results)} results",
            f"tier={filtered_result.tier_used}"
        ]
        if semantic_result.duplicates_removed > 0:
            msg_parts.append(f"sem_dupes={semantic_result.duplicates_removed}")
            
        return self._build_response(
            request, 
            all_results, 
            source_results, 
            elapsed_ms, 
            ", ".join(msg_parts)
        )
        
    def _sort_results(self, results: List[NormalizedResult], sort: str) -> List[NormalizedResult]:
        if sort == "date":
            return sorted(results, key=lambda r: r.date, reverse=True)
        elif sort == "engagement":
            return sorted(
                results, 
                key=lambda r: r.engagement.upvotes + r.engagement.comments, 
                reverse=True
            )
        else:  # relevance (already sorted by result_filter or adapter)
            return results


class HybridPipeline(SearchPipeline):
    """
    Intention-aware pipeline using Reciprocal Rank Fusion (RRF).
    Merges Keyword and Semantic rankings based on weights.
    """
    
    # Weight configurations
    PROFILES = {
        "competitor_spy": {"keyword": 0.8, "semantic": 0.2},
        "problem_hunter": {"keyword": 0.2, "semantic": 0.8},
        "balanced":       {"keyword": 0.5, "semantic": 0.5},
    }
    
    async def execute(
        self, 
        request: UnifiedSearchRequest,
        on_progress: Optional[ProgressCallback] = None,
    ) -> UnifiedSearchResponse:
        import time
        start_time = time.time()
        filters = request.get_filters()
        
        # Select weights based on request profile
        profile_name = request.profile if request.profile in self.PROFILES else "balanced"
        weights = self.PROFILES[profile_name]
        
        # 1. Fetch (with progress callback)
        source_results = await self.fetcher.fetch_all(
            request.query,
            request.sources, 
            filters,
            targets=request.targets,
            on_progress=on_progress,
        )
        all_results = []
        for sr in source_results:
            all_results.extend(sr.results)
        
        # Emit processing phase
        if on_progress:
            await on_progress(create_event(
                SearchEventType.PROCESSING,
                message="Processing results..."
            ))
            
        # 2. Results Pre-Processing
        all_results = self.deduplicator.deduplicate(all_results)
        
        filtered_result = self.result_filter.filter_with_progressive_relaxation(
            results=all_results,
            query=request.query,
            target_count=len(all_results)  # mild filtering
        )
        candidates = filtered_result.results
        
        if on_progress:
            await on_progress(create_event(
                SearchEventType.PROCESSING,
                message="Ranking by relevance..."
            ))
        
        # 3. Rank 1: Keyword/Engagement (Traditional)
        keyword_ranked = sorted(
            candidates, 
            key=lambda r: r.engagement.upvotes + r.engagement.comments,
            reverse=True
        )
        
        # 4. Rank 2: Semantic Similarity
        semantic_ranked = self.semantic.rank_by_similarity(
            request.query, 
            candidates
        )
        
        # 5. Fuse (RRF)
        fused_results = self.fusion.reciprocal_rank_fusion(
            rankings=[keyword_ranked, semantic_ranked],
            weights=[weights["keyword"], weights["semantic"]]
        )
        
        if on_progress:
            await on_progress(create_event(
                SearchEventType.PROCESSING,
                message="Finalizing results..."
            ))
        
        # 6. Semantic Deduplication (Post-fusion cleanup)
        semantic_dedupe = self.semantic.deduplicate(fused_results, threshold=0.90)
        final_results = semantic_dedupe.results
        
        # 7. Final Sort (User Override)
        if filters.sort != "relevance":
             final_results = self._sort_override(final_results, filters.sort)
             
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        return self._build_response(
            request, 
            final_results, 
            source_results, 
            elapsed_ms, 
            f"Hybrid Search (k={weights['keyword']}, s={weights['semantic']})"
        )

    def _sort_override(self, results: List[NormalizedResult], sort: str) -> List[NormalizedResult]:
        if sort == "date":
            return sorted(results, key=lambda r: r.date, reverse=True)
        elif sort == "engagement":
             return sorted(
                results, 
                key=lambda r: r.engagement.upvotes + r.engagement.comments, 
                reverse=True
            )
        return results
