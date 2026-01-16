# Canvas Implementation Guide: Charts, Frameworks & 3D Visualizations

This document expands on the Canvas spec with concrete chart implementations, framework recommendations, and opportunities for immersive 3D data visualization.

---

## 1) Charting Framework Recommendation

### Primary Choice: **ECharts** (Apache ECharts)

| Criteria | ECharts | Chart.js | D3.js | Recharts |
|----------|---------|----------|-------|----------|
| Vue 3 Support | ✅ Excellent (vue-echarts) | ✅ Good | ⚠️ Manual | ❌ React-only |
| Chart Variety | ✅ 20+ types | ⚠️ 8 types | ✅ Unlimited | ⚠️ Limited |
| Interactivity | ✅ Built-in brush, zoom | ⚠️ Plugin-based | ✅ Manual | ⚠️ Basic |
| Performance (500+ points) | ✅ Canvas-based | ⚠️ Struggles | ✅ SVG/Canvas | ⚠️ React re-renders |
| 3D Support | ✅ echarts-gl | ❌ None | ⚠️ With three.js | ❌ None |
| Bundle Size | 400KB (tree-shakeable) | 60KB | 250KB | 200KB |
| Learning Curve | Medium | Easy | Hard | Easy |

**Why ECharts:**
- Native brush selection for date ranges and lasso filtering
- Built-in heatmaps, treemaps, scatter, and geographic maps
- `echarts-gl` adds 3D globe, scatter3D, and surface charts
- `vue-echarts` wrapper is actively maintained
- Declarative options API fits Vue's reactive model

**Installation:**
```bash
npm install echarts vue-echarts
npm install echarts-gl  # For 3D charts
```

### Secondary: **Three.js** (for custom 3D experiences)

For the world map globe and highly custom 3D interactions, Three.js provides the most control. Consider `@tresjs/core` for Vue 3 integration.

---

## 2) Detailed Chart Specifications by Tab

### A) Trends Tab

#### 1. Trend Timeline

| Property | Value |
|----------|-------|
| **Chart Type** | ECharts `line` with `areaStyle` |
| **X-Axis** | Date (auto-bucket: daily/weekly based on range) |
| **Y-Axis** | Result count |
| **Interaction** | `brush` component for range selection |
| **Colors** | Gradient fill from brand-primary to transparent |

```javascript
// Simplified ECharts option structure
{
  xAxis: { type: 'time' },
  yAxis: { type: 'value' },
  series: [{
    type: 'line',
    areaStyle: { opacity: 0.3 },
    smooth: true,
    data: timeSeriesData
  }],
  brush: {
    toolbox: ['lineX'],
    xAxisIndex: 0
  }
}
```

**Brush Event:**
- Capture `brushSelected` event → extract date range → update filter store

---

#### 2. Sentiment Bands

| Property | Value |
|----------|-------|
| **Chart Type** | ECharts `line` with stacked `areaStyle` |
| **Bands** | Positive (green), Neutral (gray), Negative (red) |
| **Interaction** | Click legend to toggle; click band to filter |
| **Data Shape** | `{ date, positive: n, neutral: n, negative: n }` |

**Design Notes:**
- Use brand color palette: `#22c55e` (positive), `#6b7280` (neutral), `#ef4444` (negative)
- Hovering a band shows tooltip with percentage breakdown
- Clicking applies `sentiment = X` filter

---

#### 3. Momentum Spikes Widget

| Property | Value |
|----------|-------|
| **Component Type** | Custom Vue component (not ECharts) |
| **Display** | Top 3 date ranges with highest week-over-week growth |
| **Data** | Pre-computed from backend or client-side diff |
| **Interaction** | Clicking a spike applies date range filter |

**UI Mockup:**
```
┌─────────────────────────────────────┐
│ 🔥 Momentum Spikes                   │
├─────────────────────────────────────┤
│ ▲ +340%  Jan 8-14   "pricing pain"  │
│ ▲ +120%  Dec 20-26  "mobile app"    │
│ ▲ +85%   Jan 1-7    "onboarding"    │
└─────────────────────────────────────┘
```

---

### B) Sources Tab

#### 1. Source Comparison Bar Chart

| Property | Value |
|----------|-------|
| **Chart Type** | ECharts horizontal `bar` |
| **Categories** | Reddit, HN, Product Hunt, App Store, Google Play |
| **Color Coding** | Each source gets its brand color |
| **Interaction** | Click bar to toggle filter; multi-select allowed |

**Brand Colors:**
- Reddit: `#FF4500`
- Hacker News: `#FF6600`
- Product Hunt: `#DA552F`
- App Store: `#0D96F6`
- Google Play: `#34A853`

---

#### 2. Subreddit Distribution

| Property | Value |
|----------|-------|
| **Chart Type** | ECharts horizontal `bar` (sorted descending) |
| **Max Items** | Top 10 subreddits |
| **Conditional Display** | Only show if Reddit is in selected sources |
| **Interaction** | Click bar to add subreddit filter |

---

#### 3. Comment Count Histogram

