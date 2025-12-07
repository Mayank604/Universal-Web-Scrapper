from bs4 import BeautifulSoup
from typing import List, Dict, Any
from .utils import make_absolute_url


def _guess_section_type(tag_name: str, classes: str) -> str:
    tag_name = (tag_name or "").lower()
    classes = (classes or "").lower()

    if tag_name == "nav":
        return "nav"
    if tag_name == "footer":
        return "footer"
    if "hero" in classes:
        return "hero"
    if "pricing" in classes:
        return "pricing"
    if "faq" in classes:
        return "faq"
    if "grid" in classes:
        return "grid"
    if tag_name in ("section", "main", "header", "article", "div"):
        return "section"
    return "unknown"


def _get_text_snippet(text: str, word_count: int = 7) -> str:
    words = text.strip().split()
    return " ".join(words[:word_count])


def extract_sections(html: str, page_url: str) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")

    body = soup.body or soup
    candidates = body.find_all(
        ["header", "nav", "main", "section", "footer", "article"], recursive=True
    )

    if not candidates:
        candidates = [body]

    sections: List[Dict[str, Any]] = []

    for idx, el in enumerate(candidates):
        tag_name = el.name or "div"
        classes = " ".join(el.get("class", []))
        sec_type = _guess_section_type(tag_name, classes)

        # Headings
        headings = []
        for h in el.find_all(["h1", "h2", "h3"]):
            text = h.get_text(separator=" ", strip=True)
            if text:
                headings.append(text)

        # Text: gather visible text from p, li
        text_chunks = []
        for p in el.find_all(["p", "li"]):
            t = p.get_text(separator=" ", strip=True)
            if t:
                text_chunks.append(t)
        full_text = " ".join(text_chunks).strip()

        # Links
        links = []
        for a in el.find_all("a", href=True):
            link_text = a.get_text(separator=" ", strip=True)
            href = make_absolute_url(page_url, a["href"])
            if href:
                links.append({"text": link_text, "href": href})

        # Images
        images = []
        for img in el.find_all("img", src=True):
            src = make_absolute_url(page_url, img["src"])
            alt = img.get("alt", "")
            images.append({"src": src, "alt": alt})

        # Lists
        lists = []
        for ul in el.find_all(["ul", "ol"]):
            items = []
            for li in ul.find_all("li", recursive=False):
                text = li.get_text(separator=" ", strip=True)
                if text:
                    items.append(text)
            if items:
                lists.append(items)

        # Tables (simplified)
        tables = []
        for table in el.find_all("table"):
            rows = []
            for tr in table.find_all("tr"):
                cells = [c.get_text(separator=" ", strip=True) for c in tr.find_all(["td", "th"])]
                if cells:
                    rows.append(cells)
            if rows:
                tables.append(rows)

        raw_html = str(el)
        max_len = 2000
        truncated = len(raw_html) > max_len
        if truncated:
            raw_html = raw_html[:max_len]

        if headings:
            label = headings[0]
        elif full_text:
            label = _get_text_snippet(full_text, 6)
        else:
            label = f"Section {idx+1}"

        section = {
            "id": f"{sec_type}-{idx}",
            "type": sec_type,
            "label": label,
            "sourceUrl": page_url,
            "content": {
                "headings": headings,
                "text": full_text,
                "links": links,
                "images": images,
                "lists": lists,
                "tables": tables,
            },
            "rawHtml": raw_html,
            "truncated": truncated,
        }
        # Skip totally empty sections
        if full_text or headings or links or images:
            sections.append(section)

    return sections
