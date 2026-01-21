"""
Query Expander

Uses GPT-4.1 to expand user queries into multiple search strings
that are more likely to surface relevant results from external platforms.

For conversational queries like "why programmers like agentic coding tools",
generates concrete search terms like:
- "agentic coding benefits developers"
- "AI coding assistant experience reddit"
- "Cursor vs Copilot programmer opinion"
"""

import logging
from typing import List, Optional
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


# Pydantic models for structured outputs
class QueryExpansions(BaseModel):
    """Expanded search queries for better retrieval."""
    expansions: List[str]


class RephrasedQuery(BaseModel):
    """A rephrased query optimized for search."""
    rephrased: str


EXPANSION_PROMPT = """You are a search query optimizer. 
Given a user's natural language question, generate 3-4 short search phrases 
that would find relevant discussions on Reddit, Hacker News, 
or app review sites.

Rules:
- Each phrase should be 3-6 words
- Use concrete terms, not questions
- Include synonyms and related concepts"""


async def expand_query(
    query: str,
    num_expansions: int = 4,
) -> List[str]:
    """
    Expand a conversational query into multiple search strings.
    
    Args:
        query: User's natural language query
        num_expansions: Target number of expanded queries
        
    Returns:
        List of search strings, including the original query
    """
    # Always include the original query
    results = [query]
    
    try:
        client = get_openai_client()
        
        response = await client.responses.parse(
            model="gpt-4.1",
            input=[
                {"role": "system", "content": EXPANSION_PROMPT},
                {"role": "user", "content": query},
            ],
            text_format=QueryExpansions,
        )
        
        # Parse the structured output
        if response.output_parsed:
            expansions = response.output_parsed.expansions
            
            # Add expansions, avoiding duplicates
            for exp in expansions[:num_expansions]:
                if exp.lower() != query.lower():
                    results.append(exp)
                        
        logger.info(f"Query expansion: '{query}' -> {results}")
        
    except Exception as e:
        logger.warning(f"Query expansion failed, using original query: {e}")
    
    return results


async def expand_query_simple(query: str) -> str:
    """
    Expand a query into a single, more searchable string.
    
    Simpler alternative when you just want one improved query.
    """
    try:
        client = get_openai_client()
        
        response = await client.responses.parse(
            model="gpt-4.1",
            input=[
                {"role": "system", "content": "Rephrase this query to optimize for finding relevant Reddit/HN posts."},
                {"role": "user", "content": query},
            ],
            text_format=RephrasedQuery,
        )
        
        if response.output_parsed:
            rephrased = response.output_parsed.rephrased
            logger.info(f"Query simple expansion: '{query}' -> '{rephrased}'")
            return rephrased
            
    except Exception as e:
        logger.warning(f"Query simple expansion failed: {e}")
    
    return query