| Property | Value |
|----------|-------|
| **Chart Type** | ECharts vertical `bar` |
| **Buckets** | 0-2, 3-5, 6-10, 11-25, 26-50, 51+ |
| **Purpose** | Find high-engagement discussions |
| **Interaction** | Click bucket to filter by comment count range |

---

#### 4. App Store Rating Distribution

| Property | Value |
|----------|-------|
| **Chart Type** | ECharts `bar` or custom star rating component |
| **Categories** | ⭐1, ⭐2, ⭐3, ⭐4, ⭐5 |
| **Conditional** | Only show if App Store OR Google Play selected |
| **Interaction** | Click rating to filter |

**Alternative:** Use a custom Vue component with star icons and count badges for a more app-store-native feel.

---

#### 5. Competitor Mentions Chart

| Property | Value |
|----------|-------|
| **Chart Type** | ECharts horizontal `bar` |
| **Data Source** | Backend NLP extracts competitor names from text |
| **Top N** | Show top 8 competitors |
| **Interaction** | Click competitor bar to filter posts mentioning it |

**Example Competitors:** Notion, Asana, Monday, ClickUp, Trello, Jira, Linear, Basecamp

---

### C) Audience Tab

#### 1. Persona Cluster Visualization

| Property | Value |
|----------|-------|
| **Chart Type** | ECharts `treemap` OR `sunburst` |
| **Categories** | Founders, PMs, Developers, Marketers, Freelancers, Designers |
| **Size** | Proportional to result count |
| **Color** | Unique color per persona |
| **Interaction** | Click segment to filter by persona |

**Why Treemap > Bubble:**
- Better space utilization
- Clearer size comparison
- Easier click targets

---

#### 2. Experience Level Distribution

| Property | Value |
|----------|-------|
| **Chart Type** | ECharts stacked horizontal `bar` |
| **Segments** | Beginner, Intermediate, Advanced |
| **Inference** | Backend NLP from language patterns |
| **Interaction** | Click segment to filter |

---

#### 3. Role × Industry Heatmap

| Property | Value |
|----------|-------|
| **Chart Type** | ECharts `heatmap` |
| **X-Axis** | Industries (SaaS, E-comm, Fintech, Health, etc.) |
| **Y-Axis** | Roles (Founder, PM, Dev, Marketer, etc.) |
| **Cell Value** | Result count (color intensity) |
| **Interaction** | Click cell to filter by both role AND industry |

**Color Scale:** White → Brand Primary (low → high density)

---

### D) Keywords Tab

#### 1. Keyword Gravity Cloud

| Property | Value |
|----------|-------|
| **Chart Type** | ECharts `wordCloud` (via echarts-wordcloud) |
| **Weight** | Frequency × Intent Score |
| **Max Words** | 50 |
| **Interaction** | Click word to filter results containing it |

**Alternative:** Horizontal bar chart (more scannable, better for accessibility)

**Installation:**
```bash
npm install echarts-wordcloud
```

---

#### 2. Feature Request Clusters

| Property | Value |
|----------|-------|
| **Chart Type** | Custom Vue list component OR ECharts `bar` |
| **Data Source** | Backend semantic clustering |
| **Display** | Top 10 feature clusters with count |
| **Interaction** | Click cluster to filter |

**UI Mockup:**
```
┌──────────────────────────────────────┐
│ 📦 Feature Requests                   │
├──────────────────────────────────────┤
│ ● Dark mode support          (127)   │
│ ● Mobile app improvements    (98)    │
│ ● Better integrations        (76)    │
│ ● Offline access             (64)    │
│ ● API access                 (52)    │
└──────────────────────────────────────┘
```

---

#### 3. Pain Point Themes

| Property | Value |
|----------|-------|
| **Chart Type** | Custom Vue list with sentiment badges |
| **Data Source** | Backend NLP pain extraction |
| **Display** | Top 10 pain phrases/themes |
| **Interaction** | Click theme to filter |

---

## 3) 3D Visualization Opportunities

### A) Global Source Map (3D Globe)

**Use Case:** Visualize geographic distribution of user pain across the world.

| Property | Value |
|----------|-------|
| **Library** | `echarts-gl` globe OR Three.js + globe.gl |
| **Data** | Country/region → result count |
| **Visual** | Glowing points or bars on globe surface |
| **Interaction** | Click country to filter; rotate/zoom globe |

**When to Use:**
- When source data includes location inference (from subreddits like r/Australia, IP hints, language)
- For global SaaS companies wanting regional pain analysis

**ECharts Globe Example:**
```javascript
{
  globe: {
    baseTexture: '/earth-texture.jpg',
    heightTexture: '/earth-height.jpg',
    shading: 'realistic',
    light: { main: { intensity: 1.2 } }
  },
  series: [{
    type: 'bar3D',
    coordinateSystem: 'globe',
    data: geoData,
    barSize: 0.5
  }]
}
```

---

### B) 3D Scatter: Pain × Engagement × Recency

**Use Case:** Multi-dimensional exploration of high-value opportunities.

| Axis | Dimension |
|------|-----------|
| X | Pain intensity score |
| Y | Engagement (upvotes + comments) |
| Z | Recency (days ago) |
| Size | Source authority |
| Color | Sentiment |

