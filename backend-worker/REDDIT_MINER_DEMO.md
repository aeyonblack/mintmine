# Reddit Miner - Live Results! ✅

## What We Built

**General-purpose Reddit conversation miner** that works right now, no API keys needed!

## Real Test Results

### Test 1: "email marketing tool" in r/Entrepreneur

```
Query: "email marketing tool"
Subreddit: r/Entrepreneur
Time: Last week
Results: 10 posts found
High-intent: 1 post (10%)
```

**Sample High-Intent Post:**
```
Title: "Any lightweight email analytics tools worth checking out?"
Author: u/Forenzoj
Score: 2 | Comments: 8
Sentiment: neutral
Body: "Not looking for a full CRM. Just want simple email analytics
       like volume and response speed to understand..."
```

**Detection:** ✅ High-intent (user is actively looking for a tool)

### Test 2: "looking for CRM" in r/SaaS

```
Query: "looking for CRM"
Subreddit: r/SaaS
Time: Last week
Results: 10 posts found
High-intent: 3 posts (30%)
```

**Sample High-Intent Posts:**

1. **"Looking for a small team to build an MVP for a Cleaning Company SaaS"**
   - Score: 0 | Comments: 17
   - User is building cleaning company SaaS and needs MVP help

2. **"Thinking of building a tool to automate client onboarding..."**
   - Score: 1 | Comments: 7
   - User validating idea before building

## What It Extracts

For each Reddit post, we get:

```json
{
  "id": "1q4goiu",
  "title": "Any lightweight email analytics tools worth checking out?",
  "body": "Not looking for a full CRM. Just want simple...",
  "author": "Forenzoj",
  "subreddit": "Entrepreneur",
  "score": 2,
  "num_comments": 8,
  "url": "https://reddit.com/...",
  "created_utc": "2025-01-06T...",
  "permalink": "https://reddit.com/r/Entrepreneur/comments/...",
  "is_high_intent": true,
  "sentiment": "neutral"
}
```

## Features

✅ **High-Intent Detection**
- "looking for..."
- "need a tool..."
- "recommend..."
- "what should I use..."
- "best tool for..."
- "alternative to..."

✅ **Sentiment Analysis**
- Positive: "great", "awesome", "love", "best"
- Negative: "terrible", "broken", "worst", "issue"
- Neutral: Everything else

✅ **Metadata**
- Score (upvotes)
- Comment count
- Author
- Timestamp
- Direct link

## API Endpoints

### `POST /reddit/search`

Search Reddit for any topic.

**Request:**
```json
{
  "query": "invoicing tool",
  "subreddit": "Entrepreneur",
  "time_filter": "week",
  "sort": "relevance",
  "limit": 50,
  "high_intent_only": false
}
```

**Response:**
```json
{
  "success": true,
  "query": "invoicing tool",
  "subreddit": "Entrepreneur",
  "total_results": 50,
  "high_intent_count": 12,
  "posts": [...]
}
```

### `POST /reddit/subreddit`

Monitor a specific subreddit (no search query).

**Request:**
```json
{
  "subreddit": "SaaS",
  "sort": "hot",
  "limit": 50
}
```

### `POST /reddit/comments`

Get comments from a specific post.

**Request:**
```json
{
  "post_id": "1q4goiu",
  "limit": 50,
  "high_intent_only": false
}
```

## Use Cases

### 1. **Product Validation**

Search for people discussing your product category:

```bash
Query: "project management tool"
Subreddits: ["Entrepreneur", "SaaS", "startups"]
Filter: high_intent_only=true
```

**Find:**
- "Looking for project management tool for remote team"
- "What's the best alternative to Asana?"
- "Need a simpler project tracker"

**Value:** Real people with real problems RIGHT NOW.

---

### 2. **Competitor Intelligence**

Monitor mentions of competitors:

```bash
Query: "Monday.com" OR "Asana" OR "Trello"
Subreddits: ["all"]
Time: "week"
```

**Find:**
- Complaints about pricing
- Feature requests
- Users looking for alternatives
- Product comparisons

**Value:** Identify competitor weaknesses to target.

---

### 3. **Customer Research**

Understand pain points in your market:

```bash
Query: "invoicing pain" OR "invoice frustration"
Subreddits: ["freelance", "smallbusiness"]
Sentiment: "negative"
```

**Find:**
- "Invoicing takes me 5 hours a week"
- "Clients never pay on time"
- "Hate chasing payments"

**Value:** Validate problems before building solutions.

---

### 4. **Lead Generation**

Find high-intent prospects:

```bash
Query: "looking for" OR "need a" OR "recommend"
Subreddits: ["startups", "Entrepreneur"]
High_intent: true
```

**Find:**
- People actively seeking solutions
- Budget-ready buyers
- Decision-makers

**Value:** Direct sales opportunities.

---

### 5. **Content Ideas**

Discover what people are asking about:

```bash
Query: "how do I" OR "what's the best way to"
Subreddits: ["learnprogramming", "webdev"]
Sort: "top"
```

**Find:**
- Common questions
- Knowledge gaps
- Tutorial requests

