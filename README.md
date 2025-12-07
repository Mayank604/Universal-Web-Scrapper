# README.md

## How to Set Up and Run the Project
This project includes a run.sh script that sets up the environment, installs
Playwright browsers, and runs both the backend (FastAPI) and the frontend.

Run the following commands:

    chmod +x run.sh
    ./run.sh

### Environment Details
- run.sh automatically installs Playwright and required Chromium browsers using:
      playwright install
- Backend runs on: http://localhost:8000
- Frontend UI runs on: http://localhost:8080

---

## Primary Testing URLs

These three URLs were used to validate different behaviors of the scraper:

### 1. Wikipedia — Static Page
URL: https://en.wikipedia.org/wiki/Artificial_intelligence
- Pure static HTML
- No client-side JS needed
- Strategy: static

### 2. Vercel — JS-Heavy Marketing Page With Tabs
URL: https://vercel.com/
- React/Next.js based
- Heavy script usage
- Tab-like interactions possible
- Strategy: js

### 3. Hacker News — Pagination Depth ≥ 3
URL: https://news.ycombinator.com/
- “More” pagination link generates new pages (?p=2, ?p=3 ...)
- Used to test multi-page depth and interaction recording
- Strategy: js

---

## Known Limitations / Caveats

- Some websites block static scraping (403); JS fallback handles most cases.
- Highly dynamic or virtualized pages may not load all content even with scrolling.
---
