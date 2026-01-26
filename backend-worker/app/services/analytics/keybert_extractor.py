"""
KeyBERT-based Keyword Extraction

Simple keyword extraction using KeyBERT:
- Extracts 1-3 word phrases using BERT embeddings
- Scores by semantic relevance to document
- Aggregates across multiple documents with frequency counting
"""

import logging
from typing import List, Dict, Tuple
from keybert import KeyBERT

logger = logging.getLogger(__name__)

# Lazy load model (singleton)
_model = None


def _get_model():
    """Lazy load KeyBERT model once."""
    global _model
    if _model is None:
        logger.info("Loading KeyBERT model (first time only)...")
        try:
            _model = KeyBERT(model='all-MiniLM-L6-v2')
            logger.info("KeyBERT model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load KeyBERT model: {e}")
            raise
    return _model


def extract_keywords(
    texts: List[str],
    top_n: int = 8,  # Reduced from 15 to 8 for faster processing
    ngram_range: Tuple[int, int] = (1, 3),
    max_texts: int = 100  # Limit to first 100 texts for performance
) -> Dict[str, Tuple[int, float]]:
    """
    Extract keywords from multiple texts using KeyBERT.

    Args:
        texts: List of document texts
        top_n: Number of keywords to extract per document
        ngram_range: Range of n-grams (1-3 = unigrams to trigrams)
        max_texts: Maximum number of texts to process

    Returns:
        Dict mapping keyword → (frequency, avg_relevance_score)
    """
    if not texts:
        return {}

    # Limit texts for performance (process first N texts only)
    texts_to_process = texts[:max_texts]
    if len(texts) > max_texts:
        logger.info(f"Processing first {max_texts} of {len(texts)} texts")

    try:
        model = _get_model()
    except Exception as e:
        logger.error(f"KeyBERT model loading failed: {e}")
        return {}

    # Extract keywords from all documents
    keyword_data: Dict[str, List[float]] = {}  # keyword → list of relevance scores
    processed = 0

    for text in texts_to_process:
        if not text or len(text.strip()) < 20:
            continue

        try:
            # Extract keywords with scores
            # use_mmr=True for diversity (avoid similar keywords)
            keywords = model.extract_keywords(
                text,
                keyphrase_ngram_range=ngram_range,
                stop_words='english',
                top_n=top_n,
                use_mmr=True,
                diversity=0.6  # Increased diversity to avoid duplicates
            )

            # Aggregate: keyword → list of scores (one per occurrence)
            for keyword, score in keywords:
                if keyword not in keyword_data:
                    keyword_data[keyword] = []
                keyword_data[keyword].append(score)

            processed += 1

        except Exception as e:
            logger.warning(f"KeyBERT extraction failed for text: {e}")
            continue

    # Filter out very generic single words
    GENERIC_WORDS = {
        'post', 'user', 'comment', 'thread', 'reddit', 'app', 'thing',
        'time', 'way', 'people', 'need', 'want', 'like', 'think', 'know'
    }

    # Compute final scores: (frequency, average_relevance)
    result: Dict[str, Tuple[int, float]] = {}
    for keyword, scores in keyword_data.items():
        # Skip single generic words
        if len(keyword.split()) == 1 and keyword.lower() in GENERIC_WORDS:
            continue

        frequency = len(scores)
        avg_score = sum(scores) / len(scores)
        result[keyword] = (frequency, avg_score)

    logger.info(f"Extracted {len(result)} unique keywords from {processed} documents")
    return result
