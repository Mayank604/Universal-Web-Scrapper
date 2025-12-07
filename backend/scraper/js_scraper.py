from typing import Dict, Any, Tuple
from playwright.sync_api import sync_playwright


def js_render_and_interact(url: str) -> Tuple[str, Dict[str, Any]]:
    """
    Returns (html, interactions) for a JS-rendered page.
    - Clicks tabs and "load more" style buttons (best-effort).
    - Scrolls at least 3 times.
    - Follows "Next" / "More" pagination to reach depth >= 3 when possible.
    - Records clicks, scroll count, and distinct visited page URLs.
    """
    interactions = {
        "clicks": [],
        "scrolls": 0,
        "pages": [],
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(url, wait_until="networkidle", timeout=30000)

        visited = set()

        def record_page():
            current = page.url
            if current not in visited:
                visited.add(current)

        # record initial page
        record_page()

        # ---------- 1. Tab clicks ----------
        tab_selectors = ['[role="tab"]', 'button[role="tab"]']
        for sel in tab_selectors:
            elements = page.query_selector_all(sel)
            for idx, el in enumerate(elements[:3]):  # limit a bit
                try:
                    label = (el.inner_text() or sel).strip()
                    interactions["clicks"].append(f"{sel} #{idx} ({label[:40]})")
                    el.click()
                    # allow tab content to render
                    page.wait_for_timeout(800)
                    record_page()  # URL might change (hash, etc.)
                except Exception:
                    continue

        # ---------- 2. Load more / show more / more / next ----------
        load_more_texts = ["Load more", "Show more", "More", "Next"]
        for text in load_more_texts:
            try:
                el = page.query_selector(f"text={text}")
                if not el:
                    continue
                label = (el.inner_text() or text).strip()
                interactions["clicks"].append(f'text="{label[:40]}"')
                with page.expect_navigation(wait_until="networkidle", timeout=15000) as nav:
                    el.click()
                # navigation may or may not happen; both cases are fine
                _ = nav.value if nav else None
                page.wait_for_timeout(800)
                record_page()
            except Exception:
                # if it wasn't a real navigation element, just ignore
                continue

        # ---------- 3. Scroll (infinite scroll style) ----------
        for i in range(3):
            try:
                page.mouse.wheel(0, 4000)
                interactions["scrolls"] += 1
                page.wait_for_timeout(1200)
                record_page()  # some SPAs update URL on scroll/route
            except Exception:
                break

        # ---------- 4. Explicit "Next" pagination for up to ~3 pages ----------
        # We already have page 1; try to go to two more pages via "Next"
        for i in range(2):
            try:
                next_link = page.query_selector("a:has-text('More')")
                if not next_link:
                    next_link = page.query_selector("a:has-text('Next')")
                if not next_link:
                    break

                interactions["clicks"].append("pagination:More/Next")

                # Extract target URL manually
                href = next_link.get_attribute("href")
                if href:
                    target = page.url.rsplit("/", 1)[0] + "/" + href
                else:
                    break

                # Click the element
                next_link.click()
                # Force navigation by directly navigating
                page.goto(target, wait_until="networkidle")

                page.wait_for_timeout(800)
                record_page()

            except Exception:
                break


        interactions["pages"] = list(visited)

        html = page.content()
        browser.close()

    return html, interactions
