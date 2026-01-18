# Pattern Matching Fallback Strategy
**Ensuring Quality Results Even With Sparse Data**

---

## The Core Problem

**Scenario:**
- You scrape 100 Reddit results for "project management tools"
- Pattern matching filters out 95 items (spam, low engagement, off-topic)
- You're left with 5 candidates
- **Problem:** Can't deliver 20 high-quality results to user

**Challenge:**
- Need enough candidates for subsequent pipeline stages
- Can't compromise on quality by accepting spam
- Must balance speed vs thoroughness
- User expects meaningful results, not "no results found"

---

## The Solution: Progressive Relaxation + Pagination

### Core Strategy

Instead of failing when filtering is too aggressive:
1. **Fetch more results** from the source (pagination)
2. **Progressively relax filters** in a controlled manner
3. **Maintain quality thresholds** at each stage
4. **Communicate transparently** with user about result quality

---

## Multi-Tier Filtering Approach

### Tier 1: Strict Filtering (Initial Batch)

**Applied to:** First 100 results scraped

**Criteria:**
- High engagement threshold (50+ upvotes for Reddit)
- Must match primary keywords exactly
- No spam patterns detected
- Source quality filters active (exclude known spam subreddits)

**Target:** 40-60 candidates

**Decision:**
- ✅ If ≥40 candidates: Proceed to Stage 2
- ⚠️ If <40 candidates: Move to Tier 2

---

### Tier 2: Relaxed Filtering (Pagination)

**Applied to:** Next 100 results (fetch more from source)

**Criteria:**
- Lower engagement threshold (20+ upvotes for Reddit)
- Match primary keywords OR secondary keywords
- Match competitor names as alternative
- Still filter spam patterns
- Relaxed source quality (include medium-tier subreddits)

**Target:** Combined total of 40-60 candidates

**Decision:**
- ✅ If combined ≥40 candidates: Proceed to Stage 2
- ⚠️ If combined <40 candidates: Move to Tier 3

---

### Tier 3: Minimal Filtering (More Pagination)

**Applied to:** Next 100 results (fetch even more)

**Criteria:**
- Very low engagement threshold (5+ upvotes for Reddit)
- Any keyword match (fuzzy matching)
- Any competitor mention
- Only filter obvious spam (referral codes, bots)
- Accept most sources (still exclude known spam sources)

**Target:** Combined total of 30+ candidates minimum

**Decision:**
- ✅ If combined ≥30 candidates: Proceed to Stage 2 with warning
- ⚠️ If combined <30 candidates: Move to Tier 4

---

### Tier 4: Accept What You Have

**Applied to:** All fetched results (up to 300-500 total)

**Criteria:**
- Process whatever passed minimal spam filters
- Let embedding filter (Stage 2) do heavy lifting
- Let LLM scoring (Stage 3) refine quality
- Surface disclaimer to user

**Target:** Return whatever is available

**User Communication:**
- "Limited results found for this search"
- "Try broader keywords or additional sources"
- "Showing X results (fewer than typical)"

---

## Pagination Strategy

### Fetch in Batches

**Initial Scrape:** 100 results

**Quality Check After Stage 1:**

```
Candidates ≥ 40:
  → Proceed to Stage 2 immediately ✅
  → No additional scraping needed
  → Optimal flow

Candidates 20-39:
  → Fetch 50 more results
  → Apply same filters
  → Combine with existing candidates
  → Proceed to Stage 2 ✅
  → Slight delay acceptable

Candidates 10-19:
  → Fetch 100 more results
  → Relax filters to Tier 2 level
  → Combine all candidates
  → Proceed to Stage 2 ⚠️
  → User sees "fetching more results" indicator

Candidates < 10:
  → Fetch 100 more results
  → Relax filters to Tier 3 level
  → If still < 10: Accept and warn user 🚨
  → Show "limited results" message
```

---

## Dynamic Threshold Adjustment

### Progressive Relaxation Logic

**Step 1: Start Strict**
```
Engagement threshold: 50+ upvotes
Keyword matching: Exact primary keywords
Source quality: High-tier sources only
Result: 45 candidates found ✅

Decision: Proceed to Stage 2 (optimal)
```

**Step 2: Relax If Needed**
```
Result from Step 1: Only 18 candidates

Actions:
  - Lower engagement: 20+ upvotes
  - Expand keywords: Include synonyms
  - Fetch more: Pull next 100 results

New result: 42 total candidates ✅

Decision: Proceed to Stage 2 (acceptable)
```

