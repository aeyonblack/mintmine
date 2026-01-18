"""
Fusion Engine

Implements Reciprocal Rank Fusion (RRF) for merging multiple ranked result sets.
"""
from typing import List, Dict
from app.models.search import NormalizedResult

class FusionEngine:
    @staticmethod
    def reciprocal_rank_fusion(
        rankings: List[List[NormalizedResult]],
        weights: List[float] = None,
        k: int = 60
    ) -> List[NormalizedResult]:
        """
        Merge multiple ranked lists using RRF.
        
        Score = sum(weight * (1 / (k + rank)))
        """
        if not rankings:
            return []
            
        if weights is None:
            weights = [1.0] * len(rankings)
            
        # Map item IDs to their fused score
        scores: Dict[str, float] = {}
        # Keep map of ID -> Object to reconstruct list
        item_map: Dict[str, NormalizedResult] = {}
        
        for i, ranking in enumerate(rankings):
            weight = weights[i]
            for rank, item in enumerate(ranking):
                # Unique key for the item
                item_key = item.id
                item_map[item_key] = item
                
                # RRF formula
                score = weight * (1.0 / (k + rank + 1))
                scores[item_key] = scores.get(item_key, 0.0) + score
                
        # Sort by fused score descending
        sorted_items = sorted(
            scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [item_map[item_id] for item_id, _ in sorted_items]
