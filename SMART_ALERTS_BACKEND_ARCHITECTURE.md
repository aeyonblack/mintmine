# Smart Alerts Backend Architecture

**Version**: 1.0
**Last Updated**: 2026-02-02
**Status**: Architecture Design

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Overview](#system-overview)
3. [Core Components](#core-components)
4. [Scheduling Architecture](#scheduling-architecture)
5. [Execution Pipeline](#execution-pipeline)
6. [Notification System](#notification-system)
7. [Data Models](#data-models)
8. [Reliability & Fault Tolerance](#reliability--fault-tolerance)
9. [Performance & Scalability](#performance--scalability)
10. [Monitoring & Observability](#monitoring--observability)
11. [Cost Optimization](#cost-optimization)
12. [Implementation Roadmap](#implementation-roadmap)

---

## Executive Summary

### Design Principles

1. **Simplicity First**: Use existing infrastructure, avoid premature optimization
2. **Decouple Everything**: Clean separation between scheduling, execution, and delivery
3. **Fail Gracefully**: Every component must handle failures without data loss
4. **Observable**: Full visibility into every alert execution
5. **Extensible**: Adding new notification channels should be trivial

### Key Design Decisions

| Decision                     | Choice                  | Rationale                                      |
| ---------------------------- | ----------------------- | ---------------------------------------------- |
| **Task Queue**               | Celery + Redis          | See detailed analysis below                    |
| **Scheduler**                | Celery Beat + Database  | Built-in, reliable, supports dynamic schedules |
| **Database**                 | PostgreSQL (existing)   | Already using it, ACID guarantees              |
| **Notification Abstraction** | Strategy Pattern        | Clean interface for multiple channels          |
| **Deduplication**            | Bloom Filter + DB       | Fast lookups, memory efficient                 |
| **Monitoring**               | Sentry + Custom Metrics | Error tracking + business metrics              |

### Architecture at a Glance

```
┌─────────────────────────────────────────────────────────────┐
│                     Alert Scheduler                          │
│              (Celery Beat + PostgreSQL)                      │
└──────────────────┬──────────────────────────────────────────┘
                   │ Schedules tasks every 1 min
                   ↓
┌─────────────────────────────────────────────────────────────┐
│                   Task Queue (Celery)                        │
│   Tasks: check_alerts, execute_alert, send_notification     │
└──────────────────┬──────────────────────────────────────────┘
                   │ Workers pick up tasks
                   ↓
┌─────────────────────────────────────────────────────────────┐
│                  Alert Executor                              │
│  • Fetch alert config                                        │
│  • Run search (reuse existing pipeline)                      │
│  • Deduplicate results                                       │
│  • Rank & filter results                                     │
└──────────────────┬──────────────────────────────────────────┘
                   │ Enqueue notification tasks
                   ↓
┌─────────────────────────────────────────────────────────────┐
│              Notification Dispatcher                         │
│   Strategy Pattern:                                          │
│   • EmailNotifier                                            │
│   • TelegramNotifier (future)                                │
│   • WhatsAppNotifier (future)                                │
└──────────────────┬──────────────────────────────────────────┘
                   │ Delivers via channel APIs
                   ↓
┌─────────────────────────────────────────────────────────────┐
│                External Services                             │
│   Email: SendGrid/AWS SES                                    │
│   Telegram: Bot API                                          │
│   WhatsApp: Twilio/Meta Business API                         │
└─────────────────────────────────────────────────────────────┘
```

---

## Message Broker: Redis vs RabbitMQ

### The Decision

**Chosen**: Redis (with caveats)

This is the most important infrastructure decision. Let's examine it thoroughly.

### Comparison Matrix

| Criteria                 | Redis                    | RabbitMQ                  | Winner   |
| ------------------------ | ------------------------ | ------------------------- | -------- |
| **Setup Complexity**     | ⭐⭐⭐⭐⭐ Simple        | ⭐⭐⭐ Moderate           | Redis    |
| **Durability**           | ⭐⭐ Weak (in-memory)    | ⭐⭐⭐⭐⭐ Strong (disk)  | RabbitMQ |
| **Performance**          | ⭐⭐⭐⭐⭐ ~100k msg/sec | ⭐⭐⭐⭐ ~50k msg/sec     | Redis    |
| **Operational Overhead** | ⭐⭐⭐⭐⭐ Low           | ⭐⭐⭐ Moderate           | Redis    |
| **Memory Usage**         | ⭐⭐⭐⭐ Low             | ⭐⭐⭐ Higher             | Redis    |
| **Observability**        | ⭐⭐⭐ Basic             | ⭐⭐⭐⭐⭐ Excellent (UI) | RabbitMQ |
| **Advanced Routing**     | ⭐⭐ Limited             | ⭐⭐⭐⭐⭐ Extensive      | RabbitMQ |
| **Dead Letter Queue**    | ⭐⭐ Manual              | ⭐⭐⭐⭐⭐ Built-in       | RabbitMQ |
| **Cost**                 | ⭐⭐⭐⭐⭐ $50/mo        | ⭐⭐⭐ $100/mo            | Redis    |
| **Already in Stack**     | ✅ Yes (cache)           | ❌ No                     | Redis    |

### Detailed Analysis

#### Redis Advantages

**1. Already in Infrastructure**

```python
# We're already using Redis for:
# - Bloom filters (deduplication)
# - Session storage
# - Rate limiting
# - Cache layer

# Adding task queue = no new infrastructure
```

**2. Simplicity**

```yaml
# docker-compose.yml (Redis only)
redis:
  image: redis:7-alpine
  ports:
    - "6379:6379"
  volumes:
    - redis_data:/data
```

vs.

```yaml
# docker-compose.yml (RabbitMQ)
rabbitmq:
  image: rabbitmq:3-management
  ports:
    - "5672:5672" # AMQP
    - "15672:15672" # Management UI
  environment:
    RABBITMQ_DEFAULT_USER: admin
    RABBITMQ_DEFAULT_PASS: ${RABBITMQ_PASSWORD}
  volumes:
    - rabbitmq_data:/var/lib/rabbitmq
```

**3. Performance**

- Redis: 100,000+ messages/sec (single-threaded)
- RabbitMQ: 50,000 messages/sec (with persistence)
- Our load: 200 tasks/minute peak = 3.3 tasks/sec
- **Both are massive overkill**, but Redis is simpler

**4. Lower Operational Overhead**

```bash
# Redis monitoring
redis-cli INFO stats

# RabbitMQ monitoring
rabbitmqctl list_queues
rabbitmqctl list_connections
rabbitmqctl cluster_status
# ... many more commands
```

**5. Cost**

- Redis Cloud (256 MB): $50/month
- CloudAMQP (RabbitMQ): $100/month
- Difference: $600/year saved

#### RabbitMQ Advantages

**1. Durability (The Big One)**

```python
# Redis: Tasks lost if Redis crashes
# Scenario:
# 1. 100 alerts queued
# 2. Redis crashes before workers process them
# 3. All 100 tasks lost forever

# RabbitMQ: Tasks persisted to disk
# Scenario:
# 1. 100 alerts queued with durable=True
# 2. RabbitMQ crashes
# 3. After restart, all 100 tasks recovered
```

**This is a real concern.** But let's examine impact:

```python
# Impact Analysis for Redis Task Loss

# Best case: Redis crashes during low activity
# - 10 alerts lost
# - Celery Beat re-queues them in 1 minute
# - Users see 1-2 minute delay
# - Impact: Minor

# Worst case: Redis crashes during peak
# - 1000 alerts lost (unlikely, but possible)
# - Celery Beat re-queues them in 1 minute
# - All 1000 execute within next 5 minutes
# - Impact: Moderate delay, no data loss

# Critical insight: Alerts are idempotent!
# - Safe to run multiple times
# - Celery Beat = automatic retry mechanism
# - Deduplication prevents duplicate notifications
```

**2. Better Observability**

RabbitMQ Management UI shows:

- Queue depths in real-time
- Message rates (in/out)
- Consumer utilization
- Dead letter queue stats
- Connection details

Redis monitoring is basic:

```bash
redis-cli INFO stats | grep instantaneous
# instantaneous_ops_per_sec:42
# instantaneous_input_kbps:1.23
```

**3. Built-in Dead Letter Queue**

```python
# RabbitMQ: DLQ is first-class
from celery import Celery

app = Celery(
    broker_url='amqp://localhost',
    task_reject_on_worker_lost=True,
    task_acks_late=True
)

# Failed tasks automatically route to DLQ
# Can inspect and replay them later
```

```python
# Redis: Manual DLQ implementation
@app.task(bind=True, max_retries=3)
def execute_alert(self, alert_id):
    try:
        # ... task logic
    except Exception as e:
        if self.request.retries >= self.max_retries:
            # Manual DLQ
            store_in_dlq(self.request.id, alert_id, str(e))
        raise self.retry(exc=e)
```

**4. Complex Routing (We Don't Need This)**

RabbitMQ supports:

- Topic exchanges
- Fanout exchanges
- Header-based routing
- Priority queues

Our needs:

- Simple FIFO queue
- High-priority queue (realtime alerts)
- That's it

### The Verdict: Redis (For Now)

**Why Redis wins for our use case:**

1. **Durability is less critical** because:
   - Celery Beat re-queues alerts every minute
   - Alerts are idempotent (safe to run multiple times)
   - No user data lost (results saved to DB after execution)
   - Worst case: 1-2 minute delay

2. **Simpler operations** = faster development
   - One less service to monitor
   - One less service to scale
   - One less service to debug at 3 AM

3. **Cost effective**
   - $50/month vs $100/month
   - Small savings now, matters at scale

4. **Already in stack**
   - Reduces infrastructure complexity
   - Team already knows Redis

5. **Performance is overkill for both**
   - 3 tasks/sec << 50,000 tasks/sec (RabbitMQ)
   - 3 tasks/sec << 100,000 tasks/sec (Redis)

### When to Switch to RabbitMQ

**Trigger conditions:**

1. **Scale exceeds 10,000 concurrent tasks**
   - Redis queue depth > 10aaak consistently
   - Memory pressure on Redis instance

2. **Durability becomes critical**
   - SLA requirements: 99.99% uptime
   - Regulatory requirements (finance, healthcare)
   - Alerts generate revenue (billing events)

3. **Complex routing needed**
   - Priority queues for different alert tiers
   - Topic-based routing (by source, by urgency)
   - Multiple consumer patterns

4. **Team grows**
   - Dedicated DevOps team can handle RabbitMQ complexity
   - 24/7 on-call rotation established

### Migration Path (Redis → RabbitMQ)

If we need to switch later, it's straightforward:

```python
# Step 1: Change broker URL in config
# OLD
CELERY_BROKER_URL = "redis://localhost:6379/0"

# NEW
CELERY_BROKER_URL = "amqp://user:pass@localhost:5672//"

# Step 2: Update Celery config
app = Celery(
    broker_url=settings.CELERY_BROKER_URL,
    # RabbitMQ-specific settings
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    broker_connection_retry_on_startup=True
)

# Step 3: Deploy RabbitMQ
docker-compose up -d rabbitmq

# Step 4: Restart workers
# No code changes needed!
```

**Migration time**: 2-4 hours
**Risk**: Low (Celery abstracts broker differences)

### Hybrid Approach (Best of Both Worlds?)

**Option: Use both!**

```python
# Redis for high-throughput, low-priority tasks
celery_app = Celery(
    broker_url='redis://localhost:6379/0',
    result_backend='redis://localhost:6379/1'
)

# RabbitMQ for critical, low-volume tasks
critical_app = Celery(
    broker_url='amqp://localhost:5672',
    result_backend='redis://localhost:6379/1'
)

# Route tasks by importance
@celery_app.task  # Redis queue
def send_notification(alert_id):
    # Email/Telegram notifications (can tolerate loss)
    pass

@critical_app.task  # RabbitMQ queue
def process_payment(user_id, amount):
    # Billing events (cannot tolerate loss)
    pass
```

**Verdict on hybrid**: Over-engineering for now, but good future option

### Mitigations for Redis Durability

If we stick with Redis, here's how to minimize risk:

**1. Redis Persistence (AOF)**

```conf
# redis.conf
appendonly yes
appendfsync everysec  # Flush to disk every second
```

- Worst-case loss: 1 second of tasks
- Performance hit: ~10% slower writes
- Recommendation: **Enable this**

**2. Redis Replication**

```yaml
# docker-compose.yml
redis-master:
  image: redis:7

redis-replica:
  image: redis:7
  command: redis-server --replicaof redis-master 6379
```

- Automatic failover with Redis Sentinel
- Recommendation: **Enable in production**

**3. Monitoring & Alerts**

```python
# Alert if Redis queue depth > 1000
if redis.llen('celery') > 1000:
    send_ops_alert("Celery queue backing up!")

# Alert if Redis memory > 80%
if redis.info()['used_memory_pct'] > 80:
    send_ops_alert("Redis memory high!")
```

- Recommendation: **Set up day 1**

**4. Graceful Degradation**

```python
# If Redis unavailable, write to PostgreSQL queue
try:
    execute_alert.delay(alert_id)
except RedisConnectionError:
    # Fallback: Write to DB queue
    PendingAlert.create(alert_id=alert_id, retry_at=now())
    logger.error("Redis down, using DB queue fallback")
```

- Recommendation: **Implement in Phase 2**

### Final Recommendation

**Start with Redis + AOF + Replication**

```python
# Configuration for production-ready Redis
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"

# Redis persistence
REDIS_PERSISTENCE = "aof"  # Append-only file
REDIS_AOF_FSYNC = "everysec"  # Sync every second

# High availability
REDIS_REPLICATION = True
REDIS_SENTINEL_ENABLED = True

# Monitoring
REDIS_MAXMEMORY = "4gb"
REDIS_MAXMEMORY_POLICY = "allkeys-lru"
```

**Switch to RabbitMQ if**:

- Scale > 10k concurrent tasks
- SLA requirements demand 99.99% durability
- Investors/customers require it
- Revenue depends on alert delivery

---

## System Overview

### High-Level Flow

```python
# Pseudocode for complete flow
async def alert_lifecycle():
    # 1. SCHEDULING (Runs every minute)
    alerts_to_check = db.query("""
        SELECT * FROM alerts
        WHERE enabled = true
        AND next_run_at <= NOW()
    """)

    for alert in alerts_to_check:
        # Enqueue execution task
        execute_alert.delay(alert.id)

    # 2. EXECUTION (Celery worker picks up task)
    async def execute_alert(alert_id):
        alert = db.get_alert(alert_id)

        # Run search using existing pipeline
        results = await search_service.search(
            query=alert.query,
            sources=alert.sources,
            filters=alert.filters
        )

        # Deduplicate against history
        new_results = deduplicate(results, alert.last_result_ids)

        if len(new_results) == 0:
            # No new results, update next_run_at and exit
            db.update_alert_next_run(alert)
            return

        # Rank and filter results
        ranked_results = rank_results(new_results, alert)

        # Save run history
        run = db.create_alert_run(
            alert_id=alert.id,
            results_found=len(new_results),
            status="success"
        )

        # 3. NOTIFICATION (Enqueue per channel)
        for channel in alert.enabled_channels:
            send_notification.delay(
                alert_id=alert.id,
                run_id=run.id,
                channel=channel,
                results=ranked_results[:10]  # Top 10
            )

    # 4. DELIVERY (Celery worker picks up task)
    async def send_notification(alert_id, run_id, channel, results):
        # Get notifier for channel
        notifier = NotifierFactory.get(channel)

        # Format message
        message = notifier.format_message(alert, results)

        # Send with retry logic
        try:
            delivery_id = await notifier.send(message)
            db.track_delivery(run_id, channel, "sent", delivery_id)
        except Exception as e:
            db.track_delivery(run_id, channel, "failed", error=str(e))
            raise  # Celery will retry
```

### Key Characteristics

- **Async by default**: All operations are async to maximize throughput
- **Queue-based**: Tasks are queued, workers process them independently
- **Idempotent**: Same task can run multiple times safely
- **Traceable**: Every alert run gets a UUID, full audit trail
- **Decoupled**: Scheduling → Execution → Notification are independent

---

## Core Components

### 1. Alert Scheduler

**Purpose**: Determine when to run each alert based on frequency and timezone.

**Technology Choice: Celery Beat + PostgreSQL Schedule**

**Why Celery Beat?**

- ✅ Built into Celery ecosystem (we already need Celery for workers)
- ✅ Supports dynamic schedules (read from DB)
- ✅ Battle-tested, used by millions of applications
- ✅ No additional infrastructure required

**Alternatives Considered:**

| Option              | Pros                         | Cons                                   | Verdict             |
| ------------------- | ---------------------------- | -------------------------------------- | ------------------- |
| **Cron jobs**       | Simple, OS-level             | Hard to scale, no dynamic schedules    | ❌ Not flexible     |
| **APScheduler**     | Lightweight, Python-native   | Requires separate process, less mature | ⚠️ Could work       |
| **AWS EventBridge** | Fully managed, reliable      | Vendor lock-in, additional cost        | ⚠️ Over-engineering |
| **Temporal**        | Workflow engine, bulletproof | Heavy, complex, overkill               | ❌ Too complex      |
| **Celery Beat**     | Proven, integrated           | Requires Redis/RabbitMQ                | ✅ **Winner**       |

**Implementation Strategy:**

```python
# app/services/alerts/scheduler.py

from celery import Celery
from celery.schedules import crontab
from datetime import datetime, timedelta

app = Celery('mintmine')

@app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    """
    Run alert checker every 1 minute.

    This is the ONLY scheduled task. It checks DB for alerts
    that need to run and enqueues them.
    """
    sender.add_periodic_task(
        60.0,  # Every 60 seconds
        check_alerts_due.s(),
        name='check-alerts-due'
    )

@app.task
def check_alerts_due():
    """
    Find all alerts that should run now and enqueue execution tasks.

    Algorithm:
    1. Query alerts where next_run_at <= NOW() AND enabled = true
    2. For each alert, enqueue execute_alert.delay(alert_id)
    3. Update alert.next_run_at based on frequency

    This function is idempotent and safe to run multiple times.
    """
    from app.models import Alert
    from app.services.alerts.executor import execute_alert

    # Atomic query: get and lock alerts due now
    alerts_due = Alert.query.filter(
        Alert.enabled == True,
        Alert.next_run_at <= datetime.utcnow()
    ).with_for_update(skip_locked=True).all()

    for alert in alerts_due:
        # Enqueue execution task
        execute_alert.delay(alert.id)

        # Immediately update next_run_at to prevent double-execution
        alert.next_run_at = calculate_next_run(alert)
        db.session.commit()

    return len(alerts_due)

def calculate_next_run(alert: Alert) -> datetime:
    """
    Calculate next run time based on frequency and user timezone.

    Frequencies:
    - daily: Next day at 9 AM user timezone
    - weekly: Next Monday at 9 AM user timezone
    - realtime: 15 minutes from now (Pro only)
    """
    user_tz = pytz.timezone(alert.user.timezone or 'UTC')
    now = datetime.now(user_tz)

    if alert.frequency == 'daily':
        # Next day at 9 AM
        next_run = (now + timedelta(days=1)).replace(
            hour=9, minute=0, second=0, microsecond=0
        )
    elif alert.frequency == 'weekly':
        # Next Monday at 9 AM
        days_ahead = 7 - now.weekday()  # 0 = Monday
        next_run = (now + timedelta(days=days_ahead)).replace(
            hour=9, minute=0, second=0, microsecond=0
        )
    elif alert.frequency == 'realtime':
        # 15 minutes from now
        next_run = now + timedelta(minutes=15)

    return next_run.astimezone(pytz.UTC)
```

**Why This Design?**

1. **Single scheduled task**: Only `check_alerts_due` runs on a schedule. Everything else is queued.
2. **Database-driven**: Alert schedules live in PostgreSQL, easy to update dynamically.
3. **Skip locked**: Prevents concurrent executions if checker runs slow.
4. **Timezone-aware**: Uses user's timezone for "9 AM" scheduling.

**Scalability Considerations:**

- **Current scale**: 1,000 alerts checked per minute = no problem
- **Future scale**: 100,000 alerts → batch processing (query in chunks of 1000)
- **Horizontal scaling**: Run multiple Celery Beat instances with leader election

---

### 2. Alert Executor

**Purpose**: Run the search, deduplicate results, and prepare for notification.

**Design Philosophy**: Reuse 100% of existing search infrastructure.

```python
# app/services/alerts/executor.py

from app.services.search.pipeline import SearchPipeline
from app.services.alerts.deduplicator import ResultDeduplicator
from app.models import Alert, AlertRun
import uuid

@app.task(bind=True, max_retries=3, default_retry_delay=60)
def execute_alert(self, alert_id: str):
    """
    Execute an alert: search, deduplicate, enqueue notifications.

    This is the core execution logic. It's idempotent and retryable.

    Args:
        alert_id: UUID of the alert to execute

    Returns:
        AlertRun ID if successful, None if no new results

    Raises:
        Retries automatically on transient failures
    """
    try:
        # 1. Load alert config
        alert = Alert.query.get(alert_id)
        if not alert or not alert.enabled:
            return None

        # 2. Run search (reuse existing pipeline)
        search_pipeline = SearchPipeline()
        search_results = await search_pipeline.execute(
            query=alert.query,
            sources=alert.sources,
            mode="keyword",  # Alerts always use keyword mode
            filters={
                "time_range": alert.time_range or "week",
                "min_engagement": alert.min_engagement or 5,
                "sentiment": alert.sentiment_filter,
                "subreddits": alert.subreddits,
            }
        )

        # 3. Deduplicate against previous runs
        deduplicator = ResultDeduplicator(alert)
        new_results = deduplicator.filter_seen(search_results.results)

        if len(new_results) == 0:
            # No new results, log and exit
            logger.info(f"Alert {alert_id}: No new results")
            return None

        # 4. Rank results by relevance + engagement
        ranked_results = rank_and_filter_results(
            new_results,
            alert.max_results or 50
        )

        # 5. Create alert run record
        run = AlertRun(
            id=str(uuid.uuid4()),
            alert_id=alert.id,
            results_found=len(new_results),
            results_sent=min(len(ranked_results), 10),  # Top 10
            status="success",
            execution_time_ms=(datetime.utcnow() - start_time).total_seconds() * 1000
        )
        db.session.add(run)
        db.session.commit()

        # 6. Update alert's last_result_ids for future deduplication
        alert.last_result_ids = [r.id for r in ranked_results[:100]]
        alert.total_results_sent += run.results_sent
        alert.last_run_at = datetime.utcnow()
        db.session.commit()

        # 7. Enqueue notification tasks (one per channel)
        for channel in alert.get_enabled_channels():
            send_notification.delay(
                alert_id=alert.id,
                run_id=run.id,
                channel=channel,
                results=ranked_results[:10]  # Serialize top 10
            )

        return run.id

    except Exception as e:
        # Log error and retry
        logger.error(f"Alert {alert_id} execution failed: {e}")
        self.retry(exc=e)

def rank_and_filter_results(results: list, max_results: int) -> list:
    """
    Rank results by composite score: relevance * engagement.

    Score formula:
    - Engagement score: log(upvotes + 1) * 0.7 + log(comments + 1) * 0.3
    - Recency boost: Results from last 24h get 1.5x multiplier
    - Quality filter: Remove results with <5 upvotes (likely spam)
    """
    scored_results = []

    for result in results:
        # Base engagement score
        upvotes = result.engagement.get("upvotes", 0)
        comments = result.engagement.get("comments", 0)
        engagement_score = math.log(upvotes + 1) * 0.7 + math.log(comments + 1) * 0.3

        # Recency boost
        age_hours = (datetime.utcnow() - result.date).total_seconds() / 3600
        recency_multiplier = 1.5 if age_hours < 24 else 1.0

        # Final score
        score = engagement_score * recency_multiplier
        scored_results.append((score, result))

    # Sort by score descending
    scored_results.sort(key=lambda x: x[0], reverse=True)

    # Return top N results
    return [r for _, r in scored_results[:max_results]]
```

**Key Design Decisions:**

1. **Reuse search pipeline**: Don't rebuild search logic, wrap existing pipeline
2. **Deduplication**: Critical for user experience (no repeat notifications)
3. **Ranking**: Simple but effective scoring algorithm
4. **Idempotent**: Can run same alert multiple times safely
5. **Retryable**: Celery auto-retries on transient failures

---

### 3. Deduplication System

**Purpose**: Ensure users don't receive duplicate notifications for same content.

**Challenge**: Search results can appear multiple times (reposts, cross-posts, trending again).

**Solution: Hybrid Approach**

```python
# app/services/alerts/deduplicator.py

from typing import List
from app.models import Alert
import hashlib
from redis import Redis

class ResultDeduplicator:
    """
    Deduplicate search results against alert history.

    Strategy:
    1. Bloom filter (Redis) for fast negative lookups
    2. PostgreSQL for authoritative dedup storage

    Why hybrid?
    - Bloom filter: O(1) lookups, extremely fast, low memory
    - PostgreSQL: Source of truth, handles edge cases
    """

    def __init__(self, alert: Alert):
        self.alert = alert
        self.redis = Redis.from_url(settings.REDIS_URL)
        self.bloom_key = f"alert:{alert.id}:seen_ids"

    def filter_seen(self, results: List[dict]) -> List[dict]:
        """
        Remove results that user has already seen.

        Algorithm:
        1. Check bloom filter (fast path)
        2. If NOT in bloom, check PostgreSQL (slow path)
        3. Add new results to bloom filter

        Returns only truly new results.
        """
        new_results = []

        for result in results:
            result_id = result["id"]

            # Fast path: Check bloom filter
            if self._is_in_bloom(result_id):
                # Likely seen, skip
                continue

            # Slow path: Check database
            if result_id in self.alert.last_result_ids:
                # Definitely seen, add to bloom and skip
                self._add_to_bloom(result_id)
                continue

            # New result!
            new_results.append(result)
            self._add_to_bloom(result_id)

        return new_results

    def _is_in_bloom(self, result_id: str) -> bool:
        """Check if ID exists in bloom filter."""
        return self.redis.getbit(self.bloom_key, self._hash(result_id)) == 1

    def _add_to_bloom(self, result_id: str):
        """Add ID to bloom filter."""
        self.redis.setbit(self.bloom_key, self._hash(result_id), 1)
        # Set expiry: 30 days (older results naturally expire)
        self.redis.expire(self.bloom_key, 60 * 60 * 24 * 30)

    def _hash(self, result_id: str) -> int:
        """Hash result ID to bloom filter bit position."""
        hash_bytes = hashlib.sha256(result_id.encode()).digest()
        return int.from_bytes(hash_bytes[:4], 'big') % (2**20)  # 1M bits
```

**Why This Design?**

1. **Bloom filter first**: 99% of checks hit Redis (sub-millisecond)
2. **PostgreSQL backup**: Handles false positives from bloom filter
3. **Auto-expiry**: Old results naturally expire after 30 days
4. **Memory efficient**: 1M bits = 125KB per alert

**Alternatives Considered:**

| Approach              | Pros             | Cons                     | Verdict               |
| --------------------- | ---------------- | ------------------------ | --------------------- |
| **DB only**           | Simple, accurate | Slow for large history   | ❌ Too slow           |
| **Bloom filter only** | Ultra fast       | False positives possible | ⚠️ Risky              |
| **Hybrid (chosen)**   | Fast + accurate  | Slightly complex         | ✅ **Winner**         |
| **Redis Set**         | Fast, accurate   | High memory usage        | ⚠️ Expensive at scale |

---

### 4. Notification System

**Purpose**: Deliver alert results via multiple channels (email, Telegram, WhatsApp).

**Design Philosophy**: Strategy pattern for channel abstraction.

```python
# app/services/alerts/notifiers/base.py

from abc import ABC, abstractmethod
from typing import List, Dict
from app.models import Alert, AlertRun

class BaseNotifier(ABC):
    """
    Abstract base class for notification channels.

    All notifiers must implement:
    - format_message(): Convert results to channel-specific format
    - send(): Deliver message via channel API
    - supports_retry(): Whether channel supports automatic retry
    """

    @abstractmethod
    async def format_message(
        self,
        alert: Alert,
        results: List[Dict]
    ) -> Dict:
        """
        Format search results for this channel.

        Returns:
            Channel-specific message payload
        """
        pass

    @abstractmethod
    async def send(
        self,
        message: Dict,
        recipient: str
    ) -> str:
        """
        Send message via channel API.

        Args:
            message: Formatted message payload
            recipient: Channel-specific recipient ID

        Returns:
            Delivery ID from channel provider

        Raises:
            NotificationError: On delivery failure
        """
        pass

    @abstractmethod
    def supports_retry(self) -> bool:
        """Whether this channel supports automatic retry."""
        pass
```

**Email Notifier Implementation:**

```python
# app/services/alerts/notifiers/email.py

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from app.services.alerts.notifiers.base import BaseNotifier

class EmailNotifier(BaseNotifier):
    """
    Email notification via SendGrid.

    Features:
    - HTML templates with Jinja2
    - Click tracking for engagement metrics
    - Unsubscribe links per alert
    """

    def __init__(self):
        self.client = SendGridAPIClient(settings.SENDGRID_API_KEY)

    async def format_message(self, alert: Alert, results: List[Dict]) -> Dict:
        """
        Format results as HTML email using template.
        """
        template = self._load_template("alert_digest.html")

        # Compute sentiment summary
        sentiment_summary = self._compute_sentiment(results)

        # Top 3 mentions
        top_mentions = results[:3]

        html_content = template.render(
            alert_name=alert.name,
            results=top_mentions,
            total_new=len(results),
            sentiment=sentiment_summary,
            view_all_url=f"{settings.APP_URL}/app/alerts/{alert.id}",
            unsubscribe_url=f"{settings.APP_URL}/api/alerts/{alert.id}/unsubscribe"
        )

        return {
            "subject": f"[MintMine] {len(results)} new mentions for \"{alert.name}\" 🔔",
            "html": html_content,
            "from_email": "alerts@mintmine.app",
            "to_email": alert.user.email,
            "reply_to": "noreply@mintmine.app"
        }

    async def send(self, message: Dict, recipient: str) -> str:
        """
        Send email via SendGrid.
        """
        mail = Mail(
            from_email=message["from_email"],
            to_emails=message["to_email"],
            subject=message["subject"],
            html_content=message["html"]
        )

        # Add custom headers for tracking
        mail.add_custom_arg("alert_id", message.get("alert_id"))
        mail.add_custom_arg("run_id", message.get("run_id"))

        response = self.client.send(mail)

        if response.status_code not in [200, 202]:
            raise NotificationError(f"SendGrid failed: {response.body}")

        return response.headers.get("X-Message-Id")

    def supports_retry(self) -> bool:
        return True  # SendGrid has built-in retry logic
```

**Notifier Factory:**

```python
# app/services/alerts/notifiers/factory.py

from app.services.alerts.notifiers.email import EmailNotifier
from app.services.alerts.notifiers.telegram import TelegramNotifier
from app.services.alerts.notifiers.whatsapp import WhatsAppNotifier

class NotifierFactory:
    """
    Factory for creating channel-specific notifiers.

    Adding a new channel:
    1. Create notifier class (inherit BaseNotifier)
    2. Register in _NOTIFIERS dict
    3. Done! No other changes needed.
    """

    _NOTIFIERS = {
        "email": EmailNotifier,
        "telegram": TelegramNotifier,
        "whatsapp": WhatsAppNotifier,
    }

    @classmethod
    def get(cls, channel: str) -> BaseNotifier:
        """Get notifier instance for channel."""
        notifier_class = cls._NOTIFIERS.get(channel)
        if not notifier_class:
            raise ValueError(f"Unknown channel: {channel}")
        return notifier_class()

    @classmethod
    def register(cls, channel: str, notifier_class: type):
        """Register a new notifier (for plugins/extensions)."""
        cls._NOTIFIERS[channel] = notifier_class
```

**Notification Task:**

```python
# app/services/alerts/notifier_task.py

@app.task(bind=True, max_retries=5, default_retry_delay=300)
async def send_notification(
    self,
    alert_id: str,
    run_id: str,
    channel: str,
    results: List[Dict]
):
    """
    Send notification via specified channel.

    Retries:
    - Email: 5 retries with exponential backoff
    - Telegram/WhatsApp: 3 retries (faster failure)

    Tracking:
    - Logs every attempt to notification_deliveries table
    - Tracks delivery status: pending → sent → delivered → failed
    """
    from app.models import Alert, NotificationDelivery
    from app.services.alerts.notifiers.factory import NotifierFactory

    try:
        # Load alert
        alert = Alert.query.get(alert_id)

        # Get notifier for channel
        notifier = NotifierFactory.get(channel)

        # Format message
        message = await notifier.format_message(alert, results)
        message["alert_id"] = alert_id
        message["run_id"] = run_id

        # Get recipient ID (email, telegram chat_id, whatsapp number)
        recipient = alert.user.get_channel_id(channel)

        # Send with channel-specific logic
        delivery_id = await notifier.send(message, recipient)

        # Track successful delivery
        delivery = NotificationDelivery(
            id=str(uuid.uuid4()),
            alert_run_id=run_id,
            channel=channel,
            status="sent",
            provider_id=delivery_id,
            delivered_at=datetime.utcnow()
        )
        db.session.add(delivery)
        db.session.commit()

        logger.info(f"Notification sent: {channel} → {recipient}")
        return delivery.id

    except Exception as e:
        # Track failed delivery
        delivery = NotificationDelivery(
            id=str(uuid.uuid4()),
            alert_run_id=run_id,
            channel=channel,
            status="failed",
            error_message=str(e)
        )
        db.session.add(delivery)
        db.session.commit()

        # Retry if channel supports it
        if notifier.supports_retry():
            logger.warning(f"Notification failed, retrying: {e}")
            self.retry(exc=e)
        else:
            logger.error(f"Notification failed permanently: {e}")
            raise
```

**Why This Design?**

1. **Strategy pattern**: Each channel is a plugin, easy to add new ones
2. **Separation of concerns**: Formatting vs. delivery are separate
3. **Retry logic**: Per-channel retry strategies
4. **Tracking**: Full audit trail of every notification attempt
5. **Extensible**: Third-party plugins can register custom notifiers

---

## Data Models

### Database Schema

```sql
-- ============================================
-- ALERTS TABLE
-- ============================================
CREATE TABLE alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Alert configuration
    name VARCHAR(255) NOT NULL,
    query TEXT NOT NULL,
    sources TEXT[] NOT NULL,  -- ['reddit', 'hackernews']
    mode VARCHAR(20) DEFAULT 'keyword',  -- keyword | conversation

    -- Filters (stored as JSONB for flexibility)
    filters JSONB DEFAULT '{}',
    -- Example: {"sentiment": "negative", "min_engagement": 10, "subreddits": ["SaaS"]}

    -- Schedule
    frequency VARCHAR(20) NOT NULL,  -- daily | weekly | realtime
    timezone VARCHAR(50) DEFAULT 'UTC',
    next_run_at TIMESTAMP NOT NULL,

    -- Status
    enabled BOOLEAN DEFAULT true,

    -- Notification channels
    email_enabled BOOLEAN DEFAULT true,
    telegram_enabled BOOLEAN DEFAULT false,
    whatsapp_enabled BOOLEAN DEFAULT false,

    -- Deduplication (last 100 result IDs)
    last_result_ids TEXT[] DEFAULT ARRAY[]::TEXT[],

    -- Tracking
    last_run_at TIMESTAMP,
    total_results_sent INTEGER DEFAULT 0,

    -- Metadata
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),

    -- Indexes
    INDEX idx_alerts_next_run (next_run_at) WHERE enabled = true,
    INDEX idx_alerts_user (user_id)
);

-- ============================================
-- ALERT RUNS TABLE (History)
-- ============================================
CREATE TABLE alert_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    alert_id UUID NOT NULL REFERENCES alerts(id) ON DELETE CASCADE,

    -- Execution results
    results_found INTEGER NOT NULL,
    results_sent INTEGER NOT NULL,

    -- Status
    status VARCHAR(20) NOT NULL,  -- success | no_results | error
    error_message TEXT,

    -- Performance
    execution_time_ms INTEGER,

    -- Timing
    started_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP,

    -- Indexes
    INDEX idx_alert_runs_alert (alert_id, started_at DESC),
    INDEX idx_alert_runs_status (status) WHERE status = 'error'
);

-- ============================================
-- NOTIFICATION DELIVERIES TABLE
-- ============================================
CREATE TABLE notification_deliveries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    alert_run_id UUID NOT NULL REFERENCES alert_runs(id) ON DELETE CASCADE,

    -- Channel
    channel VARCHAR(20) NOT NULL,  -- email | telegram | whatsapp

    -- Status
    status VARCHAR(20) NOT NULL,  -- pending | sent | delivered | opened | clicked | failed
    provider_id VARCHAR(255),  -- Message ID from SendGrid/Telegram/Twilio
    error_message TEXT,

    -- Timing
    sent_at TIMESTAMP,
    delivered_at TIMESTAMP,
    opened_at TIMESTAMP,
    clicked_at TIMESTAMP,

    -- Retries
    retry_count INTEGER DEFAULT 0,

    created_at TIMESTAMP DEFAULT NOW(),

    -- Indexes
    INDEX idx_deliveries_run (alert_run_id),
    INDEX idx_deliveries_status (status, channel),
    INDEX idx_deliveries_tracking (provider_id) WHERE provider_id IS NOT NULL
);

-- ============================================
-- ANALYTICS VIEWS
-- ============================================

-- Alert performance summary
CREATE VIEW alert_performance AS
SELECT
    a.id,
    a.name,
    a.user_id,
    COUNT(ar.id) as total_runs,
    SUM(ar.results_sent) as total_results_sent,
    AVG(ar.execution_time_ms) as avg_execution_time_ms,
    MAX(ar.started_at) as last_run_at
FROM alerts a
LEFT JOIN alert_runs ar ON a.id = ar.alert_id
WHERE ar.status = 'success'
GROUP BY a.id;

-- Notification delivery rates
CREATE VIEW notification_stats AS
SELECT
    channel,
    COUNT(*) as total_sent,
    COUNT(*) FILTER (WHERE status = 'delivered') as delivered_count,
    COUNT(*) FILTER (WHERE status = 'opened') as opened_count,
    COUNT(*) FILTER (WHERE status = 'clicked') as clicked_count,
    COUNT(*) FILTER (WHERE status = 'failed') as failed_count,
    ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'delivered') / NULLIF(COUNT(*), 0), 2) as delivery_rate,
    ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'opened') / NULLIF(COUNT(*), 0), 2) as open_rate,
    ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'clicked') / NULLIF(COUNT(*), 0), 2) as click_rate
FROM notification_deliveries
GROUP BY channel;
```

### SQLAlchemy Models

```python
# app/models/alert.py

from sqlalchemy import Column, String, Boolean, ARRAY, DateTime, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import uuid

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    # Configuration
    name = Column(String(255), nullable=False)
    query = Column(String, nullable=False)
    sources = Column(ARRAY(String), nullable=False)
    mode = Column(String(20), default="keyword")
    filters = Column(JSON, default={})

    # Schedule
    frequency = Column(String(20), nullable=False)
    timezone = Column(String(50), default="UTC")
    next_run_at = Column(DateTime, nullable=False, index=True)

    # Status
    enabled = Column(Boolean, default=True)

    # Channels
    email_enabled = Column(Boolean, default=True)
    telegram_enabled = Column(Boolean, default=False)
    whatsapp_enabled = Column(Boolean, default=False)

    # Deduplication
    last_result_ids = Column(ARRAY(String), default=[])

    # Tracking
    last_run_at = Column(DateTime)
    total_results_sent = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def get_enabled_channels(self) -> List[str]:
        """Return list of enabled notification channels."""
        channels = []
        if self.email_enabled:
            channels.append("email")
        if self.telegram_enabled:
            channels.append("telegram")
        if self.whatsapp_enabled:
            channels.append("whatsapp")
        return channels
```

---

## Reliability & Fault Tolerance

### Error Handling Strategy

```python
# app/services/alerts/error_handler.py

from enum import Enum
from typing import Optional
import logging

class ErrorSeverity(Enum):
    TRANSIENT = "transient"  # Retry automatically
    PERMANENT = "permanent"  # Don't retry, alert user
    CRITICAL = "critical"    # System-wide issue, page ops

class AlertErrorHandler:
    """
    Centralized error handling for alert system.

    Responsibilities:
    - Classify errors by severity
    - Decide retry strategy
    - Log to appropriate monitoring system
    - Notify users when needed
    """

    @staticmethod
    def handle_execution_error(
        alert_id: str,
        error: Exception,
        context: dict
    ) -> ErrorSeverity:
        """
        Handle error during alert execution.

        Returns severity to determine retry strategy.
        """
        error_name = type(error).__name__

        # Transient errors (retry automatically)
        if error_name in ["ConnectionError", "Timeout", "HTTPError"]:
            logger.warning(f"Transient error in alert {alert_id}: {error}")
            return ErrorSeverity.TRANSIENT

        # Permanent errors (don't retry)
        if error_name in ["InvalidQuery", "SourceNotFound"]:
            logger.error(f"Permanent error in alert {alert_id}: {error}")
            AlertErrorHandler._notify_user(alert_id, error)
            return ErrorSeverity.PERMANENT

        # Critical errors (page ops)
        if error_name in ["DatabaseError", "RedisConnectionError"]:
            logger.critical(f"Critical error in alert {alert_id}: {error}")
            AlertErrorHandler._page_ops(error, context)
            return ErrorSeverity.CRITICAL

        # Unknown error, treat as transient
        logger.warning(f"Unknown error in alert {alert_id}: {error}")
        return ErrorSeverity.TRANSIENT

    @staticmethod
    def _notify_user(alert_id: str, error: Exception):
        """Send email to user about alert failure."""
        # TODO: Implement user notification
        pass

    @staticmethod
    def _page_ops(error: Exception, context: dict):
        """Page on-call engineer via PagerDuty/Opsgenie."""
        # TODO: Implement ops paging
        pass
```

### Retry Strategies

| Component             | Retry Strategy | Max Retries | Backoff             |
| --------------------- | -------------- | ----------- | ------------------- |
| **Alert Execution**   | Exponential    | 3           | 60s → 300s → 900s   |
| **Email Delivery**    | Exponential    | 5           | 300s → 900s → 1800s |
| **Telegram Delivery** | Linear         | 3           | 60s → 60s → 60s     |
| **WhatsApp Delivery** | Linear         | 3           | 60s → 60s → 60s     |
| **Database Queries**  | Immediate      | 2           | 0s → 1s             |

### Dead Letter Queue

```python
# app/services/alerts/dlq.py

@app.task
def handle_failed_task(task_id: str, task_name: str, args: tuple, kwargs: dict, exception: str):
    """
    Dead letter queue handler for permanently failed tasks.

    Triggered after max retries exhausted.

    Actions:
    1. Log to DLQ table
    2. Send alert to ops
    3. Notify user if user-facing
    """
    from app.models import DeadLetterQueue

    dlq_entry = DeadLetterQueue(
        task_id=task_id,
        task_name=task_name,
        args=str(args),
        kwargs=str(kwargs),
        exception=exception,
        created_at=datetime.utcnow()
    )
    db.session.add(dlq_entry)
    db.session.commit()

    # Alert ops
    logger.error(f"Task failed permanently: {task_name} - {exception}")

    # TODO: Send to Sentry/DataDog
```

---

## Performance & Scalability

### Current Scale (MVP)

```
Users: 1,000
Alerts: 5,000 (5 per user avg)
Executions per day: 5,000 (daily frequency)
Notifications per day: 5,000 (email only)

Hardware Requirements:
- Celery workers: 2 processes (2 CPU cores)
- Redis: 256 MB memory
- PostgreSQL: 2 GB storage
- Estimated cost: $50/month
```

### Target Scale (6 months)

```
Users: 50,000
Alerts: 200,000 (4 per user avg)
Executions per day: 400,000 (mix of daily/weekly/realtime)
Notifications per day: 600,000 (1.5 per execution avg)

Hardware Requirements:
- Celery workers: 20 processes (20 CPU cores)
- Redis: 4 GB memory
- PostgreSQL: 100 GB storage
- Estimated cost: $500/month
```

### Scaling Strategies

**Horizontal Scaling:**

```python
# docker-compose.yml

services:
  celery-worker-1:
    build: .
    command: celery -A app worker --loglevel=info --concurrency=10
    replicas: 5  # Scale to 5 workers

  celery-beat:
    build: .
    command: celery -A app beat --loglevel=info
    replicas: 1  # Only 1 beat instance
```

**Database Optimization:**

```sql
-- Partitioning for alert_runs (by month)
CREATE TABLE alert_runs_2026_02 PARTITION OF alert_runs
FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');

-- Materialized view for analytics
CREATE MATERIALIZED VIEW alert_performance_mv AS
SELECT * FROM alert_performance;
REFRESH MATERIALIZED VIEW CONCURRENTLY alert_performance_mv;
```

**Caching Strategy:**

```python
# app/services/alerts/cache.py

from redis import Redis
import json

class AlertCache:
    """
    Cache alert configurations and run history.

    Cache TTL:
    - Alert config: 1 hour (rarely changes)
    - Run history: 5 minutes (changes after each run)
    """

    def __init__(self):
        self.redis = Redis.from_url(settings.REDIS_URL)

    def get_alert(self, alert_id: str) -> Optional[dict]:
        """Get cached alert config."""
        key = f"alert:config:{alert_id}"
        cached = self.redis.get(key)
        if cached:
            return json.loads(cached)
        return None

    def set_alert(self, alert_id: str, config: dict):
        """Cache alert config for 1 hour."""
        key = f"alert:config:{alert_id}"
        self.redis.setex(key, 3600, json.dumps(config))
```

---

## Monitoring & Observability

### Metrics to Track

```python
# app/services/alerts/metrics.py

from prometheus_client import Counter, Histogram, Gauge

# Alert execution metrics
alert_executions_total = Counter(
    'alert_executions_total',
    'Total number of alert executions',
    ['status', 'frequency']
)

alert_execution_duration = Histogram(
    'alert_execution_duration_seconds',
    'Alert execution duration',
    buckets=[0.1, 0.5, 1, 2, 5, 10, 30]
)

alert_results_found = Histogram(
    'alert_results_found',
    'Number of results found per alert',
    buckets=[0, 1, 5, 10, 25, 50, 100]
)

# Notification metrics
notifications_sent_total = Counter(
    'notifications_sent_total',
    'Total notifications sent',
    ['channel', 'status']
)

notification_delivery_duration = Histogram(
    'notification_delivery_duration_seconds',
    'Notification delivery duration',
    ['channel']
)

# System health
celery_queue_size = Gauge(
    'celery_queue_size',
    'Number of tasks in Celery queue',
    ['queue_name']
)

alerts_due_count = Gauge(
    'alerts_due_count',
    'Number of alerts due to run'
)
```

### Logging Strategy

```python
# app/services/alerts/logger.py

import structlog

logger = structlog.get_logger()

# Structured logging example
logger.info(
    "alert_executed",
    alert_id=alert.id,
    user_id=alert.user_id,
    results_found=len(results),
    execution_time_ms=execution_time,
    status="success"
)
```

### Health Checks

```python
# app/api/health.py

from fastapi import APIRouter
from app.services.alerts.scheduler import check_alerts_due

router = APIRouter()

@router.get("/health/alerts")
async def alerts_health():
    """
    Health check for alert system.

    Checks:
    - Celery workers alive
    - Redis connection
    - Database connection
    - Alerts due vs. executed
    """
    health = {
        "celery_workers": await check_celery_workers(),
        "redis": await check_redis(),
        "database": await check_database(),
        "alerts_behind": await check_alerts_behind(),
    }

    overall_status = "healthy" if all(health.values()) else "degraded"

    return {
        "status": overall_status,
        "components": health,
        "timestamp": datetime.utcnow().isoformat()
    }

async def check_alerts_behind() -> bool:
    """
    Check if alerts are behind schedule.

    Alert if >100 alerts are >5 minutes late.
    """
    from app.models import Alert

    five_min_ago = datetime.utcnow() - timedelta(minutes=5)
    behind_count = Alert.query.filter(
        Alert.enabled == True,
        Alert.next_run_at < five_min_ago
    ).count()

    return behind_count < 100
```

---

## Cost Optimization

### Cost Breakdown (Target Scale: 50k users)

| Component                    | Monthly Cost   | Notes                        |
| ---------------------------- | -------------- | ---------------------------- |
| **Compute (Celery Workers)** | $200           | 20 vCPUs on AWS EC2/Fly.io   |
| **Redis (Cache + Queue)**    | $50            | 4 GB Redis Cloud             |
| **PostgreSQL**               | $100           | 100 GB managed PostgreSQL    |
| **SendGrid (Email)**         | $80            | 600k emails @ $0.13/1k       |
| **Monitoring (Sentry)**      | $30            | Error tracking               |
| **Logs (DataDog)**           | $40            | Optional, can use CloudWatch |
| **Total**                    | **$500/month** | **$0.01 per user/month**     |

### Cost Optimization Strategies

1. **Batch email sends**: Group multiple alerts into daily digest
2. **Smart scheduling**: Run alerts during off-peak hours
3. **Result caching**: Cache search results for 15 minutes
4. **Compression**: Compress large payloads in Redis
5. **Spot instances**: Use spot/preemptible VMs for workers

---

## Implementation Roadmap

### Phase 1: Core Infrastructure (Week 1-2)

**Goals:**

- Alert creation and scheduling
- Email delivery only
- Basic monitoring

**Tasks:**

```markdown
- [ ] Database schema migration
- [ ] Alert CRUD API endpoints
- [ ] Celery setup (Beat + Workers)
- [ ] Email notifier implementation
- [ ] Alert executor (search + dedupe)
- [ ] Basic metrics and logging
- [ ] Health check endpoint
```

**Deliverables:**

- Users can create alerts via API
- Alerts execute on schedule
- Email notifications delivered
- Monitoring dashboard shows key metrics

### Phase 2: Reliability & UX (Week 3-4)

**Goals:**

- Retry logic and error handling
- User-facing alert management UI
- Performance optimization

**Tasks:**

```markdown
- [ ] Dead letter queue
- [ ] Error classification and handling
- [ ] Alert performance dashboard
- [ ] Email templates (HTML)
- [ ] Notification tracking (opens/clicks)
- [ ] Alert pause/resume API
- [ ] Bloom filter deduplication
```

**Deliverables:**

- Reliable alert execution with retries
- Users can manage alerts in UI
- Email templates look professional
- Full observability into alert performance

### Phase 3: Multi-Channel (Week 5-6)

**Goals:**

- Telegram and WhatsApp delivery
- Channel abstraction tested in production

**Tasks:**

```markdown
- [ ] Telegram bot setup
- [ ] Telegram notifier implementation
- [ ] WhatsApp Business API integration
- [ ] WhatsApp notifier implementation
- [ ] Channel selection UI
- [ ] Multi-channel delivery testing
- [ ] Rate limit handling per channel
```

**Deliverables:**

- Pro users receive alerts via Telegram/WhatsApp
- Channel selection works in UI
- Delivery tracking for all channels

### Phase 4: Scale & Optimize (Week 7-8)

**Goals:**

- Handle 10x current load
- Optimize costs
- Advanced features

**Tasks:**

```markdown
- [ ] Horizontal scaling setup (k8s/Docker Compose)
- [ ] Database partitioning
- [ ] Result caching layer
- [ ] Batch processing for heavy users
- [ ] Alert templates (pre-built alerts)
- [ ] Alert sharing (team collaboration)
- [ ] Public API endpoints
```

**Deliverables:**

- System handles 200k alerts/day
- Cost per user < $0.01/month
- Advanced features for power users

---

## Design Trade-offs & Alternatives

### Trade-off 1: Celery vs. Temporal

**Chosen**: Celery

**Why?**

- ✅ Simpler, mature, well-documented
- ✅ Python-native, integrates with FastAPI
- ✅ Lower operational overhead

**Alternative: Temporal**

- ✅ Better for complex workflows
- ✅ Built-in state management
- ❌ Heavier, requires separate service
- ❌ Steeper learning curve

**Verdict**: Celery for MVP, consider Temporal if workflows get complex

---

### Trade-off 2: Push vs. Pull for Results

**Chosen**: Push (queue tasks)

**Why?**

- ✅ Decouples components
- ✅ Easy to scale workers independently
- ✅ Natural retry mechanism

**Alternative: Pull (workers poll database)**

- ✅ Simpler (no queue)
- ❌ Less efficient (polling overhead)
- ❌ Hard to implement backpressure

**Verdict**: Push via queues is more scalable

---

### Trade-off 3: Sync vs. Async Notification Delivery

**Chosen**: Async (queue notification tasks)

**Why?**

- ✅ Faster alert execution
- ✅ Retry logic per channel
- ✅ Independent scaling

**Alternative: Sync (send notifications inline)**

- ✅ Simpler code
- ❌ Slower overall execution
- ❌ Alert execution blocks on delivery

**Verdict**: Async for better performance and reliability

---

### Trade-off 4: Database vs. Redis for Deduplication

**Chosen**: Hybrid (Bloom filter + DB)

**Why?**

- ✅ Fast (Redis bloom filter)
- ✅ Accurate (PostgreSQL backup)
- ✅ Memory efficient

**Alternative: Redis Set only**

- ✅ Simplest implementation
- ❌ High memory usage at scale
- ❌ Data loss if Redis crashes

**Verdict**: Hybrid approach balances speed and reliability

---

## Open Questions & Future Considerations

### Technical

1. **Should we use GraphQL for alert management API?**
   - Pro: Better for complex queries
   - Con: Additional complexity
   - Decision: Start with REST, evaluate GraphQL later

2. **Should we support custom webhook notifications?**
   - Pro: Maximum flexibility
   - Con: Security concerns (SSRF attacks)
   - Decision: Phase 2 feature, with strict validation

3. **Should we batch multiple alerts for same query?**
   - Pro: Huge cost savings (1 search for 100 alerts)
   - Con: Complex deduplication logic
   - Decision: Implement if >50% of alerts share queries

### Product

1. **Should alerts support OR logic (multiple keywords)?**
   - Current: Single query per alert
   - Future: `keyword1 OR keyword2` support
   - Decision: Yes, implement in Phase 2

2. **Should we allow custom cron schedules?**
   - Current: Fixed frequencies (daily, weekly, realtime)
   - Future: "Every Monday at 10 AM" custom schedules
   - Decision: Pro feature, implement if users request

3. **Should we support team collaboration?**
   - Current: Individual alerts
   - Future: Shared team alerts
   - Decision: Yes, key for enterprise plan

---

## Conclusion

This architecture provides:

- ✅ **Reliable**: Retry logic, error handling, dead letter queue
- ✅ **Scalable**: Queue-based, horizontal scaling, database partitioning
- ✅ **Maintainable**: Clean abstractions, well-documented, observable
- ✅ **Extensible**: Easy to add new channels, features
- ✅ **Cost-effective**: $0.01 per user/month at scale

**Next Steps:**

1. Review this architecture with team
2. Get approval on technical choices
3. Start Phase 1 implementation (Weeks 1-2)
4. Set up monitoring dashboards
5. Plan infrastructure provisioning

---

**Document Status**: Ready for Review
**Estimated Implementation**: 8 weeks
**Team Size**: 1 backend engineer + 1 DevOps
**Total Cost (MVP)**: ~$200/month infrastructure
