# AI Usage Disclosure

## 1. AI Tools Used

ChatGPT was used as a development assistant during the project.

It helped with:
- Understanding implementation approaches for website crawling and SEO analysis.
- Reviewing Python code and debugging errors.
- Structuring FastAPI endpoints.
- Designing automated test cases.
- Improving the prompt for AI-generated SEO recommendations.
- Preparing project documentation.

Groq API with the `openai/gpt-oss-20b` model was integrated into the application to generate SEO recommendations from structured crawler findings.

## 2. AI Mistakes and How I Detected Them

### Mistake 1: Incorrect Interpretation of SEO Findings

During initial testing, the LLM interpreted failed title and meta-description length checks as missing HTML tags. It also described image-alt failures as if all images on the affected pages lacked alt text.

I compared the generated recommendations with the actual crawler output and identified the mismatch.

I corrected the prompt by explicitly explaining what each metric failure represents and what conclusions the model must not make.

A subsequent run generated more accurate recommendations.

### Mistake 2: Incorrect Test Expectations

During test development, an AI-generated test expectation treated URLs containing different fragments as separate links.

However, the crawler intentionally removes URL fragments and checks each unique destination only once.

I ran the tests, inspected the extraction logic, identified the incorrect expectation, and corrected the test to match the intended behavior.

## 3. Work Verified Without Relying on AI Output

I manually executed the crawler against Plausible Analytics and inspected the returned page count, SEO score, broken-link count, and AI recommendation status.

I also ran the complete pytest suite and checked the actual test results.

This verification was important because successful code generation alone does not establish that the application works against a real website.

## 4. One-Day Improvement Plan

With one additional day, I would:

1. Add database persistence for audit history.
2. Improve crawler coverage with configurable page limits and additional sitemap handling.
3. Add stronger protection against DNS rebinding and other server-side request forgery risks.
4. Add more redirect and network-failure test cases.
5. Evaluate the SEO scoring weights against additional websites.

## 5. Responsibility

AI tools assisted with development, but I reviewed the generated code, executed commands, investigated errors, tested application behavior, and verified the final results.

The crawler, SEO calculations, and scoring logic remain application-controlled. The LLM is responsible only for interpreting findings and generating recommendations.

