from app.crawler import crawl_website

if __name__ == "__main__":
    result = crawl_website("https://plausible.io")

    print("Website:", result["website"])
    print("Pages crawled:", result["total_pages_crawled"])

    print("\nFirst 5 pages:")

    for page in result["pages"][:5]:
        print("URL:", page["url"])
        print("Status:", page["status_code"])
        print("Internal links:", len(page["internal_links"]))
        print("Error:", page["error"])
        print("-" * 40)

