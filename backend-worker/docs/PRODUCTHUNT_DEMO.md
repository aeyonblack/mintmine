# Product Hunt Miner - Ready! ✅

## What We Built

**Complete Product Hunt mining service** - GraphQL API v2 integration!

**⚠️ Authentication Required:** Product Hunt requires API token (free to get!)

## Setup: Get Your API Token

### Step 1: Create Product Hunt Account
1. Go to [https://www.producthunt.com/](https://www.producthunt.com/)
2. Sign up or log in

### Step 2: Create API Application
1. Visit [https://www.producthunt.com/v2/oauth/applications](https://www.producthunt.com/v2/oauth/applications)
2. Click "Create an application"
3. Fill in:
   - **Name:** "MintMine Content Miner" (or any name)
   - **Redirect URI:** `http://localhost:8000/callback` (not used for developer token)
4. Click "Create application"

### Step 3: Get Developer Token
1. On your application page, look for "Developer Token"
2. Copy the token (looks like: `abc123def456...`)
3. Keep it secret!

### Step 4: Set Environment Variable

```bash
# On macOS/Linux
export PRODUCTHUNT_API_TOKEN="your_token_here"

# Or add to your .env file
echo "PRODUCTHUNT_API_TOKEN=your_token_here" >> .env
```

**Done!** You're ready to mine Product Hunt data.

---

## What You Can Extract

### Post/Product Data
```json
{
  "post_id": "12345",
  "name": "Awesome AI Tool",
  "tagline": "Generate amazing content with AI",
  "description": "Full product description...",
  "url": "https://www.producthunt.com/posts/awesome-ai-tool",
  "website": "https://awesomeai.com",
  "votes_count": 247,
  "comments_count": 42,
  "created_at": "2026-01-08T10:00:00Z",
  "featured_at": "2026-01-08T12:00:00Z",
  "thumbnail_url": "https://...",
  "makers": ["John Doe", "Jane Smith"],
  "topics": ["Artificial Intelligence", "Productivity"]
}
```

### Comment Data
```json
{
  "comment_id": "67890",
  "body": "This is amazing! Would love to see X feature added.",
  "author": "ProductHunter",
  "votes_count": 15,
  "created_at": "2026-01-08T11:30:00Z",
  "is_high_intent": true,
  "sentiment": "positive"
}
```

---

## Features

### ✅ Search Products
- Search by keyword or get all posts
- Filter by featured status
- Sort by: VOTES, RANKING, NEWEST, FEATURED_AT
- Returns up to 20 products per request (API limit)

### ✅ Get Product Details
- Complete product information
- Maker/creator list
- Vote and comment counts
- Featured date, topics, thumbnail
- Product website and PH URL

### ✅ Mine Comments
- Top-level comments (sorted by votes)
- Up to 20 comments per request (API complexity limit)
- Author, votes, timestamp

### ✅ High-Intent Detection
- Feature requests
- Product comparisons
- "Looking for alternative"
- "Need X feature"
- "Would be great if"
- "Better than X"

### ✅ Sentiment Analysis
- Positive/Negative/Neutral
- Keyword-based classification
- Automatic tagging

---

## API Endpoints

### `POST /producthunt/search`

Search for posts.

**Request:**
```json
{
  "query": null,
  "featured": true,
  "order": "VOTES",
  "limit": 20
}
```

**Response:**
```json
{
  "success": true,
  "total_results": 20,
  "posts": [
    {
      "post_id": "12345",
      "name": "Awesome AI Tool",
      "tagline": "Generate content with AI",
      "votes_count": 247,
      "comments_count": 42,
      "makers": ["John Doe"],
      "topics": ["AI", "Productivity"]
    }
  ]
}
```

---

### `POST /producthunt/post`

Get post details.

**Request:**
```json
{
  "post_id": "12345"
}
```

Or by slug:
```json
{
  "slug": "awesome-ai-tool"
}
```

**Response:**
```json
{
  "success": true,
  "post": {
    "post_id": "12345",
    "name": "Awesome AI Tool",
    "tagline": "Generate content with AI",
    "description": "Full description...",
    "votes_count": 247,
    "comments_count": 42,
    "website": "https://awesomeai.com",
    "makers": ["John Doe"],
    "topics": ["AI"]
  }
}
```

---

### `POST /producthunt/comments`

Get post comments.

**Request:**
```json
{
  "post_id": "12345",
  "limit": 20,
  "high_intent_only": false
}
```

**Response:**
```json
{
  "success": true,
  "post_id": "12345",
  "total_comments": 20,
  "high_intent_count": 5,
  "comments": [
    {
      "comment_id": "67890",
      "body": "Love this! Need X feature.",
      "author": "ProductHunter",
      "votes_count": 15,
      "is_high_intent": true,
      "sentiment": "positive"
    }
  ]
}
```

---

### `POST /producthunt/post-with-comments`

Get post and comments in one request.

**Request:**
```json
{
  "post_id": "12345",
  "comment_limit": 20
}
```

Or by slug:
```json
{
  "slug": "awesome-ai-tool",
  "comment_limit": 20
}
```

**Response:**
```json
{
  "success": true,
  "post": {...},
  "comments": [...],
  "high_intent_count": 5
}
```

---

## Use Cases

### 1. **Product Launch Validation**

**Track recent launches in your category:**
```bash
POST /producthunt/search
{
  "query": null,
  "featured": true,
  "order": "NEWEST",
  "limit": 20
}
```

**Analyze:**
- What products are launching?
- What features do they have?
- How is reception (votes, comments)?
- What are users asking for?

**Example insights:**
- "5 AI tools launched this week"
- "Average votes: 180 for featured products"
- "Top request: API access (mentioned 12 times)"

---

### 2. **Competitor Analysis**

**Track competitor products:**
```bash
POST /producthunt/post-with-comments
{
  "slug": "competitor-product",
  "comment_limit": 20
}
```

**Monitor:**
- Vote trends
- User feedback
- Feature requests
- Pain points
- Pricing discussions

**Example:**
- "Competitor has 500+ votes"
- "Users complaining about pricing"
- "Top feature request: Dark mode"

---

### 3. **Feature Discovery**

**Mine comments for feature requests:**
```bash
POST /producthunt/comments
{
  "post_id": "12345",
  "high_intent_only": true
}
```

**Extract:**
- "Would love to see X"
- "Missing Y feature"
- "Please add Z"
- "Needs integration with..."

**Build what users want!**

---

### 4. **Market Research**

**Search category:**
```bash
POST /producthunt/search
{
  "query": "productivity tool",
  "order": "VOTES",
  "limit": 20
}
```

**Analyze market:**
- How many competitors?
- What's their traction (votes)?
- What features are common?
- What gaps exist?

**Example validation:**
- Market: 50+ productivity tools
- Top products: 200-500 votes
- Common features: Calendar, Tasks, Notes
- Gap: "No tool for X specific use case"

---

### 5. **Trend Spotting**

**Track featured products daily:**
```bash
POST /producthunt/search
{
  "featured": true,
  "order": "FEATURED_AT",
  "limit": 20
}
```

**Identify trends:**
- What categories are hot?
- What technologies are popular?
- What problems are being solved?

**Example trends:**
- "AI tools dominating (12 of 20 featured)"
- "No-code movement strong (8 products)"
- "Privacy-focused products trending"

---

### 6. **Launch Strategy**

**Study successful launches:**
```bash
POST /producthunt/search
{
  "order": "VOTES",
  "limit": 20
}
```

**Learn from winners:**
- What makes a good tagline?
- What maker strategies work?
- What launch times are best?
- What topics get traction?

---

## Technical Details

**API Used:**
- **Product Hunt GraphQL API v2**
- Base: `https://api.producthunt.com/v2/api/graphql`
- Authentication: OAuth2 Developer Token (Bearer)

**Libraries:**
- `httpx` - HTTP client (already in requirements)
- No special dependencies needed!

**Rate Limits:**
- **Complexity limit:** 1000 per request
- **Rate limit:** Resets every 15 minutes
- **Results per request:** 20 (GraphQL API limit)

**Data Freshness:**
- Real-time from Product Hunt
- New products appear immediately
- Comments updated live

---

## Quick Start

### CLI Test

**With API token:**
```bash
cd backend-worker
source venv/bin/activate

# Set token
export PRODUCTHUNT_API_TOKEN="your_token_here"

# Run test
python app/services/producthunt_miner.py
```

**Expected output:**
```
Testing Product Hunt Miner
[ProductHuntMiner] Initialized with API token
Test 1: Search for recent featured posts...
[ProductHuntMiner] Searching posts...
[ProductHuntMiner] Found 5 posts

📱 Recent Featured Products:
1. Awesome AI Tool
   Tagline: Generate content with AI
   Votes: 247 | Comments: 42
```

---

### API Test

```bash
# Start service (with token in env)
export PRODUCTHUNT_API_TOKEN="your_token"
./run.sh

# Search posts
curl -X POST http://localhost:8000/producthunt/search \
  -H "Content-Type: application/json" \
  -d '{
    "featured": true,
    "order": "NEWEST",
    "limit": 10
  }'

# Get post details
curl -X POST http://localhost:8000/producthunt/post \
  -H "Content-Type: application/json" \
  -d '{
    "slug": "awesome-ai-tool"
  }'

# Get comments
curl -X POST http://localhost:8000/producthunt/comments \
  -H "Content-Type: application/json" \
  -d '{
    "post_id": "12345",
    "high_intent_only": true
  }'
```

---

### Python Example

```python
import httpx
import os

# Ensure token is set
os.environ["PRODUCTHUNT_API_TOKEN"] = "your_token"

# Search for AI tools
response = httpx.post(
    "http://localhost:8000/producthunt/search",
    json={
        "query": "AI",
        "featured": True,
        "order": "VOTES",
        "limit": 10
    }
)
posts = response.json()["posts"]

print(f"Found {len(posts)} AI tools")

# Get comments for each
for post in posts[:5]:
    response = httpx.post(
        "http://localhost:8000/producthunt/comments",
        json={
            "post_id": post["post_id"],
            "high_intent_only": True
        }
    )

    comments = response.json()
    print(f"\n{post['name']}: {comments['high_intent_count']} high-intent comments")
```

---

## Why Product Hunt Matters

**Product Hunt = Tech early adopters**
- 5+ million monthly users
- Makers, founders, investors
- High-quality product feedback
- Real validation data
- Launch platform for products

**Perfect for:**
- B2B SaaS validation
- Product launch feedback
- Competitor tracking
- Feature discovery
- Market research
- Trend analysis

---

## Limitations

### What Works ✅

- Search posts by keyword
- Get post details
- Fetch comments (top-level)
- High-intent detection
- Sentiment analysis
- Real-time data

### What's Limited ⚠️

- **20 results per request** (GraphQL API limit)
- **20 comments per request** (complexity limit)
- **Top-level comments only** (no nested replies due to complexity)
- **Rate limits** (complexity: 1000, resets every 15 min)
- **Requires API token** (free to get, but required)

### Not Issues for MVP 📝

- 20 posts is enough for analysis
- 20 comments covers most important feedback
- Top-level comments are the most valuable
- API token is free and easy to get
- Rate limits are reasonable for research

---

## Next Steps

### Immediate (Working Now)

- ✅ Search posts
- ✅ Get post details
- ✅ Mine comments
- ✅ High-intent detection
- ✅ Sentiment analysis

### Enhancements

- [ ] Pagination support (fetch multiple pages)
- [ ] Nested comment fetching (requires careful complexity management)
- [ ] Historical tracking (store in DB)
- [ ] Maker profile analysis
- [ ] Topic trend analysis
- [ ] Launch timing insights

---

## Bottom Line

**The Product Hunt miner works NOW.**

- ✅ GraphQL API v2 integrated
- ✅ Free API token (easy to get)
- ✅ Posts, comments, makers, topics
- ✅ High-intent detection working
- ✅ Sentiment analysis included
- ✅ Real-time data

**Perfect for:**
- Product launch validation
- Competitor analysis
- Feature discovery
- Market research
- Trend spotting
- Launch strategy

**Setup time:** 5 minutes (get token + set env var)

**Test it yourself:**
```bash
# Get token at:
https://www.producthunt.com/v2/oauth/applications

# Set token
export PRODUCTHUNT_API_TOKEN="your_token"

# Run
cd backend-worker
./run.sh
# Visit http://localhost:8000/docs
```

---

## Platform Coverage Summary

| Platform | Status | Coverage |
|----------|--------|----------|
| Reddit | ✅ Complete | General discussions, consumer insights |
| Google Play | ✅ Complete | Android apps (2.5M+) |
| Apple App Store | ✅ Complete | iOS apps (2M+) |
| Hacker News | ✅ Complete | Tech discussions, B2B validation |
| Product Hunt | ✅ Complete | Product launches, tech products |
| Shopify | ⚠️ Limited | E-commerce apps |

**Total:** 5 platforms fully operational!

**Coverage:** Consumer + Tech + Mobile apps!

---

**Sources:**
- [Product Hunt API Documentation](https://api.producthunt.com/v2/docs)
- [Product Hunt GraphQL Schema](https://github.com/producthunt/producthunt-api/blob/master/schema.graphql)
- [Product Hunt API Tutorial](https://www.bijenpatel.com/blog/how-to-query-product-hunt-graphql-python/)
- [Import Product Hunt API Data Guide](https://mixedanalytics.com/knowledge-base/import-product-hunt-data-to-google-sheets/)
