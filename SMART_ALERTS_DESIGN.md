# Smart Alerts - Feature Design & Implementation Plan

## Executive Summary

Smart Alerts transforms MintMine's search capabilities into an **automated monitoring system** that continuously tracks keywords, competitors, and market signals. Users create alerts from searches, receive notifications via email/Telegram/WhatsApp, and can interact with an AI research agent (Premium plan).

**Key Differentiator**: Most tools just send email digests. MintMine offers **conversational market research** via chat platforms users already use daily.

---

## Product Vision

### The Problem
- Marketers/founders manually search Reddit/HN daily for mentions
- Miss critical competitor updates or customer pain points
- Spend 30-60 minutes daily on manual monitoring
- Can't act quickly on time-sensitive opportunities

### The Solution
- **Set-and-forget monitoring** of keywords/competitors
- **Smart notifications** when relevant discussions happen
- **Multi-channel delivery** (email for weekly digests, WhatsApp for urgent alerts)
- **AI research agent** for deep-dive analysis on mobile

### Success Metrics
- Alert creation rate: 3+ alerts per active user
- Notification click-through rate: >30% (industry avg: 15%)
- Chat agent usage: 5+ queries/week per premium user
- Conversion from free search → paid alerts: >20%

---

## Plan Tiers & Features

| Feature | Free | Starter ($39/mo) | Pro ($79/mo) |
|---------|------|------------------|--------------|
| **Search Box** | ✅ 10 searches/day | ✅ Unlimited | ✅ Unlimited |
| **Saved Searches** | ✅ 3 saved | ✅ Unlimited | ✅ Unlimited |
| **Smart Alerts** | ❌ | ✅ 5 alerts | ✅ 20 alerts |
| **Alert Frequency** | - | Weekly only | Daily + Weekly + Real-time |
| **Email Notifications** | - | ✅ | ✅ |
| **Telegram Notifications** | - | ❌ | ✅ |
| **WhatsApp Notifications** | - | ❌ | ✅ |
| **Chat Research Agent** | - | ❌ | ✅ Unlimited queries |
| **Advanced Filters** | ❌ | Basic | ✅ Advanced (sentiment, signals) |
| **Alert History** | - | 7 days | 30 days |
| **Competitor Tracking** | - | 2 competitors | 10 competitors |
| **API Access** | ❌ | ❌ | ✅ |

### Positioning Strategy
- **Starter**: Solo founders monitoring their product mentions
- **Pro**: Growth teams tracking competitors + market research via chat

---

## Core Workflows

### 1. Alert Creation Flow (3 Entry Points)

#### Entry Point A: From Search Results (Primary Flow)
```
User searches "notion alternatives"
  ↓
Gets 50 Reddit/HN results
  ↓
Clicks "Track this topic" button (top-right of canvas)
  ↓
Alert modal opens with pre-filled config:
  - Alert name: "notion alternatives"
  - Sources: reddit, hackernews (from search)
  - Filters: All sentiment (pre-selected)
  - Keywords: "notion alternatives" (editable)
  ↓
User customizes:
  - Adds negative keywords: "spam", "promotional"
  - Sets engagement threshold: 10+ upvotes
  - Chooses frequency: Daily (if Pro)
  - Selects channels: Email + WhatsApp
  ↓
Clicks "Create Alert"
  ↓
Success toast: "Alert created! Next check: Tomorrow 9 AM"
  ↓
Background job scheduled
```

**UI Mockup - Alert Creation Modal:**
```
┌─────────────────────────────────────────┐
│ Create Smart Alert              [×]      │
├─────────────────────────────────────────┤
│                                          │
│ Alert Name *                             │
│ ┌─────────────────────────────────────┐ │
│ │ notion alternatives                  │ │
│ └─────────────────────────────────────┘ │
│                                          │
│ What to track                            │
│ ┌─────────────────────────────────────┐ │
│ │ Keywords: notion alternatives        │ │
│ │ [+ Add keyword] [+ Add competitor]   │ │
│ └─────────────────────────────────────┘ │
│                                          │
│ Sources to monitor                       │
│ [✓] Reddit  [✓] HackerNews  [ ] PH      │
│ [ ] Google Play  [ ] App Store           │
│                                          │
│ Filters                                  │
│ Sentiment: [All ▼] [Positive] [Negative]│
│ Min. engagement: [10+ upvotes ▼]        │
│ Exclude keywords: spam, promotional...  │
│                                          │
│ Notification Settings                    │
│ Frequency: ◉ Daily  ○ Weekly  ○ Real-time│
│            (Pro feature)                 │
│                                          │
│ Channels:  [✓] Email  [✓] WhatsApp      │
│            (Telegram/WhatsApp: Pro only) │
│                                          │
│ Preview: Show sample results ────────→  │
│                                          │
│        [Cancel]      [Create Alert]      │
└─────────────────────────────────────────┘
```

