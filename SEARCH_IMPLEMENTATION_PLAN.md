# MintMine Search Implementation Plan
**Low-Cost, High-Accuracy Architecture for Real-Time Filtering & Data Visualization**

---

## Executive Summary

This document outlines the implementation strategy for MintMine's search and analytics features, focusing on:
- **Cost-effective** data collection and processing (targeting <$50/month at scale)
- **Accurate** real-time filtering across multiple dimensions
- **Reliable** chart data that reflects actual user signals
- **Scalable** architecture that grows with usage

**Key Decision:** Hybrid approach combining simple search with targeted AI enhancement

---

## 1. System Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (Vue 3)                          │
│  SearchView → Canvas Charts → Real-time Filters              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                 FASTAPI BACKEND                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Search     │  │  Analysis    │  │   Storage    │      │
│  │  Orchestrator│  │   Pipeline   │  │   Layer      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              DATA SOURCES (Existing Scrapers)                │
│  Reddit │ HN │ Product Hunt │ App Store │ Google Play       │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Search Implementation Strategy

### 2.1 Core Search Approach: **Simple + Smart**

**Decision: Start with direct scraper calls, NOT agentic AI**

**Why?**
- ✅ Existing scrapers already work (Reddit proven, 1-2s response time)
- ✅ Zero cost for search itself (no LLM calls)
- ✅ Predictable, deterministic results
- ✅ Easy to debug and optimize
- ❌ Agentic AI adds complexity, cost ($0.01-0.05 per search), latency

**When to use AI:**
- Query expansion/refinement (optional, user-triggered)
- Ambiguous queries that need clarification
- Cross-platform query translation

### 2.2 Search Flow

```python
# Pseudocode for search orchestrator
async def execute_search(query: str, sources: List[str], mode: str):
    # 1. Parse query
    parsed = parse_query(query, mode)  # keyword vs conversation

    # 2. Call scrapers in parallel
    tasks = []
    if 'reddit' in sources:
        tasks.append(reddit_scraper.search(parsed.keywords, parsed.filters))
    if 'hackernews' in sources:
        tasks.append(hn_scraper.search(parsed.keywords))
    # ... etc for each source

    # 3. Collect raw results
    raw_results = await asyncio.gather(*tasks)

    # 4. Process & normalize
    normalized = normalize_results(raw_results)

    # 5. Enrich with analytics (see Section 3)
    enriched = await enrich_results(normalized)

    # 6. Store for historical tracking (optional)
    if should_track(query):
        await store_search(query, enriched)

    return enriched
```

---

## 3. Review Platform Search Strategy

### 3.1 The Core Challenge

**User searches: "product management tools"**

**Question:** Which app reviews do we show?
- Option A: Reviews of **multiple** PM tools (Asana, Jira, Monday, etc.)
- Option B: Reviews mentioning "product management" in text
- Option C: Aggregate view of the PM tools category

**Our Solution: Hybrid Contextual Search**

### 3.2 Implementation for App Stores

```python
class AppStoreSearchStrategy:
    """
    For app store searches, we use a 3-tier approach:
    1. Product Discovery
    2. Review Collection
    3. Cross-product Analysis
    """

    async def search(self, query: str, max_products: int = 5):
        # TIER 1: Find relevant products
        # Use App Store/Play Store native search API or scraping
        products = await self.discover_products(
            query=query,
            limit=max_products,
            filters={'category': 'productivity'}  # inferred from query
        )

        # TIER 2: Collect reviews for top products
        reviews = []
        for product in products[:max_products]:
            product_reviews = await self.scrape_reviews(
                product_id=product.id,
                limit=100,  # configurable
                filters={'min_rating': None}  # get all ratings
            )

            # Tag reviews with product context
            for review in product_reviews:
                review.product_name = product.name
                review.product_id = product.id

            reviews.extend(product_reviews)

        # TIER 3: Aggregate & analyze
        return {
            'products': products,
            'reviews': reviews,
            'aggregations': self.aggregate_reviews(reviews)
        }

    def aggregate_reviews(self, reviews):
        """
        Group reviews for meaningful analysis:
        - By product (compare Asana vs Jira)
        - By rating (1-star pain points vs 5-star praise)
        - By theme (pricing, performance, UX)
        """
        return {
            'by_product': group_by(reviews, 'product_id'),
            'by_rating': group_by(reviews, 'rating'),
            'by_sentiment': group_by(reviews, 'sentiment'),
            'common_themes': extract_themes(reviews)
        }
```

