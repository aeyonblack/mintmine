# Mintmine Relevance Engine Architecture
**Solving the Noise Problem: From Keyword Matching to Intelligent Context-Aware Filtering**

---

## The Core Problem

**Current State:**
- Keyword matching surfaces 500-2000 results per search
- Many results are tangentially related or completely irrelevant
- High noise-to-signal ratio frustrates users
- No understanding of project context, competitive landscape, or user intent

**Root Causes:**
1. **Lack of context**: Keywords alone don't capture what the project is about
2. **No competitive intelligence**: Missing opportunities to learn from competitor discussions
3. **Intent blindness**: Can't distinguish "looking for a solution" from "casual mention"
4. **Quality variance**: High-engagement posts mixed with spam and low-value content

**Goal:**
Transform raw scraped results into a curated feed of highly relevant, actionable insights that users actually care about.

---

## Strategic Design Principles

### 1. The Funnel Approach
**Start broad, get progressively selective**

Rather than trying to be perfect upfront, use a multi-stage funnel that:
- Casts a wide net initially (avoid missing anything important)
- Progressively applies more sophisticated (and expensive) filters
- Only uses costly AI at the final stages with small candidate sets

**Why this works:**
- Cheap filters eliminate obvious noise quickly
- Expensive filters only run on pre-vetted candidates
- Total cost stays low while quality stays high
- Fast rejection of bad results, slow careful evaluation of good ones

### 2. Cost-Quality Gradient
**Match the tool to the task**

Different filtering tasks require different levels of intelligence:
- **Spam detection**: Simple pattern matching (free)
- **Topic relevance**: Embedding similarity (cheap, one-time model download)
- **Intent classification**: Fast LLM (Claude Haiku, ~$0.01 per 100 items)
- **Strategic ranking**: Premium LLM (GPT-4, ~$0.05 per batch)

**Key insight:** Don't use a $0.05 solution for a $0.00 problem.

### 3. Context is King
**Project metadata drives everything**

The richness of project context directly impacts filtering quality:
- Website URL → Extract positioning, value prop, target audience
- Competitor URLs → Understand the landscape, identify differentiators
- User-provided description → Capture nuances that URLs might miss

**Context enables:**
- Semantic similarity scoring (is this discussion related to our space?)
- Competitive intelligence (are users comparing us to competitors?)
- Intent detection (is this our target audience expressing pain we solve?)

---

## The Four-Stage Pipeline

### Stage 1: Keyword Pre-Filter
**Goal:** Eliminate obvious mismatches
**Method:** Deterministic rules, pattern matching, engagement thresholds
**Cost:** $0
**Time:** ~1ms per item
**Retention:** 40-60% of raw results

**What it does:**
- Checks for keyword presence (both project keywords and competitor names)
- Enforces minimum engagement thresholds (upvotes, comments, ratings)
- Filters out known spam patterns (referral codes, promotional content)
- Boosts high-intent signals ("looking for", "need help", "alternative to")
- Blacklists problematic sources (known spam subreddits)

**Why it's first:**
- Free and instant
- Catches obvious noise
- No API calls or model inference needed
- Can process 1000s of items in milliseconds

**Example decisions:**
- ✅ Keep: Reddit post with 50+ upvotes mentioning your keyword
- ❌ Reject: Post with 2 upvotes, no engagement, contains "referral code"
- ✅ Keep: App review mentioning competitor + your category
- ❌ Reject: Subreddit in your excluded list (known for spam)

---

### Stage 2: Embedding Filter
**Goal:** Semantic relevance scoring
**Method:** Local embedding model (sentence-transformers)
**Cost:** $0 (one-time 80MB model download, then free forever)
**Time:** ~100ms for 100 items
**Retention:** 30-50% of Stage 1 results

**What it does:**
- Converts project description into a vector embedding (cached)
- Converts competitor descriptions into embeddings (cached)
- Converts each result into an embedding
- Calculates cosine similarity between result and project/competitors
- Keeps results above similarity threshold (e.g., 0.3)

