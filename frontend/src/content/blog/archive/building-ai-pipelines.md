---
title: 'Building AI Data Pipelines: A Technical Deep Dive'
slug: 'building-ai-pipelines'
date: '2025-12-30'
excerpt: 'Learn how to build a production-ready AI pipeline that ingests, filters, and clusters user feedback at scale. Includes Python and TypeScript code examples.'
coverImage: 'https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=1200&h=630&fit=crop'
coverAlt: 'Server room with blue lighting representing data infrastructure'
author: 'Tanya Masvita'
readingTime: 6
published: true
---

At MintMine, we process thousands of user complaints daily from Reddit, GitHub, and App Stores. In this technical deep dive, I'll walk you through how we built our AI pipeline—and how you can build something similar.

## Architecture Overview

Our pipeline consists of three main stages:

1. **Ingestion** - Collecting data from multiple sources
2. **Filtering** - Removing noise with embedding models
3. **Clustering** - Grouping similar complaints with LLMs

Let's dive into each stage.

## Stage 1: Data Ingestion

We use Python for data ingestion because of its excellent ecosystem for web scraping and API integrations.

### Reddit API Integration

```python
import praw
from datetime import datetime, timedelta

def fetch_reddit_posts(subreddit: str, query: str, days: int = 7) -> list[dict]:
    """Fetch posts from a subreddit matching a query."""
    reddit = praw.Reddit(
        client_id="your_client_id",
        client_secret="your_client_secret",
        user_agent="MintMine/1.0"
    )

    subreddit = reddit.subreddit(subreddit)
    posts = []

    for post in subreddit.search(query, time_filter="week", limit=100):
        posts.append({
            "id": post.id,
            "title": post.title,
            "body": post.selftext,
            "score": post.score,
            "url": post.url,
            "created_at": datetime.fromtimestamp(post.created_utc),
            "source": "reddit"
        })

    return posts
```

### App Store Reviews

For App Store reviews, we use the `app-store-scraper` library:

```python
from app_store_scraper import AppStore

def fetch_app_reviews(app_name: str, app_id: str, count: int = 100) -> list[dict]:
    """Fetch reviews from the iOS App Store."""
    app = AppStore(country="us", app_name=app_name, app_id=app_id)
    app.review(how_many=count)

    return [
        {
            "id": review["id"],
            "title": review["title"],
            "body": review["review"],
            "score": review["rating"],
            "created_at": review["date"],
            "source": "app_store"
        }
        for review in app.reviews
    ]
```

## Stage 2: Semantic Filtering

Raw data is noisy. We use sentence-transformers to filter relevant content.

### Setting Up the Embedding Model

```python
from sentence_transformers import SentenceTransformer
import numpy as np

class SemanticFilter:
    def __init__(self, threshold: float = 0.72):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.threshold = threshold

        # Reference embeddings for relevant content
        self.reference_texts = [
            "I wish this product had",
            "The biggest problem with this app is",
            "I'm switching to a competitor because",
            "Feature request: please add",
            "Bug report: the app crashes when"
        ]
        self.reference_embeddings = self.model.encode(self.reference_texts)

    def is_relevant(self, text: str) -> bool:
        """Check if text is semantically similar to our reference texts."""
        embedding = self.model.encode(text)

        # Calculate cosine similarity with each reference
        similarities = np.dot(self.reference_embeddings, embedding) / (
            np.linalg.norm(self.reference_embeddings, axis=1) * np.linalg.norm(embedding)
        )

        return max(similarities) >= self.threshold

    def filter_posts(self, posts: list[dict]) -> list[dict]:
        """Filter posts to keep only relevant ones."""
        return [
            post for post in posts
            if self.is_relevant(f"{post['title']} {post['body']}")
        ]
```

### Usage Example

```python
filter = SemanticFilter(threshold=0.72)

# Filter 50,000 posts down to ~4,200 relevant ones
raw_posts = fetch_all_sources()  # Returns 50,000 posts
filtered_posts = filter.filter_posts(raw_posts)

print(f"Filtered {len(raw_posts)} -> {len(filtered_posts)} posts")
# Output: Filtered 50000 -> 4200 posts
```

## Stage 3: AI Clustering

For clustering, we use GPT-4 to group similar complaints into actionable categories.

### TypeScript Implementation

We use TypeScript for our API layer. Here's how we cluster feedback:

