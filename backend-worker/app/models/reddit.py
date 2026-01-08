"""
Pydantic models for Reddit data.
"""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class RedditPostModel(BaseModel):
    """Individual Reddit post"""
    id: str
    title: str
    body: str
    author: str
    subreddit: str
    score: int
    num_comments: int
    url: str
    created_utc: str
    permalink: str
    is_high_intent: bool = False
    sentiment: Optional[str] = None


class RedditCommentModel(BaseModel):
    """Individual Reddit comment"""
    id: str
    body: str
    author: str
    score: int
    created_utc: str
    permalink: str
    is_high_intent: bool = False
    parent_id: Optional[str] = None
    depth: int = 0


class RedditSearchRequest(BaseModel):
    """Request to search Reddit"""
    query: str = Field(
        ...,
        description="Search query (e.g., 'invoicing tool', 'email marketing')",
        examples=["invoicing tool for freelancers"]
    )
    subreddit: str = Field(
        default="all",
        description="Subreddit to search (default: all)",
        examples=["all", "SaaS", "Entrepreneur"]
    )
    time_filter: Literal["hour", "day", "week", "month", "year", "all"] = Field(
        default="month",
        description="Time period to search"
    )
    sort: Literal["relevance", "hot", "top", "new", "comments"] = Field(
        default="relevance",
        description="How to sort results"
    )
    limit: int = Field(
        default=50,
        ge=1,
        le=500,
        description="Max results to return (1-500)"
    )
    high_intent_only: bool = Field(
        default=False,
        description="Only return high-intent posts (looking for/need/recommend)"
    )


class SubredditRequest(BaseModel):
    """Request to get posts from a subreddit"""
    subreddit: str = Field(
        ...,
        description="Subreddit name (e.g., 'SaaS', 'Entrepreneur')",
        examples=["SaaS", "Entrepreneur", "startups"]
    )
    sort: Literal["hot", "new", "top", "rising"] = Field(
        default="hot",
        description="How to sort posts"
    )
    time_filter: Literal["hour", "day", "week", "month", "year", "all"] = Field(
        default="week",
        description="Time period for 'top' sort"
    )
    limit: int = Field(
        default=50,
        ge=1,
        le=100,
        description="Max posts to return (1-100)"
    )


class RedditSearchResponse(BaseModel):
    """Response from Reddit search"""
    success: bool
    query: str
    subreddit: str
    total_results: int
    high_intent_count: int
    posts: List[RedditPostModel]
    message: str = ""


class CommentsRequest(BaseModel):
    """Request to get comments from a post"""
    post_id: str = Field(
        ...,
        description="Reddit post ID",
        examples=["abc123"]
    )
    limit: int = Field(
        default=50,
        ge=1,
        le=200,
        description="Max comments to return (1-200)"
    )
    high_intent_only: bool = Field(
        default=False,
        description="Only return high-intent comments"
    )


class CommentsResponse(BaseModel):
    """Response with post comments"""
    success: bool
    post_id: str
    total_comments: int
    comments: List[RedditCommentModel]
    message: str = ""
