import httpx
from bs4 import BeautifulSoup
from typing import Dict, Any, Tuple
from .section_parser import extract_sections


def fetch_static_html(url: str, timeout: float = 15.0) -> str:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }

    resp = httpx.get(
        url,
        timeout=timeout,
        follow_redirects=True,
        headers=headers,
    )
    resp.raise_for_status()
    return resp.text


def extract_meta(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")

    # Title
    title = ""
    if soup.title and soup.title.string:
        title = soup.title.string.strip()

    og_title = soup.find("meta", property="og:title")
    if og_title and og_title.get("content"):
        title = og_title["content"].strip() or title

    # Description
    description = ""
    desc_meta = soup.find("meta", attrs={"name": "description"})
    if desc_meta and desc_meta.get("content"):
        description = desc_meta["content"].strip()

    og_desc = soup.find("meta", property="og:description")
    if og_desc and og_desc.get("content"):
        description = og_desc["content"].strip() or description

    # Language
    language = ""
    html_tag = soup.find("html")
    if html_tag and html_tag.get("lang"):
        language = html_tag["lang"].strip()

    # Canonical
    canonical = None
    link_canon = soup.find("link", rel="canonical")
    if link_canon and link_canon.get("href"):
        canonical = link_canon["href"].strip()

    return {
        "title": title or "",
        "description": description or "",
        "language": language or "",
        "canonical": canonical,
    }


def static_scrape(url: str) -> Tuple[Dict[str, Any], str]:
    """
    Returns (meta, html)
    """
    html = fetch_static_html(url)
    meta = extract_meta(html)
    return meta, html