#### Entry Point B: Manual Alert Creation
```
User clicks "Alerts" in sidebar
  ↓
Sees "Create Alert" button
  ↓
Empty alert modal (same as above)
  ↓
User manually enters:
  - Keywords: "project management tools"
  - Sources: Reddit, ProductHunt
  - Filters: Negative sentiment only (pain point hunting)
  ↓
Creates alert
```

#### Entry Point C: Competitor Tracking (Quick Setup)
```
User clicks "Track Competitor" in alerts dashboard
  ↓
Competitor tracking wizard:
  Step 1: Enter competitor name + website
  Step 2: Auto-generates keywords (AI-powered)
    - "vs [competitor]"
    - "[competitor] alternative"
    - "[competitor] review"
  Step 3: Select notification preferences
  ↓
Creates 3 alerts automatically (bundled)
```

---

### 2. Alert Management Dashboard

**UI Layout:**
```
┌──────────────────────────────────────────────────────────┐
│  Smart Alerts                          [+ Create Alert]   │
├──────────────────────────────────────────────────────────┤
│                                                            │
│  [Active: 8] [Paused: 2] [All: 10]    🔍 Search alerts... │
│                                                            │
│  ┌────────────────────────────────────────────────────┐  │
│  │ 🟢 notion alternatives              Last: 2h ago    │  │
│  │ Reddit, HackerNews • Daily • 12 new mentions        │  │
│  │ [📊 View Report] [⚙️ Settings] [⏸ Pause]           │  │
│  └────────────────────────────────────────────────────┘  │
│                                                            │
│  ┌────────────────────────────────────────────────────┐  │
│  │ 🟢 Competitor: Airtable            Last: 5h ago     │  │
│  │ Reddit, ProductHunt • Weekly • 45 new mentions      │  │
│  │ [📊 View Report] [⚙️ Settings] [⏸ Pause]           │  │
│  └────────────────────────────────────────────────────┘  │
│                                                            │
│  ┌────────────────────────────────────────────────────┐  │
│  │ ⏸ saas pricing feedback           Last: 2d ago     │  │
│  │ Reddit • Weekly • Paused                            │  │
│  │ [📊 View Report] [⚙️ Settings] [▶️ Resume]         │  │
│  └────────────────────────────────────────────────────┘  │
│                                                            │
│  Usage: 8/20 alerts (Pro plan)                            │
│  Next check: Tomorrow at 9:00 AM                          │
└──────────────────────────────────────────────────────────┘
```

**Alert Card States:**
- 🟢 Active + running
- ⏸ Paused
- 🔴 Error (source unavailable, quota exceeded)
- 🆕 New results available (badge)

**Quick Actions:**
- **View Report**: Opens modal with latest results (last 24h or 7d)
- **Settings**: Edit alert configuration
- **Pause/Resume**: Toggle alert
- **Delete**: Soft delete with 7-day recovery

---

### 3. Notification Delivery Systems

#### A. Email Notifications (All Plans)

**Email Template - Daily Digest:**
```
Subject: [MintMine] 12 new mentions for "notion alternatives" 🔔

──────────────────────────────────────────────
MintMine Alert: notion alternatives
──────────────────────────────────────────────

🔥 Top Mentions (Past 24 hours)

1. "I switched from Notion to Obsidian and never looked back"
   👍 245 upvotes • 🗨️ 67 comments • Reddit r/productivity
   💬 "Notion's offline mode is terrible..."

   [Read full discussion →]

2. "Why Notion alternatives are gaining traction in 2026"
   👍 189 upvotes • 🗨️ 43 comments • HackerNews
   💬 "Notion's pricing model doesn't scale for teams..."

   [Read full discussion →]

3. "Notion vs Coda vs Airtable - comprehensive comparison"
   👍 156 upvotes • 🗨️ 92 comments • Reddit r/SaaS
   💬 "Each has its strengths, but for databases..."

   [Read full discussion →]

──────────────────────────────────────────────
📊 Insights

• Sentiment: 58% Positive, 25% Neutral, 17% Negative
• Top Pain Points: offline mode, pricing, performance
• Trending Alternative: Obsidian (+45% mentions vs last week)

[View All 12 Results →] [Manage Alert Settings →]

──────────────────────────────────────────────
Sent by MintMine • Unsubscribe from this alert
```