### 3.3 Frontend Presentation

```typescript
// In SearchResultsSection.vue
interface AppStoreResult {
  type: 'product_group'
  query: string
  products: Product[]
  total_reviews: number
  aggregated_sentiment: SentimentBreakdown
  reviews: Review[]  // All reviews across products
}

// Display strategy:
// 1. Show product cards (top 3-5 products)
// 2. Show review stream (mixed from all products)
// 3. Tag each review with product badge
// 4. Allow filtering by product in canvas
```

### 3.4 Product Grouping Logic

```python
# When to group vs when to separate

def should_group_products(query: str) -> bool:
    """
    Decide if this is a category search or specific product search
    """
    # Category indicators
    category_patterns = [
        r'\btools?\b',
        r'\bapps?\b',
        r'\bsoftware\b',
        r'\bplatforms?\b',
        r'\bsolutions?\b'
    ]

    # Specific product indicators
    specific_patterns = [
        r'\basana\b',
        r'\bjira\b',
        r'\bnotion\b',
        # etc - can maintain a product name database
    ]

    has_category = any(re.search(p, query, re.I) for p in category_patterns)
    has_specific = any(re.search(p, query, re.I) for p in specific_patterns)

    if has_specific:
        return False  # Focus on that specific product
    elif has_category:
        return True   # Show category overview
    else:
        # Ambiguous - use AI to clarify or default to category
        return True

# Example outcomes:
# "asana reviews" → Single product (Asana only)
# "project management tools" → Category (Asana, Jira, Monday, etc.)
# "best pm software" → Category (multiple products)
```

---

## 4. Data Processing & Chart Analytics

### 4.1 Processing Pipeline Architecture

**Goal:** Transform raw scraped data → chart-ready analytics

```
Raw Results → Normalization → Enrichment → Aggregation → Cache
```

### 4.2 Enrichment Strategy (Where AI Helps)

**Use Case**: Sentiment, themes, personas, intent detection

**Cost Optimization:**
- ✅ Batch processing (100 items per API call)
- ✅ Use Claude Haiku ($0.25/MTok) for analysis
- ✅ Cache aggressively (90% cache hit rate)
- ✅ Only enrich new data, not re-fetched data

```python
class DataEnrichmentPipeline:
    """
    Enrich raw results with AI-powered analytics
    Cost: ~$0.01-0.03 per 100 results
    """

    async def enrich_batch(self, results: List[Result]) -> List[EnrichedResult]:
        # 1. Check cache first
        cached = await self.cache.get_many([r.id for r in results])
        to_enrich = [r for r in results if r.id not in cached]

        if not to_enrich:
            return cached.values()

        # 2. Batch enrichment (100 at a time)
        enriched = []
        for batch in chunk(to_enrich, 100):
            prompt = self.build_batch_prompt(batch)

            response = await anthropic.messages.create(
                model="claude-3-5-haiku-20241022",  # Cheapest, fastest
                max_tokens=4000,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            parsed = self.parse_batch_response(response.content)
            enriched.extend(parsed)

        # 3. Cache results
        await self.cache.set_many({e.id: e for e in enriched}, ttl=86400)

        return cached.values() + enriched

    def build_batch_prompt(self, batch: List[Result]) -> str:
        """
        Single prompt analyzing 100 results
        Returns JSON with all enrichments
        """
        return f"""
Analyze these {len(batch)} results and extract:
1. Sentiment (positive/neutral/negative)
2. User persona (developer/founder/pm/designer/etc)
3. Experience level (beginner/intermediate/expert)
4. Intent signals (high-intent phrases like "looking for", "need")
5. Key themes/topics (max 3 per result)

Results:
{json.dumps([{
    'id': r.id,
    'title': r.title,
    'content': r.content[:500]  # Truncate to save tokens
} for r in batch], indent=2)}

Return JSON array with same IDs:
[
  {{
    "id": "reddit-1",
    "sentiment": "negative",
    "persona": "developer",
    "experience": "intermediate",
    "is_high_intent": true,
    "themes": ["pricing", "performance", "mobile"]
  }},
  ...
]
"""
```

