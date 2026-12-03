from fastapi.testclient import TestClient
import app.main as main


client = TestClient(main.app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["endpoint"] == "/audit"


def test_audit_endpoint_success(monkeypatch):
    fake_result = {
        "website": "https://example.com",
        "total_pages_crawled": 1,
        "pages": [
            {
                "url": "https://example.com",
                "html": "<html>test</html>",
                "headers": {"content-type": "text/html"}
            }
        ],
        "seo_summary": {},
        "seo_score": {"score": 90},
        "broken_link_results": {
            "total_broken_links": 0
        },
        "ai_recommendations": {
            "status": "success",
            "recommendations": []
        }
    }

    monkeypatch.setattr(
        main,
        "crawl_website",
        lambda url: fake_result
    )

    response = client.post(
        "/audit",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 200
    assert response.json()["website"] == "https://example.com"
    assert "html" not in response.json()["pages"][0]
    assert "headers" not in response.json()["pages"][0]


def test_audit_endpoint_invalid_url():
    response = client.post(
        "/audit",
        json={"url": "not-a-valid-url"}
    )

    assert response.status_code == 422


def test_audit_endpoint_value_error(monkeypatch):
    def mock_crawler(url):
        raise ValueError("Invalid website URL")

    monkeypatch.setattr(main, "crawl_website", mock_crawler)

    response = client.post(
        "/audit",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid website URL"


def test_audit_endpoint_runtime_error(monkeypatch):
    def mock_crawler(url):
        raise RuntimeError("Website could not be crawled")

    monkeypatch.setattr(main, "crawl_website", mock_crawler)

    response = client.post(
        "/audit",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Website could not be crawled"


def test_audit_endpoint_unexpected_error(monkeypatch):
    def mock_crawler(url):
        raise Exception("Internal error")

    monkeypatch.setattr(main, "crawl_website", mock_crawler)

    test_client = TestClient(
        main.app,
        raise_server_exceptions=False
    )

    response = test_client.post(
        "/audit",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "An unexpected error occurred during the website audit."
    )

