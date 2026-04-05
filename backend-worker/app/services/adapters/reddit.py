"""
Reddit Source Adapter

Hybrid search approach for maximum relevance:
1. Google SERP discovery (for high-relevance threads)
2. Reddit native API (for content and additional results)
3. Engagement-based scoring and ranking

Uses curated subreddits when none specified.
"""
import asyncio
import math
from datetime import datetime, timezone, timedelta
from typing import List, Set, Tuple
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
    1. Use Google SERP to boost especially relevant Reddit threads
    2. Fetch native Reddit candidates from either explicit subreddit lanes
       or the default combined curated search
    4. Score and rank all results by engagement signals
    """
    
    # Weights for relevance scoring
    GOOGLE_RANK_BOOST = 50  # Bonus points for Google-discovered posts
    UPVOTE_WEIGHT = 1.0
    COMMENT_WEIGHT = 2.0  # Comments indicate discussion quality
    MAX_SUBREDDIT_LANE_CONCURRENCY = 3
    
    @property
    def source_name(self) -> str:
        return "reddit"
    
    async def search(
        self, 
        query: str, 
        filters: SearchFilters,
        target_id: str = None,
    ) -> List[NormalizedResult]:
        explicit_subreddits = bool(filters.subreddits)
        subreddits = filters.subreddits if explicit_subreddits else DEFAULT_SUBREDDITS

        # Step 1: Google SERP discovery (high relevance) + native retrieval
        google_results, native_search = await asyncio.gather(
            asyncio.to_thread(self._google_discovery, query, subreddits),
            self._reddit_native_search(
                query,
                subreddits,
                filters,
                explicit_subreddits=explicit_subreddits,
            ),
        )
        native_results, native_requested = native_search
        google_post_ids: Set[str] = {r.post_id for r in google_results}
        
        # Step 3: Post-filter native results by time (for 3months/6months)
        native_results_filtered = self._post_filter_by_time(
            native_results, 
            filters.time_range,
            native_requested
        )
        
        # Step 4: Validate yield
        yield_validator = YieldValidator(threshold=0.9)
        yield_result = yield_validator.validate_with_metrics(
            pre_filter_count=len(native_results),
            post_filter_count=len(native_results_filtered),
            requested=native_requested,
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
    
    async def _reddit_native_search(
        self, 
        query: str, 
        subreddits: List[str], 
        filters: SearchFilters,
        *,
        explicit_subreddits: bool,
    ) -> Tuple[List, int]:
        """Search Reddit using native API with pagination for reliable results."""
        if not explicit_subreddits:
            posts = await asyncio.to_thread(
                self._search_native_combined_sync,
                query,
                subreddits,
                filters.time_range,
                filters.limit_per_source,
            )
            return self._dedupe_native_posts(posts), filters.limit_per_source

        per_subreddit_requested = max(1, math.ceil(filters.limit_per_source / max(len(subreddits), 1)))
        semaphore = asyncio.Semaphore(self.MAX_SUBREDDIT_LANE_CONCURRENCY)

        lane_tasks = [
            self._fetch_native_subreddit_lane(
                query,
                subreddit,
                filters.time_range,
                per_subreddit_requested,
                semaphore,
            )
            for subreddit in subreddits
        ]

        lane_results = await asyncio.gather(*lane_tasks, return_exceptions=True)

        native_results = []
        successful_lane_count = 0
        lane_failures: list[tuple[str, Exception]] = []

        for subreddit, lane_result in zip(subreddits, lane_results):
            if isinstance(lane_result, Exception):
                lane_failures.append((subreddit, lane_result))
                print(f"[RedditAdapter] Native lane failed for r/{subreddit}: {lane_result}")
                continue

            successful_lane_count += 1
            native_results.extend(lane_result)

        if successful_lane_count == 0:
            first_failure = lane_failures[0][1] if lane_failures else RuntimeError("Unknown Reddit lane failure")
            raise RuntimeError("Reddit native search failed for all selected subreddits") from first_failure

        return (
            self._dedupe_native_posts(native_results),
            per_subreddit_requested * successful_lane_count,
        )

    async def _fetch_native_subreddit_lane(
        self,
        query: str,
        subreddit: str,
        time_range: str,
        requested_limit: int,
        semaphore: asyncio.Semaphore,
    ) -> List:
        async with semaphore:
            return await asyncio.to_thread(
                self._search_native_subreddit_sync,
                query,
                subreddit,
                time_range,
                requested_limit,
            )

    def _search_native_combined_sync(
        self,
        query: str,
        subreddits: List[str],
        time_range: str,
        requested_limit: int,
    ) -> List:
        pagination_plan = self._calculate_pagination_plan(
            requested_limit=requested_limit,
            time_range=time_range,
            page_size=100,
        )
        pages_for_query = pagination_plan.pages_per_query[0] if pagination_plan.pages_per_query else 1

        print(
            f"[RedditAdapter] Combined pagination: {pages_for_query} pages "
            f"(multiplier: {pagination_plan.overfetch_multiplier}x)"
        )

        miner = RedditMiner()
        try:
            return miner.search_paginated(
                query=query,
                subreddit="+".join(subreddits),
                time_filter=self._get_native_time_filter(time_range),
                sort="relevance",
                pages=pages_for_query,
                per_page=100,
            )
        finally:
            miner.client.close()

    def _search_native_subreddit_sync(
        self,
        query: str,
        subreddit: str,
        time_range: str,
        requested_limit: int,
    ) -> List:
        page_size = min(max(requested_limit, 1), 100)
        pagination_plan = self._calculate_pagination_plan(
            requested_limit=requested_limit,
            time_range=time_range,
            page_size=page_size,
        )
        pages_for_query = pagination_plan.pages_per_query[0] if pagination_plan.pages_per_query else 1

        print(
            f"[RedditAdapter] Lane r/{subreddit}: {pages_for_query} pages × {page_size} "
            f"(requested={requested_limit}, multiplier={pagination_plan.overfetch_multiplier}x)"
        )

        miner = RedditMiner()
        try:
            return miner.search_paginated(
                query=query,
                subreddit=subreddit,
                time_filter=self._get_native_time_filter(time_range),
                sort="relevance",
                pages=pages_for_query,
                per_page=page_size,
            )
        finally:
            miner.client.close()

    def _get_native_time_filter(self, time_range: str) -> str:
        time_filter_map = {
            "day": "day",
            "week": "week",
            "month": "month",
            "3months": "year",
            "6months": "year",
            "year": "year",
            "all": "all",
        }
        return time_filter_map.get(time_range, "month")

    def _calculate_pagination_plan(
        self,
        *,
        requested_limit: int,
        time_range: str,
        page_size: int,
    ):
        """
        Calculate pagination plan using TimeRangePaginationStrategy.
        
        IMPORTANT: Pipeline already distributes limit_per_source across expanded queries.
        Each adapter call handles ONE query, so num_parallel_queries=1.
        Do NOT use filters.num_expanded_queries here - that causes double distribution.
        """
        strategy = TimeRangePaginationStrategy()
        config = PaginationConfig(
            requested_limit=requested_limit,
            page_size=page_size,
            time_range=time_range,
            num_parallel_queries=1,  # This adapter call = 1 query (not filters.num_expanded_queries!)
            max_pages=5
        )
        plan = strategy.calculate(config)
        return plan

    def _dedupe_native_posts(self, posts: List) -> List:
        unique_posts = []
        seen_ids = set()
        seen_permalinks = set()

        for post in posts:
            post_dict = post.to_dict()
            post_id = post_dict["id"]
            permalink = post_dict["permalink"].lower().rstrip("/")

            if post_id in seen_ids or permalink in seen_permalinks:
                continue

            seen_ids.add(post_id)
            seen_permalinks.add(permalink)
            unique_posts.append(post)

        return unique_posts
    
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
        
        # Sort by relevance score first, then let fresher posts win ties.
        scored_results.sort(
            key=lambda item: (item[0], item[1].date.timestamp()),
            reverse=True,
        )
        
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
