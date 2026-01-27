"""
Hybrid Deterministic Keyword Extraction with Metric Integrity.

Combines:
- KeyBERT semantic ranking (BERT embeddings)
- TF-IDF statistical significance
- Exact frequency counting (regex word boundaries)
- Document centroid similarity
- Position weighting (title/header boost)

Output is fully deterministic for identical inputs.
Frequency is an exact integer count. Relevance is normalized to [0, 1].
"""
from __future__ import annotations

import logging
import os
import random
import re
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from keybert import KeyBERT
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

# -----------------------------------------------------------------------------
# Constants
# -----------------------------------------------------------------------------
_SEED = 42
_TOKEN_PATTERN = r"(?u)\b[a-z][a-z0-9\-]{1,}\b"
_HAS_ALPHA = re.compile(r"[a-z]", re.IGNORECASE)
_ONLY_NUMBERS = re.compile(r"^\d+$")

# Domain-specific noise words (platform meta-terms, generic fillers)
_NOISE_WORDS = frozenset({
    "post", "user", "comment", "thread", "reddit", "sub", "subreddit",
    "hn", "hackernews", "review", "reviews", "rating", "ratings",
    "thing", "stuff", "way", "lot", "bit", "kind", "type", "sort",
    "something", "anything", "everything", "someone", "anyone", "everyone",
    "use", "using", "used", "make", "made", "get", "got", "getting",
    "want", "need", "like", "know", "think", "see", "try", "tried",
    "going", "goes", "went", "come", "came", "take", "took",
    "time", "day", "week", "month", "year", "today", "yesterday", "ago", "now",
    "really", "actually", "just", "still", "even", "also", "always", "never",
    "people", "person", "guy", "guys", "one", "ones",
    "app", "apps", "site", "sites", "page", "pages", "link", "links",
    "great", "good", "bad", "best", "better", "worse", "worst",
    "new", "old", "first", "last", "next", "previous",
})

# Short terms that ARE meaningful (acronyms, technical terms)
_SHORT_ALLOWLIST = frozenset({
    "ai", "ml", "ux", "ui", "api", "ios", "ip", "vr", "ar", "db", "saas",
    "ci", "cd", "qa", "pm", "pr", "hr", "seo", "cto", "ceo", "aws", "gcp",
})

_STOPWORDS = frozenset(ENGLISH_STOP_WORDS).union(_NOISE_WORDS)
_STOPWORDS_LIST = sorted(_STOPWORDS)

# Scoring weights (sum to 1.0)
_W_SEMANTIC = 0.35    # Cosine similarity to document centroid
_W_TFIDF = 0.25       # TF-IDF statistical significance
_W_FREQUENCY = 0.20   # Raw term frequency (normalized)
_W_POSITION = 0.10    # Position boost (title/early occurrence)
_W_NGRAM = 0.10       # N-gram preference (bigrams > unigrams when frequent)

# Minimum document frequency thresholds
_MIN_DF_RATIO_UNIGRAM = 0.02  # Unigrams need 2% of docs
_MIN_DF_RATIO_BIGRAM = 0.01   # Bigrams need 1% of docs (more specific)

# Singleton models
_keybert_model: Optional[KeyBERT] = None
_sentence_model: Optional[SentenceTransformer] = None


