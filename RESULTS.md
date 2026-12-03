# Evaluation Results

## 1. Evaluation Target

The application was evaluated using the Plausible Analytics website.

- Website: https://plausible.io
- Maximum configured crawl limit: 50 pages
- Pages successfully analyzed: 50

## 2. SEO Metric Results

| SEO Metric | Passed | Failed | Pass Percentage |
|---|---:|---:|---:|
| Title | 15 | 35 | 30% |
| Meta description | 27 | 23 | 54% |
| H1 headings | 50 | 0 | 100% |
| Image alt text | 0 | 50 | 0% |
| Indexing directives | 50 | 0 | 100% |

### Observations

- Most analyzed pages did not meet the configured title-length threshold.
- Meta descriptions performed better than titles, but several pages still failed the configured length check.
- All analyzed pages passed the exactly-one-H1 check.
- Every analyzed page had at least one image with a missing or empty alt attribute.
- No unintended noindex directive was detected by the implemented checks.

A failed image-alt check does not mean every image on that page lacked alt text. It means at least one image had a missing or empty alt attribute.

## 3. Broken Internal Links

| Measurement | Result |
|---|---:|
| Unique internal links checked | 175 |
| Broken internal links | 0 |
| Unreachable links | 0 |

The crawler did not identify any broken or unreachable internal links during this evaluation.

## 4. Overall SEO Score

**Final SEO Score: 66.8 / 100**

The score is calculated using the application's predefined metric weights.

| Metric | Weight | Contribution |
|---|---:|---:|
| Title | 20 | 6.0 |
| Meta description | 20 | 10.8 |
| H1 headings | 15 | 15.0 |
| Image alt text | 10 | 0.0 |
| Indexing directives | 10 | 10.0 |
| Broken internal links | 25 | 25.0 |
| **Total** | **100** | **66.8** |

The score represents the project's own weighted SEO audit heuristic. It is not an official Google ranking score.

## 5. AI Recommendation Results

- AI provider: Groq
- Configured model: `openai/gpt-oss-20b`
- Recommendation generation status: Success
- Recommendations generated: 3

The LLM interpreted the crawler's structured findings and generated prioritized recommendations with suggested actions and business impact.

The crawler and Python metric functions independently calculate all SEO measurements and the overall score.

## 6. Automated Testing Results

The project was tested using pytest.

| Test Module | Tests Passed |
|---|---:|
| API tests | 6 |
| Crawler tests | 13 |
| SEO metric tests | 5 |
| **Total** | **24** |

Final result: **24 passed, 0 failed.**

One Starlette deprecation warning was reported by the test environment. It did not affect test execution.

## 7. Limitations

1. The crawler analyzes a maximum of 50 pages per website.
2. The evaluation covers only the selected website and is not a general benchmark across websites.
3. Title and meta-description length thresholds are project-defined checks.
4. Exactly one H1 is treated as a project heuristic.
5. Empty alt attributes may be appropriate for decorative images and should be reviewed in context.
6. Some noindex directives may be intentional.
7. The current implementation does not store audit history in a database.
8. DNS validation does not completely prevent DNS rebinding attacks.

## 8. Conclusion

The application successfully crawled and analyzed 50 pages of Plausible Analytics, calculated an SEO score of 66.8, checked 175 unique internal links without finding broken links, and generated three AI recommendations.

All 24 automated tests passed. The results demonstrate that the implemented crawler, SEO analysis functions, API, and AI recommendation component work together successfully within the defined project scope.