**Step 3: Further Relaxation If Still Needed**
```
Result from Step 2: Only 25 candidates

Actions:
  - Further lower engagement: 10+ upvotes
  - Include competitor mentions only (no primary keywords)
  - Fetch another 100 results

New result: 38 total candidates ⚠️

Decision: Proceed but flag as "moderate confidence"
```

**Step 4: Safety Net**
```
Result from Step 3: Only 8 candidates

Actions:
  - Minimal engagement: 5+ upvotes
  - Any keyword or competitor mention
  - Fetch another 100 results

New result: 14 total candidates 🚨

Decision: Proceed with user warning
Message: "Limited results found - consider broader search"
```

---

## Source-Specific Strategies

### Reddit
**Characteristics:** High volume, variable quality

**Default Strategy:**
- Initial fetch: 100 results
- Strict threshold: 30+ upvotes
- Relaxed threshold: 10+ upvotes
- Minimal threshold: 5+ upvotes
- Max total fetch: 300 results

**Rationale:**
- Reddit has lots of content, can afford to be picky
- Pagination is fast and cheap
- Better to fetch more than relax quality

**Typical Flow:**
- Tier 1: Usually gets 40+ candidates ✅
- Tier 2: Rarely needed
- Tier 3: Only for very niche topics

---

### Hacker News
**Characteristics:** Medium volume, high signal

**Default Strategy:**
- Initial fetch: 100 results
- Strict threshold: 10+ points
- Relaxed threshold: 3+ points
- Minimal threshold: 1+ point
- Max total fetch: 200 results

**Rationale:**
- HN has less total volume than Reddit
- But quality is generally higher
- Can relax filters earlier without quality loss

**Typical Flow:**
- Tier 1: Often gets 20-30 candidates
- Tier 2: Frequently needed, acceptable
- Tier 3: Rarely needed

---

### App Store Reviews
**Characteristics:** Very high volume, mixed quality

**Default Strategy:**
- Initial fetch: 100 reviews per app
- Strict threshold: 3-5 star reviews with 10+ helpful votes
- Relaxed threshold: All 2-5 star reviews with any helpful votes
- Minimal threshold: All reviews 2+ stars
- Max total fetch: 500 reviews per app

**Rationale:**
- App stores have massive volume
- Can be very strict and still get results
- Focus on high-signal reviews (helpful votes, verified purchases)

**Typical Flow:**
- Tier 1: Usually gets 60+ candidates ✅
- Tier 2: Rarely needed
- Tier 3: Almost never needed

**Special consideration:**
- Multi-app searches may need different strategy
- Distribute fetching across top 5 relevant apps
- 100 reviews × 5 apps = 500 total starting point

---

### Product Hunt
**Characteristics:** Low volume, pre-curated

**Default Strategy:**
- Initial fetch: 50-100 results (may be all that exist)
- Strict threshold: 20+ upvotes
- Relaxed threshold: 5+ upvotes
- Minimal threshold: Any upvotes
- Max total fetch: 150 results (might be everything)

**Rationale:**
- Product Hunt has limited total content
- Already curated by the platform
- Can relax filters more aggressively
- Quality is generally high regardless

**Typical Flow:**
- Tier 1: Often gets only 10-15 candidates
- Tier 2: Almost always needed, that's fine
- Tier 3: Frequently needed, acceptable

---

## Smart Relaxation Order

### What to Relax First (Priority Order)

**1. Engagement Threshold** ⭐ (Safest)
- Start: 50 upvotes → Relax to: 20 → 10 → 5
- Still filters noise effectively
- Catches hidden gems (good posts with low visibility)
- Low risk of quality degradation

**2. Keyword Strictness** ⭐ (Moderate Risk)
- Start: Exact match → Relax to: Fuzzy match → Synonyms → Conceptual match
- Start: Must match primary keywords → Relax to: Can match secondary keywords
- Start: Must match → Relax to: Nice to match
- Moderate risk of off-topic content

**3. Source Quality Filters** (Higher Risk)
- Start: Top-tier subreddits only → Relax to: Include mid-tier → Include all (except spam)
- Start: Verified reviews only → Relax to: All reviews
- Higher risk of lower quality content entering

**4. Spam Pattern Filters** ⚠️ (Use with Extreme Caution)
- Keep most spam filters active always
- Only relax specific patterns with high false-positive rates
- Last resort only
- Never relax obvious spam (referral codes, bots, duplicate posts)

### What NEVER to Relax

