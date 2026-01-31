"""
AI Summarizer

Uses GPT-5.2 to generate concise summaries of thread discussions.
Analyzes comment sentiment and key themes to produce actionable insights.
"""

import logging
from typing import Optional, List
from openai import AsyncOpenAI
from pydantic import BaseModel

logger = logging.getLogger(__name__)

# Default client (singleton)
_client: Optional[AsyncOpenAI] = None

# Configure your API key here (or use OPENAI_API_KEY env var)
OPENAI_API_KEY: Optional[str] = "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"


def get_openai_client() -> AsyncOpenAI:
    """Get or create the OpenAI client."""
    global _client
    if _client is None:
        if OPENAI_API_KEY:
            _client = AsyncOpenAI(api_key=OPENAI_API_KEY)
        else:
            # Falls back to OPENAI_API_KEY env var
            _client = AsyncOpenAI()
    return _client


# Pydantic model for structured output
class ThreadSummary(BaseModel):
    """AI-generated summary of a thread discussion."""
    summary: str


SUMMARIZATION_PROMPT = """You are a discussion analyst.
Given comments from a thread, generate a concise summary that:
- Identifies the main themes and topics discussed
- Captures the overall sentiment (positive, mixed, negative)
- Highlights key pain points or feature requests
- Note any emerging consensus or disagreements
- Use plain and simple english that informs.
- Keep your summary to no more than 5-6 high quality sentences.

Focus on actionable insights for product teams and indie hacker/builders."""


async def summarize_thread(
    comments_text: List[str],
    keywords: Optional[List[str]] = None,
    sentiment_counts: Optional[dict] = None,
) -> Optional[str]:
    """
    Generate AI summary of thread discussion.

    Args:
        comments_text: List of comment content strings
        keywords: Optional top keywords to provide context
        sentiment_counts: Optional sentiment breakdown (positive, neutral, negative)

    Returns:
        Summary string, or None if generation fails
    """
    if not comments_text:
        return None

    # Build context message
    context_parts = [
        f"Analyzing {len(comments_text)} comments from a discussion thread.",
    ]

    if keywords:
        top_keywords = ", ".join(keywords[:5])
        context_parts.append(f"Top keywords: {top_keywords}")

    if sentiment_counts:
        pos = sentiment_counts.get("positive", 0)
        neu = sentiment_counts.get("neutral", 0)
        neg = sentiment_counts.get("negative", 0)
        context_parts.append(f"Sentiment: {pos} positive, {neu} neutral, {neg} negative")

    context = "\n".join(context_parts)

    # Combine sample comments
    comments_combined = "\n\n---\n\n".join(comments_text)

    try:
        client = get_openai_client()

        response = await client.responses.parse(
            model="gpt-5.2",
            input=[
                {"role": "system", "content": SUMMARIZATION_PROMPT},
                {"role": "user", "content": f"{context}\n\nComments:\n{comments_combined}"},
            ],
            text_format=ThreadSummary,
        )

        # Parse the structured output
        if response.output_parsed:
            summary = response.output_parsed.summary
            logger.info(f"Generated thread summary: {len(summary)} chars")
            return summary

    except Exception as e:
        logger.warning(f"Thread summarization failed: {e}")

    return None


def generate_fallback_summary(
    comment_count: int,
    keywords: List[str],
    sentiment_counts: dict
) -> str:
    """
    Generate a simple template-based summary as fallback.

    Used when AI summarization fails or is disabled.
    """
    top_keywords = ", ".join(keywords[:3]) if keywords else "various topics"

    pos = sentiment_counts.get("positive", 0)
    neu = sentiment_counts.get("neutral", 0)
    neg = sentiment_counts.get("negative", 0)
    total = pos + neu + neg

    if total == 0:
        sentiment_desc = "neutral"
    elif pos > neg and pos > neu:
        sentiment_desc = "mostly positive"
    elif neg > pos:
        sentiment_desc = "mixed with concerns"
    else:
        sentiment_desc = "balanced"

    return (
        f"This thread contains {comment_count} comments discussing {top_keywords}. "
        f"The overall sentiment is {sentiment_desc}, with {pos} positive, "
        f"{neu} neutral, and {neg} negative comments."
    )
