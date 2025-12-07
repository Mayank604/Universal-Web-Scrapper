# Design Notes

## Static vs JS Fallback
Strategy:
The scraper is static-first. It fetches the HTML using httpx and extracts sections.  
JS rendering is used when:
- static extraction returns no sections, or  
- extracted text is very small (< 500 chars), or  
- the HTML looks JS-rendered (React/Next markers, many scripts, bundler filenames, low text/HTML ratio, noscript JS warnings).  

If triggered, `strategy` is set to `"js"`.

## Wait Strategy for JS
- [] Network idle  
- [] Fixed sleep  
- [] Wait for selectors  

Details:  
During JS rendering, every navigation uses `wait_until="networkidle"` for stable loading.  
After clicks or scrolls, small `wait_for_timeout` sleeps (800–1200 ms) help content load.  
Selectors are not waited explicitly; instead, general waits make the scraper simpler and more robust.

## Click & Scroll Strategy
Click flows implemented:
- Tab-like elements: `[role="tab"]` and `button[role="tab"]`
- “Load more / Show more / More / Next” buttons

Scroll / pagination approach:
- Three downward scrolls to trigger infinite scroll  
- Up to two explicit “More/Next” pagination clicks to reach ~3 pages  

Stop conditions:
- Pagination loop stops after 2 successful page transitions  
- Scroll loop stops after 3 iterations  
- Errors (missing element / navigation failure) break the attempt safely

## Section Grouping & Labels
How DOM is grouped:
- Sections come from semantic containers: `header`, `nav`, `main`, `section`, `footer`, `article`, and `div`.

How section `type` and `label` are derived:
- Type is guessed from tag name or class patterns (e.g., hero, nav, footer).  
- The label is the first heading found (h1–h3); if none exists, a short text snippet becomes the label.

