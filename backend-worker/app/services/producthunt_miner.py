"""
Product Hunt miner.
Extract posts, comments, and product data from Product Hunt.
Uses the official GraphQL API v2.
"""

import os
import re
from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

import httpx


# API Configuration
PRODUCTHUNT_API_BASE = "https://api.producthunt.com/v2/api/graphql"
PRODUCTHUNT_TOKEN_ENV = "PRODUCTHUNT_API_TOKEN"


@dataclass
class ProductHuntComment:
    """Product Hunt comment data"""
    comment_id: str
    body: str
    author: str
    votes_count: int
    created_at: str
    is_high_intent: bool = False
    sentiment: Optional[str] = None

    def to_dict(self):
        return {
            "comment_id": self.comment_id,
            "body": self.body,
            "author": self.author,
            "votes_count": self.votes_count,
            "created_at": self.created_at,
            "is_high_intent": self.is_high_intent,
            "sentiment": self.sentiment
        }


@dataclass
class ProductHuntPost:
    """Product Hunt post/product data"""
    post_id: str
    name: str
    tagline: str
    description: Optional[str]
    url: str
    website: Optional[str]
    votes_count: int
    comments_count: int
    created_at: str
    featured_at: Optional[str]
    thumbnail_url: Optional[str]
    makers: List[str]
    topics: List[str]

    def to_dict(self):
        return {
            "post_id": self.post_id,
            "name": self.name,
            "tagline": self.tagline,
            "description": self.description,
            "url": self.url,
            "website": self.website,
            "votes_count": self.votes_count,
            "comments_count": self.comments_count,
            "created_at": self.created_at,
            "featured_at": self.featured_at,
            "thumbnail_url": self.thumbnail_url,
            "makers": self.makers,
            "topics": self.topics
        }


