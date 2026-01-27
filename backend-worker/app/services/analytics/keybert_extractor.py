"""
KeyBERT + GPT Keyword Extraction

High-intent keyword extraction combining:
- KeyBERT for semantic keyword extraction using BERT embeddings
- Verification that keywords actually appear in source texts
- GPT for noise filtering and intent scoring (with timeout/fallback)
- Accurate frequency counting based on actual text occurrences
"""

import asyncio
import json
import logging
import re
from collections import defaultdict
from typing import List, Dict, Tuple, Optional
from keybert import KeyBERT

logger = logging.getLogger(__name__)

# Lazy load KeyBERT model (singleton)
_keybert_model: Optional[KeyBERT] = None


def _get_keybert_model() -> KeyBERT:
    """Lazy load KeyBERT model once."""
    global _keybert_model
    if _keybert_model is None:
        logger.info("Loading KeyBERT model (first time only)...")
        try:
            _keybert_model = KeyBERT(model='all-MiniLM-L6-v2')
            logger.info("KeyBERT model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load KeyBERT model: {e}")
            raise
    return _keybert_model


def _normalize_keyword(kw: str) -> str:
    """Normalize keyword for comparison and deduplication."""
    return kw.lower().strip()


def _keyword_in_text(keyword: str, text: str) -> bool:
    """
    Check if keyword actually appears in text (case-insensitive, word boundary aware).
    """
    # Escape special regex chars and create word-boundary pattern
    pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
    return bool(re.search(pattern, text.lower()))


def _count_keyword_occurrences(keyword: str, texts: List[str]) -> int:
    """
    Count how many texts actually contain this keyword.
    This is the TRUE frequency - number of documents with this keyword.
    """
    count = 0
    for text in texts:
        if _keyword_in_text(keyword, text):
            count += 1
    return count


def _simple_deduplicate(
    keyword_data: Dict[str, List[float]]
) -> Dict[str, List[float]]:
    """
    Simple deduplication based on normalized string matching.
    Groups exact matches (case-insensitive) and keeps the most common variant.
    """
    normalized_groups: Dict[str, List[Tuple[str, List[float]]]] = defaultdict(list)

    for keyword, scores in keyword_data.items():
        norm = _normalize_keyword(keyword)
        normalized_groups[norm].append((keyword, scores))

    result: Dict[str, List[float]] = {}
    for norm, variants in normalized_groups.items():
        canonical = max(variants, key=lambda x: len(x[1]))[0]
        merged_scores = []
        for _, scores in variants:
            merged_scores.extend(scores)
        result[canonical] = merged_scores

    return result


async def _gpt_filter_and_score(
    keywords: List[Tuple[str, int, float]],
    context_summary: str,
    timeout_seconds: float = 15.0
) -> Optional[List[Tuple[str, int, float, float]]]:
    """
    Use GPT to filter noise and score keywords for actionability/intent.
    Returns None on timeout or failure (caller should use fallback).
    """
    from app.services.query_expander import get_openai_client

    if not keywords:
        return []

    kw_list = [{"keyword": kw, "frequency": freq, "relevance": round(rel, 3)}
               for kw, freq, rel in keywords[:40]]

    prompt = f"""Analyze keywords from user discussions about: "{context_summary}"

Keywords to analyze:
{json.dumps(kw_list, indent=2)}

KEEP keywords that are:
- Product/tool/app names (e.g., "notion", "slack", "cursor")
- Features or capabilities (e.g., "dark mode", "api", "sync")
- Pain points or problems (e.g., "slow", "crash", "expensive")
- Actions or needs (e.g., "export", "integration", "support")
- Technical terms relevant to the topic

REMOVE keywords that are:
- Generic fillers (thing, stuff, way, lot, bit)
- Platform/meta terms (reddit, post, comment, thread, user)
- Time words (today, yesterday, week, month, year)
- Common verbs alone (use, make, get, want, need, like)
- Pronouns and articles

Return JSON:
{{"filtered_keywords": [{{"keyword": "...", "intent_score": 0.0-1.0, "keep": true/false}}]}}

Intent scores:
- 0.8-1.0: Product names, specific features, clear pain points
- 0.6-0.8: Technical terms, relevant actions
- 0.4-0.6: General but topic-relevant terms
- Below 0.4: Remove (keep=false)

Return ONLY valid JSON."""

    try:
        client = get_openai_client()

        response = await asyncio.wait_for(
            client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Filter and score keywords for actionability. Return valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.2
            ),
            timeout=timeout_seconds
        )

        content = response.choices[0].message.content
        data = json.loads(content)

        gpt_scores = {}
        for item in data.get("filtered_keywords", []):
            kw = item.get("keyword", "").lower()
            if item.get("keep", True):
                gpt_scores[kw] = item.get("intent_score", 0.5)

        result = []
        for keyword, freq, relevance in keywords:
            kw_lower = keyword.lower()
            if kw_lower in gpt_scores:
                result.append((keyword, freq, relevance, gpt_scores[kw_lower]))

        logger.info(f"GPT filtering: {len(keywords)} -> {len(result)} keywords")
        return result

    except asyncio.TimeoutError:
        logger.warning(f"GPT filtering timed out after {timeout_seconds}s, using fallback")
        return None
    except Exception as e:
        logger.warning(f"GPT filtering failed: {e}, using fallback")
        return None


