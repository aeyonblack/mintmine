"""
Product Hunt miner using GraphQL API v2.

Uses Product Hunt's official GraphQL API for real-time data access.
Provides posts, comments, and full metadata.
"""

from datetime import datetime, timezone, timedelta
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

import httpx


# GraphQL API Configuration
GRAPHQL_API_URL = "https://api.producthunt.com/v2/api/graphql"
# TODO: Move to environment variable for production
DEVELOPER_TOKEN = "VxF7mPccFvxr2hCnvq1X2A4CLDinkaOKogqiDNA52pg"


@dataclass
class ProductHuntPost:
    """Product Hunt post/product data"""
    post_id: str
    name: str
    tagline: str
    description: str
    slug: str
    url: str
    website: Optional[str]
    votes_count: int
    comments_count: int
    created_at: str
    featured_at: Optional[str]
    thumbnail_url: Optional[str]
    maker_name: str
    makers: List[str]
    topics: List[str]
    
    def to_dict(self):
        return {
            "id": self.post_id,
            "post_id": self.post_id,
            "name": self.name,
            "tagline": self.tagline,
            "description": self.description,
            "slug": self.slug,
            "url": self.url,
            "website": self.website,
            "votes_count": self.votes_count,
            "comments_count": self.comments_count,
            "created_at": self.created_at,
            "featured_at": self.featured_at,
            "thumbnail_url": self.thumbnail_url,
            "maker_name": self.maker_name,
            "makers": self.makers,
            "topics": self.topics
        }


@dataclass
class ProductHuntComment:
    """Product Hunt comment on a post"""
    comment_id: str
    body: str
    author: str
    votes_count: int
    created_at: str
    
    def to_dict(self):
        return {
            "comment_id": self.comment_id,
            "body": self.body,
            "author": self.author,
            "votes_count": self.votes_count,
            "created_at": self.created_at
        }


