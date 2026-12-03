from app.seo_metrics import (
    analyze_page,
    summarize_seo_metrics,
    calculate_seo_score
)


def test_analyze_page_with_valid_html():
    html = """
    <html>
        <head>
            <title>Complete SEO Testing Example Page</title>
            <meta name="description"
                  content="This is a sample description that has enough characters for SEO testing purposes.">
        </head>
        <body>
            <h1>SEO Testing</h1>
            <img src="test.jpg" alt="Sample image">
        </body>
    </html>
    """

    result = analyze_page(html)

    assert result["title"]["present"] is True
    assert result["meta_description"]["present"] is True
    assert result["h1"]["count"] == 1
    assert result["image_alt"]["images_missing_alt"] == 0


def test_analyze_page_with_missing_metadata():
    html = """
    <html>
        <head></head>
        <body>
            <p>Page without SEO metadata.</p>
        </body>
    </html>
    """

    result = analyze_page(html)

    assert result["title"]["present"] is False
    assert result["meta_description"]["present"] is False
    assert result["h1"]["present"] is False


def test_analyze_page_with_multiple_h1_tags():
    html = """
    <html>
        <head>
            <title>Multiple Heading Test Page</title>
        </head>
        <body>
            <h1>First heading</h1>
            <h1>Second heading</h1>
        </body>
    </html>
    """

    result = analyze_page(html)

    assert result["h1"]["count"] == 2
    assert result["h1"]["passed"] is False


def test_summarize_empty_pages():
    result = summarize_seo_metrics([])

    assert result["total_pages_analyzed"] == 0
    assert result["title"]["passed"] == 0
    assert result["title"]["failed"] == 0


def test_calculate_seo_score_without_pages():
    summary = {
        "total_pages_analyzed": 0
    }

    result = calculate_seo_score(
        summary,
        {
            "total_unique_links_checked": 0,
            "total_broken_links": 0,
            "broken_links": []
        }
    )

    assert result["score"] is None

