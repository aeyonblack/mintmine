"""
Unit Tests for Result Filter

Tests cover:
- Spam pattern detection
- Engagement threshold filtering (tiered)
- Relevance scoring
- Deduplication behavior (inherited from orchestrator)
- Cross-source compatibility
"""

import pytest
from datetime import datetime
from app.models.search import NormalizedResult, Engagement
from app.lib.result_filter import ResultFilter, FilteredResults
from app.lib.filter_config import get_config, UNIVERSAL_SPAM_PATTERNS


# --- Test Fixtures ---

def make_result(
    source: str = "reddit",
    title: str = "Test Title",
    content: str = "This is test content with enough length to pass validation.",
    upvotes: int = 50,
    comments: int = 10,
    source_id: str = "abc123",
) -> NormalizedResult:
    """Factory for creating test results."""
    return NormalizedResult(
        id=f"{source}-{source_id}",
        source=source,
        source_id=source_id,
        result_type="post",
        title=title,
        content=content,
        url=f"https://example.com/{source_id}",
        author="testuser",
        date=datetime.now(),
        engagement=Engagement(upvotes=upvotes, comments=comments),
        metadata={"subreddit": "test"} if source == "reddit" else {},
    )


# --- Spam Detection Tests ---

class TestSpamDetection:
    """Tests for spam pattern detection."""
    
    def test_referral_code_detected(self):
        """Referral codes should be filtered as spam."""
        result = make_result(
            content="Use my referral code ABC123 for 10% off!"
        )
        filter = ResultFilter()
        filtered = filter.filter_results([result], query="test")
        
        assert filtered.total_output == 0
        assert filtered.spam_removed == 1
    
    def test_affiliate_link_detected(self):
        """Affiliate language should be filtered."""
        result = make_result(
            content="Check out this affiliate promo code for great deals"
        )
        filter = ResultFilter()
        filtered = filter.filter_results([result], query="test")
        
        assert filtered.spam_removed == 1
    
    def test_url_shortener_detected(self):
        """URL shorteners (often spam) should be filtered."""
        result = make_result(
            content="Click here: bit.ly/abc123 for more info"
        )
        filter = ResultFilter()
        filtered = filter.filter_results([result], query="test")
        
        assert filtered.spam_removed == 1
    
    def test_deleted_content_detected(self):
        """Deleted/removed content should be filtered."""
        result = make_result(content="[deleted]")
        filter = ResultFilter()
        filtered = filter.filter_results([result], query="test")
        
        assert filtered.spam_removed == 1
    
    def test_short_content_rejected(self):
        """Content too short is considered spam."""
        result = make_result(content="Too short")
        filter = ResultFilter()
        filtered = filter.filter_results([result], query="test")
        
        assert filtered.spam_removed == 1
    
    def test_legitimate_content_passes(self):
        """Legitimate content should not be flagged as spam."""
        result = make_result(
            title="Best project management tools in 2024",
            content="Here's my comprehensive review of the top project management tools for teams..."
        )
        filter = ResultFilter()
        filtered = filter.filter_results([result], query="project management")
        
        assert filtered.total_output == 1
        assert filtered.spam_removed == 0


# --- Engagement Threshold Tests ---

class TestEngagementThresholds:
    """Tests for tiered engagement filtering."""
    
    def test_strict_tier_high_engagement_passes(self):
        """High engagement (30+ upvotes) passes strict tier for Reddit."""
        result = make_result(source="reddit", upvotes=50, comments=10)
        filter = ResultFilter()
        filtered = filter.filter_results([result], query="test", tier="strict")
        
        assert filtered.total_output == 1
    
    def test_strict_tier_low_engagement_rejected(self):
        """Low engagement fails strict tier."""
        result = make_result(source="reddit", upvotes=5, comments=1)
        filter = ResultFilter()
        filtered = filter.filter_results([result], query="test", tier="strict")
        
        assert filtered.total_output == 0
        assert filtered.low_engagement_removed == 1
    
    def test_relaxed_tier_medium_engagement_passes(self):
        """Medium engagement (10+ upvotes) passes relaxed tier."""
        result = make_result(source="reddit", upvotes=15, comments=3)
        filter = ResultFilter()
        filtered = filter.filter_results([result], query="test", tier="relaxed")
        
        assert filtered.total_output == 1
    
    def test_minimal_tier_low_engagement_passes(self):
        """Low engagement (5+ upvotes) passes minimal tier."""
        result = make_result(source="reddit", upvotes=5, comments=0)
        filter = ResultFilter()
        filtered = filter.filter_results([result], query="test", tier="minimal")
        
        assert filtered.total_output == 1
    
    def test_hackernews_different_thresholds(self):
        """HN has lower thresholds than Reddit."""
        result = make_result(source="hackernews", upvotes=10, comments=3)
        filter = ResultFilter()
        
        # Should pass strict for HN (threshold is 10)
        filtered = filter.filter_results([result], query="test", tier="strict")
        assert filtered.total_output == 1


# --- Relevance Scoring Tests ---