**Why it's second:**
- Semantic understanding without API costs
- Catches conceptually related content that keyword matching misses
- Fast batch processing (encode 100 items in ~100ms)
- One-time model download, infinite free usage

**What it catches:**
- Posts discussing the same problem space without exact keyword matches
- Reviews mentioning use cases similar to your project
- Discussions comparing solutions in your category
- Pain points your project is positioned to solve

**Example:**
- Your project: "Simple project management for small teams"
- Embedding matches: "Our team of 5 needs lightweight task tracking"
- Even if it doesn't say "project management", the semantic similarity is high

---

### Stage 3: Local LLM Scoring
**Goal:** Intent classification and relevance scoring
**Method:** Claude Haiku (batch processing)
**Cost:** ~$0.01 per 100 items
**Time:** ~2 seconds per batch
**Retention:** Top 40-60 items

**What it does:**
- Evaluates each item on three dimensions:
  - **Intent Score**: Is the user looking for a solution? (0-100)
  - **Relevance Score**: How relevant to the project? (0-100)
  - **Quality Score**: Is this substantive or noise? (0-100)
- Processes in batches of 50-100 for efficiency
- Provides reasoning for each score

**Why it's third:**
- Need real language understanding for intent detection
- Cheap enough to use on 100-200 items
- Fast enough for near-real-time results
- Catches nuances that embeddings miss

**What it evaluates:**
- **High intent**: "We're actively searching for an alternative to [competitor]"
- **Medium intent**: "Has anyone tried [category] tools for [use case]?"
- **Low intent**: "I've heard of [tool] but never used it"
- **Relevance**: How well does this align with project positioning?
- **Quality**: Is this a thoughtful discussion or throwaway comment?

**Key advantage:**
- Understands context beyond keyword matching
- Differentiates between "user seeking solution" vs "casual mention"
- Batch processing keeps costs low (~$0.01 for 100 items)

---

### Stage 4: GPT-4 Final Ranking
**Goal:** Deep strategic analysis and ranking
**Method:** GPT-4 (latest reasoning model)
**Cost:** ~$0.05 per batch of 60
**Time:** ~3-5 seconds
**Output:** Top 20 results

