# API Endpoint Standardization

## Overview
All backend API endpoints have been standardized to use the `/api` prefix for consistency and better proxy management.

## Changes Made

### Backend Routers Updated

All routers now use `/api` prefix:

| Router | Old Prefix | New Prefix | Status |
|--------|-----------|------------|--------|
| analytics.py | `/api/analytics` | `/api/analytics` | ✅ Already correct |
| search.py | `/api` | `/api` | ✅ Already correct |
| reddit.py | `/api/reddit` | `/api/reddit` | ✅ Already correct |
| reviews.py | `/api/reviews` | `/api/reviews` | ✅ Already correct |
| apps.py | `/api/apps` | `/api/apps` | ✅ Already correct |
| chrome_web_store.py | `/api/chrome-web-store` | `/api/chrome-web-store` | ✅ Already correct |
| **threads.py** | `/threads` | `/api/threads` | 🔧 Updated |
| **hackernews.py** | `/hackernews` | `/api/hackernews` | 🔧 Updated |
| **producthunt.py** | `/producthunt` | `/api/producthunt` | 🔧 Updated |
| **shopify.py** | `/shopify` | `/api/shopify` | 🔧 Updated |
| **google_play.py** | `/google-play` | `/api/google-play` | 🔧 Updated |
| **apple_app_store.py** | `/apple-app-store` | `/api/apple-app-store` | 🔧 Updated |

### Frontend Service Updates

Updated all frontend API calls to match new endpoints:

**Files Modified:**
1. `frontend/src/services/threads.ts`
   - Changed: `/threads/${source}/${itemId}` → `/api/threads/${source}/${itemId}`

2. `frontend/src/stores/threadInsights.ts`
   - Changed: `/threads/${source}/${itemId}/insights` → `/api/threads/${source}/${itemId}/insights`

### Vite Proxy Configuration

**Simplified to single proxy rule:**
```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },
  },
}
```

**Removed:**
- `/threads` proxy (no longer needed)

### Documentation Updates

Updated `app/main.py` root endpoint to reflect standardized routes:

```json
{
  "endpoints": {
    "search": "/api/search",
    "analytics": "/api/analytics/*",
    "threads": "/api/threads/*",
    "reddit": "/api/reddit/*",
    "hackernews": "/api/hackernews/*",
    "producthunt": "/api/producthunt/*",
    "google_play": "/api/google-play/*",
    "apple_app_store": "/api/apple-app-store/*",
    "chrome_web_store": "/api/chrome-web-store/*",
    "shopify": "/api/shopify/*",
    "apps": "/api/apps/*",
    "reviews": "/api/reviews/*"
  }
}
```

## Complete API Reference

### Core Endpoints

#### Search
- `POST /api/search` - Unified search across all sources

#### Analytics
- `POST /api/analytics/keywords` - Extract keywords from results
- `POST /api/analytics/features` - Extract feature requests

#### Threads
- `GET /api/threads/{source}/{item_id}` - Get thread detail with comments
- `GET /api/threads/{source}/{item_id}/insights` - Get thread insights (sentiment, keywords, AI summary)

### Source-Specific Endpoints

#### Reddit
- `GET /api/reddit/search` - Search Reddit
- `GET /api/reddit/subreddit/{subreddit}` - Get subreddit posts
- `GET /api/reddit/post/{post_id}` - Get specific post

#### Hacker News
- `GET /api/hackernews/search` - Search HN
- `GET /api/hackernews/top` - Get top stories
- `GET /api/hackernews/best` - Get best stories
- `GET /api/hackernews/new` - Get new stories

#### Product Hunt
- `GET /api/producthunt/search` - Search PH
- `GET /api/producthunt/today` - Today's products
- `GET /api/producthunt/posts/{slug}` - Get specific product

#### App Stores
- `GET /api/google-play/search` - Search Google Play
- `GET /api/google-play/app/{app_id}` - Get app details
- `GET /api/apple-app-store/search` - Search App Store
- `GET /api/apple-app-store/app/{app_id}` - Get app details

#### Other
- `GET /api/chrome-web-store/search` - Search Chrome Web Store
- `GET /api/shopify/apps` - Search Shopify apps
- `GET /api/apps/search` - Universal app search
- `GET /api/reviews/fetch` - Paginated review fetching

## Benefits of Standardization

### 1. Simplified Proxy Configuration
- Single proxy rule for all API endpoints
- No need to add new proxy rules for new endpoints

### 2. Consistent Developer Experience
- Predictable endpoint structure
- Easy to remember patterns
- Clear separation between API and static assets

### 3. Better Security
- Easier to apply security rules to `/api/*`
- Simplified CORS configuration
- Centralized rate limiting

### 4. Easier Documentation
- All API endpoints grouped under `/api`
- OpenAPI/Swagger docs at `/docs` clearly show all routes
- Consistent with REST API best practices

### 5. Future-Proof
- Easy to add API versioning (`/api/v2/...`)
- Microservices can use sub-paths (`/api/ml/...`, `/api/cache/...`)
- Gateway/load balancer routing simplified

## Testing

### Verify Backend Routes
```bash
# Start backend
cd backend-worker
python -m app.main

# Check available routes
curl http://localhost:8000/ | jq .endpoints
```

### Verify Frontend Integration
```bash
# Start frontend
cd frontend
npm run dev

# All API calls should now go through /api proxy
# Check browser network tab - all requests should be to /api/*
```

## Migration Notes

**Breaking Changes:**
- All endpoints previously not under `/api` are now under `/api`
- Frontend must be restarted to pick up new Vite config
- Backend must be restarted to register new route prefixes

**No Breaking Changes For:**
- Endpoints already using `/api` prefix (no changes)
- External API integrations (Reddit, HN, etc. - unchanged)
- Database schemas or models

## Rollback Plan

If issues arise, revert these commits:
1. Backend router prefix changes
2. Frontend API call updates
3. Vite proxy config changes
4. Main.py documentation updates

All changes are isolated to routing configuration - no business logic affected.

## Files Modified

### Backend (6 files)
- `app/routers/threads.py`
- `app/routers/hackernews.py`
- `app/routers/producthunt.py`
- `app/routers/shopify.py`
- `app/routers/google_play.py`
- `app/routers/apple_app_store.py`
- `app/main.py`

### Frontend (3 files)
- `frontend/src/services/threads.ts`
- `frontend/src/stores/threadInsights.ts`
- `frontend/vite.config.ts`

## Verification Checklist

- ✅ All backend routers use `/api` prefix
- ✅ Frontend services updated to use `/api` prefix
- ✅ Vite proxy simplified to single `/api` rule
- ✅ Main.py documentation updated
- ✅ No hardcoded endpoints missed
- ✅ Test scripts updated (if any)
- ✅ Documentation reflects new structure

## Success Criteria

- ✅ All API calls go through `/api/*`
- ✅ Single proxy rule handles all backend communication
- ✅ Consistent endpoint structure across all routers
- ✅ No breaking changes to existing functionality
- ✅ Clear, maintainable routing configuration
