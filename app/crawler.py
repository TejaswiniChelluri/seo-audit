import httpx
import ipaddress
import socket
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

from app.ai_recommendations import generate_recommendations
from app.seo_metrics import (
    analyze_page,
    summarize_seo_metrics,
    calculate_seo_score
)


USER_AGENT = "SEOMarketingAuditBot"
TIMEOUT = 15
MAX_PAGES = 50


def validate_website_url(url):
    """Validate a URL and reject local or private network destinations."""

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("A valid HTTP or HTTPS website URL is required.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not allowed.")

    hostname = parsed.hostname.lower().rstrip(".")

    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise ValueError("Localhost URLs are not allowed.")

    try:
        ip = ipaddress.ip_address(hostname)

        if not ip.is_global:
            raise ValueError(
                "Private or non-public IP addresses are not allowed."
            )

    except ValueError as error:

        if "not allowed" in str(error):
            raise

        try:
            addresses = socket.getaddrinfo(
                hostname,
                None,
                type=socket.SOCK_STREAM
            )

            if not addresses:
                raise ValueError(
                    "The website hostname could not be resolved."
                )

            for address in addresses:
                resolved_ip = ipaddress.ip_address(address[4][0])

                if not resolved_ip.is_global:
                    raise ValueError(
                        "The website resolves to a private or non-public IP address."
                    )

        except socket.gaierror:
            raise ValueError(
                "The website hostname could not be resolved."
            )

    return parsed


def safe_get(url, client, max_redirects=5):
    """Send an HTTP GET request while validating every redirect."""

    current_url = url

    for redirect_count in range(max_redirects + 1):

        validate_website_url(current_url)

        response = client.get(current_url)

        if response.status_code not in (301, 302, 303, 307, 308):
            return response

        redirect_url = response.headers.get("location")

        if not redirect_url:
            return response

        if redirect_count == max_redirects:
            raise ValueError("Maximum redirect limit exceeded.")

        current_url = urljoin(current_url, redirect_url)

    raise ValueError("Unable to complete the request safely.")


def get_robots_parser(base_url, client):
    """Fetch and parse robots.txt for the website."""

    robots_url = urljoin(base_url, "/robots.txt")

    parser = RobotFileParser()
    parser.set_url(robots_url)

    try:
        response = safe_get(robots_url, client)

        if response.status_code == 200:
            parser.parse(response.text.splitlines())
            return parser

        if response.status_code in (404, 410):
            parser.parse([])
            return parser

        raise RuntimeError(
            f"Could not retrieve robots.txt: HTTP {response.status_code}"
        )

    except httpx.RequestError as error:
        raise RuntimeError(
            f"Could not access robots.txt: {error}"
        )


def get_sitemap_urls(sitemap_url, client, visited=None):
    """Extract URLs from a sitemap or sitemap index."""

    if visited is None:
        visited = set()

    if sitemap_url in visited:
        return []

    visited.add(sitemap_url)

    try:
        response = safe_get(sitemap_url, client)
        response.raise_for_status()

        root = ET.fromstring(response.content)
        urls = []

        root_type = root.tag.split("}")[-1]

        if root_type == "urlset":

            for url_element in root:

                for child in url_element:

                    if child.tag.split("}")[-1] == "loc" and child.text:
                        urls.append(child.text.strip())

        elif root_type == "sitemapindex":

            for sitemap_element in root:

                for child in sitemap_element:

                    if child.tag.split("}")[-1] == "loc" and child.text:

                        child_sitemap = child.text.strip()

                        urls.extend(
                            get_sitemap_urls(
                                child_sitemap,
                                client,
                                visited
                            )
                        )

        return urls

    except (httpx.HTTPError, ET.ParseError):
        return []


def fetch_page(url, client):
    """Fetch a webpage and return its HTML and status code."""

    try:
        response = safe_get(url, client)

        return {
            "url": url,
            "status_code": response.status_code,
            "html": response.text,
            "headers": dict(response.headers),
            "error": None
        }

    except httpx.RequestError as error:

        return {
            "url": url,
            "status_code": None,
            "html": "",
            "headers": {},
            "error": str(error)
        }