### 4.3 Chart Data Generation

**Principle:** Pre-aggregate data for charts, don't compute on-the-fly

```python
class ChartDataGenerator:
    """
    Generate all chart data in a single pass
    """

    def generate_all_charts(self, results: List[EnrichedResult]) -> ChartData:
        # Single iteration, multiple aggregations
        aggregator = StreamingAggregator()

        for result in results:
            aggregator.add_to_trends(result)
            aggregator.add_to_sources(result)
            aggregator.add_to_audience(result)
            aggregator.add_to_keywords(result)

        return ChartData(
            trends=aggregator.get_trends(),
            sources=aggregator.get_sources(),
            audience=aggregator.get_audience(),
            keywords=aggregator.get_keywords()
        )

class StreamingAggregator:
    """
    Efficiently build all chart datasets in one pass
    """

    def __init__(self):
        # Trends
        self.timeline = defaultdict(lambda: {
            'count': 0,
            'signal_strength': [],
            'positive': 0,
            'neutral': 0,
            'negative': 0
        })

        # Sources
        self.sources = defaultdict(lambda: {
            'count': 0,
            'engagement': []
        })

        # Audience
        self.personas = defaultdict(int)
        self.experience_levels = defaultdict(int)
        self.persona_sentiments = defaultdict(lambda: {
            'positive': 0, 'neutral': 0, 'negative': 0
        })

        # Keywords
        self.keyword_freq = defaultdict(int)
        self.feature_requests = defaultdict(int)

    def add_to_trends(self, result: EnrichedResult):
        date = result.date.strftime('%Y-%m-%d')
        day = self.timeline[date]

        day['count'] += 1
        day['signal_strength'].append(result.signal_strength)
        day[result.sentiment] += 1

    def add_to_sources(self, result: EnrichedResult):
        source = self.sources[result.source]
        source['count'] += 1
        source['engagement'].append(result.engagement_score)

    def add_to_audience(self, result: EnrichedResult):
        self.personas[result.persona] += 1
        self.experience_levels[result.experience_level] += 1
        self.persona_sentiments[result.persona][result.sentiment] += 1

    def add_to_keywords(self, result: EnrichedResult):
        for theme in result.themes:
            self.keyword_freq[theme] += 1

        if result.is_feature_request:
            self.feature_requests[result.feature_category] += 1

    def get_trends(self) -> TrendData:
        """Convert aggregated data to chart format"""
        return [
            {
                'date': date,
                'count': data['count'],
                'signal_strength': mean(data['signal_strength']),
                'positive': data['positive'],
                'neutral': data['neutral'],
                'negative': data['negative']
            }
            for date, data in sorted(self.timeline.items())
        ]

    # Similar methods for get_sources(), get_audience(), get_keywords()
```

### 4.4 Custom Analysis Scripts vs AI Inference

**Decision Matrix:**

| Metric | Approach | Why |
|--------|----------|-----|
| **Sentiment** | AI (Haiku) | Complex, nuanced, requires context |
| **Timeline aggregation** | Script | Simple counting, deterministic |
| **Persona detection** | AI (Haiku) | Language patterns, self-identification |
| **Experience level** | AI (Haiku) | Vocabulary complexity analysis |
| **Keyword extraction** | Hybrid | TF-IDF + AI validation |
| **Theme clustering** | Script (BERTopic) | Local model, one-time cost |
| **Signal strength** | Script | Engagement metrics (upvotes, comments) |
| **Source distribution** | Script | Simple counting |