**Email Frequency Logic:**
- **Daily**: Sent every morning at 9 AM user's timezone (if new results)
- **Weekly**: Sent Monday 9 AM with past 7 days aggregated
- **No results**: Send weekly summary "No new mentions this week"

#### B. Telegram Integration (Pro Plan)

**Setup Flow:**
1. User enables Telegram in alert settings
2. Clicks "Connect Telegram" → Opens Telegram bot
3. User sends `/start` to @MintMineBot
4. Bot replies: "Connected! You'll receive alerts here."
5. Background: Link Telegram chat_id to user account

**Telegram Message Format:**
```
🔔 New mention for "notion alternatives"

📝 "I switched from Notion to Obsidian..."
👤 u/productivity_nerd • Reddit r/productivity
👍 245 upvotes • 🗨️ 67 comments • 2 hours ago

💬 Preview:
"Notion's offline mode is terrible. Obsidian works
beautifully offline and syncs perfectly..."

[Read Full Discussion] [Mark as Read] [Mute Alert]
```

**Telegram-Specific Features:**
- **Inline buttons**: Read full, mark as read, mute alert
- **Real-time delivery**: Instant for "Real-time" frequency alerts
- **Thread support**: Group related mentions in one message
- **Rich previews**: Show sentiment badges, engagement metrics

#### C. WhatsApp Business Integration (Pro Plan)

**Setup Flow:**
1. User scans QR code to connect WhatsApp Business account
2. Receives test message: "Connected to MintMine alerts!"
3. Background: Store WhatsApp Business number + auth token

**WhatsApp Message Format:**
```
🔔 *MintMine Alert*

*notion alternatives*
New mention on Reddit

📝 "I switched from Notion to Obsidian and never looked back"

👍 245 upvotes • 💬 67 comments
⏰ 2 hours ago

💡 _"Notion's offline mode is terrible..."_

────────────
📊 12 total mentions today
📈 +45% vs yesterday

Reply:
• *1* - View full discussion
• *2* - See all mentions
• *3* - Pause this alert
• *4* - Chat with agent
```

**WhatsApp Interaction Patterns:**
- **Menu-driven**: User replies with numbers for actions
- **Quick replies**: Pre-defined button responses
- **Chat handoff**: Reply "4" → Switches to chat agent mode

---

### 4. Chat Research Agent (Pro Plan Only)

**Vision**: Market research on mobile via conversational interface

#### Agent Capabilities

**Core Commands:**
- `/research [topic]` - Deep dive into a topic
- `/competitor [name]` - Analyze competitor mentions
- `/painpoints [product]` - Find user pain points
- `/trends [keyword]` - Show trending discussions
- `/summarize [url]` - Summarize a Reddit/HN thread

**Conversational Flow Example:**
```
User: "What are people saying about Notion pricing?"

Agent: 🔍 Researching Notion pricing mentions...

Agent: Found 127 discussions in the past 30 days.

📊 Sentiment Breakdown:
• 68% Negative (pricing too high)
• 22% Neutral
• 10% Positive (worth it for teams)

💬 Top Pain Points:
1. "Per-seat pricing doesn't scale" (45 mentions)
2. "Free plan too limited" (38 mentions)
3. "Expensive for students" (29 mentions)

🔥 Trending Discussion:
"Why I switched to Obsidian after Notion raised prices"
👍 892 upvotes • Reddit r/productivity

Reply *1* for full analysis
Reply *2* for competitor comparison
Reply *3* for pricing alternatives mentioned

User: "2"

Agent: 📊 Competitor Comparison

When users discuss Notion pricing, they mention:

1. **Obsidian** (78 mentions)
   • "Free for personal use"
   • "One-time payment option"

2. **Coda** (42 mentions)
   • "Generous free tier"
   • "Predictable pricing"

3. **Roam Research** (31 mentions)
   • "Expensive but worth it"
   • "Clear pricing tiers"

💡 Recommendation: Users want transparent,
scalable pricing without per-seat models.

Want me to find specific quotes? (Y/N)
```

**Agent Features:**
- **Context retention**: Remembers conversation for 30 minutes
- **Follow-up questions**: "Tell me more", "Show examples"
- **Export results**: "Send this to email"
- **Smart summarization**: Uses GPT-5.2 for concise insights
- **Source linking**: Every claim links to original discussion

**Agent UX Principles:**
- **Mobile-first**: Short messages, emoji-rich, button-driven
- **Fast responses**: <3 seconds for simple queries
- **Graceful degradation**: If timeout, send "Still researching... I'll notify you in 30s"
- **Proactive suggestions**: "Want me to track this as an alert?"

