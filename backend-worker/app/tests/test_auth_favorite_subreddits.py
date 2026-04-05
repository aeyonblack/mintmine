from app.routers.auth import MAX_FAVORITE_SUBREDDITS, _normalize_favorite_subreddits


def test_normalize_favorite_subreddits_deduplicates_and_normalizes_case():
    assert _normalize_favorite_subreddits([
        "r/SaaS",
        " saas ",
        "R/Startups",
        "startups",
        "growthhacking",
    ]) == ["saas", "startups", "growthhacking"]


def test_normalize_favorite_subreddits_drops_blanks_and_caps_length():
    payload = ["", "   ", *[f"r/test{i}" for i in range(MAX_FAVORITE_SUBREDDITS + 5)]]

    normalized = _normalize_favorite_subreddits(payload)

    assert len(normalized) == MAX_FAVORITE_SUBREDDITS
    assert normalized[0] == "test0"
    assert normalized[-1] == f"test{MAX_FAVORITE_SUBREDDITS - 1}"


def test_normalize_favorite_subreddits_handles_non_list_values():
    assert _normalize_favorite_subreddits(None) == []
    assert _normalize_favorite_subreddits([]) == []
