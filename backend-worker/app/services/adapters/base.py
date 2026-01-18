"""
Source Adapter Protocol

Defines the interface all source adapters must implement.
This enables the orchestrator to treat all sources uniformly.
"""

from abc import ABC, abstractmethod
from typing import List
from app.models.search import NormalizedResult, SearchFilters


class SourceAdapter(ABC):
    """
    Abstract base for platform-specific search adapters.
    
    Each adapter is responsible for:
    1. Calling its platform's API/scraper
    2. Converting results to NormalizedResult format
    """
    
    @property
    @abstractmethod
    def source_name(self) -> str:
        """Identifier for this source (e.g., 'reddit', 'hackernews')."""
        pass
    
    @abstractmethod
    async def search(
        self, 
        query: str, 
        filters: SearchFilters
    ) -> List[NormalizedResult]:
        """
        Execute search and return normalized results.
        
        Args:
            query: Search query string
            filters: Search filters (time range, limit, etc.)
            
        Returns:
            List of NormalizedResult objects
        """
        pass