---

## Technical Architecture

### Backend Components

#### 1. Alert Scheduler Service
```python
# app/services/alerts/scheduler.py

class AlertScheduler:
    """
    Background job scheduler for running alerts.

    Uses APScheduler for cron-like scheduling.
    Runs alerts in parallel with rate limiting.
    """

    async def schedule_alert(self, alert: Alert):
        """
        Schedule an alert based on frequency.

        - Daily: 9 AM user timezone
        - Weekly: Monday 9 AM user timezone
        - Real-time: Every 15 minutes (Pro only)
        """
        if alert.frequency == "daily":
            self.scheduler.add_job(
                self.run_alert,
                trigger="cron",
                hour=9,
                timezone=alert.user.timezone,
                args=[alert.id]
            )
        elif alert.frequency == "realtime":
            self.scheduler.add_job(
                self.run_alert,
                trigger="interval",
                minutes=15,
                args=[alert.id]
            )
```

#### 2. Alert Execution Engine
```python
# app/services/alerts/executor.py

class AlertExecutor:
    """
    Executes alert search and deduplicates results.

    Flow:
    1. Fetch latest results using existing search infrastructure
    2. Deduplicate against previous alert runs
    3. Score/rank results
    4. Format for notifications
    """

    async def execute_alert(self, alert: Alert) -> AlertResults:
        # Reuse existing search pipeline
        request = UnifiedSearchRequest(
            query=alert.query,
            sources=alert.sources,
            mode="keyword",  # Alerts use keyword search
            filters=alert.get_filters()
        )

        search_results = await self.search_pipeline.execute(request)

        # Deduplicate against previous runs
        new_results = self.deduplicate_history(
            search_results.results,
            alert.last_sent_result_ids
        )

        # Rank by relevance + engagement
        ranked_results = self.rank_results(new_results, alert)

        # Return top N (based on plan limits)
        return AlertResults(
            alert_id=alert.id,
            results=ranked_results[:alert.max_results],
            total_new=len(new_results),
            sentiment_summary=self.compute_sentiment(new_results)
        )
```

#### 3. Notification Dispatcher
```python
# app/services/alerts/notifier.py

class NotificationDispatcher:
    """
    Multi-channel notification delivery.

    Supports: Email, Telegram, WhatsApp
    Handles retry logic and delivery tracking.
    """

    async def send_alert(self, alert: Alert, results: AlertResults):
        # Send to all enabled channels in parallel
        tasks = []

        if alert.email_enabled:
            tasks.append(self.email_service.send_digest(alert, results))

        if alert.telegram_enabled and alert.user.is_pro:
            tasks.append(self.telegram_bot.send_alert(alert, results))

        if alert.whatsapp_enabled and alert.user.is_pro:
            tasks.append(self.whatsapp_api.send_alert(alert, results))

        await asyncio.gather(*tasks)

        # Track delivery
        await self.analytics.track_alert_sent(alert.id, results)
```

#### 4. Chat Agent Service
```python
# app/services/alerts/chat_agent.py

class ChatAgent:
    """
    Conversational research agent for WhatsApp/Telegram.

    Uses GPT-5.2 for natural language understanding.
    Maintains conversation context in Redis.
    """

    async def handle_message(self, user_id: str, message: str, platform: str):
        # Get conversation context
        context = await self.redis.get(f"chat:{user_id}")

        # Parse intent (research, competitor, painpoints, etc.)
        intent = await self.parse_intent(message, context)

        if intent.type == "research":
            # Run search using existing infrastructure
            search_results = await self.search_service.search(
                query=intent.query,
                sources=intent.sources or ["reddit", "hackernews"]
            )

            # Summarize with GPT
            summary = await self.summarizer.summarize(
                results=search_results,
                question=message,
                format="chat"  # Mobile-optimized format
            )

            # Send formatted response
            await self.send_message(user_id, summary, platform)

        # Update context
        await self.redis.set(f"chat:{user_id}", context + [message, summary])
```

### Database Schema