**Library:** `echarts-gl` scatter3D

**Interaction:**
- Rotate, zoom, pan
- Click point to select result
- Lasso selection for bulk filtering

**When to Use:**
- Power users doing deep analysis
- When 3 dimensions genuinely add insight (avoid 3D for 2D data)

---

### C) 3D Force-Directed Keyword Graph

**Use Case:** Show relationships between keywords and topics.

| Property | Value |
|----------|-------|
| **Library** | Three.js + 3d-force-graph |
| **Nodes** | Keywords |
| **Edges** | Co-occurrence strength |
| **Interaction** | Click node to filter; drag to explore |

**When to Use:**
- Keyword tab for advanced users
- Discovering unexpected topic relationships

---

### D) Timeline Mountain (3D Surface)

**Use Case:** Show volume over time × sentiment as a 3D surface.

| Axis | Dimension |
|------|-----------|
| X | Date |
| Y | Sentiment (-1 to +1) |
| Z (height) | Result count |

**Visual:** Mountain peaks show spikes in negative or positive chatter over time.

---

## 4) Implementation Priorities

### Phase 1 (MVP)
| Tab | Charts |
|-----|--------|
| Trends | Trend Timeline, Sentiment Bands |
| Sources | Source Comparison Bar, Subreddit Distribution |
| Keywords | Keyword Bar Chart (not cloud), Pain Points List |

### Phase 2 (Enhanced)
| Tab | Charts |
|-----|--------|
| Trends | Momentum Spikes Widget |
| Sources | Comment Histogram, Star Ratings, Competitor Mentions |
| Audience | Persona Treemap, Experience Level Bar |
| Keywords | Feature Request Clusters, Word Cloud |

### Phase 3 (Advanced / 3D)
| Feature | Chart |
|---------|-------|
| Geographic | 3D Globe with regional data |
| Multi-axis Explore | 3D Scatter (pain × engagement × recency) |
| Keyword Exploration | 3D Force-Directed Graph |

---

## 5) Filter Store Architecture

```typescript
// stores/canvasFilters.ts
import { defineStore } from 'pinia'

interface FilterState {
  dateRange: [Date, Date] | null
  sentiments: ('positive' | 'neutral' | 'negative')[]
  sources: string[]
  subreddits: string[]
  commentRange: [number, number] | null
  ratings: number[]
  competitors: string[]
  personas: string[]
  experienceLevels: string[]
  roleIndustry: { role: string; industry: string } | null
  keywords: string[]
  featureClusters: string[]
  painThemes: string[]
}

export const useCanvasFilters = defineStore('canvasFilters', {
  state: (): FilterState => ({
    dateRange: null,
    sentiments: [],
    sources: [],
    subreddits: [],
    commentRange: null,
    ratings: [],
    competitors: [],
    personas: [],
    experienceLevels: [],
    roleIndustry: null,
    keywords: [],
    featureClusters: [],
    painThemes: [],
  }),
  
  getters: {
    activeFilterCount: (state) => {
      return Object.values(state).filter(v => 
        v !== null && (Array.isArray(v) ? v.length > 0 : true)
      ).length
    },
    
    hasActiveFilters: (state) => {
      return Object.values(state).some(v => 
        v !== null && (Array.isArray(v) ? v.length > 0 : true)
      )
    }
  },
  
  actions: {
    toggleSource(source: string) {
      const idx = this.sources.indexOf(source)
      if (idx > -1) this.sources.splice(idx, 1)
      else this.sources.push(source)
    },
    
    toggleSentiment(sentiment: 'positive' | 'neutral' | 'negative') {
      const idx = this.sentiments.indexOf(sentiment)
      if (idx > -1) this.sentiments.splice(idx, 1)
      else this.sentiments.push(sentiment)
    },
    
    setDateRange(range: [Date, Date] | null) {
      this.dateRange = range
    },
    
    resetAll() {
      this.$reset()
    }
  }
})
```

---

## 6) Performance Considerations

| Concern | Solution |
|---------|----------|
| Chart re-renders | Use `shallowRef` for chart data; batch updates |
| 500+ data points | Use ECharts `large` mode and sampling |
| 3D performance | Limit to 10K points; use LOD (level of detail) |
| Initial load | Lazy-load 3D libraries; show 2D first |
| Mobile | Hide 3D; simplify to 2-3 key charts |

---

## 7) Accessibility Notes

- Every chart should have an alternative table view option
- Color choices must pass WCAG contrast
- Keyboard navigation for filter toggles
- Screen reader announcements for filter changes
- Avoid relying solely on color (use patterns/icons)

---

## 8) Summary

The Canvas is the **analytical heart** of MintMine. By using ECharts as the primary framework with echarts-gl for 3D, we get:

- Rich interactivity out of the box
- Excellent Vue 3 integration
- Path to immersive 3D visualizations
- Good performance at scale

The phased approach ensures we ship a valuable MVP quickly while having a clear roadmap to advanced features like the 3D globe and multi-dimensional scatter plots.