**Absolute Rules (Never Compromise):**
- ❌ Referral code detection (always filter)
- ❌ Bot detection (always filter)
- ❌ Duplicate/identical content (always filter)
- ❌ Known spam domains (always filter)
- ❌ Completely off-topic content (even if high engagement)

**Why Never Relax These:**
- Spam destroys user trust
- Better to show 5 good results than 20 with spam mixed in
- Subsequent pipeline stages can't fix spam, only catch it
- User experience degradation is permanent

---

## Quality Guarantees Per Stage

### Minimum Candidate Targets

**Stage 1: Pattern Matching**
- **Target:** 40-60 candidates
- **Acceptable Minimum:** 20 candidates
- **Abort Threshold:** <10 candidates
- **Action if below abort:** Warn user, return what you have

**Stage 2: Embedding Filter**
- **Input Target:** 40-60 from Stage 1
- **Output Target:** 100-150 candidates after similarity filtering
- **Acceptable Minimum:** 30 candidates
- **Abort Threshold:** <15 candidates
- **Action if below abort:** Skip to Stage 3 with warning

**Stage 3: LLM Scoring**
- **Input Target:** 100-150 from Stage 2
- **Output Target:** 40-60 candidates after scoring
- **Acceptable Minimum:** 20 candidates
- **Abort Threshold:** <10 candidates
- **Action if below abort:** Process all and proceed to Stage 4

**Stage 4: GPT-4 Final Ranking**
- **Input Target:** 40-60 from Stage 3
- **Output Target:** 20 final results
- **Acceptable Minimum:** 10 final results
- **Abort Threshold:** <5 results
- **Action if below abort:** Return all candidates with disclaimer

---

## User Experience & Communication

### Transparent Feedback

**Scenario A: Normal Flow (Optimal)**
```
🔍 Searching "project management tools" on Reddit...
✓ Found 247 raw results
✓ Filtered to 58 high-quality candidates
✓ Analyzing relevance...
✓ Showing top 20 results

User sees: Confident results, no warnings
```

**Scenario B: Needed More Results (Acceptable)**
```
🔍 Searching "project management tools" on Reddit...
✓ Found 87 raw results
⚠ Only 18 high-quality candidates found
↻ Fetching more results...
✓ Found 156 additional results
✓ Filtered to 45 high-quality candidates
✓ Analyzing relevance...
✓ Showing top 20 results

User sees: Results with note "Expanded search to include more sources"
```

**Scenario C: Sparse Results (Warning)**
```
🔍 Searching "very niche obscure tool" on Reddit...
✓ Found 23 raw results
⚠ Only 7 met quality criteria
⚠ Limited results found - showing all 7
💡 Suggestion: Try broader keywords or additional sources

User sees:
- Results with clear warning
- Suggestion to improve search
- Understanding that this is a niche query
```

**Scenario D: Very Sparse (Critical)**
```
🔍 Searching "ultra-niche topic" on Hacker News...
✓ Found 12 raw results
⚠ Only 2 met quality criteria
🚨 Very limited results found
💡 Suggestions:
   - Try broader keywords
   - Add more sources (Reddit, Product Hunt)
   - Remove strict filters

User sees:
- Clear expectation management
- Actionable suggestions
- Option to refine search
```

---

## Adaptive Learning System

### Per-Project Memory

**Track Historical Performance:**
```
Project X - "AI tools for developers"

Historical data:
├─ Reddit:
│   └─ Typical yield: 55 candidates (strict filters work well) ✓
├─ Hacker News:
│   └─ Typical yield: 12 candidates (needs relaxed filters) ⚠
└─ App Store:
    └─ Typical yield: 85 candidates (strict filters work well) ✓

Next search for Project X:
→ Start Reddit with strict filters (usually works)
→ Start HN with relaxed filters (learned from history)
→ Start App Store with strict filters (usually works)
```

**Auto-Tuning Logic:**
```
If Project X searches consistently yield < 30 candidates:
  → Adjust default thresholds lower
  → Start with Tier 2 relaxation instead of Tier 1
  → Fetch larger initial batches

If Project X searches consistently yield > 100 candidates:
  → Adjust default thresholds higher
  → Can be more selective
  → Reduce initial batch size
```