# -----------------------------------------------------------------------------
# Initialization
# -----------------------------------------------------------------------------
def _set_deterministic_seed(seed: int = _SEED) -> None:
    """Set seeds for reproducibility across numpy, random, and torch."""
    random.seed(seed)
    np.random.seed(seed)
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

    try:
        import torch
        torch.manual_seed(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
        try:
            torch.use_deterministic_algorithms(True)
        except Exception:
            pass
        try:
            torch.set_num_threads(1)
        except Exception:
            pass
    except ImportError:
        pass


def _get_sentence_model() -> SentenceTransformer:
    """Lazy load SentenceTransformer for centroid computation."""
    global _sentence_model
    if _sentence_model is None:
        _set_deterministic_seed()
        _sentence_model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
        _sentence_model.eval()
        logger.info("SentenceTransformer model loaded (CPU, deterministic).")
    return _sentence_model


def _get_keybert_model() -> KeyBERT:
    """Lazy load KeyBERT model (shares SentenceTransformer)."""
    global _keybert_model
    if _keybert_model is None:
        model = _get_sentence_model()
        _keybert_model = KeyBERT(model=model)
        logger.info("KeyBERT model initialized.")
    return _keybert_model


# -----------------------------------------------------------------------------
# Text Preparation
# -----------------------------------------------------------------------------
def _normalize_text(text: str) -> str:
    """Normalize text: lowercase, collapse whitespace, strip."""
    if not text:
        return ""
    normalized = text.lower().strip()
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def _prepare_texts(texts: List[str], max_texts: int) -> List[str]:
    """Clean and normalize texts, filter empty ones."""
    cleaned: List[str] = []
    for text in texts[:max_texts]:
        if not text:
            continue
        normalized = _normalize_text(text)
        if len(normalized) < 10:
            continue
        cleaned.append(normalized)
    return cleaned


def _extract_title(text: str) -> str:
    """Extract likely title from text (first line or first sentence)."""
    if not text:
        return ""
    # First line (often title)
    first_line = text.split("\n")[0].strip()
    if len(first_line) > 10:
        return _normalize_text(first_line)
    # First sentence
    first_sentence = text.split(".")[0].strip()
    return _normalize_text(first_sentence)


# -----------------------------------------------------------------------------
# Filtering
# -----------------------------------------------------------------------------
def _min_doc_freq(num_docs: int, ngram_len: int) -> int:
    """Compute minimum document frequency threshold."""
    if num_docs <= 0:
        return 1
    ratio = _MIN_DF_RATIO_UNIGRAM if ngram_len == 1 else _MIN_DF_RATIO_BIGRAM
    return max(1, int(round(num_docs * ratio)))


def _passes_filters(term: str, doc_freq: int, num_docs: int) -> bool:
    """Check if term passes all quality filters."""
    if not term:
        return False
    if _ONLY_NUMBERS.match(term):
        return False
    if not _HAS_ALPHA.search(term):
        return False

    tokens = term.split()
    ngram_len = len(tokens)

    # Document frequency threshold
    min_df = _min_doc_freq(num_docs, ngram_len)
    if doc_freq < min_df:
        return False

    # Stopword filtering
    if ngram_len == 1:
        token = tokens[0]
        if token in _STOPWORDS:
            return False
        if len(token) < 3 and token not in _SHORT_ALLOWLIST:
            return False
    else:
        # For bigrams: reject if ALL tokens are stopwords
        if all(t in _STOPWORDS for t in tokens):
            return False
        # Reject bigrams where BOTH tokens are very short (unless in allowlist)
        if all(len(t) < 3 and t not in _SHORT_ALLOWLIST for t in tokens):
            return False

    return True


# -----------------------------------------------------------------------------
# Exact Frequency Counting (Deterministic)
# -----------------------------------------------------------------------------
@lru_cache(maxsize=1024)
def _compile_keyword_pattern(keyword: str) -> re.Pattern:
    """Compile regex pattern for exact keyword matching (cached)."""
    escaped = re.escape(keyword).replace(r"\ ", r"\s+")
    return re.compile(r"\b" + escaped + r"\b", re.IGNORECASE)


def _count_exact_occurrences_vectorized(
    keywords: List[str],
    texts: List[str]
) -> Dict[str, int]:
    """
    Count exact occurrences of keywords across all texts.

    Uses regex with word boundaries for precise matching.
    Returns: Dict[keyword] -> exact integer count
    """
    counts: Dict[str, int] = {kw: 0 for kw in keywords}

    # Pre-compile patterns
    patterns = {kw: _compile_keyword_pattern(kw) for kw in keywords}

    # Count in each text (vectorized across keywords)
    for text in texts:
        if not text:
            continue
        for kw, pattern in patterns.items():
            matches = pattern.findall(text)
            counts[kw] += len(matches)

    return counts


def _count_doc_occurrences(
    keywords: List[str],
    texts: List[str]
) -> Dict[str, int]:
    """
    Count how many documents contain each keyword.

    Returns: Dict[keyword] -> document count (not token count)
    """
    doc_counts: Dict[str, int] = {kw: 0 for kw in keywords}
    patterns = {kw: _compile_keyword_pattern(kw) for kw in keywords}

    for text in texts:
        if not text:
            continue
        for kw, pattern in patterns.items():
            if pattern.search(text):
                doc_counts[kw] += 1

    return doc_counts


# -----------------------------------------------------------------------------
# TF-IDF Computation
# -----------------------------------------------------------------------------
def _compute_tfidf_stats(
    texts: List[str],
    ngram_range: Tuple[int, int],
) -> Tuple[Dict[str, float], Dict[str, int]]:
    """
    Compute TF-IDF scores and document frequencies.

    Returns:
        tfidf_map: Dict[term] -> sum of TF-IDF across documents
        doc_freq_map: Dict[term] -> document frequency
    """
    vectorizer = CountVectorizer(
        ngram_range=ngram_range,
        stop_words=_STOPWORDS_LIST,
        token_pattern=_TOKEN_PATTERN,
        lowercase=True,
        strip_accents="unicode",
    )

    try:
        counts = vectorizer.fit_transform(texts)
    except ValueError:
        # Empty vocabulary
        return {}, {}

    terms = vectorizer.get_feature_names_out()
    if len(terms) == 0:
        return {}, {}

    # Document frequency (vectorized)
    doc_freq = np.asarray((counts > 0).sum(axis=0)).ravel().astype(int)

    # TF-IDF transformation
    tfidf = TfidfTransformer(
        norm=None,
        use_idf=True,
        smooth_idf=True,
        sublinear_tf=True,  # Use log(tf) + 1 for better scaling
    )
    tfidf_matrix = tfidf.fit_transform(counts)
    tfidf_sum = np.asarray(tfidf_matrix.sum(axis=0)).ravel().astype(np.float64)

    tfidf_map = {term: float(tfidf_sum[idx]) for idx, term in enumerate(terms)}
    doc_freq_map = {term: int(doc_freq[idx]) for idx, term in enumerate(terms)}

    return tfidf_map, doc_freq_map


# -----------------------------------------------------------------------------
# Semantic Similarity (Document Centroid)
# -----------------------------------------------------------------------------
def _compute_document_centroid(texts: List[str]) -> np.ndarray:
    """
    Compute centroid embedding of all documents.

    This represents the "average" semantic meaning of the corpus.
    """
    model = _get_sentence_model()

    # Sample if too many texts (for performance)
    sample_texts = texts[:50] if len(texts) > 50 else texts
    embeddings = model.encode(sample_texts, show_progress_bar=False)

    # Centroid is mean of all embeddings
    centroid = np.mean(embeddings, axis=0)
    return centroid


def _compute_keyword_semantic_scores(
    keywords: List[str],
    centroid: np.ndarray
) -> Dict[str, float]:
    """
    Compute cosine similarity of each keyword to document centroid.

    Higher score = keyword is semantically closer to corpus meaning.
    """
    if len(keywords) == 0:
        return {}

    model = _get_sentence_model()
    keyword_embeddings = model.encode(keywords, show_progress_bar=False)

    # Cosine similarity to centroid (vectorized)
    centroid_2d = centroid.reshape(1, -1)
    similarities = cosine_similarity(keyword_embeddings, centroid_2d).ravel()

    # Normalize to [0, 1]
    min_sim = similarities.min()
    max_sim = similarities.max()
    if max_sim > min_sim:
        similarities = (similarities - min_sim) / (max_sim - min_sim)
    else:
        similarities = np.ones_like(similarities) * 0.5

    return {kw: float(similarities[i]) for i, kw in enumerate(keywords)}


# -----------------------------------------------------------------------------
# Position Weighting
# -----------------------------------------------------------------------------
def _compute_position_scores(
    keywords: List[str],
    texts: List[str]
) -> Dict[str, float]:
    """
    Compute position scores: keywords appearing in titles get boost.

    Score is proportion of documents where keyword appears in title/first line.
    """
    position_scores: Dict[str, float] = {kw: 0.0 for kw in keywords}
    patterns = {kw: _compile_keyword_pattern(kw) for kw in keywords}

    title_hits: Dict[str, int] = {kw: 0 for kw in keywords}
    total_docs = 0

    for text in texts:
        if not text:
            continue
        title = _extract_title(text)
        if not title:
            continue
        total_docs += 1

        for kw, pattern in patterns.items():
            if pattern.search(title):
                title_hits[kw] += 1

    if total_docs > 0:
        for kw in keywords:
            position_scores[kw] = title_hits[kw] / total_docs

    return position_scores


# -----------------------------------------------------------------------------
# N-gram Preference Scoring
# -----------------------------------------------------------------------------
def _compute_ngram_scores(
    keywords: List[str],
    doc_freqs: Dict[str, int],
    num_docs: int
) -> Dict[str, float]:
    """
    Compute n-gram preference scores.

    Bigrams get higher scores when:
    - They appear in multiple documents (not just one)
    - They are not composed entirely of stopwords

    Unigrams get lower scores unless they are highly frequent.
    """
    ngram_scores: Dict[str, float] = {}

    for kw in keywords:
        ngram_len = len(kw.split())
        doc_freq = doc_freqs.get(kw, 0)
        doc_freq_ratio = doc_freq / max(num_docs, 1)

        if ngram_len == 2:
            # Bigrams: boost based on document spread
            # Higher score if appears in many docs (not just one)
            if doc_freq >= 3:
                score = 0.9 + 0.1 * min(doc_freq_ratio * 5, 1.0)
            elif doc_freq >= 2:
                score = 0.7 + 0.2 * doc_freq_ratio
            else:
                score = 0.5
        else:
            # Unigrams: need high frequency to compete
            if doc_freq_ratio >= 0.1:
                score = 0.6 + 0.4 * min(doc_freq_ratio * 2, 1.0)
            else:
                score = 0.4 + 0.2 * doc_freq_ratio

        ngram_scores[kw] = min(1.0, score)

    return ngram_scores


# -----------------------------------------------------------------------------
# KeyBERT Candidate Extraction
# -----------------------------------------------------------------------------
def _extract_keybert_candidates(
    texts: List[str],
    ngram_range: Tuple[int, int],
    per_doc_top_n: int,
) -> Dict[str, List[float]]:
    """
    Extract candidate keywords using KeyBERT from each document.

    Returns: Dict[keyword] -> list of KeyBERT scores across documents
    """
    model = _get_keybert_model()
    candidates: Dict[str, List[float]] = {}

    for text in texts:
        if not text or len(text.strip()) < 20:
            continue

        try:
            keywords = model.extract_keywords(
                text,
                keyphrase_ngram_range=ngram_range,
                stop_words=_STOPWORDS_LIST,
                top_n=per_doc_top_n,
                use_mmr=False,  # Deterministic (no random sampling)
            )
        except Exception as exc:
            logger.warning("KeyBERT extraction failed: %s", exc)
            continue

        for keyword, score in keywords:
            kw = _normalize_text(keyword)
            if len(kw) < 2:
                continue
            candidates.setdefault(kw, []).append(float(max(0.0, score)))

    return candidates


# -----------------------------------------------------------------------------
# Final Scoring
# -----------------------------------------------------------------------------
def _score_candidates(
    candidates: Dict[str, List[float]],
    texts: List[str],
    ngram_range: Tuple[int, int],
) -> List[Dict[str, Any]]:
    """
    Score all candidate keywords using multi-signal approach.

    Combines:
    - Semantic similarity to document centroid
    - TF-IDF statistical significance
    - Exact term frequency
    - Position weighting (title boost)
    - N-gram preference (bigrams > unigrams when frequent)

    Returns: List of {keyword, relevance_score, doc_frequency, total_occurrences}
    """
    if not candidates:
        return []

    num_docs = len(texts)
    keyword_list = list(candidates.keys())

    # Step 1: TF-IDF and document frequency
    tfidf_map, doc_freq_map = _compute_tfidf_stats(texts, ngram_range)

    # Step 2: Filter candidates
    filtered_keywords: List[str] = []
    for term in keyword_list:
        if term not in doc_freq_map:
            continue
        doc_freq = doc_freq_map.get(term, 0)
        if not _passes_filters(term, doc_freq, num_docs):
            continue
        filtered_keywords.append(term)

    if not filtered_keywords:
        return []

    # Step 3: Count metrics (deterministic)
    # Document frequency: how many unique documents contain this keyword
    doc_counts = _count_doc_occurrences(filtered_keywords, texts)
    # Total occurrences: total count across all documents (for tooltip)
    total_counts = _count_exact_occurrences_vectorized(filtered_keywords, texts)

    # Filter out keywords not found in any document
    filtered_keywords = [kw for kw in filtered_keywords if doc_counts.get(kw, 0) > 0]
    if not filtered_keywords:
        return []

    # Step 4: Compute document centroid and semantic scores
    logger.debug("Computing document centroid for %d texts", len(texts))
    centroid = _compute_document_centroid(texts)
    semantic_scores = _compute_keyword_semantic_scores(filtered_keywords, centroid)

    # Step 5: Position scores
    position_scores = _compute_position_scores(filtered_keywords, texts)

    # Step 6: N-gram preference scores
    ngram_scores = _compute_ngram_scores(filtered_keywords, doc_freq_map, num_docs)

    # Step 7: Normalize raw scores
    # KeyBERT scores
    keybert_scores = {kw: np.mean(candidates[kw]) for kw in filtered_keywords}
    max_keybert = max(keybert_scores.values()) if keybert_scores else 1.0
    keybert_norm = {kw: s / max_keybert for kw, s in keybert_scores.items()}

    # TF-IDF scores
    tfidf_scores = {kw: tfidf_map.get(kw, 0.0) for kw in filtered_keywords}
    max_tfidf = max(tfidf_scores.values()) if tfidf_scores else 1.0
    tfidf_norm = {kw: s / max(max_tfidf, 1e-6) for kw, s in tfidf_scores.items()}

    # Frequency scores (log scale for better distribution)
    # Use document frequency for scoring (how many docs mention this keyword)
    doc_freq_values = np.array([doc_counts[kw] for kw in filtered_keywords])
    log_freq = np.log1p(doc_freq_values)  # log(1 + x) to handle 0
    max_log_freq = log_freq.max() if log_freq.size > 0 else 1.0
    freq_norm = {kw: float(log_freq[i] / max(max_log_freq, 1e-6))
                 for i, kw in enumerate(filtered_keywords)}

    # Step 8: Compute final scores
    results: List[Dict[str, Any]] = []

    for kw in filtered_keywords:
        # Weighted combination
        score = (
            _W_SEMANTIC * semantic_scores.get(kw, 0.5) +
            _W_TFIDF * tfidf_norm.get(kw, 0.0) +
            _W_FREQUENCY * freq_norm.get(kw, 0.0) +
            _W_POSITION * position_scores.get(kw, 0.0) +
            _W_NGRAM * ngram_scores.get(kw, 0.5)
        )

        # Blend with KeyBERT for semantic quality
        final_score = 0.6 * score + 0.4 * keybert_norm.get(kw, 0.0)

        # Clamp to [0, 1]
        final_score = max(0.0, min(1.0, final_score))

        results.append({
            "keyword": kw,
            "relevance_score": float(round(final_score, 6)),
            "doc_frequency": int(doc_counts[kw]),  # Unique documents containing keyword
            "total_occurrences": int(total_counts[kw]),  # Total mentions across corpus
        })

    # Step 9: Sort by relevance (primary), doc frequency (secondary), then alphabetical
    results.sort(
        key=lambda item: (
            -float(item["relevance_score"]),
            -int(item["doc_frequency"]),
            str(item["keyword"]),
        )
    )

    return results


# -----------------------------------------------------------------------------
# Main Extraction Functions
# -----------------------------------------------------------------------------
def _extract_keywords_hybrid(
    texts: List[str],
    max_keywords: Optional[int],
    ngram_range: Tuple[int, int],
    max_texts: int,
) -> List[Dict[str, Any]]:
    """
    Hybrid keyword extraction pipeline.

    1. Prepare and normalize texts
    2. Extract KeyBERT candidates
    3. Score using multi-signal approach
    4. Return top keywords
    """
    if not texts:
        return []

    texts_to_process = _prepare_texts(texts, max_texts)
    if not texts_to_process:
        return []

    logger.info("Processing %d texts for keyword extraction", len(texts_to_process))

    # Extract more candidates than needed for better filtering
    per_doc_top_n = max(20, (max_keywords or 30) * 2)
    candidates = _extract_keybert_candidates(
        texts_to_process,
        ngram_range=ngram_range,
        per_doc_top_n=per_doc_top_n,
    )

    logger.info("Extracted %d candidate keywords from KeyBERT", len(candidates))

    # Score all candidates
    scored = _score_candidates(
        candidates=candidates,
        texts=texts_to_process,
        ngram_range=ngram_range,
    )

    # Limit results
    if max_keywords is not None and max_keywords > 0:
        scored = scored[:max_keywords]

    logger.info(
        "Hybrid extraction complete: %d keywords from %d documents",
        len(scored),
        len(texts_to_process),
    )

    return scored


async def extract_keywords_async(
    texts: List[str],
    top_n: int = 15,
    ngram_range: Tuple[int, int] = (1, 2),
    max_texts: int = 100,
    context_summary: Optional[str] = None,
    use_gpt: bool = False,
    max_keywords: Optional[int] = None,
    prefer_bigrams: bool = True,
) -> List[Dict[str, Any]]:
    """
    Async hybrid deterministic keyword extraction.

    Args:
        texts: List of text documents to analyze
        top_n: Number of keywords to return (legacy param)
        ngram_range: N-gram range for extraction (default: 1-2 word phrases)
        max_texts: Maximum texts to process
        context_summary: Ignored (kept for API compatibility)
        use_gpt: Ignored (LLM filtering disabled for determinism)
        max_keywords: Maximum keywords to return (overrides top_n)
        prefer_bigrams: Ignored (bigram preference built into scoring)

    Returns:
        List of dicts with:
        - keyword: The extracted keyword/phrase
        - relevance_score: 0-1 normalized relevance
        - doc_frequency: Number of unique documents containing keyword
        - total_occurrences: Total mentions across all documents
    """
    _ = context_summary
    _ = prefer_bigrams

    if use_gpt:
        logger.info("LLM filtering disabled for deterministic extraction.")

    limit = max_keywords if max_keywords is not None else (top_n if top_n > 0 else None)

    return _extract_keywords_hybrid(
        texts=texts,
        max_keywords=limit,
        ngram_range=ngram_range,
        max_texts=max_texts,
    )


def extract_keywords(
    texts: List[str],
    top_n: int = 15,
    ngram_range: Tuple[int, int] = (1, 2),
    max_texts: int = 100,
    max_keywords: Optional[int] = None,
    prefer_bigrams: bool = True,
) -> List[Dict[str, Any]]:
    """
    Synchronous deterministic keyword extraction.

    Returns:
        List of dicts with:
        - keyword: The extracted keyword/phrase
        - relevance_score: 0-1 normalized relevance
        - doc_frequency: Number of unique documents containing keyword
        - total_occurrences: Total mentions across all documents
    """
    _ = prefer_bigrams

    limit = max_keywords if max_keywords is not None else (top_n if top_n > 0 else None)

    return _extract_keywords_hybrid(
        texts=texts,
        max_keywords=limit,
        ngram_range=ngram_range,
        max_texts=max_texts,
    )
