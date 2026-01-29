# Reddit Pagination Strategy (With Proxy Support)

## Problem Statement

Current implementation fetches a single page (100 results) from Reddit's yearly filter for 3-month/6-month time ranges, then post-filters to the exact time window. This yields unacceptably low results:

**Example**: 100 requested → 100 fetched → **38 returned** (38% yield) ❌

This destroys user trust. We need **reliable delivery** of the requested result count.

## Design Principles (Proxy-Enabled)

With proxy rotation removing rate limit constraints, our design optimizes for:

1. **Reliability First**: Guarantee ≥90% of requested results are delivered
2. **Efficiency Second**: Don't waste bandwidth fetching 10x what we need
3. **Predictable Latency**: Users should know roughly how long searches take
4. **Graceful Degradation**: Handle edge cases (sparse queries, Reddit outages)

## Pagination Depth Strategy

### Overfetch Multipliers by Time Range

Based on empirical data and Reddit's content distribution:

| Time Range  | Target Multiplier | Max Pages | Rationale                               |
| ----------- | ----------------- | --------- | --------------------------------------- |
| **3months** | **4.0x**          | 4 pages   | Recent posts are ~25% of yearly results |
| **6months** | **2.5x**          | 3 pages   | ~40% of yearly results                  |
| **year**    | **1.0x**          | 1 page    | No filtering needed                     |
| **month**   | **1.0x**          | 1 page    | Native filter accurate                  |
| **week**    | **1.0x**          | 1 page    | Native filter accurate                  |
| **day**     | **1.0x**          | 1 page    | Native filter accurate                  |

### Formula

```python
def calculate_pages_needed(time_range: str, requested_limit: int) -> int:
    """
    Calculate how many pages (100 results each) to fetch.
    """
    multipliers = {
        "3months": 4.0,
        "6months": 2.5,
    }

    if time_range not in multipliers:
        return 1  # No pagination for native filters

    multiplier = multipliers[time_range]
    total_needed = requested_limit * multiplier
    pages = math.ceil(total_needed / 100)

    # Cap at 5 pages (500 results) to avoid excessive fetching
    return min(pages, 5)
```

**Examples**:

- User requests 100, 3months → 4 pages (400 results fetched)
- User requests 50, 6months → 2 pages (200 results fetched)
- User requests 200, 3months → 5 pages (500 results, capped)

## Query Expansion Integration

In **Conversation Mode**, we expand the query into 4 variations. With pagination, this creates a matrix:

### Current Behavior (No Pagination)

```
Query 1: 1 page = 100 results
Query 2: 1 page = 100 results
Query 3: 1 page = 100 results
Query 4: 1 page = 100 results
─────────────────────────────
Total: 4 requests, ~400 results (before dedup)
```

### Proposed Behavior (With Pagination)

```
Query 1: 4 pages = 400 results
Query 2: 4 pages = 400 results
Query 3: 4 pages = 400 results
Query 4: 4 pages = 400 results
─────────────────────────────
Total: 16 requests, ~1,600 results (before dedup)
```

### Optimization: Distributed Pagination

To avoid over-fetching, **distribute pagination across queries** rather than paginating every query fully:

```python
def distribute_pagination(num_queries: int, total_pages_needed: int) -> List[int]:
    """
    Distribute pagination depth across multiple queries.

    Example: 4 queries, need 4 pages total
    → Query 1: 1 page, Query 2: 1 page, Query 3: 1 page, Query 4: 1 page

    Example: 4 queries, need 6 pages total
    → Query 1: 2 pages, Query 2: 2 pages, Query 3: 1 page, Query 4: 1 page
    """
    base_pages = total_pages_needed // num_queries
    extra_pages = total_pages_needed % num_queries

    pages_per_query = [base_pages] * num_queries

    # Distribute extra pages to first N queries
    for i in range(extra_pages):
        pages_per_query[i] += 1

    return pages_per_query
```

**Example (100 limit, 3months, 4 queries)**:

- Total pages needed: 4
- Distribution: [1, 1, 1, 1] → Each query fetches 1 page
- Total requests: **4** (same as current!)
- Total results: ~400 (after dedup: ~250-300)
- After post-filter: ~100 results ✅

**Example (200 limit, 3months, 4 queries)**:

- Total pages needed: 8
- Distribution: [2, 2, 2, 2] → Each query fetches 2 pages
- Total requests: **8**
- Total results: ~800 (after dedup: ~500-600)
- After post-filter: ~200 results ✅

## Sequential Pagination Implementation

Reddit API provides an `after` parameter for pagination:

```python
async def fetch_with_pagination(
    query: str,
    subreddit: str,
    time_filter: str,
    pages: int
) -> List[RedditPost]:
    """
    Fetch multiple pages of Reddit results sequentially.
    """
    all_posts = []
    after_token = None

    for page_num in range(pages):
        params = {
            "q": query,
            "sort": "relevance",
            "t": time_filter,
            "limit": 100,
            "restrict_sr": "on"
        }

        if after_token:
            params["after"] = after_token

        response = await client.get(url, params=params)
        data = response.json()

        posts = [parse_post(child["data"]) for child in data["data"]["children"]]
        all_posts.extend(posts)

        # Get next page token
        after_token = data["data"].get("after")

        # If no more results, stop early
        if not after_token:
            print(f"[Reddit] Stopped at page {page_num + 1}/{pages} (no more results)")
            break

    return all_posts
```