def _fallback_filter(
    keywords: List[Tuple[str, int, float]]
) -> List[Tuple[str, int, float, float]]:
    """
    Fallback filtering when GPT is unavailable.
    Uses heuristics to filter noise and boost actionable keywords.
    """
    NOISE_WORDS = {
        'post', 'user', 'comment', 'thread', 'reddit', 'app', 'sub', 'subreddit',
        'hn', 'hackernews', 'review', 'reviews', 'rating', 'ratings',
        'thing', 'stuff', 'way', 'lot', 'bit', 'kind', 'type', 'sort',
        'something', 'anything', 'everything', 'someone', 'anyone', 'everyone',
        'use', 'using', 'used', 'make', 'made', 'get', 'got', 'getting',
        'want', 'need', 'like', 'know', 'think', 'see', 'try', 'tried',
        'going', 'goes', 'went', 'come', 'came', 'take', 'took',
        'time', 'day', 'week', 'month', 'year', 'today', 'yesterday', 'ago', 'now',
        'really', 'actually', 'just', 'still', 'even', 'also', 'always', 'never',
        'people', 'person', 'guy', 'guys', 'one', 'ones',
    }

    ACTION_INDICATORS = {
        'api', 'sync', 'export', 'import', 'integration', 'plugin', 'extension',
        'feature', 'update', 'version', 'release', 'bug', 'fix', 'crash', 'error',
        'slow', 'fast', 'speed', 'performance', 'pricing', 'price', 'cost', 'free',
        'support', 'help', 'issue', 'problem', 'solution', 'alternative',
        'mobile', 'desktop', 'web', 'offline', 'cloud', 'local',
        'dark', 'mode', 'theme', 'ui', 'ux', 'design', 'interface',
    }

    result = []
    for keyword, freq, relevance in keywords:
        words = keyword.lower().split()

        if len(words) == 1 and words[0] in NOISE_WORDS:
            continue

        if all(w in NOISE_WORDS for w in words):
            continue

        has_action_word = any(w in ACTION_INDICATORS for w in words)

        if has_action_word:
            intent = 0.75 if len(words) == 2 else 0.7
        elif len(words) == 2:
            intent = 0.6
        else:
            intent = 0.55

        if freq >= 3:
            intent = min(1.0, intent + 0.1)

        result.append((keyword, freq, relevance, intent))

    logger.info(f"Fallback filter: {len(keywords)} -> {len(result)} keywords")
    return result


def _compute_final_scores(
    keywords: List[Tuple[str, int, float, float]],
    total_docs: int
) -> Dict[str, Tuple[int, float]]:
    """
    Compute final scores prioritizing keywords that appear across multiple docs.
    Returns scores in 0.5-1.0 range (maps to 50-100 relevance in UI).
    """
    if not keywords:
        return {}

    max_freq = max(k[1] for k in keywords) if keywords else 1

    def raw_score(item):
        keyword, freq, relevance, intent = item
        freq_score = (freq / max(max_freq, 1)) ** 0.5
        return 0.45 * freq_score + 0.25 * relevance + 0.30 * intent

    sorted_keywords = sorted(keywords, key=raw_score, reverse=True)

    result: Dict[str, Tuple[int, float]] = {}
    n = len(sorted_keywords)

    for rank, (keyword, freq, relevance, intent) in enumerate(sorted_keywords):
        freq_score = (freq / max(max_freq, 1)) ** 0.5
        base = 0.45 * freq_score + 0.25 * relevance + 0.30 * intent

        if n > 1:
            position_penalty = (rank / (n - 1)) ** 0.7 * 0.4
        else:
            position_penalty = 0

        final_score = 0.55 + base * 0.4 - position_penalty
        final_score = min(1.0, max(0.5, final_score))

        result[keyword] = (freq, final_score)

    return result