```sql
-- Alerts table
CREATE TABLE alerts (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    name VARCHAR(255) NOT NULL,
    query TEXT NOT NULL,
    sources TEXT[] NOT NULL,  -- ["reddit", "hackernews"]
    filters JSONB,  -- {sentiment: "negative", min_engagement: 10}
    frequency VARCHAR(20),  -- "daily" | "weekly" | "realtime"
    enabled BOOLEAN DEFAULT true,

    -- Notification channels
    email_enabled BOOLEAN DEFAULT true,
    telegram_enabled BOOLEAN DEFAULT false,
    whatsapp_enabled BOOLEAN DEFAULT false,

    -- Tracking
    last_run_at TIMESTAMP,
    last_sent_result_ids TEXT[],  -- For deduplication
    total_results_sent INTEGER DEFAULT 0,

    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Alert runs (history)
CREATE TABLE alert_runs (
    id UUID PRIMARY KEY,
    alert_id UUID REFERENCES alerts(id),
    run_at TIMESTAMP DEFAULT NOW(),
    results_found INTEGER,
    results_sent INTEGER,
    status VARCHAR(20),  -- "success" | "error" | "no_results"
    error_message TEXT,
    execution_time_ms INTEGER
);

-- Notification deliveries (tracking)
CREATE TABLE notification_deliveries (
    id UUID PRIMARY KEY,
    alert_run_id UUID REFERENCES alert_runs(id),
    channel VARCHAR(20),  -- "email" | "telegram" | "whatsapp"
    delivered_at TIMESTAMP,
    opened_at TIMESTAMP,
    clicked_at TIMESTAMP,
    status VARCHAR(20)  -- "sent" | "delivered" | "failed"
);

-- Chat sessions (for agent context)
CREATE TABLE chat_sessions (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    platform VARCHAR(20),  -- "telegram" | "whatsapp"
    context JSONB,  -- Conversation history
    started_at TIMESTAMP DEFAULT NOW(),
    last_message_at TIMESTAMP,
    expired_at TIMESTAMP  -- Auto-expire after 30 min
);
```

### Integration Points with Existing Search

**Reuse 100% of existing infrastructure:**
1. ✅ **Search Pipeline**: Alerts use `KeywordPipeline` or `HybridPipeline`
2. ✅ **Source Adapters**: Same Reddit/HN/ProductHunt adapters
3. ✅ **Analytics**: Reuse sentiment analyzer and keyword extraction
4. ✅ **Deduplication**: Semantic layer for result dedup
5. ✅ **Filtering**: Result filter with quality scoring

**New components needed:**
1. ❌ Alert scheduler (APScheduler)
2. ❌ Notification dispatcher (Email/Telegram/WhatsApp APIs)
3. ❌ Chat agent service (GPT-5.2 wrapper)
4. ❌ Result history tracking (database)

---

## UI/UX Refinements

### Design System Extensions

#### Alert Card Component
```vue
<!-- AlertCard.vue -->
<template>
  <div class="alert-card" :class="alertStatus">
    <div class="alert-header">
      <div class="status-indicator" />
      <h3 class="alert-name">{{ alert.name }}</h3>
      <span class="last-run">Last: {{ formatRelativeTime(alert.lastRunAt) }}</span>
    </div>

    <div class="alert-meta">
      <span class="sources">{{ alert.sources.join(", ") }}</span>
      <span class="separator">•</span>
      <span class="frequency">{{ alert.frequency }}</span>
      <span class="separator">•</span>
      <span class="results-count">
        {{ alert.totalResultsSent }} new mentions
      </span>
    </div>

    <div class="alert-actions">
      <button @click="viewReport">📊 View Report</button>
      <button @click="editSettings">⚙️ Settings</button>
      <button @click="toggleAlert">
        {{ alert.enabled ? "⏸ Pause" : "▶️ Resume" }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.alert-card {
  background: var(--strata-800);
  border: 1px solid var(--strata-700);
  border-radius: 12px;
  padding: 1rem;
  transition: all 0.2s;
}

.alert-card:hover {
  border-color: var(--mint);
  box-shadow: 0 0 0 1px var(--mint);
}

.alert-card.active .status-indicator {
  background: var(--mint);
  box-shadow: 0 0 8px var(--mint);
}

.alert-card.paused .status-indicator {
  background: var(--strata-600);
}

.alert-card.error .status-indicator {
  background: var(--error);
  box-shadow: 0 0 8px var(--error);
}
</style>
```

#### Notification Preview Component
```vue
<!-- NotificationPreview.vue -->
<template>
  <div class="notification-preview">
    <div class="preview-tabs">
      <button @click="channel = 'email'" :class="{active: channel === 'email'}">
        📧 Email
      </button>
      <button @click="channel = 'telegram'" :class="{active: channel === 'telegram'}">
        ✈️ Telegram
      </button>
      <button @click="channel = 'whatsapp'" :class="{active: channel === 'whatsapp'}">
        💬 WhatsApp
      </button>
    </div>

    <div class="preview-content">
      <EmailPreview v-if="channel === 'email'" :results="sampleResults" />
      <TelegramPreview v-if="channel === 'telegram'" :results="sampleResults" />
      <WhatsAppPreview v-if="channel === 'whatsapp'" :results="sampleResults" />
    </div>
  </div>
</template>
```

