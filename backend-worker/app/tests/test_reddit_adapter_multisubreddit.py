import asyncio
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from app.models.search import SearchFilters
from app.services.adapters.reddit import RedditAdapter
from app.services.google_serp_reddit import GoogleRedditResult


class FakeRedditPost:
    def __init__(
        self,
        *,
        post_id: str,
        subreddit: str,
        score: int = 10,
        comments: int = 2,
        created_at: datetime | None = None,
    ):
        self._created_at = created_at or datetime.now(timezone.utc)
        self._post_id = post_id
        self._subreddit = subreddit
        self._score = score
        self._comments = comments

    def to_dict(self):
        return {
            "id": self._post_id,
            "title": f"Post {self._post_id}",
            "body": f"Body for {self._post_id}",
            "author": "tester",
            "subreddit": self._subreddit,
            "score": self._score,
            "num_comments": self._comments,
            "url": f"https://reddit.com/r/{self._subreddit}/comments/{self._post_id}",
            "created_utc": self._created_at.isoformat(),
            "permalink": f"https://reddit.com/r/{self._subreddit}/comments/{self._post_id}",
            "is_high_intent": False,
            "sentiment": "neutral",
        }


class RedditAdapterMultiSubredditTests(unittest.TestCase):
    def test_explicit_subreddits_use_per_lane_budget_and_bounded_concurrency(self):
        adapter = RedditAdapter()
        subreddits = ["saas", "startups", "marketing", "webdev", "programming"]
        calls: list[tuple[str, int, str]] = []
        active_lanes = 0
        max_active_lanes = 0

        async def fake_lane(query, subreddit, time_range, requested_limit, semaphore):
            nonlocal active_lanes, max_active_lanes
            async with semaphore:
                calls.append((subreddit, requested_limit, time_range))
                active_lanes += 1
                max_active_lanes = max(max_active_lanes, active_lanes)
                await asyncio.sleep(0.01)
                active_lanes -= 1
                return [FakeRedditPost(post_id=f"{subreddit}-1", subreddit=subreddit)]

        filters = SearchFilters(
            subreddits=subreddits,
            time_range="week",
            result_limit=50,
            limit_per_source=20,
        )

        with patch.object(adapter, "_google_discovery", return_value=[]), patch.object(
            adapter,
            "_fetch_native_subreddit_lane",
            new=fake_lane,
        ):
            results = asyncio.run(adapter.search("crm", filters))

        self.assertEqual(len(calls), len(subreddits))
        self.assertEqual({call[0] for call in calls}, set(subreddits))
        self.assertTrue(all(call[1] == 4 for call in calls))
        self.assertTrue(all(call[2] == "week" for call in calls))
        self.assertLessEqual(max_active_lanes, adapter.MAX_SUBREDDIT_LANE_CONCURRENCY)
        self.assertEqual({result.metadata["subreddit"] for result in results}, set(subreddits))

    def test_partial_lane_failures_keep_successful_subreddits_and_google_boost(self):
        adapter = RedditAdapter()
        now = datetime.now(timezone.utc)

        async def fake_lane(query, subreddit, time_range, requested_limit, semaphore):
            async with semaphore:
                if subreddit == "startups":
                    raise RuntimeError("temporary reddit failure")

                created_at = now - timedelta(minutes=30 if subreddit == "saas" else 60)
                return [
                    FakeRedditPost(
                        post_id=f"{subreddit}-1",
                        subreddit=subreddit,
                        score=12,
                        comments=2,
                        created_at=created_at,
                    )
                ]

        google_results = [
            GoogleRedditResult(
                url="https://reddit.com/r/marketing/comments/marketing-1",
                title="marketing post",
                snippet="",
                subreddit="marketing",
                post_id="marketing-1",
                rank=1,
            )
        ]

        filters = SearchFilters(
            subreddits=["saas", "startups", "marketing"],
            time_range="week",
            result_limit=50,
            limit_per_source=50,
        )

        with patch.object(adapter, "_google_discovery", return_value=google_results), patch.object(
            adapter,
            "_fetch_native_subreddit_lane",
            new=fake_lane,
        ):
            results = asyncio.run(adapter.search("crm", filters))

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0].source_id, "marketing-1")
        self.assertEqual({result.source_id for result in results}, {"saas-1", "marketing-1"})
        self.assertTrue(results[0].metadata["google_discovered"])

    def test_all_selected_subreddit_lanes_failing_raises(self):
        adapter = RedditAdapter()

        async def failing_lane(query, subreddit, time_range, requested_limit, semaphore):
            async with semaphore:
                raise RuntimeError(f"lane failed for {subreddit}")

        filters = SearchFilters(
            subreddits=["saas", "startups"],
            time_range="week",
            result_limit=50,
            limit_per_source=50,
        )

        with patch.object(adapter, "_google_discovery", return_value=[]), patch.object(
            adapter,
            "_fetch_native_subreddit_lane",
            new=failing_lane,
        ):
            with self.assertRaises(RuntimeError):
                asyncio.run(adapter.search("crm", filters))


if __name__ == "__main__":
    unittest.main()
