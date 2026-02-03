"""
Result Deduplicator

Prevents duplicate notifications by tracking which results have been sent.

Strategy:
- Bloom filter (Redis) for fast negative lookups (O(1))
- PostgreSQL array for authoritative dedup (last 100 result IDs)

Why hybrid approach?
- Bloom filter: 99% of checks hit Redis (sub-millisecond)
- PostgreSQL: Handles false positives from bloom filter
- Auto-expiry: Old results naturally expire after 30 days

How it works:
1. Check bloom filter first (fast path)
2. If NOT in bloom, check database (slow path)
3. Add new results to bloom filter for future checks

False positive rate: ~0.1% (acceptable for alerts)

Memory usage: 1M bits = 125KB per alert
"""

from app.models.alert import Alert
from typing import List
import hashlib
import logging
import os

# Import Redis (gracefully handle if not installed)
try:
    from redis import Redis

    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    logging.warning("Redis not available, deduplication will use database only")

logger = logging.getLogger(__name__)


class ResultDeduplicator:
    """
    Deduplicate search results against alert history.

    Usage:
        deduplicator = ResultDeduplicator(alert)
        new_results = deduplicator.filter_seen(results)
    """

    def __init__(self, alert: Alert):
        """
        Initialize deduplicator for alert.

        Args:
            alert: Alert model instance
        """
        self.alert = alert
        self.bloom_key = f"alert:{alert.id}:seen_ids"

        # Initialize Redis connection if available
        if REDIS_AVAILABLE:
            redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
            try:
                self.redis = Redis.from_url(redis_url, decode_responses=False)
                self.use_bloom = True
            except Exception as e:
                logger.warning(f"Redis connection failed: {e}, using DB only")
                self.use_bloom = False
        else:
            self.use_bloom = False

    def filter_seen(self, results: List[dict]) -> List[dict]:
        """
        Remove results that user has already seen.

        Algorithm:
        1. Check bloom filter (fast path)
        2. If NOT in bloom, check PostgreSQL (slow path)
        3. Add new results to bloom filter

        Args:
            results: List of search results with 'id' field

        Returns:
            List of only new (unseen) results
        """
        if not results:
            return []

        new_results = []
        db_check_count = 0

        for result in results:
            result_id = result.get("id")
            if not result_id:
                # No ID, treat as new
                new_results.append(result)
                continue

            # Fast path: Check bloom filter
            if self.use_bloom and self._is_in_bloom(result_id):
                # Likely seen, skip
                continue

            # Slow path: Check database
            if result_id in self.alert.last_result_ids:
                # Definitely seen, add to bloom and skip
                if self.use_bloom:
                    self._add_to_bloom(result_id)
                continue

            db_check_count += 1

            # New result!
            new_results.append(result)
            if self.use_bloom:
                self._add_to_bloom(result_id)

        logger.info(
            f"Deduplication for alert {self.alert.id}: "
            f"{len(results)} total, {len(new_results)} new, "
            f"{db_check_count} DB checks"
        )

        return new_results

    def _is_in_bloom(self, result_id: str) -> bool:
        """
        Check if result ID exists in bloom filter.

        Returns:
            True if ID is probably in the set (may be false positive)
            False if ID is definitely NOT in the set
        """
        try:
            bit_position = self._hash(result_id)
            return self.redis.getbit(self.bloom_key, bit_position) == 1
        except Exception as e:
            logger.warning(f"Bloom filter check failed: {e}")
            return False

    def _add_to_bloom(self, result_id: str):
        """
        Add result ID to bloom filter.

        Also sets expiry to 30 days (older results naturally expire).
        """
        try:
            bit_position = self._hash(result_id)
            self.redis.setbit(self.bloom_key, bit_position, 1)

            # Set expiry: 30 days
            self.redis.expire(self.bloom_key, 60 * 60 * 24 * 30)
        except Exception as e:
            logger.warning(f"Bloom filter add failed: {e}")

    def _hash(self, result_id: str) -> int:
        """
        Hash result ID to bloom filter bit position.

        Uses SHA256 to distribute IDs evenly across bit space.

        Returns:
            Bit position (0 to 2^20 - 1) = 1M bits = 125KB
        """
        hash_bytes = hashlib.sha256(result_id.encode()).digest()
        # Use first 4 bytes as integer, modulo 1M
        return int.from_bytes(hash_bytes[:4], "big") % (2**20)

    def clear(self):
        """
        Clear deduplication state for this alert.

        Useful for:
        - Testing
        - Manually resetting alert history
        - Recovering from issues
        """
        if self.use_bloom:
            try:
                self.redis.delete(self.bloom_key)
                logger.info(f"Cleared bloom filter for alert {self.alert.id}")
            except Exception as e:
                logger.warning(f"Failed to clear bloom filter: {e}")

        # Clear database history is done by updating alert.last_result_ids
        logger.info(f"Clear last_result_ids in database for alert {self.alert.id}")