### Mobile-First Chat Interface

**WhatsApp/Telegram Chat Agent UI:**
```
┌─────────────────────────────┐
│  MintMine Research Agent    │
│  Active • Last message 2m   │
├─────────────────────────────┤
│                             │
│  You:                       │
│  What are people saying     │
│  about Notion pricing?      │
│                      [3:45] │
│                             │
│         Agent:              │
│  🔍 Researching...          │
│                             │
│  Found 127 discussions!     │
│                             │
│  📊 Sentiment:              │
│  68% Negative               │
│  22% Neutral                │
│  10% Positive               │
│                             │
│  💬 Top Pain Point:         │
│  "Per-seat pricing          │
│  doesn't scale"             │
│  (45 mentions)              │
│                             │
│  Reply options:             │
│  1️⃣ Full analysis           │
│  2️⃣ Competitor compare      │
│  3️⃣ View sources            │
│                      [3:46] │
│                             │
│  You: 2                     │
│                      [3:47] │
│                             │
│         Agent:              │
│  📊 When users discuss      │
│  Notion pricing, they       │
│  mention:                   │
│                             │
│  1. Obsidian (78×)          │
│     ✓ Free personal use     │
│                             │
│  2. Coda (42×)              │
│     ✓ Generous free tier    │
│                             │
│  Want specific quotes?      │
│  Reply Y/N                  │
│                      [3:48] │
│                             │
└─────────────────────────────┘
```

### Alert Performance Dashboard

```
┌──────────────────────────────────────────────────────┐
│  Alert Performance                                    │
├──────────────────────────────────────────────────────┤
│                                                        │
│  Past 30 Days                                         │
│                                                        │
│  ┌────────────────────────────────────────────────┐  │
│  │  Total Mentions Sent                            │  │
│  │  1,234 ↑ 23% vs last month                      │  │
│  └────────────────────────────────────────────────┘  │
│                                                        │
│  ┌────────────────────────────────────────────────┐  │
│  │  Notification Open Rate                         │  │
│  │  42% ↑ 5% vs last month                         │  │
│  │  [████████░░] Email: 38%                        │  │
│  │  [██████████] Telegram: 52%                     │  │
│  │  [███████████] WhatsApp: 61%                    │  │
│  └────────────────────────────────────────────────┘  │
│                                                        │
│  Top Performing Alerts                                │
│  1. notion alternatives • 245 mentions • 67% CTR      │
│  2. Competitor: Airtable • 189 mentions • 52% CTR     │
│  3. saas pricing feedback • 156 mentions • 48% CTR    │
│                                                        │
│  Alert Activity Chart (Line graph)                    │
│  [Chart showing mentions over time]                   │
│                                                        │
└──────────────────────────────────────────────────────┘
```

---

## Pricing & Monetization Strategy

### Free → Starter Conversion Triggers

**Limit Hit Prompts:**
```
┌─────────────────────────────────────────┐
│  You've used 10/10 searches today 🔍    │
├─────────────────────────────────────────┤
│  Upgrade to Starter for:                │
│  ✓ Unlimited searches                   │
│  ✓ 5 smart alerts (auto-monitor topics) │
│  ✓ Weekly email digests                 │
│                                          │
│  $39/month • Start 7-day free trial     │
│                                          │
│  [Start Free Trial] [Maybe Later]       │
└─────────────────────────────────────────┘
```

**Search → Alert CTA:**
```
After every search completion:

┌─────────────────────────────────────────┐
│  💡 Track this topic automatically?     │
│                                          │
│  Get notified when new mentions appear  │
│  • Weekly email digests                 │
│  • Never miss important discussions     │
│                                          │
│  [Track This Topic] (Starter required)  │
└─────────────────────────────────────────┘
```

### Starter → Pro Conversion Triggers

**Alert Limit Hit:**
```
┌─────────────────────────────────────────┐
│  Alert Limit Reached (5/5 alerts)       │
├─────────────────────────────────────────┤
│  Upgrade to Pro for:                    │
│  ✓ 20 alerts (4x more)                  │
│  ✓ Daily + Real-time notifications      │
│  ✓ WhatsApp + Telegram delivery         │
│  ✓ AI Research Agent on mobile          │
│                                          │
│  $79/month • 14-day money-back guarantee│
│                                          │
│  [Upgrade to Pro] [Learn More]          │
└─────────────────────────────────────────┘
```

