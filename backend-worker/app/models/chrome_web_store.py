"""
Pydantic models for Chrome Web Store data.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class ChromeWebStoreReviewModel(BaseModel):
    """Individual Chrome Web Store review"""
    review_id: str
    username: str
    rating: int = Field(..., ge=1, le=5)
    text: str
    date: str
    helpful_count: int = 0
    is_high_intent: bool = False
    sentiment: Optional[str] = None


class ChromeWebStoreExtensionModel(BaseModel):
    """Chrome Web Store extension details"""
    extension_id: str
    name: str
    description: str
    developer: str
    developer_email: Optional[str] = None
    developer_website: Optional[str] = None
    category: str
    rating: float
    rating_count: int
    user_count: str  # e.g., "10,000+ users"
    price: str  # e.g., "Free" or "$4.99"
    icon_url: str
    screenshots: List[str] = Field(default_factory=list)
    version: str
    last_updated: str
    size: Optional[str] = None
    permissions: List[str] = Field(default_factory=list)
    featured: bool = False


class ChromeWebStoreSearchResult(BaseModel):
    """Search result item"""
    extensionId: str
    title: str
    developer: str
    icon: str
    rating: float
    ratingCount: int
    userCount: str
    price: str
    featured: bool = False


class ChromeWebStoreOpportunity(BaseModel):
    """Opportunity scanner result"""
    extension: ChromeWebStoreSearchResult
    opportunity_score: float
    opportunity_type: str  # "low_rating_high_users", "feature_requests", "abandoned"
    reason: str
    rating: float
    user_count: str
    last_updated: Optional[str] = None


class SearchRequest(BaseModel):
    """Request to search Chrome Web Store"""
    query: str = Field(
        ...,
        description="Search query (e.g., 'CRM extension', 'productivity tool')",
        examples=["CRM extension"]
    )
    limit: int = Field(
        default=50,
        ge=1,
        le=100,
        description="Max results (1-100)"
    )


class ExtensionDetailsRequest(BaseModel):
    """Request to get extension details"""
    extension_id: str = Field(
        ...,
        description="Chrome Web Store extension ID",
        examples=["nmmhkkegccagdldgiimedpiccmgmieda"]
    )


class ReviewsRequest(BaseModel):
    """Request to get extension reviews"""
    extension_id: str = Field(
        ...,
        description="Chrome Web Store extension ID",
        examples=["nmmhkkegccagdldgiimedpiccmgmieda"]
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


class OpportunityScanRequest(BaseModel):
    """Request to scan for opportunities"""
    category: Optional[str] = Field(
        default=None,
        description="Category to scan (e.g., 'productivity', 'developer-tools')",
        examples=["productivity"]
    )
    query: Optional[str] = Field(
        default=None,
        description="Search query to scan",
        examples=["CRM"]
    )
    min_users: int = Field(
        default=10000,
        description="Minimum user count for opportunities"
    )
    max_rating: float = Field(
        default=3.5,
        ge=1.0,
        le=5.0,
        description="Maximum rating to consider as opportunity"
    )
    limit: int = Field(
        default=20,
        ge=1,
        le=50,
        description="Max opportunities to return"
    )


class SearchResponse(BaseModel):
    """Response from search"""
    success: bool
    query: str
    total_results: int
    extensions: List[ChromeWebStoreSearchResult]
    message: str = ""


class ExtensionDetailsResponse(BaseModel):
    """Response with extension details"""
    success: bool
    extension: Optional[ChromeWebStoreExtensionModel] = None
    error: Optional[str] = None
    message: str = ""


class ReviewsResponse(BaseModel):
    """Response with reviews"""
    success: bool
    extension_id: str
    total_reviews: int
    high_intent_count: int
    reviews: List[ChromeWebStoreReviewModel]
    message: str = ""


class OpportunityScanResponse(BaseModel):
    """Response from opportunity scan"""
    success: bool
    total_opportunities: int
    opportunities: List[ChromeWebStoreOpportunity]
    message: str = ""
