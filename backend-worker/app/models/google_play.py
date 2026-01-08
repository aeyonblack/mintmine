"""
Pydantic models for Google Play Store data.
"""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class GooglePlayReviewModel(BaseModel):
    """Individual Google Play review"""
    review_id: str
    username: str
    rating: int = Field(..., ge=1, le=5)
    text: str
    date: str
    thumbs_up: int
    reply_text: Optional[str] = None
    reply_date: Optional[str] = None
    app_version: Optional[str] = None
    is_high_intent: bool = False
    sentiment: Optional[str] = None


class GooglePlayAppModel(BaseModel):
    """Google Play app details"""
    app_id: str
    title: str
    description: str
    summary: str
    developer: str
    developer_email: Optional[str] = None
    developer_website: Optional[str] = None
    category: str
    rating: float
    ratings_count: int
    installs: str
    price: float
    free: bool
    version: str
    released: str
    updated: str
    icon_url: str
    screenshots: List[str] = Field(default_factory=list)
    video_url: Optional[str] = None


class GooglePlaySearchResult(BaseModel):
    """Search result item"""
    appId: str
    title: str
    developer: str
    icon: str
    score: float
    scoreText: str
    installs: str
    price: float
    free: bool
    summary: str


class SearchRequest(BaseModel):
    """Request to search Google Play"""
    query: str = Field(
        ...,
        description="Search query (e.g., 'invoicing app', 'email marketing')",
        examples=["invoicing app"]
    )
    limit: int = Field(
        default=50,
        ge=1,
        le=250,
        description="Max results (1-250)"
    )


class AppDetailsRequest(BaseModel):
    """Request to get app details"""
    app_id: str = Field(
        ...,
        description="Google Play app ID (e.g., 'com.freshbooks.andromeda')",
        examples=["com.freshbooks.andromeda"]
    )


class ReviewsRequest(BaseModel):
    """Request to get app reviews"""
    app_id: str = Field(
        ...,
        description="Google Play app ID",
        examples=["com.freshbooks.andromeda"]
    )
    sort: Literal["newest", "most_relevant", "rating"] = Field(
        default="newest",
        description="Sort order for reviews"
    )
    count: int = Field(
        default=100,
        ge=1,
        le=3000,
        description="Number of reviews to fetch (1-3000)"
    )
    filter_score: Optional[int] = Field(
        default=None,
        ge=1,
        le=5,
        description="Filter by rating (1-5 stars), None for all"
    )
    high_intent_only: bool = Field(
        default=False,
        description="Only return high-intent reviews (feature requests, complaints)"
    )


class SearchResponse(BaseModel):
    """Response from search"""
    success: bool
    query: str
    total_results: int
    apps: List[GooglePlaySearchResult]
    message: str = ""


class AppDetailsResponse(BaseModel):
    """Response with app details"""
    success: bool
    app: Optional[GooglePlayAppModel] = None
    error: Optional[str] = None
    message: str = ""


class ReviewsResponse(BaseModel):
    """Response with reviews"""
    success: bool
    app_id: str
    total_reviews: int
    high_intent_count: int
    reviews: List[GooglePlayReviewModel]
    message: str = ""
