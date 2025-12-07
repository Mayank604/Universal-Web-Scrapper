from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Any, Dict, List
from datetime import datetime, timezone

from .scraper.static_scraper import static_scrape
from .scraper.js_scraper import js_render_and_interact
from .scraper.section_parser import extract_sections
from .scraper.utils import is_http_url

import traceback
from bs4 import BeautifulSoup

def is_js_heavy_html(html: str) -> bool:
    """
    Detects pages that are likely JS-rendered or CSR-heavy by inspecting HTML structure.
    No domain-based logic—pure heuristic only.
    """
    soup = BeautifulSoup(html, "html.parser")

    # 1) React / Next.js / SPA markers
    if soup.find(id="__next") or soup.find(attrs={"data-reactroot": True}):
        return True
    if soup.find(id="root") or soup.find(id="app"):
        return True

    # 2) Compute text-to-HTML ratio
    full_text = " ".join(soup.stripped_strings)
    html_len = max(len(html), 1)
    text_ratio = len(full_text) / html_len  # small ratio → JS-heavy shell

    # 3) Count script tags & bundled script patterns
    scripts = soup.find_all("script")
    script_count = len(scripts)
    bundler_keywords = ("bundle", "chunk", "webpack", "main.", "next", "app.")
    script_srcs = [s.get("src", "") for s in scripts if s.get("src")]
    has_heavy_bundles = any(any(k in src for k in bundler_keywords) for src in script_srcs)

    # 4) noscript messages
    noscripts = " ".join(ns.get_text(" ", strip=True).lower() for ns in soup.find_all("noscript"))
    js_required_hint = "enable javascript" in noscripts or "without javascript" in noscripts

    # Heuristic rules
    if js_required_hint:
        return True
    if has_heavy_bundles and script_count > 10 and text_ratio < 0.03:
        return True
    if script_count > 30 and text_ratio < 0.05:
        return True

    return False



def should_use_js(html: str, sections, total_text: int) -> bool:
    """
    Combined heuristic:
    1. Static scrape must produce meaningful text.
    2. HTML structure suggests JS-heavy content.
    """
    # Original rule
    if not sections or total_text < 500:
        return True

    # New heuristic rule
    if is_js_heavy_html(html):
        return True

    return False

app = FastAPI(title="Lyftr Universal Website Scraper")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


class ScrapeRequest(BaseModel):
    url: str


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


def _compute_total_text(sections: List[Dict[str, Any]]) -> int:
    length = 0
    for s in sections:
        text = s.get("content", {}).get("text", "") or ""
        length += len(text)
    return length
@app.post("/scrape")
def scrape(req: ScrapeRequest):
    url = req.url.strip()
    if not is_http_url(url):
        raise HTTPException(status_code=400, detail="Only http(s) URLs are supported.")

    errors: List[Dict[str, str]] = []
    interactions: Dict[str, Any] = {"clicks": [], "scrolls": 0, "pages": [url]}
    meta: Dict[str, Any] = {
        "title": "",
        "description": "",
        "language": "",
        "canonical": None,
    }
    sections: List[Dict[str, Any]] = []
    strategy = "static"

    # 1. Static first
    try:
        meta, html = static_scrape(url)
        sections = extract_sections(html, url)
    except Exception as e:
        errors.append({"message": f"Static scrape failed: {str(e)}", "phase": "fetch"})
        html = ""

    # NEW: compute text + run heuristic
    total_text = _compute_total_text(sections) if sections else 0
    try_js = should_use_js(html, sections, total_text)

    if try_js:
        try:
            js_html, js_interactions = js_render_and_interact(url)
            js_sections = extract_sections(js_html, url)
            if js_sections:
                sections = js_sections
                interactions = js_interactions
                strategy = "js"
        except Exception as e:
            errors.append(
                {
                    "message": f"JS rendering failed: {str(e)}",
                    "phase": "render",
                }
            )

    if not sections:
        errors.append(
            {"message": "No meaningful content could be extracted.", "phase": "parse"}
        )

    scraped_at = datetime.now(timezone.utc).isoformat()

    result = {
        "url": url,
        "scrapedAt": scraped_at,
        "meta": {
            "title": meta.get("title", ""),
            "description": meta.get("description", ""),
            "language": meta.get("language", ""),
            "canonical": meta.get("canonical", None),
            "strategy": strategy,
        },
        "sections": sections,
        "interactions": interactions,
        "errors": errors,
    }

    return {"result": result}