def extract_internal_links(html, page_url):
    """Extract unique internal links from a webpage."""

    soup = BeautifulSoup(html, "lxml")
    base_domain = urlparse(page_url).netloc.lower()

    links = set()

    for tag in soup.find_all("a", href=True):

        href = tag["href"].strip()

        if not href:
            continue

        absolute_url = urljoin(page_url, href)
        parsed_url = urlparse(absolute_url)

        if (
            parsed_url.scheme in ("http", "https")
            and parsed_url.netloc.lower() == base_domain
        ):

            clean_url = parsed_url._replace(
                fragment=""
            ).geturl()

            links.add(clean_url)

    return sorted(links)


def check_broken_links(pages, client):
    """Check unique internal URLs and report broken and unreachable links."""

    link_status_cache = {}
    broken_links = []
    unreachable_links = []

    for page in pages:

        source_url = page["url"]

        for target_url in page["internal_links"]:

            if target_url not in link_status_cache:

                try:
                    response = safe_get(target_url, client)

                    link_status_cache[target_url] = {
                        "status_code": response.status_code,
                        "error": None
                    }

                except httpx.RequestError as error:

                    link_status_cache[target_url] = {
                        "status_code": None,
                        "error": str(error)
                    }

            result = link_status_cache[target_url]
            status_code = result["status_code"]

            if status_code is not None and status_code >= 400:

                broken_links.append({
                    "source_page": source_url,
                    "broken_url": target_url,
                    "status_code": status_code
                })

            elif status_code is None:

                unreachable_links.append({
                    "source_page": source_url,
                    "unreachable_url": target_url,
                    "error": result["error"]
                })

    return {
        "total_unique_links_checked": len(link_status_cache),
        "total_broken_links": len(broken_links),
        "broken_links": broken_links,
        "total_unreachable_links": len(unreachable_links),
        "unreachable_links": unreachable_links
    }


def crawl_website(base_url):
    """Crawl a website and collect page information."""

    parsed_url = validate_website_url(base_url)

    base_url = f"{parsed_url.scheme}://{parsed_url.netloc}/"

    with httpx.Client(
        headers={"User-Agent": USER_AGENT},
        timeout=TIMEOUT,
        follow_redirects=False
    ) as client:

        # Fetch robots.txt once and extract its sitemap declarations.
        robots = get_robots_parser(base_url, client)

        sitemap_urls = robots.site_maps() or []

        if not sitemap_urls:
            sitemap_urls = [
                urljoin(base_url, "sitemap.xml")
            ]

        discovered_urls = []

        for sitemap_url in sitemap_urls:

            discovered_urls.extend(
                get_sitemap_urls(sitemap_url, client)
            )

        if not discovered_urls:
            discovered_urls = [base_url]

        # Keep only URLs belonging to the target website.
        domain = urlparse(base_url).netloc.lower()

        unique_urls = list(dict.fromkeys(
            url for url in discovered_urls
            if urlparse(url).netloc.lower() == domain
        ))

        pages = []
        visited = set()

        for url in unique_urls:

            if len(pages) >= MAX_PAGES:
                break

            if not robots.can_fetch(USER_AGENT, url):
                continue

            if url in visited:
                continue

            visited.add(url)

            page = fetch_page(url, client)

            if (
                page["status_code"] is not None
                and page["status_code"] < 400
            ):

                page["internal_links"] = extract_internal_links(
                    page["html"],
                    url
                )

                page["seo_metrics"] = analyze_page(
                    page["html"],
                    page["headers"]
                )

            else:

                page["internal_links"] = []
                page["seo_metrics"] = None

            pages.append(page)

        # Check internal links.
        broken_link_results = check_broken_links(
            pages,
            client
        )

        # Calculate SEO metrics and score.
        seo_summary = summarize_seo_metrics(pages)

        seo_score = calculate_seo_score(
            seo_summary,
            broken_link_results
        )

        # Generate AI recommendations.
        ai_recommendations = generate_recommendations(
            seo_summary,
            seo_score,
            broken_link_results
        )

        return {
            "website": base_url,
            "total_pages_crawled": len(pages),
            "pages": pages,
            "seo_summary": seo_summary,
            "seo_score": seo_score,
            "broken_link_results": broken_link_results,
            "ai_recommendations": ai_recommendations
        }
