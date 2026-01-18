"""
Source Fetcher

Executes searches across multiple adapters in parallel.
"""
import asyncio
import time
from typing import List, Dict, Optional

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
        filters: SearchFilters,
        targets: Optional[Dict[str, str]] = None,
    ) -> List[SourceResult]:
        """
        Execute search across all requested sources in parallel.
        
        Args:
            query: Search query
            sources: List of source names
            filters: Search filters
            targets: Optional dict mapping source -> target_id for direct scraping
        """
        valid_sources = [s for s in sources if AdapterRegistry.get(s)]
        
        if not valid_sources:
            return []
        
        # Get target_id for each source (if any)
        targets = targets or {}
            
        tasks = [
            self._search_source(source, query, filters, targets.get(source))
            for source in valid_sources
        ]
        
        return await asyncio.gather(*tasks)
    
    async def _search_source(
        self, 
        source: str, 
        query: str, 
        filters: SearchFilters,
        target_id: Optional[str] = None,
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
            results = await adapter.search(query, filters, target_id=target_id)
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

