"""
Pydantic models for Product Hunt data.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class ProductHuntCommentModel(BaseModel):
    """Individual Product Hunt comment"""
    comment_id: str
    body: str
    author: str
    votes_count: int
    created_at: str
    is_high_intent: bool = False
    sentiment: Optional[str] = None


class ProductHuntPostModel(BaseModel):
    """Product Hunt post/product details"""
    post_id: str
    name: str
    tagline: str
    description: Optional[str] = None
    url: str
    website: Optional[str] = None
    votes_count: int
    comments_count: int
    created_at: str
    featured_at: Optional[str] = None
    thumbnail_url: Optional[str] = None
    makers: List[str] = Field(default_factory=list)
    topics: List[str] = Field(default_factory=list)


class SearchPostsRequest(BaseModel):
    """Request to search Product Hunt posts"""
    query: Optional[str] = Field(
        default=None,
        description="Search query (optional, returns all if None)"
    )
    featured: bool = Field(
        default=False,
        description="Only return featured posts"
    )
    order: str = Field(
        default="VOTES",
        description="Order by: VOTES, RANKING, NEWEST, or FEATURED_AT"
    )
    limit: int = Field(
        default=20,
        ge=1,
        le=20,
        description="Max results (API limit is 20)"
    )


class GetPostRequest(BaseModel):
    """Request to get post details"""
    post_id: Optional[str] = Field(
        default=None,
        description="Product Hunt post ID"
    )
    slug: Optional[str] = Field(
        default=None,
        description="Product Hunt post slug (URL-friendly name)"
    )

    def model_post_init(self, __context):
        """Validate that at least one field is provided."""
        if not self.post_id and not self.slug:
            raise ValueError("Either post_id or slug must be provided")


class GetCommentsRequest(BaseModel):
    """Request to get post comments"""
    post_id: str = Field(
        ...,
        description="Product Hunt post ID"
    )
    limit: int = Field(
        default=20,
        ge=1,
        le=20,
        description="Max comments (API complexity limit is ~20)"
    )
    high_intent_only: bool = Field(
        default=False,
        description="Only return high-intent comments"
    )


class PostWithCommentsRequest(BaseModel):
    """Request to get post with comments"""
    post_id: Optional[str] = Field(
        default=None,
        description="Product Hunt post ID"
    )
    slug: Optional[str] = Field(
        default=None,
        description="Product Hunt post slug"
    )
    comment_limit: int = Field(
        default=20,
        ge=1,
        le=20,
        description="Max comments to return"
    )

    def model_post_init(self, __context):
        """Validate that at least one field is provided."""
        if not self.post_id and not self.slug:
            raise ValueError("Either post_id or slug must be provided")


class SearchPostsResponse(BaseModel):
    """Response from search"""
    success: bool
    total_results: int
    posts: List[ProductHuntPostModel]
    message: str = ""


class GetPostResponse(BaseModel):
    """Response with post details"""
    success: bool
    post: Optional[ProductHuntPostModel] = None
    error: Optional[str] = None
    message: str = ""


class GetCommentsResponse(BaseModel):
    """Response with comments"""
    success: bool
    post_id: str
    total_comments: int
    high_intent_count: int
    comments: List[ProductHuntCommentModel]
    message: str = ""


class PostWithCommentsResponse(BaseModel):
    """Response with post and comments"""
    success: bool
    post: Optional[ProductHuntPostModel] = None
    comments: List[ProductHuntCommentModel] = Field(default_factory=list)
    high_intent_count: int = 0
    message: str = ""
