"""
Pagination Infrastructure

Source-agnostic pagination utilities for reliable data fetching.
Designed to be reusable across Reddit, HackerNews, ProductHunt, etc.

Core Concepts:
- PaginationConfig: Input parameters for pagination calculation
- PaginationPlan: Output plan specifying how to paginate
- PaginationStrategy: Calculates plans based on different strategies
"""

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class PaginationConfig:
    """
    Configuration for pagination calculation.
    
    This is source-agnostic - the same config structure works for
    Reddit, HackerNews, ProductHunt, or any paginated API.
    
    Attributes:
        requested_limit: Number of results the user wants
        page_size: Maximum results per API request (source-specific)
        time_range: Time filter being applied (affects overfetch needs)
        num_parallel_queries: Number of parallel queries (e.g., 4 for conversation mode)
        max_pages: Hard cap on pagination depth to prevent runaway fetching
    """
    requested_limit: int
    page_size: int = 100
    time_range: Optional[str] = None
    num_parallel_queries: int = 1
    max_pages: int = 5


@dataclass
class PaginationPlan:
    """
    Output of pagination calculation.
    
    Tells the caller exactly how to paginate to achieve reliable results.
    
    Attributes:
        total_pages_needed: Total pages to fetch across all queries
        pages_per_query: Distribution of pages across parallel queries
        per_page_limit: Results to request per page
        total_fetch_target: Expected total results before filtering
        overfetch_multiplier: The multiplier that was applied
    """
    total_pages_needed: int
    pages_per_query: List[int]
    per_page_limit: int
    total_fetch_target: int
    overfetch_multiplier: float
    
    @property
    def total_requests(self) -> int:
        """Total API requests that will be made."""
        return sum(self.pages_per_query)


class PaginationStrategy(ABC):
    """
    Base class for pagination strategies.
    
    Different strategies can be implemented for different use cases:
    - TimeRangePaginationStrategy: Overfetch based on time range
    - FixedMultiplierStrategy: Always use same multiplier
    - AdaptiveStrategy: Adjust based on historical yield data
    
    To add a new source, you don't need to modify this class.
    Just configure the appropriate strategy with source-specific parameters.
    """
    
    @abstractmethod
    def calculate(self, config: PaginationConfig) -> PaginationPlan:
        """
        Calculate the pagination plan for given configuration.
        
        Args:
            config: Pagination configuration
            
        Returns:
            PaginationPlan with detailed fetch instructions
        """
        pass
    
    def distribute_pages(self, total_pages: int, num_queries: int) -> List[int]:
        """
        Distribute pages across multiple parallel queries.
        
        This ensures balanced distribution while handling remainders.
        
        Examples:
            distribute_pages(4, 4) -> [1, 1, 1, 1]
            distribute_pages(6, 4) -> [2, 2, 1, 1]
            distribute_pages(3, 4) -> [1, 1, 1, 0]
        
        Args:
            total_pages: Total pages to distribute
            num_queries: Number of parallel queries
            
        Returns:
            List of page counts per query
        """
        if num_queries <= 0:
            return []
        
        if total_pages <= 0:
            return [0] * num_queries
        
        base_pages = total_pages // num_queries
        extra_pages = total_pages % num_queries
        
        pages_per_query = [base_pages] * num_queries
        
        # Distribute extra pages to first N queries
        for i in range(extra_pages):
            pages_per_query[i] += 1
        
        return pages_per_query


class TimeRangePaginationStrategy(PaginationStrategy):
    """
    Pagination strategy that adjusts overfetch based on time range.
    
    Different time ranges have different content density:
    - 3 months: Only ~25% of yearly results are recent -> need 4x overfetch
    - 6 months: ~40% of yearly results -> need 2.5x overfetch
    - week/month/year: Native filters work -> no overfetch needed
    
    This strategy is designed for sources like Reddit where the API
    doesn't support exact date filtering, requiring post-filter approaches.
    
    Usage:
        strategy = TimeRangePaginationStrategy()
        plan = strategy.calculate(PaginationConfig(
            requested_limit=100,
            time_range="3months",
            num_parallel_queries=4
        ))
    """
    
    # Default multipliers - can be customized per source
    DEFAULT_MULTIPLIERS: Dict[str, float] = {
        "3months": 4.0,    # Recent posts sparse in yearly results
        "6months": 2.5,    # More posts available
        "year": 1.0,       # No post-filtering needed
        "month": 1.0,      # Native filter works
        "week": 1.0,       # Native filter works
        "day": 1.0,        # Native filter works
        "all": 1.0,        # No filtering
    }
    
    def __init__(self, multipliers: Optional[Dict[str, float]] = None):
        """
        Initialize with optional custom multipliers.
        
        Args:
            multipliers: Override default time range multipliers
        """
        self.multipliers = multipliers or self.DEFAULT_MULTIPLIERS.copy()
    
    def get_multiplier(self, time_range: Optional[str]) -> float:
        """Get overfetch multiplier for a time range."""
        if time_range is None:
            return 1.0
        return self.multipliers.get(time_range, 1.0)
    
    def calculate(self, config: PaginationConfig) -> PaginationPlan:
        """
        Calculate pagination plan based on time range.
        
        The algorithm:
        1. Determine overfetch multiplier from time range
        2. Calculate total results needed (limit * multiplier)
        3. Calculate pages needed (total / page_size)
        4. Cap at max_pages
        5. Distribute across parallel queries
        """
        multiplier = self.get_multiplier(config.time_range)
        
        # Calculate total fetch target
        total_fetch_target = math.ceil(config.requested_limit * multiplier)
        
        # Calculate pages needed
        total_pages_needed = math.ceil(total_fetch_target / config.page_size)
        
        # Apply hard cap
        total_pages_needed = min(total_pages_needed, config.max_pages)
        
        # Recalculate actual fetch target after capping
        actual_fetch_target = total_pages_needed * config.page_size
        
        # Distribute across parallel queries
        pages_per_query = self.distribute_pages(
            total_pages_needed, 
            config.num_parallel_queries
        )
        
        return PaginationPlan(
            total_pages_needed=total_pages_needed,
            pages_per_query=pages_per_query,
            per_page_limit=config.page_size,
            total_fetch_target=actual_fetch_target,
            overfetch_multiplier=multiplier
        )


# Convenience function for simple use cases
def calculate_pagination(
    requested_limit: int,
    time_range: str = "week",
    num_queries: int = 1,
    page_size: int = 100,
    max_pages: int = 5
) -> PaginationPlan:
    """
    Convenience function for quick pagination calculation.
    
    Args:
        requested_limit: Number of results user wants
        time_range: Time filter (3months, 6months, week, etc.)
        num_queries: Number of parallel queries (1 for keyword, 4 for conversation)
        page_size: Max results per page (usually 100 for Reddit)
        max_pages: Hard cap on pagination depth
        
    Returns:
        PaginationPlan with fetch instructions
        
    Example:
        plan = calculate_pagination(100, "3months", num_queries=4)
        # plan.pages_per_query = [1, 1, 1, 1]
        # plan.total_requests = 4
    """
    config = PaginationConfig(
        requested_limit=requested_limit,
        page_size=page_size,
        time_range=time_range,
        num_parallel_queries=num_queries,
        max_pages=max_pages
    )
    
    strategy = TimeRangePaginationStrategy()
    return strategy.calculate(config)