**Hybrid Example: Keyword Extraction**

```python
class KeywordExtractor:
    """
    Combine statistical methods with AI validation
    """

    def extract_keywords(self, results: List[Result]) -> List[Keyword]:
        # 1. Statistical extraction (free, fast)
        candidates = self.tfidf_extract(results)  # Top 50 keywords

        # 2. AI validation & categorization (cheap, accurate)
        validated = await self.ai_validate(candidates)

        return validated

    def tfidf_extract(self, results: List[Result]) -> List[str]:
        """
        Use scikit-learn TF-IDF (no cost, deterministic)
        """
        from sklearn.feature_extraction.text import TfidfVectorizer

        texts = [r.title + ' ' + r.content for r in results]
        vectorizer = TfidfVectorizer(
            max_features=50,
            stop_words='english',
            ngram_range=(1, 2)  # unigrams and bigrams
        )

        vectorizer.fit_transform(texts)
        return vectorizer.get_feature_names_out()

    async def ai_validate(self, candidates: List[str]) -> List[Keyword]:
        """
        Let AI categorize and score relevance
        Single API call for all keywords (~$0.001)
        """
        prompt = f"""
Categorize these keywords from user discussions:
{json.dumps(candidates)}

For each, provide:
- category: "feature" | "pain" | "general" | "competitor"
- relevance: 0-100 score
- trend: "up" | "down" | "stable" (infer from context)

Return JSON array.
"""
        # ... AI call
```

---

## 5. Semantic Filtering & Embeddings

### 5.1 Do We Need Semantic Search?

**Answer: Not for MVP, but valuable for Phase 2**

**Current filtering (sufficient for launch):**
- ✅ Source filtering (Reddit, HN, etc.)
- ✅ Sentiment filtering (positive, neutral, negative)
- ✅ Persona filtering (developer, founder, etc.)
- ✅ Date range filtering
- ✅ Keyword filtering (exact + fuzzy match)
- ✅ Rating filtering (for app stores)

**Semantic search adds value for:**
- "Show me posts about pricing complaints" → Find conceptually similar
- "Find alternatives mentioned in comments"
- Clustering similar pain points automatically

### 5.2 Low-Cost Semantic Implementation

**If needed, use this approach:**

```python
class SemanticFilter:
    """
    Local embeddings for semantic search
    Cost: ~$5 one-time for model download, then free
    """

    def __init__(self):
        # Use local embedding model (no API costs)
        from sentence_transformers import SentenceTransformer

        # Small, fast model (all-MiniLM-L6-v2)
        # 384 dimensions, 80MB download
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

        # Vector store (in-memory for small datasets)
        self.vectors = None
        self.index = None

    def build_index(self, results: List[Result]):
        """
        Pre-compute embeddings for all results
        Runtime: ~1s per 100 results
        """
        texts = [r.title + ' ' + r.content[:500] for r in results]

        # Batch encode (efficient)
        self.vectors = self.model.encode(
            texts,
            batch_size=32,
            show_progress_bar=False
        )

        # Build fast lookup index (FAISS)
        import faiss
        dimension = self.vectors.shape[1]
        self.index = faiss.IndexFlatIP(dimension)  # Inner product
        self.index.add(self.vectors)

    def semantic_search(self, query: str, top_k: int = 50):
        """
        Find semantically similar results
        Runtime: ~10ms
        """
        # Encode query
        query_vector = self.model.encode([query])

        # Search index
        distances, indices = self.index.search(query_vector, top_k)

        return indices[0], distances[0]  # Result IDs and scores

# Usage:
# filter = SemanticFilter()
# filter.build_index(search_results)
# similar_ids, scores = filter.semantic_search("pricing is too expensive")
```

