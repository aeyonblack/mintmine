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
    SourceMetadata,
    SearchFilters,
    compute_fetch_limit_per_source,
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
from app.services.analytics.enrichment_pipeline import get_enrichment_pipeline


class SearchPipeline(ABC):
    """Abstract base class for search execution strategies."""
    
    def __init__(self):
        self.fetcher = SourceFetcher()
        self.deduplicator = ResultDeduplicator()
        self.result_filter = ResultFilter()
        self.semantic = get_semantic_layer()
        self.fusion = FusionEngine()
        self.enrichment = get_enrichment_pipeline()

    @abstractmethod
    async def execute(
        self,
        request: UnifiedSearchRequest,
        on_progress: Optional[ProgressCallback] = None,
    ) -> UnifiedSearchResponse:
        """Execute the search workflow."""
        pass

    def _aggregate_source_results(
        self,
        source_results: List
    ) -> List:
        """
        Aggregate multiple SourceResult objects for the same source.
        Used when query expansion creates duplicate source entries.

        For each unique source:
        - Sum all fetched_counts
        - Keep the highest timing_ms
        - Combine all results (deduplication happens at result level)
        - Use first success/error status
        """
        from collections import defaultdict
        from app.services.search.fetcher import SourceResult

        aggregated: Dict[str, Dict] = defaultdict(lambda: {
            'source': '',
            'success': True,
            'results': [],
            'count': 0,
            'timing_ms': 0,
            'error': None
        })

        for sr in source_results:
            agg = aggregated[sr.source]
            agg['source'] = sr.source
            agg['success'] = agg['success'] and sr.success
            agg['results'].extend(sr.results)
            agg['count'] += sr.count
            agg['timing_ms'] = max(agg['timing_ms'], sr.timing_ms)
            if sr.error and not agg['error']:
                agg['error'] = sr.error

        return [
            SourceResult(
                source=agg['source'],
                success=agg['success'],
                results=agg['results'],
                count=agg['count'],
                timing_ms=agg['timing_ms'],
                error=agg['error']
            )
            for agg in aggregated.values()
        ]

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

    def _build_fetch_filters(
        self,
        filters: SearchFilters,
        *,
        source_count: int,
        num_expanded_queries: int = 1,
    ) -> SearchFilters:
        fetch_limit_per_source = compute_fetch_limit_per_source(
            result_limit=filters.result_limit,
            source_count=source_count,
            time_range=filters.time_range,
        )
        return filters.model_copy(
            update={
                "limit_per_source": fetch_limit_per_source,
                "num_expanded_queries": num_expanded_queries,
            }
        )

    def _cap_results(
        self,
        results: List[NormalizedResult],
        *,
        result_limit: int,
    ) -> List[NormalizedResult]:
        return results[:result_limit]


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
        fetch_filters = self._build_fetch_filters(filters, source_count=len(request.sources))

        # 1. Fetch (with progress callback)
        source_results = await self.fetcher.fetch_all(
            request.query,
            request.sources,
            fetch_filters,
            targets=request.targets,
            on_progress=on_progress,
        )

        # Aggregate
        all_results = []
        for sr in source_results:
            all_results.extend(sr.results)

        # For review mining with targets, skip aggressive filtering
        # User wants exactly what they requested
        is_targeted_review_mining = request.targets and request.mode == "review_mining"

        if is_targeted_review_mining:
            # Only do strict deduplication (source+ID only, preserve similar content)
            if on_progress:
                await on_progress(create_event(
                    SearchEventType.PROCESSING,
                    message="Finalizing results..."
                ))

            all_results = self.deduplicator.deduplicate(all_results, strict_only=True)

            # Enrich with sentiment and signal strength
            all_results = self.enrichment.enrich(all_results)

            all_results = self._sort_results(all_results, filters.sort)
            all_results = self._cap_results(all_results, result_limit=filters.result_limit)

            elapsed_ms = int((time.time() - start_time) * 1000)

            return self._build_response(
                request,
                all_results,
                source_results,
                elapsed_ms,
                f"Review Mining: {len(all_results)} reviews"
            )

        # Standard keyword search with full filtering pipeline
        if on_progress:
            await on_progress(create_event(
                SearchEventType.PROCESSING,
                message="Deduplicating results..."
            ))

        # 2. Deduplicate (Strict)
        all_results = self.deduplicator.deduplicate(all_results)

        # 3. Filter (Pattern/Quality)
        target_count = filters.result_limit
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

        # 5. Enrich with sentiment and signal strength
        all_results = self.enrichment.enrich(all_results)

        # 6. Sort
        all_results = self._sort_results(all_results, filters.sort)
        all_results = self._cap_results(all_results, result_limit=filters.result_limit)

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
    Intention-aware pipeline using semantic search enhancements.
    
    Flow:
    1. Query Expansion (ChatGPT) - optional, for conversational queries
    2. Parallel Fetch from sources
    3. Bi-Encoder Relevance Filter (threshold 0.35)
    4. Cross-Encoder Rerank (top 50)
    5. Final Sort
    """
    
    # Relevance threshold for bi-encoder filtering
    RELEVANCE_THRESHOLD = 0.35
    
    # Max results to rerank with cross-encoder (will use min of this and user's limit)
    CROSS_ENCODER_MAX = 100
    
    # Sources that use target_id (app stores) - skip expansion for these
    TARGETED_SOURCES = {"googleplay", "appstore"}
    
    async def execute(
        self, 
        request: UnifiedSearchRequest,
        on_progress: Optional[ProgressCallback] = None,
    ) -> UnifiedSearchResponse:
        import time
        import logging
        logger = logging.getLogger(__name__)
        start_time = time.time()
        filters = request.get_filters()
        fetch_filters = self._build_fetch_filters(filters, source_count=len(request.sources))
        
        # Separate sources into targeted (app stores with target_id) and query-based
        targets = request.targets or {}
        targeted_sources = [s for s in request.sources if s in self.TARGETED_SOURCES and s in targets]
        query_sources = [s for s in request.sources if s not in targeted_sources]
        
        # Determine if we should use query expansion (for conversational queries)
        # Only expand for query-based sources (not app stores with target_id)
        use_expansion = query_sources and self._should_expand_query(request.query)
        search_queries = [request.query]
        
        # 1. Query Expansion (for conversational mode, non-targeted sources only)
        if use_expansion:
            if on_progress:
                await on_progress(create_event(
                    SearchEventType.PROCESSING,
                    message="Understanding your query..."
                ))
            
            try:
                from app.services.query_expander import expand_query
                search_queries = await expand_query(request.query, num_expansions=3)
                logger.info(f"Expanded queries: {search_queries}")
                
                # Notify about expansion success
                if on_progress and len(search_queries) > 1:
                    await on_progress(create_event(
                        SearchEventType.PROCESSING,
                        message=f"Searching with {len(search_queries)} query variations..."
                    ))
            except Exception as e:
                logger.warning(f"Query expansion failed: {e}")
        
        all_results = []
        source_results_combined = []
        
        # 2a. Fetch from TARGETED sources (app stores with target_id) using original query
        if targeted_sources:
            if on_progress:
                await on_progress(create_event(
                    SearchEventType.PROCESSING,
                    message=f"Fetching reviews from {', '.join(targeted_sources)}..."
                ))
            
            targeted_results = await self.fetcher.fetch_all(
                request.query,
                targeted_sources,
                fetch_filters,
                targets=targets,
                on_progress=on_progress,
            )
            source_results_combined.extend(targeted_results)
            for sr in targeted_results:
                all_results.extend(sr.results)
        
        # 2b. Fetch from QUERY-BASED sources using all expanded queries in parallel
        if query_sources:
            import asyncio
            import math
            
            # Calculate per-query limit to respect user's overall limit
            # Formula: (limit / num_queries) * buffer_factor
            # Buffer accounts for deduplication losses
            num_queries = len(search_queries)
            buffer_factor = 1.5 if num_queries > 1 else 1.0
            per_query_limit = math.ceil(fetch_filters.limit_per_source / num_queries * buffer_factor)
            
            # Cap at source limits to avoid rate limiting issues
            SOURCE_CAPS = {
                "reddit": 200,
                "hackernews": 300,
                "producthunt": 20,
            }
            max_source_cap = max(SOURCE_CAPS.get(s, 100) for s in query_sources)
            per_query_limit = min(per_query_limit, max_source_cap)
            
            # Create adjusted filters for query expansion using Pydantic's model_copy
            adjusted_filters = fetch_filters.model_copy(update={
                "limit_per_source": per_query_limit,
                "num_expanded_queries": num_queries
            })
            
            logger.info(
                f"Query expansion: {num_queries} queries, per-query limit: {per_query_limit} "
                f"(result limit: {filters.result_limit}, base fetch limit: {fetch_filters.limit_per_source})"
            )
            
            # Emit progress for multi-source fetch
            if on_progress:
                source_names = ', '.join(query_sources)
                if len(search_queries) > 1:
                    await on_progress(create_event(
                        SearchEventType.PROCESSING,
                        message=f"Searching {source_names}..."
                    ))
            
            async def fetch_with_query(query: str):
                return await self.fetcher.fetch_all(
                    query,
                    query_sources,
                    adjusted_filters,  # Use adjusted filters with distributed limit
                    targets=None,  # No targets for query-based sources
                    on_progress=on_progress if query == search_queries[0] else None,  # Only first query shows progress
                )
            
            # Run all expanded queries in parallel
            multi_results = await asyncio.gather(*[
                fetch_with_query(q) for q in search_queries
            ])
            
            # Flatten results from all queries
            seen_ids = set()
            for query_results in multi_results:
                source_results_combined.extend(query_results)
                for sr in query_results:
                    for result in sr.results:
                        # Dedupe by ID across query runs
                        if result.id not in seen_ids:
                            seen_ids.add(result.id)
                            all_results.append(result)
            
            logger.info(f"Multi-query fetch: {len(search_queries)} queries -> {len(all_results)} unique results")
        
        if on_progress:
            await on_progress(create_event(
                SearchEventType.PROCESSING,
                message="Processing results..."
            ))
            
        # 3. Initial Deduplication
        all_results = self.deduplicator.deduplicate(all_results)
        
        # 4. Spam/Quality Filter
        filtered_result = self.result_filter.filter_with_progressive_relaxation(
            results=all_results,
            query=request.query,
            target_count=filters.result_limit
        )
        candidates = filtered_result.results
        
        if on_progress:
            await on_progress(create_event(
                SearchEventType.PROCESSING,
                message="Ranking by relevance..."
            ))
        
        # 5. Bi-Encoder Relevance Filter (threshold 0.35)
        relevant_results = self.semantic.filter_by_relevance(
            request.query,
            candidates,
            threshold=self.RELEVANCE_THRESHOLD
        )
        
        # If too few results, use lower threshold
        if len(relevant_results) < 10 and len(candidates) >= 10:
            relevant_results = self.semantic.filter_by_relevance(
                request.query,
                candidates,
                threshold=0.25  # Relaxed fallback
            )
        
        if on_progress:
            await on_progress(create_event(
                SearchEventType.PROCESSING,
                message="Deep ranking with AI..."
            ))
        
        # 6. Cross-Encoder Rerank the top slice, then append the remaining
        cross_encoder_k = min(self.CROSS_ENCODER_MAX, filters.result_limit)
        reranked_top = self.semantic.rerank_cross_encoder(
            request.query,
            relevant_results,
            top_k=cross_encoder_k
        )
        reranked_ids = {result.id for result in reranked_top}
        reranked = reranked_top + [result for result in relevant_results if result.id not in reranked_ids]
        
        # 7. Semantic Deduplication (Post-rerank cleanup)
        semantic_dedupe = self.semantic.deduplicate(reranked, threshold=0.90)
        final_results = semantic_dedupe.results

        # 8. Enrich with sentiment and signal strength
        final_results = self.enrichment.enrich(final_results)

        # 9. Final Sort (User Override)
        if filters.sort != "relevance":
            final_results = self._sort_override(final_results, filters.sort)
        
        final_results = self._cap_results(final_results, result_limit=filters.result_limit)
        
        if on_progress:
            await on_progress(create_event(
                SearchEventType.PROCESSING,
                message="Finalizing results..."
            ))
             
        elapsed_ms = int((time.time() - start_time) * 1000)

        expansion_note = f", expanded={len(search_queries)}" if use_expansion else ""

        # Aggregate source results to remove duplicates from query expansion
        source_results_aggregated = self._aggregate_source_results(source_results_combined)

        return self._build_response(
            request,
            final_results,
            source_results_aggregated,  # Use aggregated instead of combined
            elapsed_ms,
            f"Semantic Search (threshold={self.RELEVANCE_THRESHOLD}{expansion_note})"
        )
    
    def _should_expand_query(self, query: str) -> bool:
        """
        Determine if query should be expanded.
        
        Expand if query looks conversational (contains question words,
        is longer than a few words, etc.)
        """
        query_lower = query.lower()
        
        # Question indicators
        if any(q in query_lower for q in ['why', 'how', 'what', 'which', 'should', 'would', 'could']):
            return True
        
        # Longer queries are more likely to be conversational
        if len(query.split()) >= 5:
            return True
        
        return False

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