**Chat Agent Discovery:**
```
After viewing alert results:

┌─────────────────────────────────────────┐
│  💬 Want deeper insights on mobile?     │
│                                          │
│  Ask our AI agent questions like:       │
│  • "Compare Notion vs Obsidian mentions"│
│  • "Find pricing pain points"           │
│  • "Show competitor trends"             │
│                                          │
│  Pro feature • Try 7 days free          │
│                                          │
│  [Start Pro Trial] [See Demo]           │
└─────────────────────────────────────────┘
```

### Retention Hooks

**Weekly Digest Teasers (Starter):**
```
Email footer:

────────────────────────────────────────
💡 Pro Tip: Upgrade to Pro for daily alerts
and get notified 7x faster!

[Upgrade Now] Save 20% annually
────────────────────────────────────────
```

**Chat Agent Intro (Pro Users):**
```
After first Pro upgrade:

┌─────────────────────────────────────────┐
│  🎉 Welcome to Pro!                     │
├─────────────────────────────────────────┤
│  You now have access to:                │
│  ✓ AI Research Agent on WhatsApp        │
│                                          │
│  Try asking:                             │
│  "What are the top pain points about    │
│   project management tools?"            │
│                                          │
│  [Connect WhatsApp] [Connect Telegram]  │
└─────────────────────────────────────────┘
```

---

## Implementation Roadmap

### Phase 1: Core Alerts (Weeks 1-2)
**Goal**: Starter plan alerts with email delivery

**Tasks:**
- [ ] Database schema (alerts, alert_runs, deliveries)
- [ ] Alert creation UI (modal + dashboard)
- [ ] Alert scheduler service (APScheduler)
- [ ] Alert executor (reuse search pipeline)
- [ ] Email notification service
- [ ] Alert management dashboard
- [ ] Alert performance analytics

**Deliverables:**
- Users can create 5 alerts
- Receive weekly email digests
- Manage alerts (pause/resume/edit/delete)

### Phase 2: Multi-Channel Notifications (Weeks 3-4)
**Goal**: Pro plan with Telegram + WhatsApp

**Tasks:**
- [ ] Telegram bot setup (@MintMineBot)
- [ ] Telegram message formatting
- [ ] WhatsApp Business API integration
- [ ] WhatsApp message templates
- [ ] Channel selection UI
- [ ] Notification preferences
- [ ] Real-time alert frequency (Pro)

**Deliverables:**
- Pro users receive alerts via Telegram/WhatsApp
- Daily + real-time frequency options
- Multi-channel delivery tracking

### Phase 3: Chat Research Agent (Weeks 5-6)
**Goal**: Conversational market research on mobile

**Tasks:**
- [ ] Chat agent service (GPT-5.2 wrapper)
- [ ] Intent parsing (/research, /competitor, etc.)
- [ ] Context management (Redis)
- [ ] Telegram bot command handlers
- [ ] WhatsApp bot command handlers
- [ ] Mobile-optimized response formatting
- [ ] Conversation analytics

**Deliverables:**
- Pro users can chat with agent on WhatsApp/Telegram
- Natural language queries with context retention
- Rich, mobile-optimized responses

### Phase 4: Advanced Features (Weeks 7-8)
**Goal**: Competitor tracking, advanced filters, API

**Tasks:**
- [ ] Competitor tracking wizard
- [ ] Advanced filter UI (sentiment, signals)
- [ ] Alert templates (pre-built alerts)
- [ ] Alert sharing (team collaboration)
- [ ] Public API endpoints
- [ ] Webhook integrations
- [ ] Alert performance dashboard

**Deliverables:**
- Competitor tracking with auto-generated keywords
- Advanced filters for power users
- API access for Pro users
- Team collaboration features

---

## Success Metrics & KPIs

### User Engagement
- **Alert Creation Rate**: 3+ alerts per active user
- **Alert Retention**: >70% of alerts active after 30 days
- **Notification CTR**: >30% (email), >50% (chat)
- **Chat Agent Usage**: 5+ queries/week per Pro user

### Conversion
- **Free → Starter**: >20% within 30 days
- **Starter → Pro**: >15% within 60 days
- **Trial → Paid**: >40% trial conversion

### Product-Market Fit Signals
- **Daily Active Alerts**: >60% of created alerts run daily
- **Multi-Channel Adoption**: >40% of Pro users enable 2+ channels
- **Chat Agent NPS**: >50 (exceptional for AI products)

### Business Metrics
- **MRR Growth**: 15% month-over-month
- **Churn**: <5% monthly
- **LTV:CAC Ratio**: >3:1

---

## Competitive Analysis