```typescript
import OpenAI from 'openai'

interface Complaint {
  id: string
  text: string
  source: string
  score: number
}

interface Cluster {
  name: string
  description: string
  complaints: Complaint[]
  priority: 'high' | 'medium' | 'low'
}

const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
})

async function clusterComplaints(complaints: Complaint[]): Promise<Cluster[]> {
  const prompt = `
    Analyze these user complaints and group them into actionable categories.
    For each category, provide:
    1. A short name (e.g., "Missing Offline Mode")
    2. A description of the core issue
    3. Priority based on frequency and severity

    Complaints:
    ${complaints.map((c, i) => `${i + 1}. [${c.source}] ${c.text}`).join('\n')}
  `

  const response = await openai.chat.completions.create({
    model: 'gpt-4o-mini',
    messages: [
      {
        role: 'system',
        content: 'You are a product analyst specializing in user feedback analysis.',
      },
      { role: 'user', content: prompt },
    ],
    response_format: { type: 'json_object' },
  })

  return JSON.parse(response.choices[0].message.content)
}
```

### Storing Results with pgvector

We store embeddings in PostgreSQL using pgvector for fast similarity search:

```sql
-- Enable the vector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create the complaints table
CREATE TABLE complaints (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    text TEXT NOT NULL,
    source VARCHAR(50) NOT NULL,
    embedding vector(384),
    cluster_id UUID REFERENCES clusters(id),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create an index for fast similarity search
CREATE INDEX ON complaints
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

### Querying Similar Complaints

```typescript
import { Pool } from 'pg'

const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
})

async function findSimilarComplaints(
  embedding: number[],
  limit: number = 10,
): Promise<Complaint[]> {
  const result = await pool.query(
    `
    SELECT id, text, source,
           1 - (embedding <=> $1::vector) as similarity
    FROM complaints
    ORDER BY embedding <=> $1::vector
    LIMIT $2
    `,
    [`[${embedding.join(',')}]`, limit],
  )

  return result.rows
}
```

## Performance Optimizations

### Batch Processing

Process embeddings in batches to maximize GPU utilization:

```python
def batch_encode(texts: list[str], batch_size: int = 32) -> np.ndarray:
    """Encode texts in batches for better performance."""
    embeddings = []

    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        batch_embeddings = model.encode(batch, show_progress_bar=False)
        embeddings.extend(batch_embeddings)

    return np.array(embeddings)
```

### Caching with Redis

Cache expensive LLM calls:

```typescript
import Redis from 'ioredis'
import { createHash } from 'crypto'

const redis = new Redis(process.env.REDIS_URL)

async function getCachedClusters(complaints: Complaint[]): Promise<Cluster[] | null> {
  const hash = createHash('md5').update(JSON.stringify(complaints)).digest('hex')

  const cached = await redis.get(`clusters:${hash}`)
  return cached ? JSON.parse(cached) : null
}

async function setCachedClusters(complaints: Complaint[], clusters: Cluster[]): Promise<void> {
  const hash = createHash('md5').update(JSON.stringify(complaints)).digest('hex')

  await redis.set(
    `clusters:${hash}`,
    JSON.stringify(clusters),
    'EX',
    3600, // Cache for 1 hour
  )
}
```

## Putting It All Together

Here's the complete pipeline:

```python
async def run_pipeline():
    # Stage 1: Ingest
    print("Ingesting data...")
    posts = await ingest_all_sources()
    print(f"Collected {len(posts)} posts")

    # Stage 2: Filter
    print("Filtering relevant posts...")
    filter = SemanticFilter(threshold=0.72)
    filtered = filter.filter_posts(posts)
    print(f"Filtered to {len(filtered)} relevant posts")

    # Stage 3: Cluster
    print("Clustering complaints...")
    clusters = await cluster_complaints(filtered)
    print(f"Created {len(clusters)} clusters")

    # Store results
    await store_results(clusters)
    print("Pipeline complete!")

if __name__ == "__main__":
    asyncio.run(run_pipeline())
```

## Key Takeaways

- Use **sentence-transformers** for fast, local embedding generation
- **GPT-4o-mini** is cost-effective for clustering tasks
- Store embeddings in **pgvector** for similarity search
- **Batch processing** and **caching** are essential for scale
- Process data in stages to catch issues early

The full MintMine pipeline processes 50,000+ posts daily, clustering them into ~50 actionable categories per project. Want to see it in action? Join the waitlist below.