**What it does:**
- Deep analysis of competitive mentions (how are competitors positioned?)
- Strategic value assessment (does this reveal opportunities?)
- Uniqueness scoring (does this provide insights others don't?)
- Comprehensive ranking with detailed reasoning
- Extracts action items and key insights

**Why it's last:**
- Most expensive, so only use on high-quality candidates
- Best reasoning capabilities for nuanced decisions
- Can handle complex competitive analysis
- Provides strategic insights, not just filtering

**What it provides:**
- **Ranked results**: Top 20 items ordered by strategic value
- **Key insights**: "User switching from Asana due to complexity"
- **Action items**: "Emphasize simplicity in messaging vs Asana"
- **Competitive intelligence**: "Asana users complain about pricing"
- **Overall synthesis**: Common pain points, opportunities, patterns

**When it shines:**
- Comparing mentions of multiple competitors
- Understanding nuanced user needs
- Identifying strategic opportunities
- Prioritizing insights for product/marketing decisions

---

## The Full Funnel in Action

### Example: User searches "project management tools"

**Input:** 1,200 raw scraped results across Reddit, HN, app stores

**Stage 1: Keyword Pre-Filter**
- Check for keywords: "project management", competitor names
- Require minimum engagement (10+ upvotes for Reddit)
- Filter spam patterns
- Boost high-intent phrases
- **Output:** 480 candidates (40% retention)

**Stage 2: Embedding Filter**
- Compute semantic similarity to project description
- Check similarity to competitor descriptions
- Keep items above 0.3 similarity threshold
- **Output:** 168 candidates (35% retention from Stage 1)

**Stage 3: Local LLM Scoring**
- Batch evaluate 168 items (4 batches of ~42)
- Score intent, relevance, quality
- Keep items with intent ≥60 OR relevance ≥70
- **Cost:** ~$0.012
- **Output:** 58 finalists

**Stage 4: GPT-4 Final Ranking**
- Deep analysis of 58 finalists
- Rank by strategic value
- Extract competitive insights
- **Cost:** ~$0.05
- **Output:** Top 20 results with insights

**Final Metrics:**
- Input: 1,200 items
- Output: 20 highly relevant results
- Retention: 1.7% (but 20 high-quality beats 1,200 noisy)
- Cost: ~$0.062 per search
- Time: ~8 seconds total

---

## Leveraging Project Context

### What We Extract from User Input

**From Website URL:**
- Product description and value proposition
- Target audience and use cases
- Feature highlights
- Pricing information
- Marketing positioning

**From Competitor URLs:**
- Competitor names and variations ("Asana", "asana.com", "Asana app")
- Their positioning and messaging
- Their target audience
- Key features they promote
- How they differ from each other

**From User Description:**
- Nuances not obvious from website
- Specific focus areas
- Unique differentiators
- Strategic priorities

**From Tracked Keywords:**
- Core topics of interest
- Must-have vs nice-to-have themes
- Exclusion patterns (avoid false positives)
- Priority weighting

### How Context Flows Through Pipeline

**Stage 1:**
- Use competitor name variations for keyword matching
- Apply engagement thresholds based on project stage (early stage = lower threshold)

**Stage 2:**
- Project description embedding vs result embedding
- Competitor description embeddings vs result embedding
- Combined similarity score (weighted)

**Stage 3:**
- Provide LLM with project positioning and competitors
- Ask: "Is this relevant given our positioning?"
- Ask: "Does this mention competitors in a way that matters?"

**Stage 4:**
- Full competitive landscape context
- Ask: "What strategic insights does this reveal?"
- Ask: "How does this compare to what competitors' users are saying?"

---

## Data Signals to Extract and Store

### Engagement Signals
- **Volume**: Upvotes, likes, reactions
- **Discussion**: Comment count, reply depth
- **Rating**: Star ratings for reviews
- **Velocity**: Engagement over time (trending?)
- **Normalized Score**: 0-100 scale for cross-platform comparison

### Relevance Signals (Pipeline Outputs)
- **Keyword Match Score**: How many/which keywords matched
- **Embedding Similarity**: Semantic closeness to project
- **Competitor Similarity**: Closeness to competitor discussions
- **Intent Score**: How likely is user seeking a solution (0-100)
- **Relevance Score**: How relevant to project (0-100)
- **Quality Score**: How substantive (0-100)
- **Final Rank Score**: GPT-4's strategic assessment (0-100)

### Categorical Classifications
- **User Persona**: Developer, founder, PM, designer, marketer, etc.
- **Experience Level**: Beginner, intermediate, expert
- **Sentiment**: Positive, neutral, negative
- **Intent Type**: High-intent, medium-intent, low-intent
- **Discussion Type**: Pain point, feature request, comparison, praise

### Competitive Intelligence
- **Competitors Mentioned**: List of which competitors are discussed
- **Comparison Type**: "Switching from", "comparing", "alternative to"
- **Competitor Sentiment**: Positive or negative mention
- **Switching Reasons**: Why users are leaving competitors

### Thematic Extraction
- **Pain Points**: Specific problems mentioned
- **Feature Requests**: Desired capabilities
- **Use Cases**: How users want to use products
- **Job-to-be-Done**: What users are trying to accomplish

### Strategic Insights (GPT-4 Generated)
- **Key Insights**: "User switching from Asana due to complexity"
- **Action Items**: "Emphasize simplicity in messaging"
- **Opportunity Tags**: "pricing_sensitive", "small_team", "mobile_first"
- **Competitive Gaps**: What competitors aren't doing well

---

## Quality Assurance & Evaluation

### Metrics to Track

**Precision Metrics:**
- **Precision@10**: Of top 10 results, how many are truly relevant?
- **Precision@20**: Of top 20 results, how many are truly relevant?
- **False Positive Rate**: How many irrelevant items make it through?

**Funnel Metrics:**
- **Stage 1 Retention**: What % pass keyword filter?
- **Stage 2 Retention**: What % pass embedding filter?
- **Stage 3 Retention**: What % pass LLM scoring?
- **Overall Retention**: Input to output ratio

**Cost Metrics:**
- **Cost per Search**: Total pipeline cost
- **Cost per Relevant Result**: Total cost / relevant results found
- **Stage Breakdown**: Which stages consume most budget?

**Performance Metrics:**
- **Total Latency**: End-to-end pipeline time
- **Stage Latency**: Time spent in each stage
- **Throughput**: Items processed per second

**Quality Metrics:**
- **User Satisfaction**: Thumbs up/down on results
- **Engagement**: Do users click/save/act on results?
- **Drift Detection**: Is relevance degrading over time?

### Human Feedback Loop

**Explicit Feedback:**
- Thumbs up/down on individual results
- "Why is this irrelevant?" dropdown (helps identify patterns)
- Save/bookmark actions (implicit positive signal)
- Ignore/dismiss actions (implicit negative signal)

**Usage Patterns:**
- Click-through rate on results
- Time spent reading result
- Share/export actions
- Repeat searches (couldn't find what they needed?)

**Feedback Integration:**
- Track precision over time per project
- Identify false positive patterns
- Suggest filter improvements
- Retrain embedding weights (future enhancement)

### Detecting and Fixing False Positives

**Pattern Analysis:**
When multiple high-scoring results get marked irrelevant:
- Extract common keywords from false positives
- Identify problematic sources (subreddits, domains)
- Check for ambiguous competitor names
- Look for spam patterns we missed

**Auto-Suggest Improvements:**
- "Consider excluding keyword: [X]" (appears in many false positives)
- "Consider excluding subreddit: [Y]" (low relevance rate)
- "Competitor name '[Z]' may be ambiguous" (high false positive rate)

**Adaptive Filtering:**
- Adjust embedding similarity thresholds per project
- Add project-specific exclusion patterns
- Tune intent/relevance score cutoffs based on feedback
- Build project-specific spam filters

---

## Handling Edge Cases

### 1. Ambiguous Keywords

**Problem:**
- "Python" = programming language OR snake
- "Swift" = programming language OR Taylor Swift OR fast movement
- "Zoom" = video call OR camera action

**Solution Approaches:**

**Context Window Analysis:**
- Look at words surrounding the keyword
- Check for disambiguating terms ("python code" vs "python snake")
- Require co-occurrence with domain-specific terms

**Project Context Grounding:**
- If project is a dev tool, "Python" likely means programming
- If project keywords include "programming", boost that interpretation
- Use embedding similarity to disambiguate (context matters)

**Competitor Cross-Reference:**
- If competitors are dev tools, assume "Python" means programming
- If result mentions competitor + Python, likely programming context

### 2. Drifting Intent

**Problem:**
- User's interests evolve over time
- Initial keywords become less relevant
- New themes emerge that weren't in original keywords

**Detection Strategy:**
- Track which themes get marked relevant over time
- Compare theme relevance rates: early searches vs recent searches
- Identify themes with increasing relevance (emerging interests)
- Identify themes with decreasing relevance (no longer relevant)

**Auto-Suggestion System:**
- "Theme [X] is increasingly relevant - add to keywords?"
- "Theme [Y] relevance dropping - remove from keywords?"
- "New competitor [Z] appearing frequently - add to competitors?"

**Gradual Adaptation:**
- Don't auto-change project settings (user might disagree)
- Surface suggestions in UI for user approval
- Track acceptance rate to improve suggestions

### 3. Competitor Name Collisions

**Problem:**
- "Notion" the product vs "notion" the concept
- "Slack" the product vs "slack" meaning free time
- "Zoom" the product vs "zoom" meaning fast

**Validation Strategy:**

**Product Indicator Proximity:**
- Check for product-related words near the mention
- "Using Notion" (likely product) vs "had a notion that" (concept)
- "Slack notification" (product) vs "give me some slack" (idiom)

**URL Pattern Detection:**
- Presence of .com, .io, .app near the name
- Links to competitor website
- Domain mentions

**Contextual Disambiguation:**
- "Tried Notion for project management" = product
- "The notion that tools should be simple" = concept
- Reject matches with idiomatic usage patterns

**Explicit Competitor Context:**
- Store common false-positive phrases per competitor
- "Had a notion" → exclude for Notion product
- "Cut some slack" → exclude for Slack product
- "Zoom in" → exclude for Zoom product

### 4. Multi-Product Reviews (App Stores)

**Problem:**
- User searches "project management"
- Which app's reviews do we show?
- How do we aggregate across products?

**Strategy:**

**Product Discovery Phase:**
- First, identify top 5-10 products matching the category
- Use app store native search/category APIs
- Rank by relevance, ratings, review volume

**Review Collection Phase:**
- Pull reviews from each identified product
- Tag each review with product_id and product_name
- Allow filtering by specific products in UI

**Aggregation Strategy:**
- Show reviews from all products in unified stream
- Tag each review with product badge
- Allow grouping by product in charts
- Cross-product theme analysis (common pain points across all PM tools)

**Filtering Options:**
- Filter by specific products (only Asana reviews)
- Filter by rating across products (1-star reviews from any PM tool)
- Filter by theme (pricing complaints across all products)

### 5. Low-Engagement High-Quality Content

**Problem:**
- Excellent discussion with 2 upvotes (new post, niche subreddit)
- High-quality app review with no "helpful" votes yet
- Recent HN post that hasn't gained traction yet

**Solution:**

**Time-Aware Thresholds:**
- Lower engagement threshold for very recent content (<24hrs)
- Allow time for content to accumulate engagement
- Re-scan recent content after 48hrs to catch breakout posts

**Quality over Quantity:**
- In Stage 3 LLM scoring, don't penalize low engagement heavily
- If quality_score is high (90+), keep even with low engagement
- Final ranking can boost hidden gems

**Subreddit-Specific Thresholds:**
- Small niche communities have lower engagement overall
- Adjust minimum threshold based on subreddit size
- 10 upvotes in r/SaaS (50k members) vs r/NicheTool (500 members)

### 6. Spam Evolution

**Problem:**
- Spammers adapt to filters
- New spam patterns emerge
- Sophisticated spam looks like real content

**Ongoing Defense:**

**Pattern Library:**
- Maintain and update spam pattern database
- Crowdsource patterns from user reports
- Share patterns across all users (privacy-safe)

**Anomaly Detection:**
- Sudden influx of similar results = potential spam campaign
- Flag for manual review before surfacing

**User Reports:**
- "Report as spam" button on results
- Build spam classifier from reported items
- Block similar items automatically

**LLM Spam Detection:**
- Stage 3 scoring can identify promotional language
- "This feels like marketing" = low quality score
- Referral links, affiliate mentions, self-promotion patterns

---

## Cost Optimization Strategies

### Current Cost Target: <$0.10 per search

**Breakdown:**
- Stage 1: $0.00 (free keyword filtering)
- Stage 2: $0.00 (local embeddings, one-time download)
- Stage 3: ~$0.01-0.02 (Claude Haiku, 100-200 items)
- Stage 4: ~$0.05 (GPT-4, final 60 items)
- **Total: ~$0.06-0.07 per search**

### Optimization Levers

**1. Aggressive Caching**
- Cache project description embeddings (compute once, use forever)
- Cache competitor embeddings
- Cache processed results by content hash (reuse if seen before)
- Cache GPT-4 rankings for identical candidate sets

**Expected Savings:** 40-50% on repeat searches

**2. Batch Processing**
- Process 50-100 items per LLM call (more efficient token usage)
- Group similar items together for better context
- Reduce API overhead

**Expected Savings:** 30-40% vs individual calls

**3. Threshold Tuning**
- Adjust Stage 2 embedding threshold (higher = fewer Stage 3 items)
- Adjust Stage 3 score cutoffs (only send best to Stage 4)
- Find sweet spot between cost and quality

**Expected Savings:** 20-30% with minimal quality loss

**4. Conditional Stage 4**
- Only use GPT-4 when needed (user explicitly wants deep analysis)
- Offer "Quick results" (skip Stage 4) vs "Deep analysis" (full pipeline)
- Make Stage 4 optional for high-volume users

**Expected Savings:** 70-80% for users who don't need deep insights

**5. Model Selection**
- Use cheapest model that meets quality bar per stage
- Claude Haiku for Stage 3 (not Opus)
- Consider local models for Stage 3 if quality acceptable

**Expected Savings:** 50-80% on Stage 3 costs

### Cost Monitoring & Alerting

**Track per-project spending:**
- Daily/weekly/monthly cost trends
- Alert if cost spikes unexpectedly
- Budget caps per project

**Identify cost outliers:**
- Which projects consume most budget?
- Which searches are most expensive?
- Optimize for common cases, special-case outliers

**A/B testing economics:**
- Test cheaper pipeline variations
- Measure quality impact
- Roll out cost savings that don't hurt quality

---

## Implementation Roadmap

### Phase 1: Foundation (Week 1-2)
**Build the infrastructure**

**Deliverables:**
- Project context extraction from URLs
- Competitor name variation generation
- Basic data model for storing enriched results
- Metrics collection framework

**Goal:** Can extract project context and store it properly

### Phase 2: Stages 1-2 (Week 3)
**Free filtering gets us 80% of the way**

**Deliverables:**
- Keyword pre-filter implementation
- Local embedding model integration
- Embedding similarity scoring
- Stage 1-2 funnel metrics

**Goal:** Reduce 1,000 raw results to ~100-150 candidates for free

### Phase 3: Stage 3 Integration (Week 4)
**Add cheap AI scoring**

**Deliverables:**
- Claude Haiku batch processing
- Intent/relevance/quality scoring
- Cost tracking per search
- Score threshold tuning UI

**Goal:** Further reduce to 40-60 finalists at ~$0.01 cost

### Phase 4: Stage 4 Integration (Week 5)
**Add premium ranking**

**Deliverables:**
- GPT-4 final ranking
- Strategic insights extraction
- Competitive intelligence synthesis
- Full pipeline orchestration

**Goal:** Deliver top 20 highly relevant results with insights

### Phase 5: Feedback Loop (Week 6)
**Learn and improve**

**Deliverables:**
- User feedback collection (thumbs up/down)
- Precision@10 and Precision@20 calculation
- False positive pattern detection
- Auto-suggestion system for filter improvements

**Goal:** Continuous quality improvement based on user feedback

### Phase 6: Edge Cases & Polish (Week 7-8)
**Handle the tricky stuff**

**Deliverables:**
- Ambiguous keyword disambiguation
- Competitor name collision handling
- Intent drift detection
- Spam pattern evolution defense
- Low-engagement quality content handling

**Goal:** Robust pipeline that handles real-world messiness

### Phase 7: Optimization (Week 9-10)
**Reduce costs, improve speed**

**Deliverables:**
- Aggressive caching implementation
- Batch size optimization
- Threshold tuning based on data
- Optional Stage 4 (user choice)
- Cost monitoring dashboard

**Goal:** <$0.05 per search average with maintained quality

---

## Success Criteria

### Quality Metrics (Target)
- **Precision@10**: ≥90% (9 out of 10 top results are relevant)
- **Precision@20**: ≥85% (17 out of 20 results are relevant)
- **User Satisfaction**: ≥80% positive feedback
- **False Positive Rate**: <10%

### Performance Metrics (Target)
- **Total Latency**: <10 seconds (acceptable for deep analysis)
- **Stage 1**: <100ms
- **Stage 2**: <200ms
- **Stage 3**: <3 seconds
- **Stage 4**: <5 seconds

### Cost Metrics (Target)
- **Cost per Search**: <$0.10
- **Cost per Relevant Result**: <$0.01
- **Monthly Budget**: Predictable and scalable

### User Experience Metrics (Target)
- **Engagement**: ≥60% of results clicked/saved
- **Repeat Usage**: ≥70% run multiple searches
- **Referrals**: Users recommend to others
- **Retention**: ≥80% return within 7 days

---

## Key Architectural Decisions Summary

### 1. Four-Stage Funnel
**Why:** Optimize for cost while maintaining quality. Use cheap filters first, expensive AI last.

### 2. Local Embeddings (Stage 2)
**Why:** Semantic understanding at zero ongoing cost. One-time download, infinite usage.

### 3. Claude Haiku for Bulk (Stage 3)
**Why:** Good enough quality at 1/10th the cost of GPT-4. Perfect for filtering.

### 4. GPT-4 for Strategic Insights (Stage 4)
**Why:** Best reasoning for nuanced competitive analysis. Worth the cost for final 20 results.

### 5. Context-First Design
**Why:** Project and competitor context is the key differentiator from basic keyword search.

### 6. User Feedback Loop
**Why:** Can't improve what we don't measure. Feedback drives continuous improvement.

### 7. Graceful Degradation
**Why:** Stage 4 is optional. Users can choose speed (skip Stage 4) vs depth (full pipeline).

### 8. Cache Everything
**Why:** Project embeddings, competitor embeddings, processed results - reuse expensive computations.

---

## Competitive Advantage

**What makes this better than basic keyword search:**
1. **Context-aware**: Understands project positioning and competitive landscape
2. **Intent-focused**: Finds users actively seeking solutions, not casual mentions
3. **Quality-filtered**: Surfaces substantive discussions, filters noise
4. **Strategically ranked**: Prioritizes insights that drive product/marketing decisions
5. **Competitive intelligence**: Automatically tracks competitor sentiment and switching reasons

**What makes this better than using ChatGPT/Claude directly:**
1. **Structured data**: Charts, trends, aggregations - not just text summaries
2. **Source transparency**: See actual posts/reviews, not hallucinated summaries
3. **Real-time data**: Fresh discussions and reviews, not training cutoff
4. **Continuous tracking**: Monitor trends over time, not one-off queries
5. **Lower cost**: Targeted AI usage, not full conversation context

**What makes this scalable:**
1. **Funnel design**: Most items filtered cheaply, expensive AI only on finalists
2. **Local embeddings**: No API costs for semantic search
3. **Batch processing**: Efficient token usage
4. **Caching**: Reuse expensive computations
5. **Optional depth**: Users choose speed vs quality

---

## Next Steps

1. **Start with Phase 1-2** (foundation + free filtering)
2. **Instrument everything** (metrics from day one)
3. **Collect user feedback** (thumbs up/down minimum)
4. **Iterate on thresholds** (tune based on real data)
5. **Add AI stages incrementally** (3 then 4 as needed)
6. **Monitor costs closely** (set budgets, track per-project)
7. **Build feedback loop** (auto-suggest improvements)
8. **Handle edge cases** (as they emerge in real usage)

**The goal:** Transform noisy keyword search into intelligent, context-aware insight discovery at <$0.10 per search.

Let's build it! 🚀
