from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl
from app.crawler import crawl_website

app = FastAPI(
    title="AI Marketing Intelligence Assistant",
    description="An AI-powered website SEO auditing API.",
    version="1.0.0"
)


class AuditRequest(BaseModel):
    url: HttpUrl


@app.get("/")
def home():
    return {
        "message": "AI Marketing Intelligence Assistant API is running",
        "endpoint": "/audit"
    }


@app.post("/audit")
def audit_website(request: AuditRequest):
    try:
        result = crawl_website(str(request.url))

        for page in result.get("pages", []):
            page.pop("html", None)
            page.pop("headers", None)

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during the website audit."
        )