## Post-Filter + Yield Validation

After pagination, we post-filter and check if we've met the target:

```python
def validate_yield(
    filtered_results: List,
    requested_limit: int,
    time_range: str
) -> dict:
    """
    Check if post-filtering yielded acceptable results.
    """
    actual_count = len(filtered_results)
    min_acceptable = int(requested_limit * 0.9)  # 90% threshold

    status = {
        "success": actual_count >= min_acceptable,
        "count": actual_count,
        "requested": requested_limit,
        "yield_ratio": actual_count / requested_limit if requested_limit > 0 else 0
    }

    if not status["success"]:
        status["warning"] = (
            f"Only {actual_count}/{requested_limit} results returned for {time_range} "
            f"(expected ≥{min_acceptable})"
        )

    return status
```

## Complete Flow Diagram

```
┌──────────────────────────────────────────────────┐
│ User Request: 100 results, 3months, conversation │
└─────────────────┬────────────────────────────────┘
                  │
                  ▼
         ┌────────────────┐
         │ Query Expansion │
         │   (4 queries)   │
         └────────┬────────┘
                  │
                  ▼
         ┌─────────────────────────┐
         │ Calculate Pages Needed   │
         │ 100 * 4.0 = 400          │
         │ 400 / 100 = 4 pages      │
         └────────┬────────────────┘
                  │
                  ▼
         ┌─────────────────────────┐
         │ Distribute Across Queries│
         │ [1, 1, 1, 1]            │
         └────────┬────────────────┘
                  │
        ┌─────────┴─────────┐
        ▼                   ▼
   ┌─────────┐         ┌─────────┐
   │ Query 1 │   ...   │ Query 4 │
   │ 1 page  │         │ 1 page  │
   └────┬────┘         └────┬────┘
        │                   │
        └─────────┬─────────┘
                  ▼
         ┌────────────────┐
         │ Combine Results │
         │ ~400 posts      │
         └────────┬────────┘
                  │
                  ▼
         ┌────────────────┐
         │ Deduplication   │
         │ ~300 posts      │
         └────────┬────────┘
                  │
                  ▼
         ┌────────────────────┐
         │ Post-Filter (UTC)   │
         │ 90-day window       │
         └────────┬───────────┘
                  │
                  ▼
         ┌────────────────────┐
         │ Validate Yield      │
         │ ≥90 results? ✅     │
         └────────┬───────────┘
                  │
                  ▼
         ┌────────────────────┐
         │ Merge Google SERP   │
         │ (unfiltered)        │
         └────────┬───────────┘
                  │
                  ▼
         ┌────────────────────┐
         │ Return to User      │
         │ ~100-110 results    │
         └────────────────────┘
```

## Expected Performance

### Latency Estimates

With proxy rotation (parallel requests possible):

| Scenario                           | Requests                     | Est. Latency |
| ---------------------------------- | ---------------------------- | ------------ |
| 100 results, 3months, keyword      | 4 pages sequential           | ~4-6s        |
| 100 results, 3months, conversation | 4 queries × 1 page parallel  | ~2-3s        |
| 200 results, 3months, conversation | 4 queries × 2 pages parallel | ~4-5s        |

### Bandwidth Usage

- 1 Reddit JSON page ≈ 30-40KB
- 100 results, 3months: 4 pages × 40KB = **160KB**
- 200 results, 3months, conversation: 8 pages × 40KB = **320KB**

With Smartproxy at $10/GB:

- **160KB per search = $0.0016 per search**
- 1,000 searches = **$1.60**

## Implementation Checklist

- [ ] Add `fetch_with_pagination()` to `RedditMiner`
- [ ] Update `RedditAdapter._reddit_native_search()` to call pagination
- [ ] Implement `distribute_pagination()` logic in `RedditAdapter`
- [ ] Update `HybridPipeline` to pass pagination config
- [ ] Add yield validation after post-filtering
- [ ] Update logging to track pagination stats
- [ ] Add metrics: pages fetched, yield ratio, warnings

## Edge Cases

### 1. No More Results Available

If Reddit returns `after=null` before reaching target pages, stop gracefully and use what we have.

### 2. Sparse Queries

Some niche queries may have <100 total results. The pagination will stop early automatically.

### 3. Google SERP补充

If native Reddit yields low results, Google SERP discovery may fill the gap (it's unfiltered, so older posts are fine).

## Migration from Current System

The current system already has:

- ✅ Overfetch calculation
- ✅ Post-filtering logic
- ✅ UTC timestamp handling

We need to add:

- ⭐ Pagination loop in `RedditMiner.search()`
- ⭐ Distributed pagination in conversation mode
- ⭐ Yield validation

This is **additive**, not a rewrite.
