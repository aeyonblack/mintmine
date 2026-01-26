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

# Lazy load model
_model = None


def _get_model():
    """Lazy load KeyBERT model."""
    global _model
    if _model is None:
        _model = KeyBERT()
    return _model


def extract_keywords(
    texts: List[str],
    top_n: int = 10,
    ngram_range: Tuple[int, int] = (1, 3)
) -> Dict[str, Tuple[int, float]]:
    """
    Extract keywords from multiple texts using KeyBERT.

    Args:
        texts: List of document texts
        top_n: Number of keywords to extract per document
        ngram_range: Range of n-grams (1-3 = unigrams to trigrams)

    Returns:
        Dict mapping keyword → (frequency, avg_relevance_score)
    """
    if not texts:
        return {}

    model = _get_model()

    # Extract keywords from all documents
    keyword_data: Dict[str, List[float]] = {}  # keyword → list of relevance scores

    for text in texts:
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
                diversity=0.5
            )

            # Aggregate: keyword → list of scores (one per occurrence)
            for keyword, score in keywords:
                if keyword not in keyword_data:
                    keyword_data[keyword] = []
                keyword_data[keyword].append(score)

        except Exception as e:
            logger.warning(f"KeyBERT extraction failed for text: {e}")
            continue

    # Compute final scores: (frequency, average_relevance)
    result: Dict[str, Tuple[int, float]] = {}
    for keyword, scores in keyword_data.items():
        frequency = len(scores)
        avg_score = sum(scores) / len(scores)
        result[keyword] = (frequency, avg_score)

    logger.info(f"Extracted {len(result)} unique keywords from {len(texts)} documents")
    return result