class ProductHuntMiner:
    """
    Product Hunt miner.
    Extract posts, comments, and product data using GraphQL API v2.
    """

    # High-intent keywords
    HIGH_INTENT_PATTERNS = [
        r'\blooking for\b',
        r'\bneed\b',
        r'\bwish\b.*\bhad\b',
        r'\bwould be great if\b',
        r'\bplease add\b',
        r'\brequest\b.*\bfeature\b',
        r'\bfeature request\b',
        r'\bshould have\b',
        r'\bmissing\b',
        r'\bwhy doesn\'t\b',
        r'\bcan\'t find\b',
        r'\balternative to\b',
        r'\bbetter than\b',
        r'\btrying to find\b',
    ]

    def __init__(self, api_token: Optional[str] = None):
        """
        Initialize Product Hunt miner.

        Args:
            api_token: Product Hunt API token (or set PRODUCTHUNT_API_TOKEN env var)
        """
        self.api_token = api_token or os.getenv(PRODUCTHUNT_TOKEN_ENV)
        self.client = httpx.Client(timeout=30.0)

        if not self.api_token:
            print("[ProductHuntMiner] WARNING: No API token provided")
            print("[ProductHuntMiner] Get token at: https://www.producthunt.com/v2/oauth/applications")
        else:
            print("[ProductHuntMiner] Initialized with API token")

    def _make_graphql_request(self, query: str, variables: Optional[Dict] = None) -> Dict:
        """Make GraphQL request to Product Hunt API."""
        if not self.api_token:
            raise ValueError(
                "Product Hunt API token required. "
                f"Set {PRODUCTHUNT_TOKEN_ENV} environment variable or pass api_token parameter. "
                "Get token at: https://www.producthunt.com/v2/oauth/applications"
            )

        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }

        payload = {"query": query}
        if variables:
            payload["variables"] = variables

        try:
            response = self.client.post(PRODUCTHUNT_API_BASE, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()

            if "errors" in data:
                error_messages = [e.get("message", str(e)) for e in data["errors"]]
                raise Exception(f"GraphQL errors: {', '.join(error_messages)}")

            return data.get("data", {})

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                raise ValueError(
                    "Invalid API token. Get a new token at: "
                    "https://www.producthunt.com/v2/oauth/applications"
                )
            raise Exception(f"HTTP error: {e}")
        except Exception as e:
            raise Exception(f"Request failed: {e}")

    def search_posts(
        self,
        query: Optional[str] = None,
        featured: bool = False,
        order: str = "VOTES",
        limit: int = 20
    ) -> List[ProductHuntPost]:
        """
        Search for posts on Product Hunt.

        Args:
            query: Search query (optional, returns all if None)
            featured: Only return featured posts
            order: Order by VOTES, RANKING, NEWEST, or FEATURED_AT
            limit: Max results (max 20 per request due to API limits)

        Returns:
            List of ProductHuntPost objects
        """
        print(f"[ProductHuntMiner] Searching posts: query='{query}', featured={featured}, order={order}")

        # Build GraphQL query
        graphql_query = """
        query SearchPosts($first: Int!, $order: PostsOrder!, $featured: Boolean) {
          posts(first: $first, order: $order, featured: $featured) {
            edges {
              node {
                id
                name
                tagline
                description
                url
                website
                votesCount
                commentsCount
                createdAt
                featuredAt
                thumbnail {
                  url
                }
                makers {
                  name
                }
                topics {
                  edges {
                    node {
                      name
                    }
                  }
                }
              }
            }
          }
        }
        """

        variables = {
            "first": min(limit, 20),  # API max is 20
            "order": order,
            "featured": featured
        }

        try:
            data = self._make_graphql_request(graphql_query, variables)
            posts_data = data.get("posts", {}).get("edges", [])

            posts = []
            for edge in posts_data:
                node = edge.get("node", {})
                post = self._parse_post(node)
                posts.append(post)

            print(f"[ProductHuntMiner] Found {len(posts)} posts")
            return posts

        except Exception as e:
            print(f"[ProductHuntMiner] Error searching posts: {e}")
            return []

    def get_post(self, post_id: Optional[str] = None, slug: Optional[str] = None) -> Optional[ProductHuntPost]:
        """
        Get a specific post by ID or slug.

        Args:
            post_id: Product Hunt post ID
            slug: Product Hunt post slug (URL-friendly name)

        Returns:
            ProductHuntPost object or None
        """
        if not post_id and not slug:
            raise ValueError("Either post_id or slug must be provided")

        print(f"[ProductHuntMiner] Fetching post: id={post_id}, slug={slug}")

        graphql_query = """
        query GetPost($id: ID, $slug: String) {
          post(id: $id, slug: $slug) {
            id
            name
            tagline
            description
            url
            website
            votesCount
            commentsCount
            createdAt
            featuredAt
            thumbnail {
              url
            }
            makers {
              name
            }
            topics {
              edges {
                node {
                  name
                }
              }
            }
          }
        }
        """

        variables = {}
        if post_id:
            variables["id"] = post_id
        if slug:
            variables["slug"] = slug

        try:
            data = self._make_graphql_request(graphql_query, variables)
            post_data = data.get("post")

            if not post_data:
                return None

            post = self._parse_post(post_data)
            print(f"[ProductHuntMiner] Post: {post.name} ({post.votes_count} votes, {post.comments_count} comments)")
            return post

        except Exception as e:
            print(f"[ProductHuntMiner] Error fetching post: {e}")
            return None

    def get_comments(self, post_id: str, limit: int = 50) -> List[ProductHuntComment]:
        """
        Get comments for a post.

        Note: Due to API complexity limits, this fetches top-level comments only.

        Args:
            post_id: Product Hunt post ID
            limit: Max comments to return

        Returns:
            List of ProductHuntComment objects
        """
        print(f"[ProductHuntMiner] Fetching comments for post: {post_id}")

        graphql_query = """
        query GetComments($id: ID!, $first: Int!) {
          post(id: $id) {
            id
            comments(first: $first, order: VOTES) {
              edges {
                node {
                  id
                  body
                  user {
                    name
                  }
                  votesCount
                  createdAt
                }
              }
            }
          }
        }
        """

        variables = {
            "id": post_id,
            "first": min(limit, 20)  # API complexity limits
        }

        try:
            data = self._make_graphql_request(graphql_query, variables)
            post_data = data.get("post", {})
            comments_data = post_data.get("comments", {}).get("edges", [])

            comments = []
            for edge in comments_data:
                node = edge.get("node", {})
                comment = self._parse_comment(node)
                comments.append(comment)

            print(f"[ProductHuntMiner] Fetched {len(comments)} comments")

            # Count high-intent comments
            high_intent_count = sum(1 for c in comments if c.is_high_intent)
            if high_intent_count > 0:
                print(f"[ProductHuntMiner] High-intent comments: {high_intent_count}")

            return comments

        except Exception as e:
            print(f"[ProductHuntMiner] Error fetching comments: {e}")
            return []

    def _parse_post(self, node: Dict) -> ProductHuntPost:
        """Parse post data from GraphQL response."""
        # Extract makers
        makers = [m.get("name", "Unknown") for m in node.get("makers", [])]

        # Extract topics
        topics_edges = node.get("topics", {}).get("edges", [])
        topics = [edge.get("node", {}).get("name", "") for edge in topics_edges]

        # Get thumbnail
        thumbnail = node.get("thumbnail", {})
        thumbnail_url = thumbnail.get("url") if thumbnail else None

        return ProductHuntPost(
            post_id=node.get("id", ""),
            name=node.get("name", ""),
            tagline=node.get("tagline", ""),
            description=node.get("description"),
            url=node.get("url", ""),
            website=node.get("website"),
            votes_count=node.get("votesCount", 0),
            comments_count=node.get("commentsCount", 0),
            created_at=node.get("createdAt", ""),
            featured_at=node.get("featuredAt"),
            thumbnail_url=thumbnail_url,
            makers=makers,
            topics=topics
        )

    def _parse_comment(self, node: Dict) -> ProductHuntComment:
        """Parse comment data from GraphQL response."""
        body = node.get("body", "")
        author = node.get("user", {}).get("name", "Unknown")

        # Check for high intent
        is_high_intent = self._is_high_intent(body)

        # Detect sentiment
        sentiment = self._detect_sentiment(body)

        return ProductHuntComment(
            comment_id=node.get("id", ""),
            body=body,
            author=author,
            votes_count=node.get("votesCount", 0),
            created_at=node.get("createdAt", ""),
            is_high_intent=is_high_intent,
            sentiment=sentiment
        )

    def _is_high_intent(self, text: str) -> bool:
        """Check if text contains high-intent signals."""
        text_lower = text.lower()
        for pattern in self.HIGH_INTENT_PATTERNS:
            if re.search(pattern, text_lower):
                return True
        return False

    def _detect_sentiment(self, text: str) -> str:
        """
        Detect sentiment from text.

        Returns: "positive", "negative", or "neutral"
        """
        positive_words = ['great', 'awesome', 'love', 'best', 'excellent', 'amazing', 'perfect', 'fantastic', 'congrats', 'brilliant']
        negative_words = ['bad', 'terrible', 'hate', 'worst', 'awful', 'sucks', 'broken', 'issue', 'problem', 'disappointed', 'confusing']

        text_lower = text.lower()

        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)

        if pos_count > neg_count:
            return "positive"
        elif neg_count > pos_count:
            return "negative"
        else:
            return "neutral"

    def close(self):
        """Close HTTP client."""
        self.client.close()


