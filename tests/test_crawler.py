import httpx

from app.crawler import (
    extract_internal_links,
    fetch_page,
    get_sitemap_urls,
    check_broken_links,
    validate_website_url
)


class MockResponse:
    def __init__(self, status_code=200, text="", content=None, headers=None):
        self.status_code = status_code
        self.text = text
        self.content = content if content is not None else text.encode()
        self.headers = headers or {"content-type": "text/html"}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise httpx.HTTPStatusError(
                "HTTP error",
                request=httpx.Request("GET", "https://example.com"),
                response=httpx.Response(self.status_code)
            )


class MockClient:
    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def get(self, url):
        self.calls.append(url)
        return self.responses[url]


def test_extract_internal_links():
    html = """
    <html>
        <body>
            <a href="/about">About</a>
            <a href="https://example.com/contact">Contact</a>
            <a href="/about#team">About Team</a>
            <a href="https://google.com">External</a>
            <a href="mailto:test@example.com">Email</a>
        </body>
    </html>
    """

    result = extract_internal_links(
        html,
        "https://example.com/"
    )

    assert result == [
        "https://example.com/about",
        "https://example.com/contact"
    ]


def test_fetch_page_success():
    url = "https://example.com"

    client = MockClient({
        url: MockResponse(
            status_code=200,
            text="<html>Test page</html>"
        )
    })

    result = fetch_page(url, client)

    assert result["status_code"] == 200
    assert result["html"] == "<html>Test page</html>"
    assert result["error"] is None


def test_fetch_page_request_error():
    url = "https://example.com"

    def failed_request(request_url):
        raise httpx.ConnectError(
            "Connection failed",
            request=httpx.Request("GET", request_url)
        )

    class FailedClient:
        def get(self, request_url):
            return failed_request(request_url)

    result = fetch_page(url, FailedClient())

    assert result["status_code"] is None
    assert result["html"] == ""
    assert result["error"] is not None


def test_get_sitemap_urls():
    sitemap_url = "https://example.com/sitemap.xml"

    sitemap_content = """<?xml version="1.0" encoding="UTF-8"?>
    <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
        <url>
            <loc>https://example.com/</loc>
        </url>
        <url>
            <loc>https://example.com/about</loc>
        </url>
    </urlset>
    """

    client = MockClient({
        sitemap_url: MockResponse(content=sitemap_content.encode())
    })

    result = get_sitemap_urls(sitemap_url, client)

    assert result == [
        "https://example.com/",
        "https://example.com/about"
    ]


def test_check_broken_links_and_cache():
    url_1 = "https://example.com/missing"
    url_2 = "https://example.com/about"

    pages = [
        {
            "url": "https://example.com/",
            "internal_links": [url_1, url_2]
        },
        {
            "url": "https://example.com/contact",
            "internal_links": [url_1]
        }
    ]

    client = MockClient({
        url_1: MockResponse(status_code=404),
        url_2: MockResponse(status_code=200)
    })

    result = check_broken_links(pages, client)

    assert result["total_unique_links_checked"] == 2
    assert result["total_broken_links"] == 2
    assert len(result["broken_links"]) == 2

    # The missing URL should be requested only once.
    assert client.calls.count(url_1) == 1


def test_check_broken_links_no_errors():
    target_url = "https://example.com/about"

    pages = [
        {
            "url": "https://example.com/",
            "internal_links": [target_url]
        }
    ]

    client = MockClient({
        target_url: MockResponse(status_code=200)
    })

    result = check_broken_links(pages, client)

    assert result["total_unique_links_checked"] == 1
    assert result["total_broken_links"] == 0
    assert result["broken_links"] == []

def test_check_unreachable_links():
    target_url = "https://example.com/unreachable"

    pages = [
        {
            "url": "https://example.com/",
            "internal_links": [target_url]
        }
    ]

    class FailedClient:
        def get(self, url):
            raise httpx.ConnectError(
                "Connection failed",
                request=httpx.Request("GET", url)
            )

    result = check_broken_links(pages, FailedClient())

    assert result["total_unique_links_checked"] == 1
    assert result["total_broken_links"] == 0
    assert result["total_unreachable_links"] == 1

    assert result["unreachable_links"][0]["unreachable_url"] == target_url
    assert result["unreachable_links"][0]["source_page"] == (
        "https://example.com/"
    )
def test_validate_public_website_url(monkeypatch):
    def mock_getaddrinfo(hostname, port, type):
        return [
            (2, 1, 6, "", ("93.184.216.34", port))
        ]

    monkeypatch.setattr(
        "app.crawler.socket.getaddrinfo",
        mock_getaddrinfo
    )

    result = validate_website_url("https://example.com")

    assert result.hostname == "example.com"
    assert result.scheme == "https"


def test_reject_localhost_url():
    import pytest

    with pytest.raises(ValueError, match="Localhost"):
        validate_website_url("http://localhost")


def test_reject_private_ip_url():
    import pytest

    with pytest.raises(ValueError, match="Private"):
        validate_website_url("http://192.168.1.10")


def test_reject_url_with_credentials():
    import pytest

    with pytest.raises(ValueError, match="credentials"):
        validate_website_url("https://user:password@example.com")


def test_reject_unsupported_url_scheme():
    import pytest

    with pytest.raises(ValueError, match="HTTP or HTTPS"):
        validate_website_url("ftp://example.com")
def test_reject_hostname_resolving_to_private_ip(monkeypatch):
    import pytest

    def mock_getaddrinfo(hostname, port, type):
        return [
            (2, 1, 6, "", ("192.168.1.10", port))
        ]

    monkeypatch.setattr(
        "app.crawler.socket.getaddrinfo",
        mock_getaddrinfo
    )

    with pytest.raises(ValueError, match="private or non-public"):
        validate_website_url("https://example.com")