**Cost Analysis:**
- Model download: One-time, ~80MB, free
- Embedding computation: Local GPU/CPU, free
- Storage: 384 floats × 1000 results = 1.5MB RAM
- Search latency: <10ms for 10K results

**When to use:**
- Dataset > 500 results (worth the indexing time)
- User wants conceptual search ("similar to this")
- Auto-clustering pain points/themes

### 5.3 Alternative: No Embeddings Needed

**For most use cases, lexical search + AI categorization is sufficient:**

```python
def smart_filter(results: List[EnrichedResult], user_filter: str):
    """
    Combine keyword matching with AI-assigned categories
    No embeddings needed, still highly accurate
    """

    # Parse filter intent
    if 'pricing' in user_filter.lower():
        return [r for r in results if 'pricing' in r.themes]

    elif 'pain' in user_filter.lower():
        return [r for r in results if r.sentiment == 'negative']

    elif 'developers' in user_filter.lower():
        return [r for r in results if r.persona == 'developer']

    # Fallback: fuzzy keyword match
    else:
        keywords = extract_keywords(user_filter)
        return [r for r in results if any(k in r.content.lower() for k in keywords)]
```

---

## 6. Cost Optimization Strategies

### 6.1 Target Budget: <$50/month at 1000 searches/month

**Cost Breakdown:**

| Component | Provider | Cost | Usage |
|-----------|----------|------|-------|
| **Scraping** | Direct (free) | $0 | Unlimited |
| **AI Enrichment** | Claude Haiku | $0.25/MTok | 100 results/search |
| **Embeddings** | Local Model | $0 | One-time download |
| **Storage** | Supabase Free | $0 | <500MB/month |
| **Hosting** | Railway/Fly | $5/month | API server |
| **Caching** | Redis Cloud Free | $0 | <30MB |
| **Total** | | **~$30/month** | 1000 searches |

### 6.2 Detailed AI Cost Calculation

```python
# Per search:
# - Scrape: 100 results (free)
# - Enrich: 100 results × 600 tokens/result = 60K tokens
# - Cost: 60K × $0.25/1M = $0.015
#
# Monthly (1000 searches):
# - 1000 × $0.015 = $15
#
# With 90% cache hit rate:
# - Actual new enrichments: 100 searches × $0.015 = $1.50
# - TOTAL: ~$1.50/month for AI
```

### 6.3 Caching Strategy

```python
class SmartCache:
    """
    Multi-layer caching to minimize costs
    """

    # L1: In-memory (Redis) - Hot data
    # L2: Database (Supabase) - Warm data
    # L3: Re-fetch - Cold data

    async def get_enriched_results(self, query: str, sources: List[str]):
        # Check L1: Redis (search results cache)
        cache_key = self.build_cache_key(query, sources)
        cached = await redis.get(cache_key)

        if cached:
            return json.loads(cached)  # 🎯 90% cache hit

        # Check L2: Database (historical enrichments)
        # Results are stored with content hash, reusable across searches
        results = await self.fetch_from_scrapers(query, sources)

        enriched = []
        for result in results:
            content_hash = hashlib.md5(result.content.encode()).hexdigest()

            # Check if we've enriched this exact content before
            db_enrichment = await db.get(f"enrichment:{content_hash}")

            if db_enrichment:
                enriched.append(db_enrichment)  # 🎯 Reuse!
            else:
                # L3: Fetch and enrich (costs money)
                new_enrichment = await ai_enrich(result)
                await db.set(f"enrichment:{content_hash}", new_enrichment)
                enriched.append(new_enrichment)

        # Store complete result
        await redis.setex(cache_key, 3600, json.dumps(enriched))  # 1 hour TTL

        return enriched

    def build_cache_key(self, query: str, sources: List[str]) -> str:
        """Deterministic cache key"""
        normalized_query = query.lower().strip()
        sorted_sources = sorted(sources)
        return f"search:{hash(normalized_query)}:{':'.join(sorted_sources)}"
```

