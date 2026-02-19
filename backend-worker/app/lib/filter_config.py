"""
Filter Configuration

Source-specific thresholds and patterns for the result filtering layer.
All tuning knobs are centralized here for easy adjustment.
"""

from dataclasses import dataclass, field
from typing import Dict, List
import re


@dataclass
class FilterConfig:
    """
    Configuration for filtering results from a specific source.
    
    Engagement tiers follow the strategy document:
    - strict: High quality, used when plenty of results available
    - relaxed: Medium quality, used when strict yields too few
    - minimal: Low barrier, last resort before accepting all
    """
    
    # Engagement thresholds per tier (upvotes/points)
    engagement_tiers: Dict[str, int] = field(default_factory=dict)
    
    # Minimum comments to consider a result engaging
    min_comments: Dict[str, int] = field(default_factory=dict)
    
    # Regex patterns that indicate spam (compiled for performance)
    spam_patterns: List[str] = field(default_factory=list)
    
    # Minimum content length (chars) to be considered valid
    min_content_length: int = 20
    
    # Score boost for keyword matches
    relevance_boost: float = 10.0
    
    def get_engagement_threshold(self, tier: str = "strict") -> int:
        return self.engagement_tiers.get(tier, 0)
    
    def get_min_comments(self, tier: str = "strict") -> int:
        return self.min_comments.get(tier, 0)
    
    def get_compiled_spam_patterns(self) -> List[re.Pattern]:
        return [re.compile(p, re.IGNORECASE) for p in self.spam_patterns]


# Spam patterns that apply to ALL sources (never relax these)
UNIVERSAL_SPAM_PATTERNS = [
    r"(?:use\s+)?(?:my\s+)?(?:referral|affiliate|promo)\s*code",
    r"bit\.ly|tinyurl\.com|t\.co|goo\.gl",  # URL shorteners (often spam)
    r"(?:click|check)\s+(?:my\s+)?(?:bio|profile|link)",
    r"(?:dm|message)\s+(?:me|for)\s+(?:more|details|info)",
    r"^(?:deleted|removed)$",  # Removed content
    r"\[deleted\]|\[removed\]",
]


# Source-specific configurations based on PATTERN_MATCHING_FALLBACK_STRATEGY.md
FILTER_CONFIGS: Dict[str, FilterConfig] = {
    
    "reddit": FilterConfig(
        engagement_tiers={
            "strict": 30,    # High-quality discussions
            "relaxed": 10,   # Decent engagement
            "minimal": 5,    # Low barrier
        },
        min_comments={
            "strict": 5,
            "relaxed": 2,
            "minimal": 0,
        },
        spam_patterns=UNIVERSAL_SPAM_PATTERNS + [
            r"upvote\s+(?:if|for)",
            r"(?:sub|subscribe)\s+(?:to|for)\s+more",
            r"^test$|^testing$",
        ],
        min_content_length=20,
        relevance_boost=10.0,
    ),
    
    "hackernews": FilterConfig(
        engagement_tiers={
            "strict": 5,     # Reduced from 10 - HN niche discussions often have 5-15 points
            "relaxed": 2,    # Reduced from 3
            "minimal": 1,    # Same
        },
        min_comments={
            "strict": 1,     # Reduced from 3 - valuable discussions often have 1-2 comments
            "relaxed": 0,    # Reduced from 1
            "minimal": 0,
        },
        spam_patterns=UNIVERSAL_SPAM_PATTERNS,
        min_content_length=10,
        relevance_boost=10.0,
    ),
    
    "googleplay": FilterConfig(
        engagement_tiers={
            "strict": 10,    # 10+ helpful votes
            "relaxed": 3,
            "minimal": 0,
        },
        min_comments={},  # Reviews don't have comments
        spam_patterns=UNIVERSAL_SPAM_PATTERNS + [
            r"(?:5|five)\s+stars?",  # Generic "5 stars!" reviews
            r"^(?:good|great|nice|bad|terrible)\.?$",  # One-word reviews
        ],
        min_content_length=50,  # App reviews should be substantive
        relevance_boost=8.0,
    ),
    
    "appstore": FilterConfig(
        engagement_tiers={
            "strict": 10,
            "relaxed": 3,
            "minimal": 0,
        },
        min_comments={},
        spam_patterns=UNIVERSAL_SPAM_PATTERNS + [
            r"(?:5|five)\s+stars?",
            r"^(?:good|great|nice|bad|terrible)\.?$",
        ],
        min_content_length=50,
        relevance_boost=8.0,
    ),
    
    "producthunt": FilterConfig(
        engagement_tiers={
            "strict": 20,    # Featured-level engagement
            "relaxed": 5,    # Some interest
            "minimal": 1,    # Any upvotes
        },
        min_comments={
            "strict": 5,
            "relaxed": 1,
            "minimal": 0,
        },
        spam_patterns=UNIVERSAL_SPAM_PATTERNS,
        min_content_length=10,
        relevance_boost=10.0,
    ),
}


def get_config(source: str) -> FilterConfig:
    """Get filter config for a source, with sensible defaults."""
    return FILTER_CONFIGS.get(source, FilterConfig(
        engagement_tiers={"strict": 5, "relaxed": 2, "minimal": 0},
        min_comments={"strict": 1, "relaxed": 0, "minimal": 0},
        spam_patterns=UNIVERSAL_SPAM_PATTERNS,
        min_content_length=10,
        relevance_boost=10.0,
    ))
