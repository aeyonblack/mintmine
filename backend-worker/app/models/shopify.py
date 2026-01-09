"""
Pydantic models for Shopify app data.
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ReviewModel(BaseModel):
    """Individual review"""
    rating: int = Field(..., ge=1, le=5, description="Star rating 1-5")
    text: str = Field(..., description="Review text content")
    author: str = Field(..., description="Reviewer name")
    date: str = Field(..., description="Review date")
    helpful_count: int = Field(default=0, description="Helpful votes")
    scraped_at: str = Field(..., description="When this was scraped")


class AppDataModel(BaseModel):
    """Complete app data with reviews"""
    app_name: str = Field(..., description="App name")
    app_slug: str = Field(..., description="App URL slug")
    app_url: str = Field(..., description="Full app URL")
    rating: float = Field(..., ge=0, le=5, description="Overall rating")
    review_count: int = Field(..., ge=0, description="Total review count")
    reviews: List[ReviewModel] = Field(default_factory=list, description="Scraped reviews")
    scraped_at: str = Field(..., description="When this was scraped")


class ScrapeRequest(BaseModel):
    """Request to scrape an app"""
    url_or_slug: str = Field(
        ...,
        description="App URL or slug (e.g., 'judge-me' or 'https://apps.shopify.com/judge-me')",
        examples=["judge-me", "https://apps.shopify.com/privy"]
    )
    save_to_file: bool = Field(
        default=False,
        description="Whether to save results to JSON file"
    )


class ScrapeResponse(BaseModel):
    """Response from scrape operation"""
    success: bool
    data: Optional[AppDataModel] = None
    error: Optional[str] = None
    message: str = Field(default="", description="Human-readable message")