**Benefits:**
- Faster results (skip tiers that historically don't work)
- Better user experience (fewer "fetching more" delays)
- Cost optimization (don't over-fetch when not needed)
- Quality maintenance (use learned optimal thresholds)

---

## Fallback Decision Tree

### Complete Flow Diagram

```
┌─────────────────────────────────────┐
│   Scrape Initial 100 Results        │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   Apply Tier 1 Filters (Strict)    │
└──────────────┬──────────────────────┘
               │
               ▼
         Have 40+ candidates?
               │
       ┌───────┴───────┐
       │               │
      Yes              No
       │               │
       ▼               ▼
   ┌────────┐   Have 20-39 candidates?
   │Stage 2 │         │
   └────────┘   ┌─────┴─────┐
                │           │
               Yes          No
                │           │
                ▼           ▼
         ┌────────────┐  Have 10-19 candidates?
         │Fetch +50   │    │
         │results     │  ┌─┴─┐
         └─────┬──────┘  │   │
               │        Yes  No
               ▼         │   │
         ┌────────┐      ▼   ▼
         │Stage 2 │  ┌──────────────┐  ┌──────────────┐
         └────────┘  │Fetch +100    │  │Fetch +100    │
                     │Tier 2 filters│  │Tier 3 filters│
                     └──────┬───────┘  └──────┬───────┘
                            │                 │
                            ▼                 ▼
                      Have 30+ total?   Have 10+ total?
                            │                 │
                      ┌─────┴─────┐     ┌─────┴─────┐
                      │           │     │           │
                     Yes          No   Yes          No
                      │           │     │           │
                      ▼           ▼     ▼           ▼
                  ┌────────┐  ┌──────────┐  ┌──────────────┐
                  │Stage 2 │  │Continue  │  │Return what   │
                  │        │  │fetching  │  │you have +    │
                  │with ⚠ │  │with ⚠⚠  │  │warning 🚨    │
                  └────────┘  └──────────┘  └──────────────┘
```

---

## Cost & Performance Implications

### Pagination Impact on Speed

**Scraping Time:**
- Initial 100 results: ~2 seconds
- Additional 100 results: ~2 seconds per batch
- Maximum (500 results): ~10 seconds total

**Trade-offs:**
```
Fast search (no pagination):
  ├─ Speed: 2 seconds
  ├─ Risk: May have insufficient candidates
  └─ User experience: Fast but potentially sparse results

Thorough search (with pagination):
  ├─ Speed: 6-10 seconds
  ├─ Benefit: Better quality, more candidates
  └─ User experience: Slower but reliable results
```

**Recommendation:**
- Start fast (100 results)
- Fetch more only if needed
- User sees progress indicator if fetching more
- Balance speed vs completeness dynamically

### When to Stop Fetching

**Hard Limits (Safety Bounds):**

**Per-Source Limits:**
- Max 500 total raw results per source
- Max 3 pagination rounds
- Max 10 seconds scraping time per source

**Overall Search Limits:**
- Max 30 seconds total search time (across all sources)
- Max 2000 total raw results (across all sources)
- Max 200 candidates passed to Stage 2

**Rationale:**
- Prevent infinite fetching loops
- Maintain reasonable response times
- Control costs (scraping + processing)
- Set user expectations (searches complete in reasonable time)

**Actions When Hitting Limits:**
```
If max results reached:
  └─ Process what you have
  └─ No warning needed (you got plenty of data)

If max time reached:
  └─ Process what you have so far
  └─ Warn user: "Search timed out, showing partial results"
  └─ Option: "Continue searching" button

If max pagination rounds reached:
  └─ Process what you have
  └─ Warn user: "Limited results available for this query"
  └─ Suggest broader keywords or different sources
```

---

## Recommended Default Thresholds

### Reddit Defaults

**Tier 1 (Strict):**
- Engagement: 30+ upvotes
- Comments: 5+ comments
- Subreddit: Top-tier only
- Keyword: Exact primary match
- Time range: Last 90 days

**Tier 2 (Relaxed):**
- Engagement: 10+ upvotes
- Comments: 2+ comments
- Subreddit: Top & mid-tier
- Keyword: Primary or secondary match
- Time range: Last 180 days

**Tier 3 (Minimal):**
- Engagement: 5+ upvotes
- Comments: Any
- Subreddit: All except spam
- Keyword: Any match or competitor mention
- Time range: Last 365 days

---

### Hacker News Defaults

**Tier 1 (Strict):**
- Points: 10+ points
- Comments: 3+ comments
- Keyword: Exact primary match
- Time range: Last 180 days

**Tier 2 (Relaxed):**
- Points: 3+ points
- Comments: 1+ comments
- Keyword: Primary or secondary match
- Time range: Last 365 days

**Tier 3 (Minimal):**
- Points: 1+ point
- Comments: Any
- Keyword: Any match or competitor mention
- Time range: Last 2 years

---

### App Store Defaults

**Tier 1 (Strict):**
- Rating: 3-5 stars
- Helpful votes: 10+
- Verified purchase: Yes
- Review length: 50+ characters
- Time range: Last 90 days

**Tier 2 (Relaxed):**
- Rating: 2-5 stars
- Helpful votes: 3+
- Verified purchase: Yes or No
- Review length: 20+ characters
- Time range: Last 180 days

**Tier 3 (Minimal):**
- Rating: 2+ stars
- Helpful votes: Any
- Verified purchase: Any
- Review length: 10+ characters
- Time range: Last 365 days

---

### Product Hunt Defaults

**Tier 1 (Strict):**
- Upvotes: 20+
- Comments: 5+
- Keyword: Exact primary match

**Tier 2 (Relaxed):**
- Upvotes: 5+
- Comments: 1+
- Keyword: Primary or secondary match

**Tier 3 (Minimal):**
- Upvotes: Any
- Comments: Any
- Keyword: Any match or competitor mention

---

## Implementation Checklist

### Phase 1: Basic Pagination
- [ ] Implement initial 100-result fetch
- [ ] Add quality check after Stage 1
- [ ] Implement "fetch more" logic if <40 candidates
- [ ] Test with known queries (both high and low volume)

### Phase 2: Progressive Relaxation
- [ ] Define Tier 1, 2, 3 threshold levels per source
- [ ] Implement threshold switching logic
- [ ] Add candidate count tracking
- [ ] Test relaxation progression

### Phase 3: User Communication
- [ ] Add progress indicators ("Fetching more results...")
- [ ] Add warning messages for sparse results
- [ ] Add suggestions for improving search
- [ ] Test all communication scenarios

### Phase 4: Adaptive Learning
- [ ] Track historical yield per project/source
- [ ] Store learned optimal thresholds
- [ ] Implement auto-tuning logic
- [ ] Test learning over multiple searches

### Phase 5: Limits & Safety
- [ ] Implement hard limits (max results, max time)
- [ ] Add timeout handling
- [ ] Add error recovery
- [ ] Test edge cases (no results, timeout, errors)

---

## Success Metrics

### Pipeline Health Metrics

**Funnel Conversion:**
- % of searches requiring pagination
- % reaching Tier 2 relaxation
- % reaching Tier 3 relaxation
- % hitting abort thresholds

**Quality Metrics:**
- Average candidates passing Stage 1
- Stage 1 retention rate
- False positive rate per tier
- User satisfaction with results

**Performance Metrics:**
- Average scraping time
- Average total search time
- Cache hit rate (for repeat searches)
- API cost per search

**Target Benchmarks:**
- 70%+ of searches succeed with Tier 1 only
- 20% require Tier 2 pagination
- <10% require Tier 3 relaxation
- <5% hit abort thresholds

---

## Summary

### The Strategy in One Sentence

**Start strict, fetch more before relaxing, progressively open filters only when needed, never compromise on spam, and communicate clearly with users.**

### Key Principles

1. **Quality First:** Better to fetch more than to relax quality
2. **Pagination Before Relaxation:** Fetching is cheap, bad results are expensive
3. **Progressive Relaxation:** Gradual steps, not all-or-nothing
4. **Source-Specific:** Each source has different characteristics
5. **Transparent Communication:** Tell users when results are limited
6. **Adaptive Learning:** Remember what works per project
7. **Hard Limits:** Prevent infinite loops and runaway costs
8. **Never Compromise:** Some filters (spam) always stay strict

### When to Use Each Tier

**Tier 1:** Default starting point (strict, high quality)
**Tier 2:** Not enough results from Tier 1 (fetch more, slightly relax)
**Tier 3:** Still not enough from Tier 2 (minimal filters, process what you have)
**Tier 4:** Absolute last resort (accept sparse results, warn user)

---

## Next Steps

1. **Implement basic pagination first** (fetch more before relaxing)
2. **Add tier thresholds per source** (source-specific strategies)
3. **Build user communication** (progress indicators, warnings)
4. **Test with real queries** (both high volume and niche)
5. **Monitor metrics** (track funnel conversion, quality)
6. **Tune thresholds** (adjust based on real data)
7. **Add adaptive learning** (remember what works)

**Goal:** Never show users "no results" when quality results exist, but never compromise on spam filtering.
