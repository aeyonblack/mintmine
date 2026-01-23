import json
from typing import List
from openai import AsyncOpenAI
import os

from app.models.validation import Post, Analysis, Signal, PainPoint, Opportunity
from app.services.miners.reddit import reddit_service


class AIService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    async def analyze(self, posts: List[Post], query: str) -> Analysis:
        """Analyze Reddit posts and extract demand signals, pain points, and opportunities."""

        if not posts:
            return Analysis(
                demand_signals=[],
                pain_points=[],
                opportunities=[],
                summary="No relevant posts found for analysis."
            )

        # Prepare posts text for analysis (limit to top 30 by upvotes)
        sorted_posts = sorted(posts, key=lambda p: p.upvotes, reverse=True)[:30]

        posts_text = "\n\n---\n\n".join([
            f"[{p.subreddit}] (Upvotes: {p.upvotes})\nTitle: {p.title}\nContent: {p.text[:500]}"
            for p in sorted_posts
        ])

        prompt = f"""Analyze these Reddit posts for someone researching: "{query}"

Posts:
{posts_text}

Your task is to extract insights for someone validating this product idea. Return a JSON object with:

1. "demand_signals": Array of posts where users express wanting/needing this type of solution. Each should have:
   - "subreddit": The subreddit name (e.g., "r/SaaS")
   - "text": An exact quote from the post (max 150 chars)
   - "upvotes": The upvote count
   - "relevance_score": 1-100 how relevant to the query

2. "pain_points": Array of common complaints/frustrations. Each should have:
   - "description": Brief description of the pain point
   - "mentions": Estimated number of times this is mentioned
   - "severity": "high", "medium", or "low"

3. "opportunities": Array of feature gaps or unmet needs. Each should have:
   - "title": Short title for the opportunity
   - "score": 1-100 opportunity score
   - "mentions": How many times mentioned

4. "summary": A 2-3 sentence verdict on market demand and what to focus on.

Return ONLY valid JSON, no markdown formatting."""

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a product market research analyst. Analyze Reddit posts to find demand signals for product ideas. Always return valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )

            content = response.choices[0].message.content
            data = json.loads(content)

            # Parse demand signals
            signals = []
            for s in data.get("demand_signals", [])[:10]:
                # Find matching post for URL and time_ago
                matching_post = next(
                    (p for p in posts if s.get("subreddit", "").replace("r/", "") in p.subreddit),
                    None
                )
                signals.append(Signal(
                    subreddit=s.get("subreddit", "r/unknown"),
                    text=s.get("text", ""),
                    upvotes=s.get("upvotes", 0),
                    url=matching_post.url if matching_post else "",
                    time_ago=reddit_service.get_time_ago(matching_post.created_at) if matching_post else "recently",
                    relevance_score=s.get("relevance_score", 50)
                ))

            # Parse pain points
            pain_points = [
                PainPoint(
                    description=p.get("description", ""),
                    mentions=p.get("mentions", 0),
                    severity=p.get("severity", "medium")
                )
                for p in data.get("pain_points", [])[:10]
            ]

            # Parse opportunities
            opportunities = [
                Opportunity(
                    title=o.get("title", ""),
                    score=o.get("score", 0),
                    mentions=o.get("mentions", 0)
                )
                for o in data.get("opportunities", [])[:5]
            ]

            return Analysis(
                demand_signals=signals,
                pain_points=pain_points,
                opportunities=opportunities,
                summary=data.get("summary", "Analysis complete.")
            )

        except Exception as e:
            return Analysis(
                demand_signals=[],
                pain_points=[],
                opportunities=[],
                summary=f"Analysis failed: {str(e)}"
            )


ai_service = AIService()
