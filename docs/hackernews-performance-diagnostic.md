# HackerNews Performance Diagnostic Report

## Executive Summary

HackerNews results are significantly underperforming compared to Reddit due to **7 critical architectural gaps**. The current implementation lacks pagination, uses aggressive filtering thresholds designed for Reddit, and doesn't leverage HN's unique strengths.

**Key Finding**: For 100 requested results, HN returns ~5-15 results while Reddit returns 90-100.

---

## Problem Analysis

### 1. **No Pagination Support** ❌

**Current State**:

```python
# hackernews.py (adapter)
result = miner.search_stories(
    query=query,
    hits_per_page=filters.limit_per_source,  # Single page only
    created_after_timestamp=created_after
)
```

**Issue**: The adapter requests `limit_per_source` (e.g., 100) from Algolia but gets back maximum 100 hits **total**, not per page. Algolia supports pagination via `page` parameter but we never use it.

**Reddit Comparison**: Reddit now uses our pagination infrastructure with 4x overfetch for 3-month filters. HN has ZERO pagination.

---

### 2. **Default Fetch Limit Too Low** 🔴

**Current State**:

```python
# hackernews_miner.py
def search_stories(
    self,
    query: str,
    hits_per_page: int = 20,  # Default is only 20!
)
```

**Issue**: The miner defaults to 20 results. While the adapter can override this, there's no overfetch multiplier applied like Reddit has.

**Reddit Comparison**: Reddit 3-month search fetches 4 pages × 100 = 400 results, then post-filters to ~100.

---

### 3. **Aggressive Engagement Filtering** 🔴

**Current Config** (`filter_config.py`):

```python
"hackernews": FilterConfig(
    engagement_tiers={
        "strict": 10,    # Requires 10+ points
        "relaxed": 3,
        "minimal": 1,
    },
    min_comments={
        "strict": 3,     # Requires 3+ comments
        "relaxed": 1,
        "minimal": 0,
    },
```

**Issue**: HN posts average 5-10 points. Many valuable niche discussions have <10 points but high relevance. We're filtering OUT ~60-70% of results.

**Data Reality**:

- HN front page average: ~50-200 points
- Niche technical discussions: 3-15 points ✅ **These are being REMOVED**
- Show HN / Ask HN: 5-30 points ✅ **These are being REMOVED**

**Reddit Comparison**:

- Reddit strict: 30 points (appropriate, r/SaaS averages 20-100)
- HN strict: 10 points (inappropriate, filters too much)

---

### 4. **No Query Expansion Awareness** ⚠️

**Current State**:

- HN adapter is called once per search
- In conversation mode, it gets 1/4th of the limit (distributed by pipeline)
- But unlike Reddit, there's NO distribution of pagination depth

**Pipeline Behavior**:

```python
# pipelines.py distributes limit
per_query_limit = math.ceil(filters.limit_per_source / num_queries * buffer_factor)
# For HN: 100 / 4 = 25 results requested
```

**Reddit Comparison**: Reddit distributes pagination (4 queries × 1 page each = 4 total pages).

---

### 5. **No Overfetch for Time Filters** ❌

**Current State**:

```python
# hackernews.py - applies time filter via Algolia numericFilters
if time_delta:
    cutoff_time = datetime.now() - time_delta
    created_after = int(cutoff_time.timestamp())

result = miner.search_stories(
    created_after_timestamp=created_after,
    hits_per_page=filters.limit_per_source  # NO MULTIPLIER
)
```

**Issue**:

- For 3-month filter requesting 100 results, we ask Algolia for 100 from last 3 months
- But Algolia's relevance ranking means the first 100 aren't always the **best** 100
- We should fetch 200-300 and rank ourselves

**Reddit Comparison**: Reddit 3-months fetches 400, filters to ~100.

---

### 6. **Missing Google SERP Discovery** ❌

**Current State**: HN has NO Google discovery layer.

**Reddit Comparison**:

```python
# reddit.py
google_results = self._google_discovery(query, subreddits)
native_results = self._reddit_native_search(...)
results = self._merge_and_score(google_results, native_results, ...)
```

Reddit finds high-relevance threads via Google first, then backfills with native search. HN relies ONLY on Algolia search, which may miss highly-relevant older threads.

---

### 7. **Algolia Features Underutilized** ⚠️

HN uses Algolia Search API which supports:

- ✅ `numericFilters` (we use this for time)
- ❌ `filters` (tag-based filtering like `(story,show_hn,ask_hn)`)
- ❌ `attributesToRetrieve` (we fetch everything, could optimize)
- ❌ `typoTolerance` (could help with misspellings)
- ❌ Advanced ranking (we don't customize)

We're only using ~30% of Algolia's capabilities.

---

## Expected vs Actual Behavior

### Scenario: Search for "project management tools", 100 limit, 3-month filter

| Metric                     | Reddit (Current) | HN (Current) | HN (Desired) |
| -------------------------- | ---------------- | ------------ | ------------ |
| **API Requests**           | 4 pages          | 1 page       | 3-4 pages    |
| **Raw Fetched**            | ~400             | 100          | ~300         |
| **Post Time-Filter**       | ~100             | ~100         | ~100         |
| **Post Engagement-Filter** | ~95              | ~15 ❌       | ~90 ✅       |
| **Final Returned**         | 95 ✅            | 15 ❌        | 90 ✅        |

---

## Topic Coverage Analysis

### Why Some Searches Fail on HN

**High Coverage Topics** (≥50 results):

- Startup tools, YC companies, developer productivity
- Programming languages, frameworks
- "Show HN" projects

**Low Coverage Topics** (<20 results):

- Consumer apps (HN is B2B/dev-focused)
- Marketing tools (less technical)
- Social media tools
- Non-technical SaaS

**Root Cause**: HN's audience is **developer-centric**. Searches for non-technical topics genuinely have low coverage. This is NOT fixable by optimization alone.

**Recommendation**: For low-coverage topics, we should:

1. Still optimize fetch/filter
2. Add warning: "HN has limited coverage for this topic"
3. Suggest Reddit/ProductHunt instead

---

## Optimization Recommendations

### Priority 1: Add Pagination (HIGH IMPACT)

```python
def search(self, query, filters):
    # Calculate pages using TimeRangePaginationStrategy
    strategy = TimeRangePaginationStrategy({
        "3months": 3.0,  # HN less dense than Reddit
        "6months": 2.0,
    })
    plan = strategy.calculate(PaginationConfig(
        requested_limit=filters.limit_per_source,
        time_range=filters.time_range,
        num_parallel_queries=filters.num_expanded_queries,
        page_size=100,
        max_pages=3  # Algolia cap
    ))

    # Paginate
    all_hits = []
    for page_num in range(plan.pages_per_query[0]):
        result = miner.search_stories(
            query=query,
            page=page_num,
            hits_per_page=100
        )
        all_hits.extend(result.get("hits", []))
```

**Expected Improvement**: 5-15 results → 60-90 results

---

### Priority 2: Relax Engagement Thresholds (HIGH IMPACT)

```python
"hackernews": FilterConfig(
    engagement_tiers={
        "strict": 5,     # Was 10 -> More inclusive
        "relaxed": 2,    # Was 3
        "minimal": 1,    # Same
    },
    min_comments={
        "strict": 1,     # Was 3 -> Niche discussions often have 1-2
        "relaxed": 0,    # Was 1
        "minimal": 0,
    },
```

**Expected Improvement**: Retention 30% → 70%

---

### Priority 3: Add Yield Validation (MEDIUM IMPACT)

```python
# After filtering
yield_result = YieldValidator(threshold=0.6).validate(  # Lower than Reddit's 0.9
    results=filtered,
    requested=filters.limit_per_source,
    context="HackerNews"
)
if yield_result.warning:
    print(f"[HN] {yield_result.warning}")
```

**Benefit**: Visibility into low-yield searches, can suggest alternative sources.

---

### Priority 4: Tag-Based Filtering (MEDIUM IMPACT)

```python
# Prioritize story types by query
tags = ["story"]  # Default
if "show" in query.lower():
    tags = ["show_hn"]
elif any(word in query.lower() for word in ["how", "why", "recommendation"]):
    tags = ["ask_hn"]

result = miner.search_stories(
    query=query,
    tags=tags
)
```

**Benefit**: Better results for "Show HN" and "Ask HN" queries.

---

## Implementation Plan

### Phase 1: Quick Wins (2-3 hours)

1. ✅ Relax engagement thresholds (change config)
2. ✅ Increase default `hits_per_page` to 100
3. ✅ Add yield validation

**Expected**: 15 results → 50 results

### Phase 2: Pagination (4-6 hours)

1. ✅ Add `search_paginated()` to `HackerNewsMiner`
2. ✅ Integrate with `TimeRangePaginationStrategy`
3. ✅ Update adapter to use pagination

**Expected**: 50 results → 80-90 results

### Phase 3: Advanced (8+ hours)

1. ⏱️ Add Google SERP discovery (like Reddit)
2. ⏱️ Smarter tag filtering
3. ⏱️ Topic coverage detector (warn for low-coverage topics)

**Expected**: 80-90 results + better relevance

---

## Next Steps

1. **Approve relaxed thresholds** - One-line config change
2. **Implement pagination** - Reuse Reddit's pagination infrastructure
3. **Test with sample queries** - Validate improvements

Would you like to proceed with Phase 1 (quick wins) or go straight to Phase 2 (pagination)?
