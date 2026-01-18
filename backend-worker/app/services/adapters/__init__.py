"""
Source Adapters Package

Provides uniform interface for all data sources.
"""

from app.services.adapters.base import SourceAdapter
from app.services.adapters.reddit import RedditAdapter
from app.services.adapters.hackernews import HackerNewsAdapter
from app.services.adapters.googleplay import GooglePlayAdapter
from app.services.adapters.appstore import AppleAppStoreAdapter
from app.services.adapters.producthunt import ProductHuntAdapter

__all__ = [
    "SourceAdapter",
    "RedditAdapter",
    "HackerNewsAdapter",
    "GooglePlayAdapter",
    "AppleAppStoreAdapter",
    "ProductHuntAdapter",
]
