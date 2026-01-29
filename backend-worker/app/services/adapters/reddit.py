"""
Reddit Source Adapter

Hybrid search approach for maximum relevance:
1. Google SERP discovery (for high-relevance threads)
2. Reddit native API (for content and additional results)
3. Engagement-based scoring and ranking

Uses curated subreddits when none specified.
"""
import math
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Set
from app.services.adapters.base import SourceAdapter
from app.services.miners.reddit_scraper import RedditMiner
from app.services.google_serp_reddit import GoogleRedditDiscovery
from app.models.search import NormalizedResult, SearchFilters, Engagement
from app.lib.pagination import TimeRangePaginationStrategy, PaginationConfig
from app.lib.yield_validator import YieldValidator


# Curated subreddits for business/tech/product discovery
DEFAULT_SUBREDDITS = [
    # Tech & Software
    "SaaS", "startups", "Entrepreneur", "smallbusiness", "productivity",
    # Development & Tools
    "webdev", "programming", "selfhosted", "opensource",
    # Product Discovery
    "AppHookup", "InternetIsBeautiful", "software",
    # Marketing & Business
    "marketing", "ecommerce", "digitalnomad",
]


class RedditAdapter(SourceAdapter):
    """
    Hybrid Reddit adapter combining Google SERP discovery with native Reddit API.
    
    Strategy:
    1. Use Google SERP to find high-relevance Reddit threads
    2. Fetch full post content via Reddit API for discovered threads
    3. Supplement with additional results from Reddit native search
    4. Score and rank all results by engagement signals
    """
    
    # Weights for relevance scoring
    GOOGLE_RANK_BOOST = 50  # Bonus points for Google-discovered posts
    UPVOTE_WEIGHT = 1.0
    COMMENT_WEIGHT = 2.0  # Comments indicate discussion quality
    
    @property
    def source_name(self) -> str:
        return "reddit"
    
    async def search(
        self, 
        query: str, 
        filters: SearchFilters,
        target_id: str = None,
    ) -> List[NormalizedResult]:
        subreddits = filters.subreddits if filters.subreddits else DEFAULT_SUBREDDITS
        
        # Step 1: Google SERP discovery (high relevance)
        google_results = self._google_discovery(query, subreddits)
        google_post_ids: Set[str] = {r.post_id for r in google_results}
        
        # Step 2: Reddit native search (comprehensive)
        native_results = self._reddit_native_search(query, subreddits, filters)
        
        # Step 3: Post-filter native results by time (for 3months/6months)
        native_results_filtered = self._post_filter_by_time(
            native_results, 
            filters.time_range,
            filters.limit_per_source
        )
        
        # Step 4: Validate yield
        yield_validator = YieldValidator(threshold=0.9)
        yield_result = yield_validator.validate_with_metrics(
            pre_filter_count=len(native_results),
            post_filter_count=len(native_results_filtered),
            requested=filters.limit_per_source,
            context=f"{filters.time_range} filter"
        )
        if yield_result.warning:
            print(f"[RedditAdapter] {yield_result.warning}")
        
        # Step 5: Merge and score results
        results = self._merge_and_score(
            google_results=google_results,
            native_results=native_results_filtered,
            google_post_ids=google_post_ids,
            limit=filters.limit_per_source
        )
        
        return results
    
    def _google_discovery(
        self, 
        query: str, 
        subreddits: List[str]
    ) -> List:
        """Discover relevant Reddit threads via Google SERP."""
        try:
            discovery = GoogleRedditDiscovery()
            results = discovery.search(
                query=query,
                num_results=10,
                subreddits=subreddits[:5]  # Limit to avoid query too long
            )
            discovery.close()
            return results
        except Exception as e:
            print(f"[RedditAdapter] Google discovery failed: {e}")
            return []
    
    def _reddit_native_search(
        self, 
        query: str, 
        subreddits: List[str], 
        filters: SearchFilters
    ) -> List:
        """Search Reddit using native API with pagination for reliable results."""
        miner = RedditMiner()
        
        time_filter_map = {
            "day": "day", "week": "week",
            "month": "month", "3months": "year", "6months": "year",
            "year": "year", "all": "all"
        }
        
        # Calculate pagination plan using the strategy
        pagination_plan = self._calculate_pagination_plan(filters)
        
        # Since pipeline distributes limit across queries, this adapter call handles exactly 1 query
        # Use the first (and only) page count from the plan
        pages_for_this_query = pagination_plan.pages_per_query[0] if pagination_plan.pages_per_query else 1
        
        print(f"[RedditAdapter] Pagination: {pages_for_this_query} pages (multiplier: {pagination_plan.overfetch_multiplier}x)")
        
        posts = miner.search_paginated(
            query=query,
            subreddit="+".join(subreddits),
            time_filter=time_filter_map.get(filters.time_range, "month"),
            sort="relevance",
            pages=pages_for_this_query,
            per_page=100
        )
        
        return posts
    
    def _calculate_pagination_plan(self, filters: SearchFilters):
        """
        Calculate pagination plan using TimeRangePaginationStrategy.
        
        IMPORTANT: Pipeline already distributes limit_per_source across expanded queries.
        Each adapter call handles ONE query, so num_parallel_queries=1.
        Do NOT use filters.num_expanded_queries here - that causes double distribution.
        """
        strategy = TimeRangePaginationStrategy()
        config = PaginationConfig(
            requested_limit=filters.limit_per_source,  # Already distributed by pipeline
            page_size=100,
            time_range=filters.time_range,
            num_parallel_queries=1,  # This adapter call = 1 query (not filters.num_expanded_queries!)
            max_pages=5
        )
        plan = strategy.calculate(config)
        return plan
    
    def _calculate_overfetch_limit(
        self, 
        requested_limit: int, 
        time_range: str,
        num_queries: int = 1
    ) -> int:
        """
        Calculate per-query overfetch limit.
        
        Args:
            requested_limit: User's limit_per_source setting
            time_range: Time range filter (3months, 6months, etc.)
            num_queries: Number of expanded queries (1 for keyword mode, 4 for conversation)
        
        Returns:
            Per-query fetch limit (capped at 100)
        """
        overfetch_factors = {
            "3months": 2.0,
            "6months": 1.5,
        }
        
        factor = overfetch_factors.get(time_range, 1.0)
        total_budget = math.ceil(requested_limit * factor)
        per_query_limit = math.ceil(total_budget / num_queries)
        
        # Reddit API hard cap
        return min(per_query_limit, 100)
    
    def _post_filter_by_time(
        self,
        posts: List,
        time_range: str,
        requested_limit: int
    ) -> List:
        """
        Post-filter Reddit posts to strict UTC time windows.
        Only filters for 3months and 6months ranges.
        
        Args:
            posts: List of RedditPost objects from native search
            time_range: Time range filter
            requested_limit: Original user-requested limit (for warning threshold)
        
        Returns:
            Filtered list of posts within the time window
        """
        if time_range not in ["3months", "6months"]:
            return posts
        
        # Calculate UTC cutoff
        now_utc = datetime.now(timezone.utc)
        days = 90 if time_range == "3months" else 180
        cutoff = now_utc - timedelta(days=days)
        
        pre_filter_count = len(posts)
        filtered = []
        
        for post in posts:
            post_dict = post.to_dict()
            # Parse UTC timestamp (format: ISO 8601 from reddit_scraper)
            post_time = datetime.fromisoformat(post_dict['created_utc'])
            
            # Ensure timezone-aware comparison
            if post_time.tzinfo is None:
                # Assume UTC if no timezone info (defensive)
                post_time = post_time.replace(tzinfo=timezone.utc)
            
            if post_time >= cutoff:
                filtered.append(post)
        
        post_filter_count = len(filtered)
        
        # Log filtering statistics
        print(f"[RedditAdapter] Time filter {time_range}: {pre_filter_count} -> {post_filter_count} posts")
        
        # Check if post-filtering yielded too few results
        threshold = 0.6  # 60% threshold
        if post_filter_count < (requested_limit * threshold):
            print(f"[RedditAdapter] Warning: Post-filter yielded {post_filter_count}/{requested_limit} "
                  f"results for {time_range} range (pre-filter: {pre_filter_count})")
        
        return filtered
    
    def _merge_and_score(
        self,
        google_results: List,
        native_results: List,
        google_post_ids: Set[str],
        limit: int
    ) -> List[NormalizedResult]:
        """
        Merge Google-discovered and native results, score by relevance.
        
        Scoring formula:
        - Base: upvotes * 1.0 + comments * 2.0
        - Boost: +50 if discovered via Google SERP
        """
        scored_results: List[tuple] = []
        seen_ids: Set[str] = set()
        
        # Process native results (have full content)
        for post in native_results:
            post_dict = post.to_dict()
            post_id = post_dict['id']
            
            if post_id in seen_ids:
                continue
            seen_ids.add(post_id)
            
            # Calculate relevance score
            score = self._calculate_score(
                upvotes=post_dict['score'],
                comments=post_dict['num_comments'],
                google_discovered=(post_id in google_post_ids)
            )
            
            normalized = self._to_normalized(post, google_discovered=(post_id in google_post_ids))
            scored_results.append((score, normalized))
        
        # Sort by score descending
        scored_results.sort(key=lambda x: x[0], reverse=True)
        
        # Return top results
        return [result for _, result in scored_results[:limit]]
    
    def _calculate_score(
        self, 
        upvotes: int, 
        comments: int, 
        google_discovered: bool
    ) -> float:
        """Calculate relevance score for a post."""
        base_score = (upvotes * self.UPVOTE_WEIGHT) + (comments * self.COMMENT_WEIGHT)
        
        if google_discovered:
            base_score += self.GOOGLE_RANK_BOOST
        
        return base_score
    
    def _to_normalized(self, post, google_discovered: bool = False) -> NormalizedResult:
        """Convert RedditPost to NormalizedResult."""
        post_dict = post.to_dict()
        
        # Calculate engagement score for metadata
        engagement_score = self._calculate_score(
            post_dict['score'],
            post_dict['num_comments'],
            google_discovered
        )
        
        return NormalizedResult(
            id=f"reddit-{post_dict['id']}",
            source="reddit",
            source_id=post_dict['id'],
            result_type="post",
            title=post_dict['title'],
            content=post_dict['body'] or post_dict['title'],
            url=post_dict['permalink'],
            author=post_dict['author'],
            date=datetime.fromisoformat(post_dict['created_utc']),
            engagement=Engagement(
                upvotes=post_dict['score'],
                comments=post_dict['num_comments'],
                score=engagement_score
            ),
            metadata={
                "subreddit": post_dict['subreddit'],
                "is_high_intent": post_dict['is_high_intent'],
                "sentiment": post_dict['sentiment'],
                "google_discovered": google_discovered
            }
        )