### 6.4 Rate Limiting & Quotas

```python
class CostGuard:
    """
    Prevent runaway AI costs
    """

    async def check_budget(self, user_id: str):
        # Track spending per user
        monthly_spend = await db.get(f"spend:{user_id}:{current_month()}")

        if monthly_spend > 100:  # $100 limit
            raise HTTPException(429, "Monthly budget exceeded")

        return True

    async def track_cost(self, user_id: str, cost: float):
        key = f"spend:{user_id}:{current_month()}"
        await db.incr(key, cost)
        await db.expire(key, 2592000)  # 30 days
```

---

## 7. Ensuring Reliable, Meaningful Filtered Data

### 7.1 Data Quality Principles

1. **Source Truth**: Scrapers pull real, unmodified content
2. **Transparent Enrichment**: AI adds metadata, doesn't alter facts
3. **Auditable Filters**: Every filter maps to concrete criteria
4. **Validation**: Cross-check aggregations against raw data

### 7.2 Filter Reliability Tests

```python
class FilterValidator:
    """
    Ensure filters produce correct results
    """

    def test_sentiment_filter(self, results: List[EnrichedResult]):
        """
        Verify sentiment filter accuracy
        """
        # Apply filter
        negative = [r for r in results if r.sentiment == 'negative']

        # Manual validation sample
        sample = random.sample(negative, min(10, len(negative)))

        for result in sample:
            # Check if sentiment makes sense
            assert any(word in result.content.lower() for word in [
                'hate', 'terrible', 'worst', 'awful', 'disappointed',
                'frustrat', 'annoying', 'broken', 'useless'
            ]), f"False negative: {result.id}"

    def test_persona_filter(self, results: List[EnrichedResult]):
        """
        Verify persona detection accuracy
        """
        developers = [r for r in results if r.persona == 'developer']

        sample = random.sample(developers, min(10, len(developers)))

        for result in sample:
            content_lower = (result.title + ' ' + result.content).lower()

            # Check for developer indicators
            has_tech_term = any(term in content_lower for term in [
                'code', 'api', 'git', 'deploy', 'bug', 'feature',
                'developer', 'engineer', 'programming'
            ])

            assert has_tech_term or 'r/programming' in result.metadata.get('subreddit', ''), \
                f"False developer classification: {result.id}"

    def test_aggregation_integrity(self, results: List[EnrichedResult], chart_data: ChartData):
        """
        Verify chart totals match raw data
        """
        # Test trends
        timeline_total = sum(day['count'] for day in chart_data.trends)
        assert timeline_total == len(results), "Timeline count mismatch"

        # Test sentiment distribution
        sentiment_counts = {
            'positive': sum(1 for r in results if r.sentiment == 'positive'),
            'neutral': sum(1 for r in results if r.sentiment == 'neutral'),
            'negative': sum(1 for r in results if r.sentiment == 'negative')
        }

        timeline_sentiments = {
            'positive': sum(day['positive'] for day in chart_data.trends),
            'neutral': sum(day['neutral'] for day in chart_data.trends),
            'negative': sum(day['negative'] for day in chart_data.trends)
        }

        assert sentiment_counts == timeline_sentiments, "Sentiment aggregation mismatch"
```

### 7.3 Chart Data Validation

