# Canvas Spec: Interactive Insight & Filtering Panel

This document defines the Canvas feature for MintMine Search. The Canvas is a right-side panel that visualizes results and provides **interactive, multi-select filters** that directly manipulate the search results list. It is designed to handle **100–500+ results** without overwhelming the user.

---

## 1) Core Goals

- **Convert volume into signal**: Summarize large result sets into meaningful, actionable insight.
- **Make filtering visual**: Every chart is an interactive control, not just a visualization.
- **Multi-select by default**: Filters are additive across charts and can stack without resetting.
- **Fast feedback loop**: Each interaction updates the results list instantly.
- **Clear state**: Active filters should always be visible and removable.

---

## 2) Canvas Layout

The Canvas uses four tabs to organize insights:

1. **Trends**
2. **Sources**
3. **Audience**
4. **Keywords**

Each tab contains a cohesive group of charts and metrics. All charts update based on current filters and selections.

---

## 3) Filtering Rules (Global Behavior)

- **Additive selection**: Clicking a data point adds it to the filter set.
- **Toggle off**: Clicking the same data point removes it from the filter set.
- **Multi-select across charts**: Filters from different charts stack (intersection).
- **Empty state handling**: If filters result in zero results, show a “Reset filters” CTA.
- **Clear visual state**: Selected items should be highlighted and reflected in a filter chip row.
- **No destructive filtering**: No chart should reset or overwrite filters from other charts.

---

## 4) Tab Specifications

### A) Trends Tab

**Purpose:** Identify momentum, recency, and emotional direction of discussions.

**Charts:**
1. **Trend Timeline (Line/Area Chart)**
   - **X-axis:** Date (daily/weekly buckets)
   - **Y-axis:** Result count
   - **Interaction:**
     - Drag-select a date range → filters results to that time window
     - Click a point → filters to that single day/week
   - **Filter effect:** `results.date in selected_range`

2. **Sentiment Bands (Stacked Area/Band Chart)**
   - **Bands:** Positive, Neutral, Negative
   - **Interaction:**
     - Click a band → filter results to that sentiment
     - Multi-select to compare combined sentiment
   - **Filter effect:** `results.sentiment in selected_sentiments`

3. **Momentum Widget (Top 3 spikes)**
   - A list of top growth periods or spike days
   - Clicking a spike applies that timeframe filter

---

### B) Sources Tab

**Purpose:** Attribute demand to platforms and categories; discover where signals are strongest.

**Charts:**
1. **Source Comparison (Bar Chart)**
   - **Bars:** Reddit, HN, App Store, Google Play, Product Hunt, etc.
   - **Interaction:**
     - Click a bar to filter to that source
     - Multi-select to compare multiple sources
   - **Filter effect:** `results.source in selected_sources`

2. **Subreddit Distribution (Horizontal Bar Chart)**
   - Only active if Reddit is included
   - **Interaction:**
     - Click subreddit names to filter
     - Multi-select supported
   - **Filter effect:** `results.subreddit in selected_subreddits`

3. **Comment Count Histogram**
   - Buckets: 0–2, 3–5, 6–10, 11–25, 26+
   - **Interaction:**
     - Click bar to filter results by comment count range
   - **Filter effect:** `results.comment_count between range`

4. **App Store Stars (Apple/Google)**
   - Stars distribution (1–5)
   - **Interaction:**
     - Click star rating to filter
   - **Filter effect:** `results.rating in selected_ratings`

5. **Competitor Mentions (Bar Chart)**
   - Aggregates tool names mentioned (Notion, Asana, etc.)
   - **Interaction:**
     - Click competitor → filters results mentioning it
   - **Filter effect:** `results.text contains competitor`

---

### C) Audience Tab

**Purpose:** Reveal which personas and user segments express the strongest pain.

**Charts:**
1. **Persona Cluster (Treemap or Bubble Chart)**
   - **Clusters:** Founders, PMs, Marketers, Developers, Freelancers, etc.
   - **Interaction:**
     - Click cluster → filters results to that persona
   - **Filter effect:** `results.persona in selected_personas`

2. **Experience Level Distribution (Stacked Bar)**
   - Beginner / Intermediate / Advanced
   - **Interaction:**
     - Click level → filter results
   - **Filter effect:** `results.experience in selected_levels`

3. **Role/Industry Cross (Grid Heatmap)**
   - Role by industry (e.g. Marketer x SaaS, Founder x E-comm)
   - **Interaction:**
     - Click cell → filters by both dimensions
   - **Filter effect:** `results.role = X AND results.industry = Y`

---

### D) Keywords Tab

**Purpose:** Understand demand themes and the most dominant language.

**Charts:**
1. **Keyword Gravity (Weighted Cloud or Bar)**
   - Weight = frequency + intent score
   - **Interaction:**
     - Click keyword → filters results to contain that term
   - **Filter effect:** `results.text contains keyword`

2. **Feature Requests (Top Clusters)**
   - Clusters from semantic grouping
   - **Interaction:**
     - Click a cluster → filters results to those feature mentions
   - **Filter effect:** `results.cluster in selected_clusters`

3. **Pain Point Themes (List + Count)**
   - Top 5–10 common pain phrases
   - **Interaction:**
     - Click a theme → filter by theme keywords
   - **Filter effect:** `results.text contains theme`

---

## 5) Results List Behavior

- The results list always reflects the **current filter stack**.
- When filters are active:
  - Results count updates dynamically
  - Filter chips appear above results with clear remove actions
- Clicking a result should highlight related points in charts (optional, phase 2).

---

## 6) State and Performance

- **Single source of truth**: Filters live in a central store/composable
- **Memoized aggregations**: Chart data should be computed from results + filters
- **Progressive loading**: If 500+ results, chart data should update incrementally

---

## 7) Example Filter Interactions

**Example 1:**
- User clicks “Reddit” in Source Comparison
- User clicks “r/SaaS” in Subreddit Distribution
- Results list shows only Reddit SaaS threads

**Example 2:**
- User selects sentiment = Negative in Sentiment Bands
- User clicks “Pricing” keyword in Keywords tab
- Results list shows negative pricing complaints

**Example 3:**
- User selects “Founders” persona in Audience tab
- User clicks competitor “Notion” in Sources tab
- Results list shows founder complaints mentioning Notion

---

## 8) Summary

The Canvas is not a passive visualization area. It is an **active insight engine** that allows users to:
- discover patterns visually
- filter results quickly without form UI
- stack filters across multiple perspectives

The design should be **minimal, fast, and precise**, with multi-select behavior and clear feedback on active filters.