| Feature | MintMine | Mention | Brand24 | Talkwalker |
|---------|----------|---------|---------|------------|
| **Reddit/HN Native** | ✅ | ❌ | ❌ | ❌ |
| **Multi-Channel** | Email + Telegram + WhatsApp | Email only | Email only | Email + Slack |
| **Chat Agent** | ✅ WhatsApp/Telegram | ❌ | ❌ | ❌ |
| **Real-time Alerts** | ✅ (Pro) | ✅ | ✅ | ✅ |
| **Sentiment Analysis** | ✅ RoBERTa | Basic | Basic | Advanced |
| **Pricing** | $39-79/mo | $99/mo | $149/mo | $9,600/yr |

**MintMine Differentiators:**
1. ✅ **Native Reddit/HN support** (competitors scrape unreliably)
2. ✅ **Conversational research agent** (unique to MintMine)
3. ✅ **WhatsApp/Telegram delivery** (chat-native experience)
4. ✅ **Affordable pricing** ($39 vs $99-149 competitors)

---

## Risk Mitigation

### Technical Risks

**Risk 1: Alert Spam (users get too many notifications)**
- **Mitigation**: Smart batching (group similar alerts)
- **Mitigation**: Engagement threshold filters
- **Mitigation**: Weekly digest default (not daily)
- **Mitigation**: Unsubscribe per alert (not all alerts)

**Risk 2: WhatsApp/Telegram rate limits**
- **Mitigation**: Queue system with exponential backoff
- **Mitigation**: Batch messages when possible
- **Mitigation**: Fallback to email if chat fails

**Risk 3: Chat agent hallucinations**
- **Mitigation**: Always link to source discussions
- **Mitigation**: Show "Based on X mentions" confidence scores
- **Mitigation**: GPT-5.2 with strict system prompts

**Risk 4: Alert execution costs (searches are expensive)**
- **Mitigation**: Incremental searches (only since last run)
- **Mitigation**: Cache search results for 15 minutes
- **Mitigation**: Batch multiple alerts for same query

### Product Risks

**Risk 1: Low alert creation rate**
- **Mitigation**: One-click "Track this" from every search
- **Mitigation**: Pre-built alert templates
- **Mitigation**: Onboarding flow suggests 3 starter alerts

**Risk 2: Low notification engagement**
- **Mitigation**: Mobile-first delivery (WhatsApp > Email)
- **Mitigation**: Actionable notifications (inline buttons)
- **Mitigation**: Personalized send times (ML-based optimal time)

**Risk 3: Chat agent too complex**
- **Mitigation**: Simple menu-driven interface
- **Mitigation**: Example queries in onboarding
- **Mitigation**: Fallback to search if confused

---

## Next Steps

### Week 1 Priorities
1. **Design Review**: Get feedback on alert creation flow
2. **Database Schema**: Finalize alerts + runs tables
3. **Alert Scheduler**: POC with APScheduler
4. **Email Templates**: Design weekly digest
5. **UI Components**: Build AlertCard + AlertModal

### Open Questions
1. Should alerts support multiple keywords (OR logic)?
2. Should we allow custom cron schedules for Pro users?
3. Should chat agent have voice message support?
4. Should we support Slack integration for teams?
5. Should we allow alert sharing/templates marketplace?

---

## Appendix: Example Alert Configurations

### Alert 1: Competitor Monitoring
```json
{
  "name": "Competitor: Notion",
  "query": "notion OR notion.so OR notionhq",
  "sources": ["reddit", "hackernews", "producthunt"],
  "filters": {
    "sentiment": "all",
    "min_engagement": 10,
    "exclude_keywords": ["spam", "promotional"]
  },
  "frequency": "daily",
  "channels": ["email", "telegram"]
}
```

### Alert 2: Pain Point Discovery
```json
{
  "name": "SaaS Pricing Pain Points",
  "query": "saas pricing OR subscription model OR pricing feedback",
  "sources": ["reddit", "hackernews"],
  "filters": {
    "sentiment": "negative",
    "min_engagement": 5
  },
  "frequency": "weekly",
  "channels": ["email"]
}
```

### Alert 3: Product Launch Monitoring
```json
{
  "name": "Product Launch: MyApp",
  "query": "myapp OR myapp.com OR \"my app\"",
  "sources": ["reddit", "hackernews", "producthunt"],
  "filters": {
    "sentiment": "all",
    "min_engagement": 1,
    "realtime": true
  },
  "frequency": "realtime",
  "channels": ["telegram", "whatsapp"]
}
```

---

**Document Version**: 1.0
**Last Updated**: 2026-02-01
**Author**: Claude (Product Design Assistant)
**Status**: Ready for Implementation
