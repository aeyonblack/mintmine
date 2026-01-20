"""
Source Fetcher

Executes searches across multiple adapters in parallel.
Supports optional progress callbacks for real-time streaming.
"""
import asyncio
import time
from typing import List, Dict, Optional

from app.models.search import SearchFilters, SourceResult
from app.services.adapters import AdapterRegistry
from app.services.search.streaming import (
    ProgressCallback,
    SearchEventType,
    create_event,
)


class SourceFetcher:
    """
    Handles parallel execution of source adapters.
    
    Supports optional progress callbacks for streaming updates.
    """
    
    async def fetch_all(
        self, 
        query: str, 
        sources: List[str], 
        filters: SearchFilters,
        targets: Optional[Dict[str, str]] = None,
        on_progress: Optional[ProgressCallback] = None,
    ) -> List[SourceResult]:
        """
        Execute search across all requested sources in parallel.
        
        Args:
            query: Search query
            sources: List of source names
            filters: Search filters
            targets: Optional dict mapping source -> target_id for direct scraping
            on_progress: Optional callback for progress updates
        """
        valid_sources = [s for s in sources if AdapterRegistry.get(s)]
        
        if not valid_sources:
            return []
        
        targets = targets or {}
            
        tasks = [
            self._search_source(source, query, filters, targets.get(source), on_progress)
            for source in valid_sources
        ]
        
        return await asyncio.gather(*tasks)
    
    async def _search_source(
        self, 
        source: str, 
        query: str, 
        filters: SearchFilters,
        target_id: Optional[str] = None,
        on_progress: Optional[ProgressCallback] = None,
    ) -> SourceResult:
        """Search a single source with error handling and progress reporting."""
        # Emit start event
        if on_progress:
            await on_progress(create_event(
                SearchEventType.SOURCE_START,
                source=source,
                message=f"Searching {source}..."
            ))
        
        start_time = time.time()
        adapter = AdapterRegistry.get(source)
        
        if not adapter:
            result = SourceResult(
                source=source,
                success=False,
                error=f"Unknown source: {source}",
                timing_ms=0
            )
            if on_progress:
                await on_progress(create_event(
                    SearchEventType.SOURCE_COMPLETE,
                    source=source,
                    message=f"{source} failed: unknown adapter",
                    count=0
                ))
            return result
        
        try:
            results = await adapter.search(query, filters, target_id=target_id)
            elapsed_ms = int((time.time() - start_time) * 1000)
            
            result = SourceResult(
                source=source,
                success=True,
                results=results,
                count=len(results),
                timing_ms=elapsed_ms
            )
            
            # Emit complete event
            if on_progress:
                await on_progress(create_event(
                    SearchEventType.SOURCE_COMPLETE,
                    source=source,
                    message=f"{source} complete",
                    count=len(results)
                ))
            
            return result
            
        except Exception as e:
            elapsed_ms = int((time.time() - start_time) * 1000)
            
            result = SourceResult(
                source=source,
                success=False,
                error=str(e),
                timing_ms=elapsed_ms
            )
            
            # Emit complete event (with error)
            if on_progress:
                await on_progress(create_event(
                    SearchEventType.SOURCE_COMPLETE,
                    source=source,
                    message=f"{source} error: {str(e)[:50]}",
                    count=0
                ))
            
            return result
