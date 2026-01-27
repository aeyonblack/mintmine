from app.services.analytics.keybert_extractor import extract_keywords


def test_deterministic_keyword_extraction():
    texts = [
        "I love dark mode and API access for faster workflows.",
        "Dark mode is great, but I need better API support.",
        "API docs are missing important examples.",
    ]

    first = extract_keywords(texts, top_n=0)
    second = extract_keywords(texts, top_n=0)

    assert first == second
    keywords = [item["keyword"] for item in first]
    assert "dark mode" in keywords
    dark_mode = next(item for item in first if item["keyword"] == "dark mode")
    assert dark_mode["exact_frequency"] == 2
