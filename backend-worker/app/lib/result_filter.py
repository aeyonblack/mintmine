"""
Result Filter

Source-agnostic filtering layer that improves result relevance across all sources.
Implements the pattern-matching fallback strategy with:
- Spam detection (always-on)
- Tiered engagement thresholds (progressive relaxation)
- Relevance scoring (keyword matching + engagement)
"""

import re
from dataclasses import dataclass
from typing import List, Optional, Set
from app.models.search import NormalizedResult
from app.lib.filter_config import FilterConfig, get_config


@dataclass
class FilteredResults:
    """Results from the filtering process with metadata."""
    results: List[NormalizedResult]
    total_input: int
    total_output: int
    spam_removed: int
    low_engagement_removed: int
    tier_used: str
    
    @property
    def retention_rate(self) -> float:
        return self.total_output / self.total_input if self.total_input > 0 else 0.0


class ResultFilter:
    """
    Source-agnostic result filtering with tiered quality thresholds.
    
    Usage:
        filter = ResultFilter()
        filtered = filter.filter_results(results, query="project management")
    """
    
    def filter_results(
        self,
        results: List[NormalizedResult],
        query: str,
        tier: str = "strict",
        min_results: int = 10,
    ) -> FilteredResults:
        """
        Filter results using the specified tier's thresholds.
        
        Progressive relaxation: if strict tier yields too few results,
        the caller can retry with "relaxed" or "minimal" tiers.
        
        Args:
            results: Raw results from source adapters
            query: User's search query (for relevance scoring)
            tier: Threshold tier - "strict", "relaxed", or "minimal"
            min_results: Minimum acceptable results (for logging/metrics)
        
        Returns:
            FilteredResults with filtered list and metadata
        """
        if not results:
            return FilteredResults(
                results=[],
                total_input=0,
                total_output=0,
                spam_removed=0,
                low_engagement_removed=0,
                tier_used=tier,
            )
        
        query_tokens = self._tokenize_query(query)
        spam_removed = 0
        low_engagement_removed = 0
        scored_results: List[tuple] = []
        
        for result in results:
            config = get_config(result.source)
            
            # Step 1: Spam detection (always on, never relaxed)
            if self._is_spam(result, config):
                spam_removed += 1
                continue
            
            # Step 2: Engagement threshold check
            if not self._meets_engagement_threshold(result, config, tier):
                low_engagement_removed += 1
                continue
            
            # Step 3: Compute relevance score
            score = self._compute_relevance_score(result, query_tokens, config)
            scored_results.append((score, result))
        
        # Sort by relevance score (descending)
        scored_results.sort(key=lambda x: x[0], reverse=True)
        filtered = [result for _, result in scored_results]
        
        return FilteredResults(
            results=filtered,
            total_input=len(results),
            total_output=len(filtered),
            spam_removed=spam_removed,
            low_engagement_removed=low_engagement_removed,
            tier_used=tier,
        )
    
    def filter_with_progressive_relaxation(
        self,
        results: List[NormalizedResult],
        query: str,
        target_count: int = 20,
    ) -> FilteredResults:
        """
        Apply progressive tier relaxation until we have enough results.
        
        Strategy from PATTERN_MATCHING_FALLBACK_STRATEGY.md:
        1. Try strict tier first
        2. If insufficient, try relaxed tier
        3. If still insufficient, try minimal tier
        """
        for tier in ["strict", "relaxed", "minimal"]:
            filtered = self.filter_results(results, query, tier=tier)
            
            if filtered.total_output >= target_count:
                return filtered
        
        # Return whatever we got from minimal tier
        return filtered
    
    def _is_spam(self, result: NormalizedResult, config: FilterConfig) -> bool:
        """
        Detect obvious spam patterns.
        
        These patterns are NEVER relaxed - spam is always filtered.
        """
        text = f"{result.title} {result.content}".lower()
        
        # Check content length
        if len(result.content.strip()) < config.min_content_length:
            return True
        
        # Check spam patterns
        for pattern in config.get_compiled_spam_patterns():
            if pattern.search(text):
                return True
        
        return False
    
    def _meets_engagement_threshold(
        self, 
        result: NormalizedResult, 
        config: FilterConfig,
        tier: str,
    ) -> bool:
        """Check if result meets the engagement threshold for the current tier."""
        threshold = config.get_engagement_threshold(tier)
        min_comments = config.get_min_comments(tier)
        
        # Primary: upvotes/points (or score from engagement)
        engagement_value = result.engagement.upvotes
        if result.engagement.score:
            engagement_value = max(engagement_value, int(result.engagement.score))
        
        if engagement_value < threshold:
            return False
        
        # Secondary: comment count (if applicable)
        if min_comments and result.engagement.comments < min_comments:
            return False
        
        return True
    
    def _compute_relevance_score(
        self,
        result: NormalizedResult,
        query_tokens: Set[str],
        config: FilterConfig,
    ) -> float:
        """
        Compute relevance score combining engagement and keyword matching.
        
        Scoring formula:
        - Base: engagement_value (upvotes + comments * 2)
        - Boost: +config.relevance_boost per keyword match in title
        - Boost: +config.relevance_boost * 0.5 per keyword match in content
        
        Non-strict matching: checks for token presence, not exact phrases.
        """
        # Base score from engagement
        base_score = (
            result.engagement.upvotes + 
            result.engagement.comments * 2
        )
        
        # Keyword matching boost
        title_lower = result.title.lower()
        content_lower = result.content[:500].lower()  # First 500 chars
        
        title_matches = sum(1 for token in query_tokens if token in title_lower)
        content_matches = sum(1 for token in query_tokens if token in content_lower)
        
        keyword_boost = (
            title_matches * config.relevance_boost +
            content_matches * config.relevance_boost * 0.5
        )
        
        return base_score + keyword_boost
    
    def _tokenize_query(self, query: str) -> Set[str]:
        """
        Extract meaningful tokens from query for relevance matching.
        
        Filters out common stop words and short tokens.
        """
        STOP_WORDS = {
            "a", "an", "the", "is", "are", "was", "were", "be", "been",
            "being", "have", "has", "had", "do", "does", "did", "will",
            "would", "could", "should", "may", "might", "must", "shall",
            "can", "for", "and", "or", "but", "if", "then", "else",
            "when", "where", "why", "how", "what", "which", "who",
            "this", "that", "these", "those", "it", "its", "to", "of",
            "in", "on", "at", "by", "with", "from", "as", "into",
            "best", "top", "good", "great", "new", "free", "2024", "2025",
        }
        
        # Extract alphanumeric tokens, lowercase
        tokens = set(re.findall(r'\b[a-z]{3,}\b', query.lower()))
        
        # Remove stop words
        return tokens - STOP_WORDS


# Convenience function for direct use
def filter_results(
    results: List[NormalizedResult],
    query: str,
    tier: str = "strict",
) -> FilteredResults:
    """Filter results using the default ResultFilter instance."""
    return ResultFilter().filter_results(results, query, tier)


def filter_with_fallback(
    results: List[NormalizedResult],
    query: str,
    target_count: int = 20,
) -> FilteredResults:
    """Filter with progressive tier relaxation."""
    return ResultFilter().filter_with_progressive_relaxation(results, query, target_count)
