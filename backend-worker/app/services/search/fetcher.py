"""
Source Fetcher

Executes searches across multiple adapters in parallel.
"""
import asyncio
import time
from typing import List

from app.models.search import SearchFilters, SourceResult
from app.services.adapters import AdapterRegistry


class SourceFetcher:
    """
    Handles parallel execution of source adapters.
    """
    
    async def fetch_all(
        self, 
        query: str, 
        sources: List[str], 
        filters: SearchFilters
    ) -> List[SourceResult]:
        """
        Execute search across all requested sources in parallel.
        """
        valid_sources = [s for s in sources if AdapterRegistry.get(s)]
        
        if not valid_sources:
            return []
            
        tasks = [
            self._search_source(source, query, filters)
            for source in valid_sources
        ]
        
        return await asyncio.gather(*tasks)
    
    async def _search_source(
        self, 
        source: str, 
        query: str, 
        filters: SearchFilters
    ) -> SourceResult:
        """Search a single source with error handling."""
        start_time = time.time()
        adapter = AdapterRegistry.get(source)
        
        if not adapter:
            return SourceResult(
                source=source,
                success=False,
                error=f"Unknown source: {source}",
                timing_ms=0
            )
        
        try:
            results = await adapter.search(query, filters)
            elapsed_ms = int((time.time() - start_time) * 1000)
            
            return SourceResult(
                source=source,
                success=True,
                results=results,
                count=len(results),
                timing_ms=elapsed_ms
            )
            
        except Exception as e:
            elapsed_ms = int((time.time() - start_time) * 1000)
            return SourceResult(
                source=source,
                success=False,
                error=str(e),
                timing_ms=elapsed_ms
            )