```python
def validate_chart_data(chart_data: ChartData, raw_results: List[Result]):
    """
    Ensure all chart calculations are correct
    """
    checks = []

    # 1. Volume & Signal Strength
    timeline_count = sum(day['count'] for day in chart_data.trends)
    checks.append({
        'metric': 'Total Volume',
        'expected': len(raw_results),
        'actual': timeline_count,
        'match': timeline_count == len(raw_results)
    })

    # 2. Source Distribution
    source_total = sum(s['count'] for s in chart_data.sources)
    checks.append({
        'metric': 'Source Total',
        'expected': len(raw_results),
        'actual': source_total,
        'match': source_total == len(raw_results)
    })

    # 3. Persona Distribution
    persona_total = sum(p['count'] for p in chart_data.audience.personas)
    checks.append({
        'metric': 'Persona Total',
        'expected': len(raw_results),
        'actual': persona_total,
        'match': persona_total == len(raw_results)
    })

    # 4. Sentiment Totals
    for day in chart_data.trends:
        day_total = day['positive'] + day['neutral'] + day['negative']
        checks.append({
            'metric': f"Sentiment Total ({day['date']})",
            'expected': day['count'],
            'actual': day_total,
            'match': day_total == day['count']
        })

    # Log any mismatches
    failures = [c for c in checks if not c['match']]
    if failures:
        logger.error(f"Chart validation failures: {json.dumps(failures, indent=2)}")
        raise ValueError("Chart data validation failed")

    return True
```

---

## 8. Implementation Phases

### Phase 1: Foundation (Week 1-2)
**Goal:** Basic search with accurate chart data

- [ ] Search orchestrator (call existing scrapers)
- [ ] Data normalization layer
- [ ] Basic aggregation (no AI yet)
- [ ] Simple chart generation
- [ ] Frontend integration

**Deliverable:** Search works, charts show raw data accurately

### Phase 2: AI Enrichment (Week 3-4)
**Goal:** Add intelligent categorization

- [ ] Sentiment analysis (Claude Haiku)
- [ ] Persona detection
- [ ] Experience level inference
- [ ] Theme extraction
- [ ] Caching layer

**Deliverable:** All canvas charts populated with AI insights

### Phase 3: Advanced Filtering (Week 5-6)
**Goal:** Real-time interactive filters

- [ ] Multi-dimensional filtering
- [ ] Chart interactivity (click to filter)
- [ ] Filter state management
- [ ] URL-based filter sharing
- [ ] Validation tests

**Deliverable:** Fully interactive canvas with reliable filters

### Phase 4: Optimization (Week 7-8)
**Goal:** Reduce costs, improve speed

- [ ] Aggressive caching
- [ ] Batch processing
- [ ] Query optimization
- [ ] Cost monitoring
- [ ] Performance benchmarks

**Deliverable:** <$30/month for 1000 searches, <2s response time

### Phase 5: Review Platform Enhancement (Week 9-10)
**Goal:** Solve multi-product search complexity

- [ ] Product discovery API integration
- [ ] Multi-product review collection
- [ ] Product comparison UI
- [ ] Cross-product theme analysis
- [ ] Product filtering in canvas

**Deliverable:** App store searches return meaningful grouped data

---

## 9. API Design

### 9.1 Search Endpoint

```python
@router.post("/api/search")
async def search(request: SearchRequest) -> SearchResponse:
    """
    Main search endpoint

    Request:
    {
      "query": "project management tools",
      "mode": "conversation",  // or "keyword"
      "sources": ["reddit", "hackernews", "appstore"],
      "filters": {
        "subreddits": ["startups", "SaaS"],
        "date_range": {"start": "2024-01-01", "end": "2024-01-31"}
      },
      "limit": 100,
      "include_charts": true
    }

    Response:
    {
      "query": "project management tools",
      "total_results": 247,
      "results": [...],
      "charts": {
        "trends": [...],
        "sources": [...],
        "audience": [...],
        "keywords": [...]
      },
      "metadata": {
        "search_time_ms": 1432,
        "cache_hit": false,
        "enrichment_cost": 0.015
      }
    }
    """
```

### 9.2 Filter Endpoint