# Convenience functions
def search_producthunt(query: Optional[str] = None, limit: int = 20, api_token: Optional[str] = None) -> List[dict]:
    """
    Quick search function.

    Usage:
        posts = search_producthunt("AI tool", limit=10, api_token="your_token")
    """
    miner = ProductHuntMiner(api_token=api_token)
    posts = miner.search_posts(query=query, limit=limit)
    miner.close()
    return [p.to_dict() for p in posts]


def get_post_with_comments(post_id: str, comment_limit: int = 20, api_token: Optional[str] = None) -> dict:
    """
    Quick function to get post with comments.

    Usage:
        data = get_post_with_comments("post-id", comment_limit=20, api_token="your_token")
    """
    miner = ProductHuntMiner(api_token=api_token)
    post = miner.get_post(post_id=post_id)
    comments = miner.get_comments(post_id, limit=comment_limit) if post else []
    miner.close()

    return {
        "post": post.to_dict() if post else None,
        "comments": [c.to_dict() for c in comments]
    }


if __name__ == "__main__":
    # Test the miner
    import json
    import sys

    print(f"\n{'='*60}")
    print(f"Testing Product Hunt Miner")
    print(f"{'='*60}\n")

    # Check for API token
    api_token = os.getenv(PRODUCTHUNT_TOKEN_ENV)
    if not api_token:
        print("❌ No API token found!")
        print(f"   Set {PRODUCTHUNT_TOKEN_ENV} environment variable")
        print("   Get token at: https://www.producthunt.com/v2/oauth/applications")
        print()
        sys.exit(1)

    miner = ProductHuntMiner(api_token=api_token)

    try:
        # Test 1: Search for posts
        print("Test 1: Search for recent featured posts...")
        posts = miner.search_posts(featured=True, order="NEWEST", limit=5)

        if posts:
            print(f"\n📱 Recent Featured Products:")
            for i, post in enumerate(posts[:3], 1):
                print(f"\n{i}. {post.name}")
                print(f"   Tagline: {post.tagline}")
                print(f"   Votes: {post.votes_count} | Comments: {post.comments_count}")
                print(f"   Makers: {', '.join(post.makers)}")
                print(f"   URL: {post.url}")

            # Test 2: Get post with comments
            first_post = posts[0]
            print(f"\n\nTest 2: Fetching comments for '{first_post.name}'...")
            comments = miner.get_comments(first_post.post_id, limit=10)

            if comments:
                print(f"\n{'='*60}")
                print(f"Sample Comments:")
                print(f"{'='*60}\n")

                for i, comment in enumerate(comments[:5], 1):
                    print(f"{i}. By: {comment.author}")
                    print(f"   Votes: {comment.votes_count}")
                    print(f"   High-Intent: {'✅' if comment.is_high_intent else '❌'}")
                    print(f"   Sentiment: {comment.sentiment}")
                    print(f"   Text: {comment.body[:150]}...")
                    print()

                # Save to JSON
                output = {
                    "post": first_post.to_dict(),
                    "comments": [c.to_dict() for c in comments]
                }
                output_file = f"producthunt_{first_post.post_id}_data.json"
                with open(output_file, "w") as f:
                    json.dump(output, f, indent=2)

                print(f"✅ Saved post and {len(comments)} comments to {output_file}")
                print()

    except Exception as e:
        print(f"❌ Error: {e}")
        print()
        sys.exit(1)

    finally:
        miner.close()
