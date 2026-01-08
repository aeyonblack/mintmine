"""
Pydantic models for Apple App Store data.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class AppleAppStoreReviewModel(BaseModel):
    """Individual Apple App Store review"""
    review_id: str
    username: str
    rating: int = Field(..., ge=1, le=5)
    text: str
    title: str
    date: str
    is_edited: bool
    is_high_intent: bool = False
    sentiment: Optional[str] = None


class AppleAppStoreAppModel(BaseModel):
    """Apple App Store app details"""
    app_id: str
    name: str
    description: str
    developer: str
    developer_url: Optional[str] = None
    category: str
    rating: float
    ratings_count: int
    price: float
    currency: str
    icon_url: str
    screenshots: List[str] = Field(default_factory=list)
    version: str
    release_date: str
    bundle_id: str


class AppleAppStoreSearchResult(BaseModel):
    """Search result item"""
    appId: str
    title: str
    developer: str
    icon: str
    score: float
    scoreText: str
    price: float
    free: bool
    userRatingCount: int


class SearchRequest(BaseModel):
    """Request to search Apple App Store"""
    query: str = Field(
        ...,
        description="Search query (e.g., 'invoicing app', 'email marketing')",
        examples=["invoicing app"]
    )
    limit: int = Field(
        default=50,
        ge=1,
        le=100,
        description="Max results (1-100)"
    )


class AppDetailsRequest(BaseModel):
    """Request to get app details"""
    app_id: str = Field(
        ...,
        description="Apple App Store app ID (numeric, e.g., '375380948')",
        examples=["375380948"]
    )


class ReviewsRequest(BaseModel):
    """Request to get app reviews"""
    app_id: str = Field(
        ...,
        description="Apple App Store app ID",
        examples=["375380948"]
    )
    count: int = Field(
        default=100,
        ge=1,
        le=500,
        description="Number of reviews to fetch (1-500)"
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
    apps: List[AppleAppStoreSearchResult]
    message: str = ""


class AppDetailsResponse(BaseModel):
    """Response with app details"""
    success: bool
    app: Optional[AppleAppStoreAppModel] = None
    error: Optional[str] = None
    message: str = ""


class ReviewsResponse(BaseModel):
    """Response with reviews"""
    success: bool
    app_id: str
    total_reviews: int
    high_intent_count: int
    reviews: List[AppleAppStoreReviewModel]
    message: str = ""
