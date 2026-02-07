# MintMine Content Miner

Mine conversations and reviews from **Reddit**, HackerNews, App Stores and more.

## 🚀 Features

### ✅ Reddit Miner (Production-Ready!)

**No API keys needed** - works right now!

- Search any subreddit for any topic
- High-intent detection ("looking for", "need", "recommend")
- Sentiment analysis (positive/negative/neutral)
- Extract posts with full metadata
- Get comments from specific posts
- Filter by time period, sort order
- Fast (~1-2 seconds per search)
- JSON export

**See:** [REDDIT_MINER_DEMO.md](docs/REDDIT_MINER_DEMO.md) for live results!

### ⚠️ Shopify Scraper (Limited)

- **HTML Scraper:** Fast, lightweight (~1-2 seconds)
- **Browser Scraper:** Full JavaScript rendering with Playwright (~3-5 seconds)
- **Limitation:** Shopify uses protected React components (reviews not extractable)
- **Works for:** App discovery, page validation, screenshots

**See:** [SHOPIFY_LIMITATIONS.md](SHOPIFY_LIMITATIONS.md) for details.

### 🏗️ Infrastructure

- FastAPI REST API with auto-docs
- Async/await throughout
- Pydantic data models
- Error handling
- Comprehensive documentation

## 📦 Setup

### 1. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python packages
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### 2. Run the Service

```bash
# Quick start
./run.sh

# Or manually
uvicorn app.main:app --reload --port 8000
```

### 3. Visit API Docs

http://localhost:8000/docs

## 🔌 API Endpoints

### `POST /shopify/scrape` (HTML Scraper)

Fast HTML-based scraping.

**Request:**
```json
{
  "url_or_slug": "omnisend",
  "save_to_file": false
}
```

### `POST /shopify/scrape-browser` (Playwright Scraper)

Full browser automation with JavaScript rendering.

**Request:**
```json
{
  "url_or_slug": "omnisend",
  "save_to_file": true
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "app_name": "Omnisend Email Marketing & SMS",
    "app_slug": "omnisend",
    "app_url": "https://apps.shopify.com/omnisend",
    "rating": 0.0,
    "review_count": 0,
    "reviews": [],
    "method": "browser"
  },
  "message": "Successfully scraped with browser..."
}
```

### `GET /shopify/app/{slug}`

Quick app lookup.

### `GET /health`

Service health check.

## 🧪 Testing

```bash
# Test HTML scraper
python test_scraper.py omnisend

# Test browser scraper
python app/services/browser_scraper.py omnisend

# Find valid apps
python find_real_apps.py

# Inspect page structure
python inspect_page.py omnisend
```

### Notification Channel Smoke Checks

With API + worker running locally:

```bash
python tests/smoke_alert_channels.py --base-url http://localhost:8000
```

Target specific channels only:

```bash
python tests/smoke_alert_channels.py --channels discord,slack
```

## ⚠️ Important Notes

### Shopify Limitations

Shopify App Store uses **heavily protected React/Vue components** for reviews:
- Individual reviews are **not reliably extractable**
- Review text, dates, authors are **obfuscated**
- Components use **anti-bot detection**

**See:** [SHOPIFY_LIMITATIONS.md](SHOPIFY_LIMITATIONS.md) for details.

### What Works ✅

- App name extraction
- Page validation (exists vs 404)
- Screenshot capture
- HTML export
- App discovery

### What's Limited ⚠️

- Individual review scraping (React components)
- Rating extraction (dynamic loading)
- Review count (unreliable selectors)

## 📚 Documentation

- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - System design & data flow
- **[NEXT_STEPS.md](docs/NEXT_STEPS.md)** - Improvement roadmap
- **[SHOPIFY_LIMITATIONS.md](SHOPIFY_LIMITATIONS.md)** - Shopify-specific challenges
- **[DEMONSTRATION.md](docs/DEMONSTRATION.md)** - What the scraper can do

## 🎯 Recommended Approach

For **Shopify App Intelligence MVP:**

1. **Metrics-Only Tracking**
   - Track review count changes
   - Monitor rating fluctuations
   - Alert on velocity spikes

2. **Manual Review Input**
   - Let users paste concerning reviews
   - Cluster manually-submitted reviews
   - Focus on actionable insights

3. **Official API** (Long-term)
   - Apply for Shopify Partner access
   - Request review data API
   - Build official integration

**This delivers 80% of value without fighting Shopify's anti-scraping.**

## 🏗️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Web Framework | FastAPI |
| HTTP Client | httpx |
| HTML Parser | BeautifulSoup4 + lxml |
| Browser Automation | Playwright |
| Validation | Pydantic |
| Server | Uvicorn |

## 📁 Project Structure

```
backend-worker/
├── app/
│   ├── main.py                     # FastAPI application
│   ├── services/
│   │   ├── shopify_scraper.py     # HTML scraper
│   │   └── browser_scraper.py     # Playwright scraper
│   ├── routers/
│   │   └── shopify.py             # API endpoints
│   └── models/
│       └── shopify.py             # Pydantic models
├── requirements.txt
├── run.sh
└── *.md                           # Documentation
```

## 🔮 Future Enhancements

- [ ] PostgreSQL caching (reduce re-scraping)
- [ ] Background jobs (Celery/RQ)
- [ ] Rate limiting middleware
- [ ] NLP review clustering
- [ ] Sentiment analysis
- [ ] Competitor comparison

## ⚡ Quick Examples

### Reddit Search (Working!)

**cURL:**
```bash
curl -X POST http://localhost:8000/reddit/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "email marketing",
    "subreddit": "Entrepreneur",
    "high_intent_only": true,
    "limit": 20
  }'
```

**Python:**
```python
import httpx

response = httpx.post(
    "http://localhost:8000/reddit/search",
    json={
        "query": "invoicing tool",
        "subreddit": "freelance",
        "high_intent_only": True
    }
)

data = response.json()
print(f"Found {data['high_intent_count']} high-intent posts!")

for post in data['posts'][:5]:
    print(f"- {post['title']}")
```

### Shopify (Limited)

**cURL:**
```bash
curl -X POST http://localhost:8000/shopify/scrape-browser \
  -H "Content-Type: application/json" \
  -d '{"url_or_slug": "omnisend"}'
```

## 📝 License

MIT

---

**Status:**
- **Reddit Miner:** ✅ Production-ready, working now, no limitations
- **Shopify Scraper:** ⚠️ Limited by protected React architecture

**Recommendation:** Use Reddit miner for live conversation mining. It works perfectly and provides rich, actionable data from real people discussing real problems.
