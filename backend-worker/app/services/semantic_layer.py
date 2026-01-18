"""
Semantic Layer

Uses Sentence Transformers to provide semantic understanding of search results.
Primary use case: Detect and remove near-duplicate content that differs in phrasing
but conveys the same information.

Model: all-MiniLM-L6-v2 (80MB, fast, optimized for semantic similarity)
"""

import logging
from dataclasses import dataclass
from typing import List, Optional, Tuple
import numpy as np

from app.models.search import NormalizedResult

logger = logging.getLogger(__name__)


@dataclass
class SemanticDedupeResult:
    """Result of semantic deduplication with metadata."""
    results: List[NormalizedResult]
    total_input: int
    total_output: int
    duplicates_removed: int
    
    @property
    def removal_rate(self) -> float:
        return self.duplicates_removed / self.total_input if self.total_input > 0 else 0.0


class SemanticLayer:
    """
    Semantic analysis layer for search results.
    
    Uses sentence embeddings to understand meaning and detect
    semantically similar content even when phrased differently.
    
    Usage:
        semantic = SemanticLayer()
        deduped = semantic.deduplicate(results, threshold=0.90)
    """
    
    MODEL_NAME = "all-MiniLM-L6-v2"
    
    def __init__(self):
        self._model = None
    
    @property
    def model(self):
        """Lazy-load the model to avoid startup overhead."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                logger.info(f"Loading embedding model: {self.MODEL_NAME}")
                self._model = SentenceTransformer(self.MODEL_NAME)
                logger.info("Embedding model loaded successfully")
            except ImportError:
                logger.error("sentence-transformers not installed")
                raise ImportError(
                    "sentence-transformers is required for semantic features. "
                    "Install with: pip install sentence-transformers"
                )
        return self._model
    
    def deduplicate(
        self,
        results: List[NormalizedResult],
        threshold: float = 0.90,
    ) -> SemanticDedupeResult:
        """
        Remove semantically duplicate results.
        
        Two results are considered duplicates if their cosine similarity
        exceeds the threshold. When duplicates are found, the result with
        higher engagement (upvotes + comments) is kept.
        
        Args:
            results: List of normalized search results
            threshold: Similarity threshold (0.0-1.0). Default 0.90 is strict.
        
        Returns:
            SemanticDedupeResult with deduplicated results and metadata
        """
        if len(results) <= 1:
            return SemanticDedupeResult(
                results=results,
                total_input=len(results),
                total_output=len(results),
                duplicates_removed=0,
            )
        
        # Generate embeddings for all results
        texts = [self._get_text_for_embedding(r) for r in results]
        embeddings = self._encode_batch(texts)
        
        if embeddings is None:
            # Fallback: return original results if encoding fails
            logger.warning("Embedding generation failed, skipping semantic dedupe")
            return SemanticDedupeResult(
                results=results,
                total_input=len(results),
                total_output=len(results),
                duplicates_removed=0,
            )
        
        # Compute similarity matrix
        similarity_matrix = self._compute_similarity_matrix(embeddings)
        
        # Find duplicates and mark for removal
        to_remove = self._find_duplicates(results, similarity_matrix, threshold)
        
        # Filter out duplicates
        unique_results = [r for i, r in enumerate(results) if i not in to_remove]
        
        duplicates_removed = len(to_remove)
        if duplicates_removed > 0:
            logger.info(f"Semantic dedupe: removed {duplicates_removed} duplicates")
        
        return SemanticDedupeResult(
            results=unique_results,
            total_input=len(results),
            total_output=len(unique_results),
            duplicates_removed=duplicates_removed,
        )
    
    def _get_text_for_embedding(self, result: NormalizedResult) -> str:
        """Extract text from result for embedding generation."""
        # Combine title + first 200 chars of content
        text = f"{result.title} {result.content[:200]}"
        # Normalize whitespace
        return " ".join(text.lower().split())
    
    def _encode_batch(self, texts: List[str]) -> Optional[np.ndarray]:
        """Encode a batch of texts into embeddings."""
        try:
            embeddings = self.model.encode(
                texts,
                convert_to_numpy=True,
                normalize_embeddings=True,  # Normalize for cosine similarity
                show_progress_bar=False,
            )
            return embeddings
        except Exception as e:
            logger.error(f"Error encoding texts: {e}")
            return None
    
    def _compute_similarity_matrix(self, embeddings: np.ndarray) -> np.ndarray:
        """Compute cosine similarity matrix between all embeddings."""
        # Since embeddings are normalized, cosine similarity = dot product
        return np.dot(embeddings, embeddings.T)
    
    def _find_duplicates(
        self,
        results: List[NormalizedResult],
        similarity_matrix: np.ndarray,
        threshold: float,
    ) -> set:
        """
        Find indices of duplicate results to remove.
        
        When two results are similar above threshold, the one with
        lower engagement score is marked for removal.
        """
        n = len(results)
        to_remove = set()
        
        # Iterate through upper triangle of similarity matrix
        for i in range(n):
            if i in to_remove:
                continue
            
            for j in range(i + 1, n):
                if j in to_remove:
                    continue
                
                similarity = similarity_matrix[i, j]
                
                if similarity >= threshold:
                    # Found a duplicate pair - keep the one with higher engagement
                    score_i = self._get_engagement_score(results[i])
                    score_j = self._get_engagement_score(results[j])
                    
                    if score_i >= score_j:
                        to_remove.add(j)
                        logger.debug(
                            f"Removing duplicate: '{results[j].title[:50]}...' "
                            f"(sim={similarity:.2f}, score={score_j})"
                        )
                    else:
                        to_remove.add(i)
                        logger.debug(
                            f"Removing duplicate: '{results[i].title[:50]}...' "
                            f"(sim={similarity:.2f}, score={score_i})"
                        )
                        break  # i is removed, no need to compare more
        
        return to_remove
    
    def rank_by_similarity(
        self,
        query: str,
        results: List[NormalizedResult],
    ) -> List[NormalizedResult]:
        """
        Rank results by cosine similarity to the query.
        
        Returns a new list of results sorted by semantic relevance.
        """
        if not results:
            return []
            
        # 1. Embed Query
        query_embedding = self._encode_batch([query])
        if query_embedding is None:
            logger.warning("Query embedding failed, returning original order")
            return results
            
        # 2. Embed Results
        texts = [self._get_text_for_embedding(r) for r in results]
        result_embeddings = self._encode_batch(texts)
        if result_embeddings is None:
            logger.warning("Result embedding failed, returning original order")
            return results
            
        # 3. Compute Similarity (Query vs Results)
        # query_embedding shape: (1, 384)
        # result_embeddings shape: (N, 384)
        # similarity shape: (1, N)
        similarities = np.dot(query_embedding, result_embeddings.T)[0]
        
        # 4. Sort
        ranked_indices = np.argsort(similarities)[::-1]
        
        # Assign similarity score to result for debugging/fusion if needed
        # (For now just returning sorted list)
        
        return [results[i] for i in ranked_indices]

    def _get_engagement_score(self, result: NormalizedResult) -> float:
        """Calculate engagement score for a result."""
        return result.engagement.upvotes + result.engagement.comments * 2


# Singleton instance for reuse
_semantic_layer: Optional[SemanticLayer] = None


def get_semantic_layer() -> SemanticLayer:
    """Get or create the singleton SemanticLayer instance."""
    global _semantic_layer
    if _semantic_layer is None:
        _semantic_layer = SemanticLayer()
    return _semantic_layer
