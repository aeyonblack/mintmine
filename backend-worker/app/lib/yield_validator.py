"""
Yield Validation

Source-agnostic utilities for validating that fetched results
meet the user's expectations after filtering.

This is critical for trust: users expect to get what they asked for.
If we can only return 38/100 results, they need to know why.
"""

from dataclasses import dataclass
from typing import List, Optional, Any


@dataclass
class YieldResult:
    """
    Result of yield validation.
    
    Attributes:
        success: Whether yield meets the threshold
        actual_count: Number of results after filtering
        requested_count: Number of results user requested
        yield_ratio: actual / requested (0.0 to 1.0+)
        warning: Human-readable warning if yield is low
    """
    success: bool
    actual_count: int
    requested_count: int
    yield_ratio: float
    warning: Optional[str] = None
    
    @property
    def shortfall(self) -> int:
        """How many results we're missing."""
        return max(0, self.requested_count - self.actual_count)
    
    @property
    def yield_percentage(self) -> float:
        """Yield as a percentage."""
        return self.yield_ratio * 100


class YieldValidator:
    """
    Validates that result yield meets expectations.
    
    This is source-agnostic - works for any data source where
    filtering may reduce the result count.
    
    Usage:
        validator = YieldValidator(threshold=0.9)
        result = validator.validate(
            results=filtered_posts,
            requested=100,
            context="3months filter"
        )
        if not result.success:
            log.warning(result.warning)
    """
    
    def __init__(self, threshold: float = 0.9):
        """
        Initialize validator with acceptance threshold.
        
        Args:
            threshold: Minimum acceptable yield ratio (0.0 to 1.0)
                       0.9 means 90% of requested results must be returned
        """
        if not 0.0 <= threshold <= 1.0:
            raise ValueError("Threshold must be between 0.0 and 1.0")
        self.threshold = threshold
    
    def validate(
        self,
        results: List[Any],
        requested: int,
        context: Optional[str] = None
    ) -> YieldResult:
        """
        Validate that results meet the yield threshold.
        
        Args:
            results: List of results after filtering
            requested: Number of results the user requested
            context: Optional context for warning message (e.g., "3months filter")
            
        Returns:
            YieldResult with validation outcome
        """
        if requested <= 0:
            return YieldResult(
                success=True,
                actual_count=len(results),
                requested_count=0,
                yield_ratio=1.0
            )
        
        actual = len(results)
        yield_ratio = actual / requested
        success = yield_ratio >= self.threshold
        
        warning = None
        if not success:
            min_expected = int(requested * self.threshold)
            context_str = f" ({context})" if context else ""
            warning = (
                f"Only {actual}/{requested} results returned{context_str}. "
                f"Expected at least {min_expected} ({self.threshold:.0%} threshold)."
            )
        
        return YieldResult(
            success=success,
            actual_count=actual,
            requested_count=requested,
            yield_ratio=yield_ratio,
            warning=warning
        )
    
    def validate_with_metrics(
        self,
        pre_filter_count: int,
        post_filter_count: int,
        requested: int,
        context: Optional[str] = None
    ) -> YieldResult:
        """
        Validate with additional pre/post filter metrics.
        
        Useful for debugging filter effectiveness.
        
        Args:
            pre_filter_count: Results before filtering
            post_filter_count: Results after filtering
            requested: User's requested count
            context: Optional context for warning
            
        Returns:
            YieldResult with detailed warning including filter stats
        """
        if requested <= 0:
            return YieldResult(
                success=True,
                actual_count=post_filter_count,
                requested_count=0,
                yield_ratio=1.0
            )
        
        yield_ratio = post_filter_count / requested
        filter_ratio = post_filter_count / pre_filter_count if pre_filter_count > 0 else 0
        success = yield_ratio >= self.threshold
        
        warning = None
        if not success:
            context_str = f" for {context}" if context else ""
            warning = (
                f"Low yield{context_str}: {post_filter_count}/{requested} results "
                f"({yield_ratio:.0%}). Fetched {pre_filter_count}, "
                f"filter kept {filter_ratio:.0%}."
            )
        
        return YieldResult(
            success=success,
            actual_count=post_filter_count,
            requested_count=requested,
            yield_ratio=yield_ratio,
            warning=warning
        )


# Default validator instance
default_validator = YieldValidator(threshold=0.9)


def validate_yield(
    results: List[Any],
    requested: int,
    context: Optional[str] = None,
    threshold: float = 0.9
) -> YieldResult:
    """
    Convenience function for quick yield validation.
    
    Args:
        results: List of results after filtering
        requested: Number requested by user
        context: Optional context for warning message
        threshold: Acceptance threshold (default 0.9)
        
    Returns:
        YieldResult
        
    Example:
        result = validate_yield(posts, 100, "3months filter")
        if result.warning:
            print(result.warning)
    """
    validator = YieldValidator(threshold=threshold)
    return validator.validate(results, requested, context)
