# Shopify Scraper - Next Steps

## Current Status ✅

The basic scraper is working and can:
- Fetch Shopify app pages
- Extract app name and basic info
- Parse HTML for review data (limited)

## Limitations ⚠️

### 1. JavaScript-Loaded Reviews

Shopify app reviews are loaded dynamically via JavaScript. Our simple HTML scraper can't see them.

**What we see:** Static HTML
**What we miss:** Reviews loaded by React/Vue components

### 2. No Official API

Shopify doesn't provide a public API for app reviews (as of 2025).

## Solutions 🚀

### Option 1: Browser Automation (Recommended)

Use Playwright or Selenium to render JavaScript.

**Pros:**
- Gets ALL reviews (including JS-loaded)
- Can scroll for pagination
- Most reliable

**Cons:**
- Slower (needs headless browser)
- More resource-intensive
- Requires Playwright/Selenium

**Implementation:**

```python
from playwright.async_api import async_playwright

async def scrape_with_browser(url: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(url)

        # Wait for reviews to load
        await page.wait_for_selector(".review-listing")

        # Extract reviews
        reviews = await page.eval_on_selector_all(
            ".review-item",
            "elements => elements.map(el => ({...}))"
        )

        await browser.close()
        return reviews
```

**Add to requirements.txt:**
```
playwright>=1.40.0
```

**Install:**
```bash
pip install playwright
playwright install chromium
```

---

### Option 2: Find the API Endpoint

Shopify's frontend calls an API to load reviews. We can find it.

**How:**
1. Open DevTools Network tab
2. Load a Shopify app page
3. Look for API calls (XHR/Fetch)
4. Find the reviews endpoint
5. Reverse-engineer the request

**Pros:**
- Fast (direct API calls)
- No browser needed
- Clean JSON response

**Cons:**
- Might be rate-limited
- Might require authentication
- API could change

**Example (if we find the endpoint):**
```python
# Hypothetical API endpoint
response = httpx.get(
    "https://apps.shopify.com/api/reviews",
    params={"app_id": "privy", "page": 1}
)
reviews = response.json()["reviews"]
```

---

### Option 3: Use Third-Party Services

Services like ScraperAPI handle JavaScript rendering.

**Pros:**
- No browser setup
- Handles anti-bot measures
- Reliable

**Cons:**
- Costs money ($49+/month)
- Adds dependency

**Implementation:**
```python
import httpx

response = httpx.get(
    "https://api.scraperapi.com",
    params={
        "api_key": "YOUR_KEY",
        "url": "https://apps.shopify.com/privy",
        "render": "true"  # Enable JS rendering
    }
)
html = response.text
```

---

### Option 4: Shopify Partners API (If Possible)

Check if Shopify Partners have access to review data.

**Pros:**
- Official API
- Reliable
- Clean data

**Cons:**
- Might not exist
- Requires partner account
- Might be restricted

---

## Recommended Approach

**For MVP (Current):**
1. Use current HTML scraper as fallback
2. Document limitation (reviews may not be available)
3. Focus on other features (competitor tracking, sentiment analysis)

**For Production (Phase 2):**
1. **Use Playwright** for JavaScript rendering
2. **Implement caching** (don't re-scrape same app twice in 24h)
3. **Add rate limiting** (avoid getting blocked)
4. **Queue system** (background jobs for slow scraping)

**Implementation Priority:**

```
Phase 1 (Now): Basic HTML scraper ✅
Phase 2 (Next): Add Playwright for JS rendering
Phase 3 (Later): API discovery or third-party service
Phase 4 (Future): Caching, queuing, webhooks
```

---

## How to Extend with Playwright

### 1. Install Playwright

```bash
cd backend-worker
source venv/bin/activate
pip install playwright
playwright install chromium
```

### 2. Update requirements.txt

```txt
playwright>=1.40.0
```

### 3. Create Browser Scraper

**File:** `app/services/browser_scraper.py`

```python
from playwright.async_api import async_playwright

class BrowserScraper:
    async def scrape_reviews(self, url: str):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()

            await page.goto(url)
            await page.wait_for_load_state("networkidle")

            # Extract reviews
            reviews = await page.evaluate("""
                () => {
                    const items = document.querySelectorAll('.review-item');
                    return Array.from(items).map(item => ({
                        rating: item.querySelector('.rating')?.textContent,
                        text: item.querySelector('.review-text')?.textContent,
                        author: item.querySelector('.author')?.textContent,
                        date: item.querySelector('.date')?.textContent
                    }));
                }
            """)

            await browser.close()
            return reviews
```

### 4. Update Router

```python
from app.services.browser_scraper import BrowserScraper

@router.post("/scrape-advanced")
async def scrape_app_advanced(request: ScrapeRequest):
    scraper = BrowserScraper()
    reviews = await scraper.scrape_reviews(request.url_or_slug)
    return {"reviews": reviews}
```

---

## Alternative: Monitor Review Count Changes

If we can't get individual reviews, we can still track:

- **Review count changes** (new reviews added)
- **Rating changes** (rating went from 4.5 to 4.3)
- **Velocity** (10 new reviews in last 24h)

This is valuable for **churn risk alerts** without needing full review text.

```python
def track_review_metrics(app_slug: str):
    """Track high-level metrics without scraping all reviews"""
    current = scrape_app_page(app_slug)

    previous = get_from_db(app_slug, date="yesterday")

    return {
        "new_reviews": current["review_count"] - previous["review_count"],
        "rating_change": current["rating"] - previous["rating"],
        "velocity": "High" if new_reviews > 10 else "Normal"
    }
```

---

## What to Build Next

### Immediate (This Week)
1. ✅ Basic scraper (done)
2. ⬜ Add Playwright for JS rendering
3. ⬜ Test with 10 real Shopify apps
4. ⬜ Document which apps work/don't work

### Short-term (This Month)
1. ⬜ Implement caching (PostgreSQL)
2. ⬜ Add background jobs (Celery/RQ)
3. ⬜ Rate limiting (avoid being blocked)
4. ⬜ Error handling (retry logic)

### Long-term (Next Quarter)
1. ⬜ NLP for review clustering
2. ⬜ Sentiment analysis (positive/negative themes)
3. ⬜ Competitor comparison
4. ⬜ Weekly digest generation

---

## Testing the Service

### Start the API

```bash
cd backend-worker
source venv/bin/activate
python -m app.main
```

Visit: http://localhost:8000/docs

### Test Endpoints

**POST /shopify/scrape**
```json
{
  "url_or_slug": "privy",
  "save_to_file": false
}
```

**GET /shopify/app/privy**

Returns app data and reviews (limited by HTML scraping).

---

## Bottom Line

The **basic scraper works** but is limited by JavaScript rendering.

**Next step:** Add Playwright to get real reviews, or focus on metrics we CAN track (review count, rating changes) for MVP.
