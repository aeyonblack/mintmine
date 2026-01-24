"""
Deduplication Logic

Strategies for removing duplicate search results.
"""
import hashlib
from typing import List, Set
from app.models.search import NormalizedResult

class ResultDeduplicator:
    """
    Standard deduplication strategies for search results.
    """

    def deduplicate(self, results: List[NormalizedResult], strict_only: bool = False) -> List[NormalizedResult]:
        """
        Remove duplicates using strict fingerprinting.

        Strategies:
        1. URL (normalized)
        2. Source + Source ID
        3. Content Hash (Title + Body snippet) - skipped if strict_only=True

        Args:
            results: List of results to deduplicate
            strict_only: If True, only use URL and Source+ID (skip content hash).
                        Use for review mining where similar content is expected.
        """
        seen_urls: Set[str] = set()
        seen_source_ids: Set[str] = set()
        seen_content_hashes: Set[str] = set()
        unique_results: List[NormalizedResult] = []

        for result in results:
            # Strategy 1: URL-based dedup
            if result.url:
                normalized_url = result.url.lower().rstrip('/')
                if normalized_url in seen_urls:
                    continue
                seen_urls.add(normalized_url)

            # Strategy 2: Source + ID based dedup
            source_key = f"{result.source}:{result.source_id}"
            if source_key in seen_source_ids:
                continue
            seen_source_ids.add(source_key)

            # Strategy 3: Content hash for near-duplicates (skip for review mining)
            if not strict_only:
                content_fingerprint = self._compute_content_hash(result)
                if content_fingerprint in seen_content_hashes:
                    continue
                seen_content_hashes.add(content_fingerprint)

            unique_results.append(result)

        return unique_results
    
    def _compute_content_hash(self, result: NormalizedResult) -> str:
        """
        Compute a hash of the result's content for near-duplicate detection.
        Uses title + first 200 chars of content, normalized.
        """
        text = (result.title + result.content[:200]).lower()
        # Remove common variations (whitespace, punctuation)
        normalized = ''.join(c for c in text if c.isalnum())
        return hashlib.md5(normalized.encode()).hexdigest()