```python
@router.post("/api/search/{search_id}/filter")
async def filter_results(search_id: str, filters: FilterRequest) -> FilterResponse:
    """
    Apply filters to existing search results (no re-scraping)

    Request:
    {
      "sentiment": ["negative"],
      "personas": ["developer", "founder"],
      "sources": ["reddit"],
      "date_range": {...},
      "ratings": [1, 2]  // for app stores
    }

    Response:
    {
      "filtered_count": 42,
      "results": [...],
      "charts": {...}  // Re-aggregated for filtered set
    }
    """
    # Get cached search results
    search = await cache.get(f"search:{search_id}")

    # Apply filters in-memory (fast)
    filtered = apply_filters(search.enriched_results, filters)

    # Re-generate charts
    charts = ChartDataGenerator().generate_all_charts(filtered)

    return FilterResponse(
        filtered_count=len(filtered),
        results=filtered,
        charts=charts
    )
```

---

## 10. Monitoring & Iteration

### 10.1 Key Metrics to Track

```python
class MetricsTracker:
    """
    Track system health and accuracy
    """

    async def track_search(self, search_id: str, metadata: dict):
        await db.insert('search_metrics', {
            'search_id': search_id,
            'query': metadata['query'],
            'sources': metadata['sources'],
            'result_count': metadata['result_count'],
            'search_time_ms': metadata['search_time_ms'],
            'cache_hit': metadata['cache_hit'],
            'enrichment_cost': metadata['enrichment_cost'],
            'timestamp': datetime.now()
        })

    async def track_filter_usage(self, filter_type: str, values: List[str]):
        """Which filters are users actually using?"""
        await db.increment(f"filter_usage:{filter_type}", len(values))

    async def track_chart_interactions(self, chart: str, action: str):
        """Which charts are most valuable?"""
        await db.increment(f"chart_interaction:{chart}:{action}")
```

### 10.2 Quality Assurance

```python
# Weekly validation job
async def validate_enrichment_quality():
    """
    Sample recent searches and verify AI accuracy
    """
    recent_searches = await db.query("""
        SELECT * FROM searches
        WHERE created_at > NOW() - INTERVAL '7 days'
        ORDER BY RANDOM()
        LIMIT 10
    """)

    for search in recent_searches:
        results = search['enriched_results']

        # Manual review sample
        sample = random.sample(results, 5)

        for result in sample:
            print(f"\n{'='*80}")
            print(f"Content: {result['title']}")
            print(f"AI Sentiment: {result['sentiment']}")
            print(f"AI Persona: {result['persona']}")
            print(f"AI Themes: {result['themes']}")
            print(f"\nCorrect? (y/n): ", end='')

            # Log accuracy for monitoring
            # Can automate this with human labelers later
```

---

## 11. Success Criteria

### 11.1 Technical Metrics

- ✅ **Search latency**: <2s for 100 results
- ✅ **Filter latency**: <200ms for cached results
- ✅ **Cache hit rate**: >85%
- ✅ **AI cost per search**: <$0.02
- ✅ **Chart accuracy**: 100% (totals match raw data)
- ✅ **Sentiment accuracy**: >85% (validated on sample)
- ✅ **Persona accuracy**: >80% (validated on sample)

### 11.2 User Experience Metrics

- ✅ **Search relevance**: Users find what they're looking for
- ✅ **Filter usefulness**: >50% of users apply at least one filter
- ✅ **Chart engagement**: >30% of users open canvas panel
- ✅ **Return usage**: >60% of users run multiple searches

---

## 12. Conclusion

### Core Decisions:
1. **Simple search first** - Use existing scrapers, not agentic AI
2. **AI for enrichment only** - Sentiment, personas, themes
3. **Batch + cache aggressively** - Keep costs <$30/month
4. **Local embeddings if needed** - No ongoing API costs
5. **Multi-product grouping** - Solve app store complexity with product discovery
6. **Validate everything** - Chart totals must match raw data

### Next Steps:
1. Implement Phase 1 (search orchestrator + basic charts)
2. Validate chart accuracy against raw data
3. Add AI enrichment with cost monitoring
4. Build interactive filters with state management
5. Optimize for speed and cost
6. Iterate based on user feedback

**Let's build this! 🚀**
