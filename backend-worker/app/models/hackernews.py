"""
Pydantic models for Hacker News data.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class HackerNewsCommentModel(BaseModel):
    """Individual Hacker News comment"""
    comment_id: int
    author: str
    text: str  # HTML formatted
    time: int  # Unix timestamp
    parent_id: int
    story_id: int
    is_high_intent: bool = False
    sentiment: Optional[str] = None


class HackerNewsStoryModel(BaseModel):
    """Hacker News story details"""
    story_id: int
    title: str
    url: Optional[str] = None
    text: Optional[str] = None  # For text posts
    author: str
    score: int
    time: int  # Unix timestamp
    descendants: int  # Total comment count
    type: str  # story, job, poll
    kids: List[int] = Field(default_factory=list)  # Comment IDs


class HackerNewsSearchHit(BaseModel):
    """Search result item from Algolia"""
    objectID: str  # Story ID as string
    title: str
    url: Optional[str] = None
    author: str
    points: int
    num_comments: int
    created_at: str
    created_at_i: int  # Unix timestamp
    tags: List[str] = Field(default_factory=list, alias="_tags")

    class Config:
        populate_by_name = True


class SearchRequest(BaseModel):
    """Request to search Hacker News"""
    query: str = Field(
        ...,
        description="Search query (e.g., 'machine learning', 'YC startup')",
        examples=["machine learning"]
    )
    tags: Optional[List[str]] = Field(
        default=None,
        description="Filter by tags (e.g., ['story', 'show_hn', 'ask_hn'])"
    )
    sort_by_date: bool = Field(
        default=False,
        description="Sort by date instead of relevance"
    )
    page: int = Field(
        default=0,
        ge=0,
        description="Page number (0-indexed)"
    )
    hits_per_page: int = Field(
        default=20,
        ge=1,
        le=1000,
        description="Results per page (1-1000)"
    )


class StoryRequest(BaseModel):
    """Request to get story details"""
    story_id: int = Field(
        ...,
        description="Hacker News story ID",
        examples=[8863]
    )


class CommentsRequest(BaseModel):
    """Request to get story comments"""
    story_id: int = Field(
        ...,
        description="Hacker News story ID",
        examples=[8863]
    )
    limit: Optional[int] = Field(
        default=None,
        ge=1,
        le=500,
        description="Maximum number of comments to return (None = all)"
    )
    depth: int = Field(
        default=2,
        ge=1,
        le=5,
        description="Comment tree depth to traverse (1 = top-level only)"
    )
    high_intent_only: bool = Field(
        default=False,
        description="Only return high-intent comments"
    )


class TopStoriesRequest(BaseModel):
    """Request to get top stories"""
    limit: int = Field(
        default=50,
        ge=1,
        le=500,
        description="Number of story IDs to return"
    )


class SearchResponse(BaseModel):
    """Response from search"""
    success: bool
    query: str
    total_results: int
    page: int
    total_pages: int
    hits: List[HackerNewsSearchHit]
    message: str = ""


class StoryResponse(BaseModel):
    """Response with story details"""
    success: bool
    story: Optional[HackerNewsStoryModel] = None
    error: Optional[str] = None
    message: str = ""


class CommentsResponse(BaseModel):
    """Response with comments"""
    success: bool
    story_id: int
    total_comments: int
    high_intent_count: int
    comments: List[HackerNewsCommentModel]
    message: str = ""


class TopStoriesResponse(BaseModel):
    """Response with top story IDs"""
    success: bool
    story_ids: List[int]
    message: str = ""


class StoryWithCommentsRequest(BaseModel):
    """Request to get story with its comments"""
    story_id: int = Field(
        ...,
        description="Hacker News story ID",
        examples=[8863]
    )
    comment_limit: Optional[int] = Field(
        default=50,
        ge=1,
        le=500,
        description="Maximum number of comments to return"
    )
    comment_depth: int = Field(
        default=2,
        ge=1,
        le=5,
        description="Comment tree depth to traverse"
    )


class StoryWithCommentsResponse(BaseModel):
    """Response with story and comments"""
    success: bool
    story: Optional[HackerNewsStoryModel] = None
    comments: List[HackerNewsCommentModel] = Field(default_factory=list)
    high_intent_count: int = 0
    message: str = ""
