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
    
    MODEL_ALIASES = {
        "mpnet": "all-mpnet-base-v2",
        "minilm": "all-MiniLM-L6-v2",
    }
    DEFAULT_MODEL = "mpnet"
    
    def __init__(self):
        self._models = {}
    
    def get_model(self, model_name: str = "mpnet"):
        """
        Get or lazy-load a specific model.
        
        Args:
            model_name: "mpnet" (default) or "minilm"
        """
        # Resolve alias if present
        full_name = self.MODEL_ALIASES.get(model_name, model_name)
        
        if full_name not in self._models:
            try:
                from sentence_transformers import SentenceTransformer
                logger.info(f"Loading embedding model: {full_name}")
                self._models[full_name] = SentenceTransformer(full_name)
                logger.info(f"Embedding model {full_name} loaded successfully")
            except ImportError:
                logger.error("sentence-transformers not installed")
                raise ImportError(
                    "sentence-transformers is required for semantic features. "
                    "Install with: pip install sentence-transformers"
                )
        return self._models[full_name]
    
    @property
    def model(self):
        """Deprecated property for backward compatibility (returns default)."""
        return self.get_model(self.DEFAULT_MODEL)
    
    def deduplicate(
        self,
        results: List[NormalizedResult],
        threshold: float = 0.90,
        model: str = "mpnet",
    ) -> SemanticDedupeResult:
        """
        Remove semantically duplicate results.
        
        Two results are considered duplicates if their cosine similarity
        exceeds the threshold. When duplicates are found, the result with
        higher engagement (upvotes + comments) is kept.
        
        Args:
            results: List of normalized search results
            threshold: Similarity threshold (0.0-1.0). Default 0.90 is strict.
            model: Model to use for embeddings ("mpnet" or "minilm")
        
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
        embeddings = self._encode_batch(texts, model_name=model)
        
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
    
    def _encode_batch(self, texts: List[str], model_name: str = "mpnet") -> Optional[np.ndarray]:
        """Encode a batch of texts into embeddings."""
        try:
            model = self.get_model(model_name)
            embeddings = model.encode(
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
        model: str = "mpnet",
    ) -> List[NormalizedResult]:
        """
        Rank results by cosine similarity to the query.
        
        Returns a new list of results sorted by semantic relevance.
        """
        ranked_with_scores = self.rank_with_scores(query, results, model=model)
        return [r for r, _ in ranked_with_scores]
    
    def rank_with_scores(
        self,
        query: str,
        results: List[NormalizedResult],
        model: str = "mpnet",
    ) -> List[Tuple[NormalizedResult, float]]:
        """
        Rank results by cosine similarity and return with scores.
        
        Returns list of (result, similarity_score) tuples sorted by relevance.
        """
        if not results:
            return []
            
        # 1. Embed Query
        query_embedding = self._encode_batch([query], model_name=model)
        if query_embedding is None:
            logger.warning("Query embedding failed, returning original order")
            return [(r, 0.0) for r in results]
            
        # 2. Embed Results
        texts = [self._get_text_for_embedding(r) for r in results]
        result_embeddings = self._encode_batch(texts, model_name=model)
        if result_embeddings is None:
            logger.warning("Result embedding failed, returning original order")
            return [(r, 0.0) for r in results]
            
        # 3. Compute Similarity (Query vs Results)
        similarities = np.dot(query_embedding, result_embeddings.T)[0]
        
        # 4. Pair results with scores and sort
        scored = list(zip(results, similarities.tolist()))
        scored.sort(key=lambda x: x[1], reverse=True)
        
        return scored
    
    def filter_by_relevance(
        self,
        query: str,
        results: List[NormalizedResult],
        threshold: float = 0.35,
        model: str = "mpnet",
    ) -> List[NormalizedResult]:
        """
        Filter results by semantic similarity threshold.
        
        Returns only results with similarity >= threshold.
        """
        scored = self.rank_with_scores(query, results, model=model)
        
        filtered = [(r, s) for r, s in scored if s >= threshold]
        
        if len(filtered) < len(scored):
            logger.info(
                f"Relevance filter: {len(scored)} -> {len(filtered)} "
                f"(threshold={threshold}, removed {len(scored) - len(filtered)})"
            )
        
        return [r for r, _ in filtered]
    
    def rerank_cross_encoder(
        self,
        query: str,
        results: List[NormalizedResult],
        top_k: int = 50,
    ) -> List[NormalizedResult]:
        """
        Rerank results using a cross-encoder for higher accuracy.
        
        Cross-encoders process query-document pairs together,
        providing more accurate relevance scoring than bi-encoders.
        
        Args:
            query: Search query
            results: Candidate results to rerank
            top_k: Number of results to return after reranking
            
        Returns:
            Top-k results reranked by cross-encoder
        """
        if not results:
            return []
        
        try:
            cross_encoder = self._get_cross_encoder()
            
            # Create query-document pairs
            pairs = [
                (query, self._get_text_for_embedding(r))
                for r in results
            ]
            
            # Get cross-encoder scores
            scores = cross_encoder.predict(pairs)
            
            # Sort by score
            scored = list(zip(results, scores))
            scored.sort(key=lambda x: x[1], reverse=True)
            
            logger.info(
                f"Cross-encoder rerank: {len(results)} -> top {min(top_k, len(results))}"
            )
            
            return [r for r, _ in scored[:top_k]]
            
        except Exception as e:
            logger.error(f"Cross-encoder reranking failed: {e}")
            return results[:top_k]
    
    def _get_cross_encoder(self):
        """Lazy-load the cross-encoder model."""
        if not hasattr(self, '_cross_encoder') or self._cross_encoder is None:
            try:
                from sentence_transformers import CrossEncoder
                logger.info("Loading cross-encoder model...")
                self._cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
                logger.info("Cross-encoder loaded successfully")
            except ImportError:
                raise ImportError(
                    "sentence-transformers is required for cross-encoder. "
                    "Install with: pip install sentence-transformers"
                )
        return self._cross_encoder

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

