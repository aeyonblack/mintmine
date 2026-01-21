"""
Query Expander

Uses ChatGPT to expand user queries into multiple search strings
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

logger = logging.getLogger(__name__)

# Default client (uses OPENAI_API_KEY env var)
_client: Optional[AsyncOpenAI] = None


def get_openai_client() -> AsyncOpenAI:
    """Get or create the OpenAI client."""
    global _client
    if _client is None:
        _client = AsyncOpenAI()
    return _client


EXPANSION_PROMPT = """You are a search query optimizer. Given a user's natural language question, generate 3-4 short search phrases that would find relevant discussions on Reddit, Hacker News, or app review sites.

Rules:
- Each phrase should be 3-6 words
- Use concrete terms, not questions
- Include synonyms and related concepts
- Format as a JSON array of strings

User Query: {query}

Output only the JSON array, no explanation."""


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
        
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": EXPANSION_PROMPT.format(query=query)
                }
            ],
            temperature=0.7,
            max_tokens=200,
        )
        
        content = response.choices[0].message.content
        if content:
            # Parse JSON array from response
            import json
            expansions = json.loads(content.strip())
            
            if isinstance(expansions, list):
                # Add expansions, avoiding duplicates
                for exp in expansions[:num_expansions]:
                    if isinstance(exp, str) and exp.lower() != query.lower():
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
        
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": f"Rephrase this query to optimize for finding relevant Reddit/HN posts. Output only the rephrased query, nothing else.\n\nQuery: {query}"
                }
            ],
            temperature=0.5,
            max_tokens=100,
        )
        
        content = response.choices[0].message.content
        if content:
            expanded = content.strip().strip('"')
            logger.info(f"Query simple expansion: '{query}' -> '{expanded}'")
            return expanded
            
    except Exception as e:
        logger.warning(f"Query simple expansion failed: {e}")
    
    return query
