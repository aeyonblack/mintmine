"""
Reddit Source Adapter

Hybrid search approach for maximum relevance:
1. Google SERP discovery (for high-relevance threads)
2. Reddit native API (for content and additional results)
3. Engagement-based scoring and ranking

Uses curated subreddits when none specified.
"""

from datetime import datetime
from typing import Dict, List, Set
from app.services.adapters.base import SourceAdapter
from app.services.miners.reddit_scraper import RedditMiner
from app.services.google_serp_reddit import GoogleRedditDiscovery
from app.models.search import NormalizedResult, SearchFilters, Engagement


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
        
        # Step 3: Merge and score results
        results = self._merge_and_score(
            google_results=google_results,
            native_results=native_results,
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
        """Search Reddit using native API."""
        miner = RedditMiner()
        
        time_filter_map = {
            "day": "day", "week": "week",
            "month": "month", "3months": "year", "6months": "year",
            "year": "year", "all": "all"
        }
        
        posts = miner.search(
            query=query,
            subreddit="+".join(subreddits),
            time_filter=time_filter_map.get(filters.time_range, "month"),
            sort="relevance",
            limit=filters.limit_per_source
        )
        
        return posts
    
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