class ProductHuntMiner:
    """
    Product Hunt miner using GraphQL API v2.
    
    Uses the official GraphQL API that provides real-time access
    to posts, comments, and all metadata.
    """
    
    def __init__(self, api_token: Optional[str] = None):
        """Initialize Product Hunt miner with GraphQL API."""
        self.api_token = api_token or DEVELOPER_TOKEN
        self.client = httpx.Client(timeout=30.0)
        print("[ProductHuntMiner] Initialized with GraphQL API")
    
    def _make_graphql_request(self, query: str, variables: Optional[Dict] = None) -> Dict:
        """Make GraphQL request to Product Hunt API."""
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
        
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
        
        try:
            response = self.client.post(GRAPHQL_API_URL, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            if "errors" in data:
                error_messages = [e.get("error_description", str(e)) for e in data["errors"]]
                raise Exception(f"GraphQL errors: {', '.join(error_messages)}")
            
            return data.get("data", {})
            
        except httpx.HTTPStatusError as e:
            raise Exception(f"HTTP error: {e}")
        except Exception as e:
            raise Exception(f"Request failed: {e}")
    
    def search_posts(
        self,
        query: str = "",
        limit: int = 20,
        order: str = "VOTES",
        featured: bool = False,
        time_range: str = "all",
    ) -> List[ProductHuntPost]:
        """
        Search for posts on Product Hunt using GraphQL.
        
        Strategy: GraphQL posts query doesn't support text search.
        So we:
        1. Find relevant topics using topics(query:) 
        2. Get posts from those topics
        3. Apply client-side text filtering for precision
        
        Args:
            query: Search query
            limit: Max results
            order: VOTES, NEWEST, or FEATURED_AT
            featured: Only return featured posts
            time_range: Time filter (day, week, month, 3months, 6months, year, all)
            
        Returns:
            List of ProductHuntPost objects
        """
        print(f"[ProductHuntMiner] Searching: query='{query}', limit={limit}, order={order}")
        
        all_posts = []
        
        if query:
            # Step 1: Find relevant topics by searching topic names
            topics = self._find_topics_for_query(query)
            
            if topics:
                # Step 2: Get posts from each relevant topic
                for topic_slug in topics[:3]:  # Limit to top 3 topics
                    topic_posts = self._get_posts_by_topic(
                        topic_slug=topic_slug,
                        limit=min(limit, 20),
                        order=order,
                        featured=featured
                    )
                    all_posts.extend(topic_posts)
            
            # Also get recent posts and filter (fallback for topics that don't match)
            if len(all_posts) < limit:
                recent_posts = self._get_recent_posts(
                    limit=20,
                    order=order,
                    featured=featured
                )
                # Client-side filter by query
                query_lower = query.lower()
                for post in recent_posts:
                    searchable = f"{post.name} {post.tagline} {post.description}".lower()
                    if query_lower in searchable and post not in all_posts:
                        all_posts.append(post)
        else:
            # No query - just get top/recent posts
            all_posts = self._get_recent_posts(limit=limit, order=order, featured=featured)
        
        # Deduplicate by post_id
        seen_ids = set()
        unique_posts = []
        for post in all_posts:
            if post.post_id not in seen_ids:
                seen_ids.add(post.post_id)
                unique_posts.append(post)
        
        # Apply time filter
        if time_range != "all":
            unique_posts = self._filter_by_time_range(unique_posts, time_range)
        
        # Limit results
        result = unique_posts[:limit]
        print(f"[ProductHuntMiner] Found {len(result)} posts")
        return result
    
    def _find_topics_for_query(self, query: str) -> List[str]:
        """Find topic slugs that match the query.
        
        Splits multi-word queries and searches for each word separately,
        then combines and deduplicates results.
        """
        graphql_query = """
        query FindTopics($query: String!, $first: Int!) {
          topics(query: $query, first: $first) {
            edges {
              node {
                slug
                name
                postsCount
              }
            }
          }
        }
        """
        
        # Split query into individual words and search each
        words = query.lower().split()
        
        # Also add common mappings for abbreviations
        word_mappings = {
            "ai": ["artificial", "intelligence", "ai"],
            "ml": ["machine", "learning"],
            "dev": ["developer", "development"],
            "saas": ["saas", "software"],
        }
        
        search_terms = set()
        for word in words:
            if word in word_mappings:
                search_terms.update(word_mappings[word])
            else:
                search_terms.add(word)
        
        all_topics = []
        seen_slugs = set()
        
        for term in search_terms:
            if len(term) < 2:  # Skip very short terms
                continue
            try:
                data = self._make_graphql_request(graphql_query, {"query": term, "first": 3})
                topics_data = data.get("topics", {}).get("edges", [])
                
                for edge in topics_data:
                    node = edge["node"]
                    slug = node["slug"]
                    if slug not in seen_slugs:
                        seen_slugs.add(slug)
                        all_topics.append((slug, node["postsCount"]))
                        
            except Exception as e:
                print(f"[ProductHuntMiner] Error finding topics for '{term}': {e}")
        
        # Sort by postsCount and return top slugs
        all_topics.sort(key=lambda x: x[1], reverse=True)
        slugs = [t[0] for t in all_topics[:5]]
        
        if slugs:
            print(f"[ProductHuntMiner] Found topics for '{query}': {slugs}")
        else:
            print(f"[ProductHuntMiner] No topics found for '{query}'")
        
        return slugs
    
    def _get_posts_by_topic(
        self,
        topic_slug: str,
        limit: int = 20,
        order: str = "VOTES",
        featured: bool = False
    ) -> List[ProductHuntPost]:
        """Get posts from a specific topic."""
        graphql_query = """
        query GetPostsByTopic($topic: String!, $first: Int!, $order: PostsOrder, $featured: Boolean) {
          posts(topic: $topic, first: $first, order: $order, featured: $featured) {
            edges {
              node {
                id
                name
                tagline
                description
                slug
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
            "topic": topic_slug,
            "first": min(limit, 20),
            "order": order,
            "featured": featured if featured else None
        }
        
        try:
            data = self._make_graphql_request(graphql_query, variables)
            posts_data = data.get("posts", {}).get("edges", [])
            return [self._parse_post_node(e["node"]) for e in posts_data]
            
        except Exception as e:
            print(f"[ProductHuntMiner] Error getting posts for topic {topic_slug}: {e}")
            return []
    
    def _get_recent_posts(
        self,
        limit: int = 20,
        order: str = "VOTES",
        featured: bool = False
    ) -> List[ProductHuntPost]:
        """Get recent/top posts without topic filter."""
        graphql_query = """
        query GetRecentPosts($first: Int!, $order: PostsOrder, $featured: Boolean) {
          posts(first: $first, order: $order, featured: $featured) {
            edges {
              node {
                id
                name
                tagline
                description
                slug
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
            "first": min(limit, 20),
            "order": order,
            "featured": featured if featured else None
        }
        
        try:
            data = self._make_graphql_request(graphql_query, variables)
            posts_data = data.get("posts", {}).get("edges", [])
            return [self._parse_post_node(e["node"]) for e in posts_data]
            
        except Exception as e:
            print(f"[ProductHuntMiner] Error getting recent posts: {e}")
            return []
    
    def get_post(
        self, 
        post_id: Optional[str] = None, 
        slug: Optional[str] = None
    ) -> Optional[ProductHuntPost]:
        """
        Get a specific post by ID or slug.
        
        Args:
            post_id: Product Hunt post ID
            slug: Product Hunt post slug
            
        Returns:
            ProductHuntPost or None if not found
        """
        if not post_id and not slug:
            raise ValueError("Either post_id or slug required")
        
        print(f"[ProductHuntMiner] Fetching post: id={post_id}, slug={slug}")
        
        # Build GraphQL query
        graphql_query = """
        query GetPost($id: ID, $slug: String) {
          post(id: $id, slug: $slug) {
            id
            name
            tagline
            description
            slug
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
            
            return self._parse_post_node(post_data)
            
        except Exception as e:
            print(f"[ProductHuntMiner] Error fetching post: {e}")
            return None
    
    def get_comments(self, post_id: str, limit: int = 50) -> List[ProductHuntComment]:
        """
        Get comments for a post.
        
        Args:
            post_id: Product Hunt post ID
            limit: Max comments to return
            
        Returns:
            List of ProductHuntComment objects
        """
        print(f"[ProductHuntMiner] Fetching comments for post: {post_id}")
        
        graphql_query = """
        query GetComments($postId: ID!, $first: Int!) {
          post(id: $postId) {
            id
            comments(first: $first) {
              edges {
                node {
                  id
                  body
                  votesCount
                  createdAt
                  user {
                    name
                  }
                }
              }
            }
          }
        }
        """
        
        variables = {
            "postId": post_id,
            "first": min(limit, 20)  # API complexity limits
        }
        
        try:
            data = self._make_graphql_request(graphql_query, variables)
            post_data = data.get("post", {})
            comments_data = post_data.get("comments", {}).get("edges", [])
            
            comments = []
            for i, edge in enumerate(comments_data):
                node = edge.get("node", {})
                # Pass index for fallback name generation (first comment = Maker)
                comment = self._parse_comment_node(node, index=i, is_first=(i == 0))
                comments.append(comment)
            
            print(f"[ProductHuntMiner] Fetched {len(comments)} comments")
            return comments
            
        except Exception as e:
            print(f"[ProductHuntMiner] Error fetching comments: {e}")
            return []
    
    def get_post_with_comments(
        self,
        post_id: Optional[str] = None,
        slug: Optional[str] = None,
        comment_limit: int = 50
    ) -> Dict[str, Any]:
        """
        Get a post with its comments.
        
        Args:
            post_id: Product Hunt post ID
            slug: Product Hunt post slug
            comment_limit: Max comments
            
        Returns:
            Dict with "post" and "comments" keys
        """
        # First get the post
        post = self.get_post(post_id=post_id, slug=slug)
        
        if not post:
            return {"post": None, "comments": []}
        
        # Then get comments using the post ID
        comments = self.get_comments(post_id=post.post_id, limit=comment_limit)
        
        return {
            "post": post.to_dict(),
            "comments": [c.to_dict() for c in comments]
        }
    
    def _parse_post_node(self, node: Dict) -> ProductHuntPost:
        """Parse GraphQL post node to ProductHuntPost."""
        # Extract makers - handle [REDACTED] names
        makers_data = node.get("makers", [])
        makers = []
        for i, m in enumerate(makers_data):
            name = m.get("name", "")
            if name == "[REDACTED]" or not name:
                name = f"Maker #{i+1}" if i > 0 else "Maker"
            makers.append(name)
        maker_name = makers[0] if makers else "Maker"
        
        # Extract topics
        topics_edges = node.get("topics", {}).get("edges", [])
        topics = [edge.get("node", {}).get("name", "") for edge in topics_edges]
        
        # Get thumbnail
        thumbnail = node.get("thumbnail", {})
        thumbnail_url = thumbnail.get("url") if thumbnail else None
        
        return ProductHuntPost(
            post_id=str(node.get("id", "")),
            name=node.get("name", ""),
            tagline=node.get("tagline", ""),
            description=node.get("description", ""),
            slug=node.get("slug", ""),
            url=node.get("url", ""),
            website=node.get("website"),
            votes_count=node.get("votesCount", 0),
            comments_count=node.get("commentsCount", 0),
            created_at=node.get("createdAt", ""),
            featured_at=node.get("featuredAt"),
            thumbnail_url=thumbnail_url,
            maker_name=maker_name,
            makers=makers,
            topics=topics
        )
    
    def _parse_comment_node(self, node: Dict, index: int = 0, is_first: bool = False) -> ProductHuntComment:
        """Parse GraphQL comment node to ProductHuntComment.
        
        Note: Product Hunt API redacts user names for privacy (GDPR).
        We generate fallback display names based on comment position.
        The first comment is typically from the Maker.
        """
        user = node.get("user", {})
        author = user.get("name", "Unknown") if user else "Unknown"
        
        # Handle [REDACTED] names with fallback display names
        if author == "[REDACTED]" or not author or author == "Unknown":
            if is_first or index == 0:
                # First comment is usually the maker's intro
                author = "Maker"
            else:
                author = f"Hunter #{index}"
        
        return ProductHuntComment(
            comment_id=str(node.get("id", "")),
            body=node.get("body", ""),
            author=author,
            votes_count=node.get("votesCount", 0),
            created_at=node.get("createdAt", "")
        )
    
    def _filter_by_time_range(self, posts: List[ProductHuntPost], time_range: str) -> List[ProductHuntPost]:
        """Filter posts by time range client-side."""
        time_map = {
            "day": timedelta(days=1),
            "week": timedelta(weeks=1),
            "month": timedelta(days=30),
            "3months": timedelta(days=90),
            "6months": timedelta(days=180),
            "year": timedelta(days=365),
        }
        
        time_delta = time_map.get(time_range)
        if not time_delta:
            return posts
        
        cutoff = datetime.now(timezone.utc) - time_delta
        
        filtered = []
        for post in posts:
            try:
                post_time = datetime.fromisoformat(post.created_at.replace("Z", "+00:00"))
                if post_time >= cutoff:
                    filtered.append(post)
            except:
                # If parsing fails, include the post
                filtered.append(post)
        
        print(f"[ProductHuntMiner] Time filter {time_range}: {len(posts)} -> {len(filtered)} posts")
        return filtered
    
    def close(self):
        """Close HTTP client."""
        self.client.close()


# Convenience function
def search_producthunt(query: str, limit: int = 20) -> List[dict]:
    """
    Quick search function.
    
    Usage:
        posts = search_producthunt("AI productivity", limit=10)
    """
    miner = ProductHuntMiner()
    posts = miner.search_posts(query=query, limit=limit)
    miner.close()
    return [p.to_dict() for p in posts]


if __name__ == "__main__":
    # Test the miner
    import json
    
    print(f"\n{'='*60}")
    print(f"Testing Product Hunt Miner (GraphQL API)")
    print(f"{'='*60}\n")
    
    miner = ProductHuntMiner()
    
    try:
        # Test 1: Search posts
        print("Test 1: Search for 'AI' posts...")
        posts = miner.search_posts(query="AI", limit=3)
        
        if posts:
            print(f"\n📱 Found {len(posts)} products:")
            for post in posts:
                print(f"  - {post.name} ({post.votes_count} votes, {post.comments_count} comments)")
                print(f"    Created: {post.created_at}")
        
        # Test 2: Get post with comments
        if posts:
            print(f"\n\nTest 2: Fetch post with comments...")
            result = miner.get_post_with_comments(post_id=posts[0].post_id)
            print(f"  Post: {result['post']['name']}")
            print(f"  Comments: {len(result['comments'])}")
            if result['comments']:
                print(f"  First comment: {result['comments'][0]['body'][:100]}...")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        miner.close()
    
    print(f"\n{'='*60}\n")
