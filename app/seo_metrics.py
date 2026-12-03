from bs4 import BeautifulSoup


def analyze_title(soup):
    """Check title tag presence and character length."""

    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else ""

    length = len(title)

    return {
        "value": title,
        "length": length,
        "present": bool(title),
        "passed": 30 <= length <= 60
    }


def analyze_meta_description(soup):
    """Check meta description presence and character length."""

    meta_tag = soup.find(
        "meta",
        attrs={"name": lambda value: value and value.lower() == "description"}
    )

    description = ""

    if meta_tag:
        description = meta_tag.get("content", "").strip()

    length = len(description)

    return {
        "value": description,
        "length": length,
        "present": bool(description),
        "passed": 70 <= length <= 160
    }


def analyze_h1(soup):
    """Check whether the page contains an H1 heading."""

    h1_tags = soup.find_all("h1")

    return {
        "count": len(h1_tags),
        "present": len(h1_tags) > 0,
        "passed": len(h1_tags) == 1,
        "headings": [
            heading.get_text(" ", strip=True)
            for heading in h1_tags
        ]
    }


def analyze_image_alt(soup):
    """Check images for missing or empty alt attributes."""

    images = soup.find_all("img")

    missing_alt = [
        image.get("src", "")
        for image in images
        if not image.has_attr("alt") or not image.get("alt", "").strip()
    ]

    total_images = len(images)
    images_with_alt = total_images - len(missing_alt)

    return {
        "total_images": total_images,
        "images_with_alt": images_with_alt,
        "images_missing_alt": len(missing_alt),
        "missing_alt_images": missing_alt,
        "passed": len(missing_alt) == 0
    }


def analyze_indexing_directives(soup, headers=None):
    """Check whether a page contains a noindex directive."""

    headers = headers or {}

    robots_meta = soup.find_all(
        "meta",
        attrs={"name": lambda value: value and value.lower() in (
            "robots", "googlebot", "bingbot"
        )}
    )

    noindex_found = False
    directives = []

    for tag in robots_meta:
        content = tag.get("content", "").lower()

        if "noindex" in content:
            noindex_found = True
            directives.append(content)

    x_robots_tag = headers.get("X-Robots-Tag", "")

    if "noindex" in x_robots_tag.lower():
        noindex_found = True
        directives.append(x_robots_tag)

    return {
        "noindex": noindex_found,
        "directives": directives,
        "passed": not noindex_found
    }


def analyze_page(html, headers=None):
    """Run all page-level SEO checks."""

    soup = BeautifulSoup(html, "lxml")

    return {
        "title": analyze_title(soup),
        "meta_description": analyze_meta_description(soup),
        "h1": analyze_h1(soup),
        "image_alt": analyze_image_alt(soup),
        "indexing": analyze_indexing_directives(soup, headers)
    }
def summarize_seo_metrics(pages):
    """Calculate website-level SEO statistics from crawled pages."""

    successful_pages = [
        page for page in pages
        if page.get("seo_metrics") is not None
    ]

    total_pages = len(successful_pages)

    if total_pages == 0:
        return {
            "total_pages_analyzed": 0,
            "title": {"passed": 0, "failed": 0},
            "meta_description": {"passed": 0, "failed": 0},
            "h1": {"passed": 0, "failed": 0},
            "image_alt": {"passed": 0, "failed": 0},
            "indexing": {"passed": 0, "failed": 0}
        }

    summary = {
        "total_pages_analyzed": total_pages
    }

    metric_names = [
        "title",
        "meta_description",
        "h1",
        "image_alt",
        "indexing"
    ]

    for metric in metric_names:
        passed = sum(
            1 for page in successful_pages
            if page["seo_metrics"][metric]["passed"]
        )

        summary[metric] = {
            "passed": passed,
            "failed": total_pages - passed,
            "pass_percentage": round(
                (passed / total_pages) * 100, 2
            )
        }

    return summary
def calculate_seo_score(seo_summary, broken_link_results):
    """Calculate an overall SEO audit score out of 100."""

    weights = {
        "title": 20,
        "meta_description": 20,
        "h1": 15,
        "image_alt": 10,
        "indexing": 10,
    }

    if seo_summary["total_pages_analyzed"] == 0:
        return {
            "score": None,
            "message": "No pages available for SEO analysis.",
            "breakdown": {}
        }

    breakdown = {}
    total_points = 0
    total_weight = 0

    for metric, weight in weights.items():
        percentage = seo_summary[metric]["pass_percentage"]

        points = (percentage / 100) * weight

        breakdown[metric] = {
            "pass_percentage": percentage,
            "weight": weight,
            "points": round(points, 2)
        }

        total_points += points
        total_weight += weight

    # Calculate broken-link pass percentage.
    checked = broken_link_results["total_unique_links_checked"]
    broken = broken_link_results["total_broken_links"]

    if checked > 0:
        broken_pass_percentage = (
            (checked - broken) / checked
        ) * 100

        weight = 25
        points = (broken_pass_percentage / 100) * weight

        breakdown["broken_links"] = {
            "checked": checked,
            "broken": broken,
            "pass_percentage": round(broken_pass_percentage, 2),
            "weight": weight,
            "points": round(points, 2)
        }

        total_points += points
        total_weight += weight

    score = (total_points / total_weight) * 100

    return {
        "score": round(score, 2),
        "message": "SEO audit score calculated successfully.",
        "breakdown": breakdown
    }
