"""
Thread Adapter Base

Protocol and factory for source-specific thread adapters.
"""

from abc import ABC, abstractmethod
from typing import Literal

from app.models.thread import ThreadDetail


SourceType = Literal["reddit", "hackernews", "producthunt"]


class ThreadAdapter(ABC):
    """
    Base class for source-specific thread adapters.
    
    Each source implements this to fetch and normalize thread data.
    """
    
    @property
    @abstractmethod
    def source_name(self) -> str:
        """Return the source identifier."""
        pass
    
    @abstractmethod
    async def fetch_thread(
        self,
        item_id: str,
        max_comments: int = 100,
        max_depth: int = 10
    ) -> ThreadDetail:
        """
        Fetch complete thread with post and nested comments.
        
        Args:
            item_id: Source-specific item identifier
            max_comments: Maximum comments to fetch
            max_depth: Maximum nesting depth for comments
            
        Returns:
            Normalized ThreadDetail
        """
        pass


def get_thread_adapter(source: SourceType) -> ThreadAdapter:
    """
    Factory function to get the appropriate adapter for a source.
    
    Args:
        source: The source name
        
    Returns:
        ThreadAdapter instance
        
    Raises:
        ValueError if source is not supported
    """
    if source == "reddit":
        from .reddit import RedditThreadAdapter
        return RedditThreadAdapter()
    elif source == "hackernews":
        from .hackernews import HackerNewsThreadAdapter
        return HackerNewsThreadAdapter()
    elif source == "producthunt":
        from .producthunt import ProductHuntThreadAdapter
        return ProductHuntThreadAdapter()
    else:
        raise ValueError(f"Unsupported source: {source}")
