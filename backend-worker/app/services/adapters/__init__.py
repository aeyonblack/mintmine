"""
Source Adapters Package

Provides uniform interface for all data sources.
"""

from typing import Dict, List, Type

from app.services.adapters.base import SourceAdapter
from app.services.adapters.reddit import RedditAdapter
from app.services.adapters.hackernews import HackerNewsAdapter
from app.services.adapters.googleplay import GooglePlayAdapter
from app.services.adapters.appstore import AppleAppStoreAdapter
from app.services.adapters.producthunt import ProductHuntAdapter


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


__all__ = [
    "SourceAdapter",
    "RedditAdapter",
    "HackerNewsAdapter",
    "GooglePlayAdapter",
    "AppleAppStoreAdapter",
    "ProductHuntAdapter",
    "AdapterRegistry",
]

