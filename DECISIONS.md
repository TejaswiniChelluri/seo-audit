# Design Decisions

## 1. Assumptions and Ambiguities

1. **Crawl scope:** A website may contain hundreds or thousands of pages. I limited each audit to a maximum of 50 pages to control execution time and resource usage.

2. **Sitemap availability:** The crawler first looks for sitemap declarations in robots.txt. If none are available, it attempts the default `/sitemap.xml` location. If no sitemap URLs are discovered, it falls back to the homepage.

3. **Title and description lengths:** I used project-defined thresholds of 30–60 characters for titles and 70–160 characters for meta descriptions. These are audit guidelines, not guaranteed search-engine ranking requirements.

4. **H1 headings:** I treated exactly one H1 per page as the passing condition. This is a consistency heuristic rather than an absolute search-engine requirement.

5. **Image alt text:** Images with missing or empty alt attributes are flagged. However, decorative images may legitimately use empty alt text, so findings require contextual review.

6. **Indexing directives:** Pages containing noindex directives are flagged. Some pages may intentionally be excluded from search results.

7. **Broken links:** Only unique internal links belonging to the target website are checked. HTTP 4xx and 5xx responses are reported as broken links. Network failures are tracked separately as unreachable links.

8. **AI responsibility:** The LLM interprets crawler-generated findings and suggests actions. All SEO measurements and the overall score are calculated by application code.

9. **Security:** URLs and redirect destinations are validated to reject local and private network addresses. DNS rebinding is not completely prevented by the current implementation.

## 2. Three Decisions I Would Revisit

### Decision 1: Crawl Strategy

The current implementation uses sitemap-based discovery and a fixed 50-page limit.

With more time, I would introduce configurable crawl limits, controlled link-based discovery, and better handling of large sitemap indexes.

### Decision 2: SEO Scoring

The current scoring system uses fixed metric weights and character-length thresholds.

I would evaluate the scoring model against a larger collection of websites and make thresholds configurable. I would also distinguish decorative images from meaningful content images.

### Decision 3: Storage and AI Integration

The current application returns audit results directly without maintaining audit history.

I would add database storage for audit history, compare results across multiple runs, and improve AI recommendation validation, retry handling, and response caching.

## 3. Final Design Principle

The application follows a separation-of-responsibilities approach:

- Python crawler: collects website information.
- SEO metric module: measures and scores SEO findings.
- FastAPI: exposes the audit functionality.
- Groq LLM: interprets findings and generates recommendations.

This ensures that AI-generated text does not replace or alter the actual measured results.

