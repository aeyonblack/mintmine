# Architecture Overview

## System Design

```
┌─────────────────────────────────────────────────────────────┐
│                     MintMine Frontend                        │
│                  (Vue 3 + TypeScript)                        │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ HTTP/REST
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend                            │
│                  (Python 3.14)                               │
│                                                              │
│  ┌──────────────────────────────────────────────────┐      │
│  │              API Layer                            │      │
│  │  - POST /shopify/scrape                          │      │
│  │  - GET  /shopify/app/{slug}                      │      │
│  │  - GET  /health                                  │      │
│  └────────────────┬─────────────────────────────────┘      │
│                   │                                          │
│                   ▼                                          │
│  ┌──────────────────────────────────────────────────┐      │
│  │           Scraper Service                        │      │
│  │  - ShopifyAppScraper                            │      │
│  │  - Extract app info                             │      │
│  │  - Parse reviews (HTML)                         │      │
│  │  - Handle pagination                            │      │
│  └────────────────┬─────────────────────────────────┘      │
│                   │                                          │
│                   ▼                                          │
│  ┌──────────────────────────────────────────────────┐      │
│  │          HTTP Client (httpx)                     │      │
│  │  - User-Agent spoofing                          │      │
│  │  - Follow redirects                             │      │
│  │  - Timeout handling                             │      │
│  └────────────────┬─────────────────────────────────┘      │
└────────────────────┼────────────────────────────────────────┘
                     │
                     │ HTTPS
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              Shopify App Store                               │
│         https://apps.shopify.com                             │
└─────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
backend-worker/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI application
│   ├── models/
│   │   ├── __init__.py
│   │   └── shopify.py          # Pydantic models
│   ├── routers/
│   │   ├── __init__.py
│   │   └── shopify.py          # API endpoints
│   └── services/
│       ├── __init__.py
│       └── shopify_scraper.py  # Core scraping logic
├── venv/                        # Virtual environment
├── requirements.txt             # Python dependencies
├── README.md                    # Setup instructions
├── NEXT_STEPS.md               # Improvement roadmap
├── ARCHITECTURE.md             # This file
├── test_scraper.py             # Test script
└── run.sh                      # Startup script
```

## Data Flow

### Scraping Request Flow

```
1. Client Request
   POST /shopify/scrape
   {
     "url_or_slug": "privy",
     "save_to_file": false
   }
   ↓

2. Router (shopify.py)
   - Validate request
   - Create scraper instance
   ↓

3. Scraper Service
   - Extract app slug
   - Build full URL
   - Fetch HTML with httpx
   ↓

4. HTML Parsing
   - Extract app name (h1 or title)
   - Extract rating (regex pattern)
   - Extract review count (regex pattern)
   - Extract reviews (HTML selectors)
   ↓

5. Data Transformation
   - Convert to ShopifyReview objects
   - Convert to Pydantic models
   - Generate response
   ↓

6. Response
   {
     "success": true,
     "data": {
       "app_name": "Privy",
       "rating": 4.5,
       "review_count": 3245,
       "reviews": [...]
     }
   }
```

## Current Limitations

### 1. JavaScript-Loaded Content
- Shopify loads reviews via React/Vue
- HTML scraper can't see JS-rendered content
- **Solution:** Add Playwright for browser automation

### 2. No Pagination
- Only scrapes reviews visible in initial HTML
- **Solution:** Implement scroll/pagination in browser mode

### 3. No Caching
- Re-scrapes same app every request
- **Solution:** Add Redis or PostgreSQL cache

### 4. No Rate Limiting
- Could get IP banned
- **Solution:** Add rate limiting middleware

### 5. Synchronous Scraping
- Blocks request until scraping completes
- **Solution:** Add background job queue (Celery/RQ)

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Web Framework | FastAPI | REST API, automatic docs |
| HTTP Client | httpx | Modern async HTTP client |
| HTML Parser | BeautifulSoup4 | HTML parsing & extraction |
| XML Parser | lxml | Fast XML/HTML parsing |
| Validation | Pydantic | Request/response validation |
| Server | Uvicorn | ASGI server |

## Future Enhancements

### Phase 2: Browser Automation
```python
from playwright.async_api import async_playwright

async def scrape_with_browser(url):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(url)
        # ... extract reviews from rendered page
```

### Phase 3: Caching Layer
```python
import redis

cache = redis.Redis()

def get_app_data(slug):
    cached = cache.get(f"app:{slug}")
    if cached:
        return json.loads(cached)

    data = scrape_app(slug)
    cache.setex(f"app:{slug}", 3600, json.dumps(data))
    return data
```

### Phase 4: Background Jobs
```python
from celery import Celery

celery = Celery('mintmine')

@celery.task
def scrape_app_async(slug):
    return scrape_app(slug)
```

### Phase 5: NLP Analysis
```python
from sklearn.cluster import KMeans
import spacy

def cluster_reviews(reviews):
    # Cluster reviews by theme
    # Detect: "billing issues", "bugs", "feature requests"
    pass
```

## API Endpoints

### `POST /shopify/scrape`
Scrape app by URL or slug.

**Request:**
```json
{
  "url_or_slug": "privy",
  "save_to_file": false
}
```

**Response:**
```json
{
  "success": true,
  "data": { /* AppDataModel */ },
  "message": "Successfully scraped..."
}
```

### `GET /shopify/app/{slug}`
Quick scrape by slug.

**Response:** `AppDataModel`

### `GET /health`
Health check.

**Response:**
```json
{
  "status": "ok"
}
```

## Security Considerations

### Current
- User-Agent spoofing to avoid detection
- HTTPS only
- CORS enabled for localhost

### Future
- API rate limiting (per IP)
- Authentication tokens
- Request validation
- IP rotation (proxy pool)
- Captcha solving (if needed)

## Performance

### Current Benchmarks
- App info scrape: ~1-2 seconds
- Review parsing: <100ms (limited by HTML)

### Optimization Targets
- Add caching: Reduce to <50ms for cached apps
- Add browser mode: ~3-5 seconds with Playwright
- Add background jobs: Return immediately, poll for results

## Monitoring

### What to Track
- Scrape success rate
- Response times
- Error rates
- Apps scraped per hour
- Cache hit rate

### Tools to Add
- Sentry (error tracking)
- Prometheus (metrics)
- Grafana (dashboards)

## Deployment

### Development
```bash
./run.sh
```

### Production (Future)
```bash
# Docker
docker build -t mintmine-backend .
docker run -p 8000:8000 mintmine-backend

# Or Railway/Render
git push railway main
```
