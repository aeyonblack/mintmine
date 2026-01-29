"""
Thread Service

Fetches and normalizes thread details across sources.
"""

from .base import ThreadAdapter, get_thread_adapter
from .normalizer import build_comment_tree, format_relative_date

__all__ = [
    "ThreadAdapter",
    "get_thread_adapter",
    "build_comment_tree",
    "format_relative_date",
]