class TestRelevanceScoring:
    """Tests for relevance scoring with keyword matching."""
    
    def test_keyword_in_title_boosts_score(self):
        """Keywords in title should boost relevance score."""
        result_match = make_result(
            title="Best project management tools for teams",
            upvotes=10, comments=2
        )
        result_no_match = make_result(
            title="Random topic without keywords",
            upvotes=10, comments=2
        )
        
        filter = ResultFilter()
        # Use relaxed tier so both pass engagement
        filtered = filter.filter_results(
            [result_no_match, result_match], 
            query="project management tools",
            tier="relaxed"
        )
        
        # Result with keyword match should be ranked first
        assert filtered.results[0].title == result_match.title
    
    def test_non_strict_matching(self):
        """Matching should work even without exact phrase match."""
        result = make_result(
            title="Management systems for projects and teams",
            content="This tool helps with managing complex projects effectively..."
        )
        
        filter = ResultFilter()
        # Tokens "management", "projects" should match
        filtered = filter.filter_results([result], query="project management", tier="relaxed")
        
        assert filtered.total_output == 1
    
    def test_stop_words_ignored(self):
        """Common stop words should not affect scoring."""
        result = make_result(
            title="The best tools",  # "the", "best" are stop words
            content="This is a great tool for productivity."
        )
        
        filter = ResultFilter()
        # Query "the best free tools" - stop words filtered, "tools" matches
        filtered = filter.filter_results([result], query="the best free tools", tier="relaxed")
        
        assert filtered.total_output == 1


# --- Progressive Relaxation Tests ---

class TestProgressiveRelaxation:
    """Tests for progressive tier relaxation."""
    
    def test_relaxation_when_strict_insufficient(self):
        """Should relax to next tier when strict yields too few results."""
        # Create results that only pass relaxed tier
        results = [
            make_result(source_id=f"r{i}", upvotes=15, comments=3)
            for i in range(15)
        ]
        
        filter = ResultFilter()
        filtered = filter.filter_with_progressive_relaxation(
            results=results,
            query="test query",
            target_count=10,
        )
        
        # Should use relaxed tier (strict requires 30+ upvotes)
        assert filtered.tier_used in ["relaxed", "minimal"]
        assert filtered.total_output >= 10
    
    def test_strict_used_when_sufficient(self):
        """Should stay on strict tier when plenty of high-quality results."""
        # Create high-engagement results
        results = [
            make_result(source_id=f"r{i}", upvotes=100, comments=20)
            for i in range(20)
        ]
        
        filter = ResultFilter()
        filtered = filter.filter_with_progressive_relaxation(
            results=results,
            query="test query",
            target_count=10,
        )
        
        assert filtered.tier_used == "strict"


# --- Cross-Source Compatibility Tests ---

class TestCrossSourceCompatibility:
    """Tests for filtering across different sources."""
    
    def test_mixed_sources_filtered_correctly(self):
        """Filter should apply correct config per source."""
        results = [
            make_result(source="reddit", source_id="r1", upvotes=50, comments=10),
            make_result(source="hackernews", source_id="h1", upvotes=15, comments=5),
            make_result(source="producthunt", source_id="p1", upvotes=25, comments=8),
        ]
        
        filter = ResultFilter()
        filtered = filter.filter_results(results, query="test tools", tier="strict")
        
        # All should pass their respective strict thresholds
        # Reddit: 30+, HN: 10+, ProductHunt: 20+
        assert filtered.total_output == 3
    
    def test_unknown_source_uses_defaults(self):
        """Unknown sources should use default filter config."""
        result = make_result(source="unknownsource", upvotes=10, comments=2)
        
        filter = ResultFilter()
        filtered = filter.filter_results([result], query="test", tier="strict")
        
        # Default strict threshold is 5, so 10 should pass
        assert filtered.total_output == 1
    
    def test_app_store_reviews_higher_content_requirement(self):
        """App store reviews require longer content."""
        short_review = make_result(
            source="googleplay",
            content="Great app!",  # Too short for app reviews
            upvotes=20, comments=0
        )
        long_review = make_result(
            source="googleplay",
            source_id="long1",
            content="This app has completely transformed how I manage my projects. The interface is intuitive and the features are comprehensive.",
            upvotes=20, comments=0
        )
        
        filter = ResultFilter()
        filtered = filter.filter_results([short_review, long_review], query="app", tier="relaxed")
        
        # Only the long review should pass (min 50 chars for app stores)
        assert filtered.total_output == 1
        assert filtered.results[0].source_id == "long1"


# --- FilteredResults Metadata Tests ---

class TestFilteredResultsMetadata:
    """Tests for FilteredResults metadata."""
    
    def test_retention_rate_calculated(self):
        """Retention rate should be calculated correctly."""
        results = [
            make_result(source_id=f"r{i}", upvotes=50, comments=10)
            for i in range(10)
        ]
        results.append(make_result(source_id="spam", content="Use my referral code!"))
        
        filter = ResultFilter()
        filtered = filter.filter_results(results, query="test")
        
        # 10 passed, 1 spam removed, so 10/11 retention
        assert filtered.retention_rate == pytest.approx(10/11, 0.01)
    
    def test_empty_input_handled(self):
        """Empty input should return empty result with zeros."""
        filter = ResultFilter()
        filtered = filter.filter_results([], query="test")
        
        assert filtered.total_input == 0
        assert filtered.total_output == 0
        assert filtered.retention_rate == 0.0


# Run with: pytest app/tests/test_result_filter.py -v
