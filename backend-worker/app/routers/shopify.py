"""
FastAPI router for Shopify app scraping.
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.models.shopify import ScrapeRequest, ScrapeResponse, AppDataModel
from app.services.shopify_scraper import ShopifyAppScraper
from app.services.browser_scraper import scrape_shopify_app_browser

router = APIRouter(prefix="/api/shopify", tags=["shopify"])


@router.post("/scrape", response_model=ScrapeResponse)
async def scrape_app(request: ScrapeRequest):
    """
    Scrape reviews and info for a Shopify app.

    - **url_or_slug**: App URL or slug (e.g., "judge-me" or full URL)
    - **save_to_file**: Whether to save results to JSON file

    Returns app data with reviews.
    """
    scraper = ShopifyAppScraper()

    try:
        # Scrape the app
        data = scraper.scrape_app_page(request.url_or_slug)

        # Optionally save to file
        if request.save_to_file:
            slug = scraper.extract_app_slug(request.url_or_slug)
            filename = f"{slug.replace('/', '_')}_reviews.json"
            scraper.save_to_json(data, filename)

        # Convert to Pydantic model
        app_data = AppDataModel(**data)

        return ScrapeResponse(
            success=True,
            data=app_data,
            message=f"Successfully scraped {app_data.app_name} ({len(app_data.reviews)} reviews found)"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to scrape app: {str(e)}"
        )

    finally:
        scraper.close()


@router.get("/app/{slug}", response_model=AppDataModel)
async def get_app_info(slug: str):
    """
    Get info and reviews for a Shopify app by slug.

    - **slug**: App slug (e.g., "judge-me")

    Returns app data with reviews.
    """
    scraper = ShopifyAppScraper()

    try:
        data = scraper.scrape_app_page(slug)
        return AppDataModel(**data)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch app: {str(e)}"
        )

    finally:
        scraper.close()


@router.post("/scrape-browser", response_model=ScrapeResponse)
async def scrape_app_browser(request: ScrapeRequest):
    """
    Scrape reviews using browser automation (Playwright).
    Gets JavaScript-rendered reviews that HTML scraper can't see.

    - **url_or_slug**: App URL or slug (e.g., "privy" or full URL)
    - **save_to_file**: Whether to save results to JSON file

    Returns app data with full reviews from browser rendering.
    Note: Slower than HTML scraping (~3-5 seconds) but more complete.
    """
    try:
        # Scrape with browser
        data = await scrape_shopify_app_browser(request.url_or_slug)

        # Optionally save to file
        if request.save_to_file:
            import json
            from app.services.shopify_scraper import ShopifyAppScraper
            scraper = ShopifyAppScraper()
            slug = scraper.extract_app_slug(request.url_or_slug)
            filename = f"{slug.replace('/', '_')}_reviews_browser.json"
            with open(filename, "w") as f:
                json.dump(data, f, indent=2)
            print(f"[API] Saved to {filename}")

        # Convert to Pydantic model
        app_data = AppDataModel(**data)

        return ScrapeResponse(
            success=True,
            data=app_data,
            message=f"Successfully scraped {app_data.app_name} with browser ({len(app_data.reviews)} reviews found)"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to scrape app with browser: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "shopify-scraper"}
