from app.crawler import crawl_website

result = crawl_website("https://plausible.io")

print("Website:", result["website"])
print("Pages crawled:", result["total_pages_crawled"])

for page in result["pages"][:3]:
    print("\nURL:", page["url"])

    metrics = page["seo_metrics"]

    if metrics:
        print("Title:", metrics["title"]["value"])
        print("Title length:", metrics["title"]["length"])
        print("Meta description length:",
              metrics["meta_description"]["length"])
        print("H1 count:", metrics["h1"]["count"])
        print("Images missing alt:",
              metrics["image_alt"]["images_missing_alt"])
        print("Noindex:", metrics["indexing"]["noindex"])

