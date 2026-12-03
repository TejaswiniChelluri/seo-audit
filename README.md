# AI Marketing Intelligence Assistant

An AI-powered SEO auditing application that crawls a website, evaluates important SEO metrics, calculates an overall SEO score, and generates prioritized recommendations using a Large Language Model (LLM).

## Features

- Website crawling using sitemap URLs and robots.txt.
- SEO analysis of page titles and meta descriptions.
- H1 heading analysis.
- Image alt-text analysis.
- Search engine indexing directive checks.
- Broken internal link detection.
- Overall weighted SEO score.
- AI-generated recommendations using the Groq API.
- REST API built with FastAPI.
- Automated tests using pytest.
- URL validation to reject localhost and private network destinations.

## Technology Stack

| Component | Technology |
|---|---|
| Backend API | Python, FastAPI |
| Website crawling | HTTPX |
| HTML parsing | BeautifulSoup, lxml |
| XML sitemap parsing | ElementTree |
| SEO analysis | Custom Python functions |
| AI recommendations | Groq API |
| Testing | Pytest |
| API documentation | Swagger UI |

## Project Structure

```text
seo-audit/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── crawler.py
│   ├── seo_metrics.py
│   └── ai_recommendations.py
├── tests/
│   ├── test_api.py
│   ├── test_crawler.py
│   └── test_seo_metrics.py
├── .env
├── .gitignore
├── requirements.txt
├── README.md
├── RESULTS.md
├── DECISIONS.md
└── AI_USAGE.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd seo-audit
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Create a `.env` file in the project root:

```text
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
```

Replace the placeholder with your own API key. Never commit `.env` or expose the API key.

### 5. Start the application

```bash
python -m uvicorn app.main:app --reload
```

The API runs at:

`http://127.0.0.1:8000`

## API Usage

### Health endpoint

**GET /**

Checks whether the API is running.

### Website audit endpoint

**POST /audit**

Accepts a website URL and returns the SEO audit results.

Example request:

```json
{
  "url": "https://plausible.io"
}
```

Example using curl:

```bash
curl -X POST "http://127.0.0.1:8000/audit" \
-H "Content-Type: application/json" \
-d '{"url": "https://plausible.io"}'
```

The response includes:

- Website URL and number of pages crawled.
- Page-level SEO findings.
- Aggregated SEO metric summaries.
- Overall SEO score.
- Broken and unreachable internal link information.
- AI-generated recommendations and their status.

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

## SEO Metrics

The application evaluates five SEO metric categories:

| Metric | Measurement | Project threshold |
|---|---|---|
| Title and meta description | Presence and character length | Title: 30–60 characters; description: 70–160 characters |
| Broken internal links | HTTP response status of unique internal links | Zero broken links |
| H1 headings | Number of H1 headings per page | Exactly one |
| Image alt text | Images with missing or empty alt attributes | No missing alt attributes |
| Indexing directives | Meta robots and X-Robots-Tag directives | No unintended noindex directive |

## SEO Score

The application calculates a weighted score using these project-defined weights:

| Metric | Weight |
|---|---:|
| Title | 20 |
| Meta description | 20 |
| H1 headings | 15 |
| Image alt text | 10 |
| Indexing directives | 10 |
| Broken internal links | 25 |
| **Total** | **100** |

The score is calculated by the application using crawler findings. The LLM does not calculate or modify the score.

These weights and thresholds are project-specific audit heuristics, not an official Google ranking formula.

## AI Recommendations

The application uses the Groq API to interpret the structured SEO findings and generate prioritized recommendations.

The AI component provides:
- Issue identification.
- Priority classification.
- Suggested corrective actions.
- Business impact explanations.

SEO measurements and scoring are performed independently by Python code. The LLM is used only to interpret the findings and suggest improvements.

## Testing

Run the automated test suite:

```bash
python -m pytest tests/ -v
```

The project currently includes 24 automated tests covering:
- API endpoints and error handling.
- URL validation and crawling.
- Sitemap parsing.
- Internal link checking.
- SEO metric analysis.
- SEO score calculation.

Latest test result: **24 passed**.

## Current Scope and Limitations

- The crawler processes a maximum of 50 pages per website.
- Only internal links belonging to the target website are checked.
- SEO thresholds and score weights are project-defined heuristics.
- Some missing alt attributes may be intentional for decorative images.
- Some pages may intentionally use noindex directives.
- AI recommendations depend on Groq API availability and credentials.
- URL validation checks DNS-resolved addresses before requests, but does not fully eliminate DNS rebinding risks. Production deployment requires stronger network-level protections.
- The application does not currently persist audit results in a database.

## Example Evaluation

The application was tested against:

`https://plausible.io`

Latest observed results:
- Pages crawled: 50
- SEO score: 66.8/100
- Broken internal links: 0
- AI recommendation status: success

See `RESULTS.md` for the detailed evaluation.

