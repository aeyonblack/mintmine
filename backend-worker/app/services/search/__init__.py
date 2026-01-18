"""
Search Package

Contains search pipeline logic and supporting components.
"""

from app.services.search.fetcher import SourceFetcher
from app.services.search.deduplication import ResultDeduplicator
from app.services.search.fusion import FusionEngine
from app.services.search.pipelines import KeywordPipeline, HybridPipeline, SearchPipeline

__all__ = [
    "SourceFetcher",
    "ResultDeduplicator",
    "FusionEngine",
    "SearchPipeline",
    "KeywordPipeline", 
    "HybridPipeline",
]
