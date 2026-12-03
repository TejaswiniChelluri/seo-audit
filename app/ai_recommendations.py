import os
import json

from groq import Groq
from dotenv import load_dotenv


load_dotenv()


def generate_recommendations(seo_summary, seo_score, broken_link_results):
    """
    Generate prioritized SEO recommendations using Groq.

    All metric values and scores come from the crawler.
    The LLM only interprets findings and suggests actions.
    """

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key:
        return {
            "status": "error",
            "recommendations": [],
            "error": "Groq API key is not configured."
        }

    findings = {
        "pages_analyzed": seo_summary["total_pages_analyzed"],
        "seo_score": seo_score["score"],
        "metrics": seo_summary,
        "broken_links": broken_link_results
    }

    prompt = f"""
You are an SEO audit assistant.

Analyze the following website audit findings.

AUDIT DATA:
{json.dumps(findings, indent=2)}

IMPORTANT INTERPRETATION RULES:

1. A failed title check means its length is outside 30-60 characters.
   It does NOT necessarily mean the title tag is missing.

2. A failed meta description check means its length is outside
   70-160 characters. It does NOT necessarily mean the description is missing.

3. A failed image alt check means that the page contains at least one
   image with a missing or empty alt attribute.
   It does NOT mean all images are missing alt text.

4. A failed H1 check means the page does not have exactly one H1.
5. A failed indexing check means a noindex directive was detected.
6. Broken links refer only to the unique internal links checked by the crawler.

YOUR TASK:

1. Identify important SEO issues.
2. Recommend practical actions.
3. Assign High, Medium, or Low priority.
4. Explain the business impact.
5. Use accurate descriptions of the measured failures.
6. Never invent missing elements, URLs, counts, or measurements.
7. Never calculate or modify the SEO score.
8. Do not recommend fixing metrics that have no failures.
9. Treat noindex directives as requiring review, not automatically as mistakes.
10. Treat decorative image alt attributes carefully.

Return valid JSON in exactly this structure:

{{
    "recommendations": [
        {{
            "priority": "High",
            "issue": "Accurate description of the measured problem",
            "action": "Practical action to take",
            "business_impact": "Why this matters"
        }}
    ]
}}
"""

    try:
        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You provide evidence-based SEO recommendations. "
                        "Never invent audit measurements."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )

        result = json.loads(response.choices[0].message.content)

        recommendations = result.get("recommendations")

        if not isinstance(recommendations, list):
            raise ValueError("Invalid recommendation response format.")

        for item in recommendations:
            if not isinstance(item, dict):
                raise ValueError("Invalid recommendation item.")

            required_fields = [
                "priority",
                "issue",
                "action",
                "business_impact"
            ]

            if not all(
                isinstance(item.get(field), str) and item[field].strip()
                for field in required_fields
            ):
                raise ValueError("Recommendation is missing required fields.")

            if item["priority"] not in ("High", "Medium", "Low"):
                raise ValueError("Invalid recommendation priority.")

        return {
            "status": "success",
            "model": model,
            "recommendations": recommendations,
            "error": None
        }

    except Exception as error:
        return {
            "status": "error",
            "recommendations": [],
            "error": str(error)
        }

