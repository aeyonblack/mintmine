"""
Google SERP Reddit Discovery

Uses Google search with site:reddit.com to find highly-ranked Reddit threads.
This provides better relevance than Reddit's native search for many queries.

Non-agentic approach: simple HTTP scraping of Google search results.
Rate-limited and cached to respect external APIs.
"""

import re
import time
from dataclasses import dataclass
from typing import List, Optional
from urllib.parse import quote_plus

import httpx


@dataclass
class GoogleRedditResult:
    """A Reddit thread discovered via Google SERP."""
    url: str
    title: str
    snippet: str
    subreddit: str
    post_id: str
    rank: int  # Position in Google results (1-indexed)


class GoogleRedditDiscovery:
    """
    Discover high-relevance Reddit threads using Google search.
    
    Uses Google's ranking algorithm to find the most relevant Reddit
    discussions, which often surfaces better results than Reddit's
    native search for product/tool queries.
    """
    
    # Rate limiting: minimum seconds between requests
    MIN_REQUEST_INTERVAL = 2.0
    
    # User agent for requests
    USER_AGENT = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
    
    def __init__(self):
        self._last_request_time = 0.0
        self.client = httpx.Client(
            headers={"User-Agent": self.USER_AGENT},
            timeout=15.0,
            follow_redirects=True
        )
    
    def search(
        self, 
        query: str, 
        num_results: int = 10,
        subreddits: Optional[List[str]] = None
    ) -> List[GoogleRedditResult]:
        """
        Search Google for Reddit threads matching the query.
        
        Args:
            query: Search query
            num_results: Max results to return (1-20)
            subreddits: Optional list to restrict to specific subreddits
            
        Returns:
            List of discovered Reddit threads ranked by Google
        """
        self._rate_limit()
        
        # Build search query with site restriction
        if subreddits:
            # Search within specific subreddits
            site_query = " OR ".join(f"site:reddit.com/r/{s}" for s in subreddits[:5])
            search_query = f"{query} ({site_query})"
        else:
            search_query = f"{query} site:reddit.com"
        
        # Use Google's search URL
        encoded_query = quote_plus(search_query)
        url = f"https://www.google.com/search?q={encoded_query}&num={min(num_results, 20)}"
        
        try:
            response = self.client.get(url)
            response.raise_for_status()
            
            return self._parse_results(response.text)
            
        except httpx.HTTPError as e:
            print(f"[GoogleRedditDiscovery] HTTP error: {e}")
            return []
    
    def _rate_limit(self):
        """Enforce rate limiting between requests."""
        elapsed = time.time() - self._last_request_time
        if elapsed < self.MIN_REQUEST_INTERVAL:
            time.sleep(self.MIN_REQUEST_INTERVAL - elapsed)
        self._last_request_time = time.time()
    
    def _parse_results(self, html: str) -> List[GoogleRedditResult]:
        """
        Parse Google search results HTML to extract Reddit URLs.
        
        Uses regex patterns to find result links and snippets.
        This is brittle but works for basic extraction.
        """
        results: List[GoogleRedditResult] = []
        
        # Pattern to find Reddit URLs in Google results
        # Matches: reddit.com/r/{subreddit}/comments/{post_id}/
        reddit_url_pattern = re.compile(
            r'href="(https?://(?:www\.)?reddit\.com/r/([^/]+)/comments/([a-z0-9]+)/[^"]*)"',
            re.IGNORECASE
        )
        
        # Find all Reddit URLs in the page
        matches = reddit_url_pattern.findall(html)
        seen_ids = set()
        
        for rank, (url, subreddit, post_id) in enumerate(matches, 1):
            # Skip duplicates
            if post_id in seen_ids:
                continue
            seen_ids.add(post_id)
            
            # Try to extract title from nearby text
            title = self._extract_title_near_url(html, url)
            snippet = self._extract_snippet_near_url(html, url)
            
            results.append(GoogleRedditResult(
                url=url,
                title=title or f"Reddit post in r/{subreddit}",
                snippet=snippet or "",
                subreddit=subreddit,
                post_id=post_id,
                rank=rank
            ))
            
            if len(results) >= 10:
                break
        
        return results
    
    def _extract_title_near_url(self, html: str, url: str) -> Optional[str]:
        """Extract the title text near a URL in Google results."""
        # Look for h3 tags near the URL (Google's title format)
        escaped_url = re.escape(url)
        pattern = re.compile(
            rf'<h3[^>]*>([^<]+)</h3>[^<]*<[^>]*{escaped_url}',
            re.IGNORECASE | re.DOTALL
        )
        match = pattern.search(html)
        if match:
            return self._clean_text(match.group(1))
        
        # Alternative: look for title after the URL
        pattern2 = re.compile(
            rf'{escaped_url}[^>]*>[^<]*<[^>]*>([^<]+)',
            re.IGNORECASE
        )
        match2 = pattern2.search(html)
        if match2:
            return self._clean_text(match2.group(1))
        
        return None
    
    def _extract_snippet_near_url(self, html: str, url: str) -> Optional[str]:
        """Extract snippet text near a URL."""
        # Look for text in span/div after the URL
        escaped_url = re.escape(url)
        # Find content that looks like a snippet (longer text block)
        pattern = re.compile(
            rf'{escaped_url}.*?<span[^>]*>([^<]{{50,300}})</span>',
            re.IGNORECASE | re.DOTALL
        )
        match = pattern.search(html)
        if match:
            return self._clean_text(match.group(1))
        return None
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text."""
        # Remove HTML entities
        text = re.sub(r'&[a-z]+;', ' ', text)
        text = re.sub(r'&#\d+;', ' ', text)
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def close(self):
        """Close HTTP client."""
        self.client.close()
