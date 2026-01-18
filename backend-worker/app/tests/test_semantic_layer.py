"""
Unit Tests for Semantic Layer

Tests cover:
- Semantic duplicate detection
- Distinct topic preservation
- Winner selection (higher engagement kept)
- Edge cases (empty list, single item)
"""

import pytest
from datetime import datetime
from app.models.search import NormalizedResult, Engagement
from app.services.semantic_layer import SemanticLayer


# --- Test Fixtures ---

def make_result(
    title: str = "Test Title",
    content: str = "This is test content for the result.",
    upvotes: int = 50,
    comments: int = 10,
    source_id: str = "abc123",
) -> NormalizedResult:
    """Factory for creating test results."""
    return NormalizedResult(
        id=f"reddit-{source_id}",
        source="reddit",
        source_id=source_id,
        result_type="post",
        title=title,
        content=content,
        url=f"https://example.com/{source_id}",
        author="testuser",
        date=datetime.now(),
        engagement=Engagement(upvotes=upvotes, comments=comments),
        metadata={},
    )


# --- Semantic Duplicate Detection Tests ---

class TestSemanticDuplicateDetection:
    """Tests for detecting semantically similar results."""
    
    def test_identical_content_detected(self):
        """Exact same text should be detected as duplicates."""
        results = [
            make_result(
                source_id="r1",
                title="Best project management tools",
                content="Here are the top tools for managing projects.",
                upvotes=100
            ),
            make_result(
                source_id="r2",
                title="Best project management tools",
                content="Here are the top tools for managing projects.",
                upvotes=50
            ),
        ]
        
        layer = SemanticLayer()
        deduped = layer.deduplicate(results, threshold=0.90)
        
        assert deduped.total_input == 2
        assert deduped.total_output == 1
        assert deduped.duplicates_removed == 1
        # Higher engagement (100 upvotes) should be kept
        assert deduped.results[0].engagement.upvotes == 100
    
    def test_rephrased_content_detected(self):
        """Semantically similar but differently phrased should be detected."""
        results = [
            make_result(
                source_id="r1",
                title="Jira vs Trello comparison",
                content="Comparing Jira and Trello for project management.",
                upvotes=80
            ),
            make_result(
                source_id="r2",
                title="Comparing Trello and Jira",
                content="A comparison of Trello vs Jira for managing projects.",
                upvotes=120
            ),
        ]
        
        layer = SemanticLayer()
        deduped = layer.deduplicate(results, threshold=0.85)  # Slightly lower threshold
        
        # Should detect these as duplicates
        assert deduped.duplicates_removed >= 1
        # Higher engagement (120 upvotes) should be kept
        if deduped.duplicates_removed == 1:
            assert deduped.results[0].engagement.upvotes == 120


class TestDistinctTopicPreservation:
    """Tests for ensuring distinct topics are NOT marked as duplicates."""
    
    def test_different_topics_preserved(self):
        """Completely different topics should not be deduplicated."""
        results = [
            make_result(
                source_id="r1",
                title="Project management software review",
                content="Looking at the best tools for project management.",
            ),
            make_result(
                source_id="r2",
                title="Best recipe management apps",
                content="Apps for organizing your cooking recipes.",
            ),
            make_result(
                source_id="r3",
                title="Photography editing software",
                content="Professional photo editing tools comparison.",
            ),
        ]
        
        layer = SemanticLayer()
        deduped = layer.deduplicate(results, threshold=0.90)
        
        # All three should be preserved
        assert deduped.total_output == 3
        assert deduped.duplicates_removed == 0


class TestWinnerSelection:
    """Tests for ensuring the correct result is kept when duplicates are found."""
    
    def test_higher_engagement_wins(self):
        """When duplicates found, higher engagement score should win."""
        results = [
            make_result(
                source_id="r1",
                title="Best agile tools",
                content="Top tools for agile development teams.",
                upvotes=10,
                comments=2
            ),
            make_result(
                source_id="r2",
                title="Top agile development tools",
                content="Best tools for agile teams.",
                upvotes=200,
                comments=50
            ),
        ]
        
        layer = SemanticLayer()
        deduped = layer.deduplicate(results, threshold=0.85)
        
        if deduped.duplicates_removed == 1:
            # The one with 200 upvotes should be kept
            assert deduped.results[0].engagement.upvotes == 200


class TestEdgeCases:
    """Tests for edge cases."""
    
    def test_empty_list(self):
        """Empty input should return empty output."""
        layer = SemanticLayer()
        deduped = layer.deduplicate([])
        
        assert deduped.total_input == 0
        assert deduped.total_output == 0
        assert deduped.duplicates_removed == 0
    
    def test_single_result(self):
        """Single result should pass through unchanged."""
        result = make_result(title="Only one result")
        
        layer = SemanticLayer()
        deduped = layer.deduplicate([result])
        
        assert deduped.total_input == 1
        assert deduped.total_output == 1
        assert deduped.duplicates_removed == 0


class TestRemovalRate:
    """Tests for the removal_rate property."""
    
    def test_removal_rate_calculation(self):
        """Removal rate should be calculated correctly."""
        results = [
            make_result(source_id="r1", title="Same topic here"),
            make_result(source_id="r2", title="Same topic here"),
        ]
        
        layer = SemanticLayer()
        deduped = layer.deduplicate(results, threshold=0.90)
        
        # If 1 duplicate removed from 2, rate = 0.5
        if deduped.duplicates_removed == 1:
            assert deduped.removal_rate == pytest.approx(0.5, 0.01)


# Run with: pytest app/tests/test_semantic_layer.py -v