def _extract_and_verify_keywords(
    texts: List[str],
    top_n: int = 15,
    ngram_range: Tuple[int, int] = (1, 2),
    max_texts: int = 100
) -> Dict[str, Tuple[int, float]]:
    """
    Extract keywords using KeyBERT and VERIFY they actually appear in the texts.
    Returns: Dict mapping keyword → (verified_frequency, avg_relevance_score)

    The frequency is the ACTUAL count of documents containing this keyword.
    """
    if not texts:
        return {}

    texts_to_process = texts[:max_texts]
    if len(texts) > max_texts:
        logger.info(f"Processing first {max_texts} of {len(texts)} texts")

    try:
        model = _get_keybert_model()
    except Exception as e:
        logger.error(f"KeyBERT model loading failed: {e}")
        return {}

    # Step 1: Extract candidate keywords from each document
    candidate_keywords: Dict[str, List[float]] = {}
    processed = 0

    for text in texts_to_process:
        if not text or len(text.strip()) < 20:
            continue

        try:
            keywords = model.extract_keywords(
                text,
                keyphrase_ngram_range=ngram_range,
                stop_words='english',
                top_n=top_n,
                use_mmr=True,
                diversity=0.7
            )

            for keyword, score in keywords:
                keyword = keyword.lower().strip()
                if len(keyword) < 3:
                    continue
                if keyword not in candidate_keywords:
                    candidate_keywords[keyword] = []
                candidate_keywords[keyword].append(max(0.0, score))

            processed += 1

        except Exception as e:
            logger.warning(f"KeyBERT extraction failed for text: {e}")
            continue

    logger.info(f"Extracted {len(candidate_keywords)} candidate keywords from {processed} documents")

    # Step 2: Deduplicate
    candidate_keywords = _simple_deduplicate(candidate_keywords)

    # Step 3: VERIFY each keyword actually appears in texts and count TRUE frequency
    verified_keywords: Dict[str, Tuple[int, float]] = {}

    for keyword, scores in candidate_keywords.items():
        # Count actual occurrences in documents
        true_frequency = _count_keyword_occurrences(keyword, texts_to_process)

        # Only keep keywords that actually appear in at least 1 document
        if true_frequency > 0:
            avg_score = sum(scores) / len(scores)
            verified_keywords[keyword] = (true_frequency, avg_score)
        else:
            logger.debug(f"Keyword '{keyword}' not found in any document, skipping")

    logger.info(f"Verified {len(verified_keywords)} keywords (removed {len(candidate_keywords) - len(verified_keywords)} non-matching)")

    return verified_keywords


async def extract_keywords_async(
    texts: List[str],
    top_n: int = 15,
    ngram_range: Tuple[int, int] = (1, 2),
    max_texts: int = 100,
    context_summary: Optional[str] = None,
    use_gpt: bool = True
) -> Dict[str, Tuple[int, float]]:
    """
    Extract high-intent keywords using KeyBERT + verification + optional GPT filtering.

    IMPORTANT: Keywords are VERIFIED to actually appear in the source texts.
    Frequency is the TRUE count of documents containing each keyword.
    """
    if not texts:
        return {}

    # Step 1: Extract and verify keywords
    verified_data = _extract_and_verify_keywords(texts, top_n, ngram_range, max_texts)
    if not verified_data:
        return {}

    # Step 2: Prepare for filtering
    keywords_for_filter = [
        (kw, freq, relevance)
        for kw, (freq, relevance) in verified_data.items()
    ]
    keywords_for_filter.sort(key=lambda x: x[1], reverse=True)

    # Step 3: GPT filtering (with fallback)
    filtered_keywords = None
    if use_gpt:
        context = context_summary or "product feedback and user discussions"
        filtered_keywords = await _gpt_filter_and_score(keywords_for_filter, context)

    if not filtered_keywords:
        logger.info("Using fallback filter (GPT unavailable or returned empty)")
        filtered_keywords = _fallback_filter(keywords_for_filter)

    if not filtered_keywords and keywords_for_filter:
        logger.warning("Both filters returned empty, using raw keywords")
        filtered_keywords = [
            (kw, freq, rel, 0.5)
            for kw, freq, rel in keywords_for_filter[:30]
        ]

    # Step 4: Compute final scores
    total_docs = min(len(texts), max_texts)
    result = _compute_final_scores(filtered_keywords, total_docs)

    logger.info(f"Final extraction: {len(result)} verified keywords from {total_docs} documents")
    return result


def extract_keywords(
    texts: List[str],
    top_n: int = 15,
    ngram_range: Tuple[int, int] = (1, 2),
    max_texts: int = 100
) -> Dict[str, Tuple[int, float]]:
    """
    Synchronous keyword extraction (backward compatibility).
    Uses fallback filtering only (no GPT) to avoid async issues.
    """
    if not texts:
        return {}

    # Extract and verify
    verified_data = _extract_and_verify_keywords(texts, top_n, ngram_range, max_texts)
    if not verified_data:
        return {}

    # Prepare keywords
    keywords_for_filter = [
        (kw, freq, relevance)
        for kw, (freq, relevance) in verified_data.items()
    ]
    keywords_for_filter.sort(key=lambda x: x[1], reverse=True)

    # Use fallback filter
    filtered_keywords = _fallback_filter(keywords_for_filter)

    # Compute final scores
    total_docs = min(len(texts), max_texts)
    return _compute_final_scores(filtered_keywords, total_docs)