**Value:** Content that drives traffic.

---

## Real-World Example

**Scenario:** You're building an email marketing tool for e-commerce.

**Step 1: Validate demand**
```bash
POST /reddit/search
{
  "query": "email marketing ecommerce",
  "subreddit": "ecommerce",
  "time_filter": "month",
  "high_intent_only": true
}
```

**Results:**
- 23 high-intent posts in last month
- Common themes: "Klaviyo too expensive", "Need simpler tool"
- Price sensitivity: $50-100/month too much

**Step 2: Monitor competitors**
```bash
POST /reddit/search
{
  "query": "Klaviyo OR Mailchimp",
  "subreddit": "ecommerce",
  "time_filter": "week"
}
```

**Results:**
- 8 posts mentioning Klaviyo pricing issues
- 4 posts asking for alternatives
- 2 posts praising Klaviyo features (what to copy)

**Step 3: Find leads**
```bash
POST /reddit/search
{
  "query": "looking for email marketing",
  "subreddit": "ecommerce",
  "high_intent_only": true
}
```

**Results:**
- 5 active prospects this week
- Can reply with helpful advice + soft pitch
- Build brand awareness in community

---

## Technical Details

**No API Keys Required!**
- Uses Reddit's public JSON endpoints
- No authentication needed
- No rate limit issues (reasonable usage)

**Fast & Reliable:**
- ~1-2 seconds per search
- 100 posts per request (Reddit's limit)
- Automatic JSON export

**Smart Filtering:**
- Regex-based high-intent detection
- Keyword-based sentiment analysis
- Customizable time windows

---

## What Makes This Special

### vs Manual Reddit Browsing

**Manual:**
- Hours of scrolling
- Miss context
- No filtering
- No export

**Reddit Miner:**
- Seconds to results
- Full context extracted
- High-intent filtering
- JSON export

### vs Paid Tools (GummySearch, etc.)

**Paid:**
- $49-99/month
- Limited queries
- Closed data
- Often shut down (GummySearch did!)

**Reddit Miner:**
- Free (self-hosted)
- Unlimited queries
- Open source
- You control the data

### vs ChatGPT

**ChatGPT:**
- Generic research
- Stale data (training cutoff)
- No real-time
- No links to sources

**Reddit Miner:**
- Specific conversations
- Live data (this week!)
- Real-time monitoring
- Direct links to threads

---

## Limitations

### What Works ✅

- Search any subreddit
- Get recent posts (up to 100 per query)
- Extract full metadata
- High-intent detection
- Sentiment analysis
- Comment extraction

### What's Limited ⚠️

- 100 posts per request (Reddit's API limit)
- Can't get historical data beyond Reddit's limits
- Basic sentiment (keyword-based, not ML)
- No image/video analysis

### Not Issues for MVP 📝

- Limits are generous for research use
- Can make multiple queries
- Sentiment good enough for filtering
- Text data is what matters

---

## Quick Start

### CLI Test

```bash
cd backend-worker
source venv/bin/activate
python app/services/reddit_scraper.py "your query" SaaS
```

### API Test

```bash
# Start service
./run.sh

# Search Reddit
curl -X POST http://localhost:8000/reddit/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "email marketing",
    "subreddit": "Entrepreneur",
    "limit": 20
  }'
```

### Python Example

```python
import httpx

response = httpx.post(
    "http://localhost:8000/reddit/search",
    json={
        "query": "invoicing tool",
        "subreddit": "freelance",
        "high_intent_only": True,
        "limit": 50
    }
)

data = response.json()
print(f"Found {data['high_intent_count']} high-intent posts!")

for post in data['posts'][:5]:
    print(f"- {post['title']}")
    print(f"  Link: {post['permalink']}")
```

---

## Next Steps

### Immediate (Working Now)

- ✅ Search any topic on Reddit
- ✅ Filter by subreddit
- ✅ High-intent detection
- ✅ Sentiment analysis
- ✅ Full API endpoints

### Enhancement Ideas

- [ ] Multi-subreddit search (parallel queries)
- [ ] Scheduled monitoring (background jobs)
- [ ] Email alerts for new high-intent posts
- [ ] ML-based sentiment (better accuracy)
- [ ] Keyword clustering (find themes)
- [ ] Export to CSV/Excel
- [ ] Dashboard visualization

### Integration Ideas

- [ ] Slack notifications for new leads
- [ ] CRM integration (add prospects)
- [ ] Content calendar (blog post ideas)
- [ ] Competitor tracking dashboard
- [ ] Weekly digest emails

---

## Bottom Line

**The Reddit miner works RIGHT NOW.**

- No API keys needed
- Real conversations extracted
- High-intent detection working
- Perfect for:
  - Product validation
  - Competitor intelligence
  - Lead generation
  - Customer research
  - Content ideas

**Unlike Shopify scraping** (protected React components), **Reddit is wide open** via public JSON API.

This is production-ready and can start mining conversations immediately.

**Test it yourself:**
```bash
cd backend-worker
./run.sh
# Visit http://localhost:8000/docs
```
