# CareerAtlas V1.0

Free educational career directory, Thai/English interface, O*NET® 31.1 occupational data. 1,016 real unique occupational codes. The dataset is US-specific; 93 titles have editorial Thai translations, with English descriptions and skills preserved as source text. No salary or country-specific qualifications are inferred.

## Local preview
Python 3.12+, no external packages needed for the data pipeline.

```bash
python scripts/build_snapshot.py
python tests/test_data.py
python -m http.server 8765 --directory docs
```

Open http://127.0.0.1:8765. For browser tests, install Playwright in a development environment with Chromium available, then run `node tests/browser.cjs` while the server is running.

## Daily automation
The data workflow checks the official source each day (04:23 Thailand time, UTC+7). It validates the current approved release and keeps the last known good snapshot if a source or license check fails. New releases require an explicit source/license/schema review; edit VERSION and SOURCE in scripts/update.py only after review and adjust source credits. Only validated changed snapshots are committed; Git history is the backup. No key is needed. Public standard GitHub-hosted runners are targeted, no paid service configured.

## Publishing gate
GitHub Pages remains off until owner approval. After approval, choose GitHub Actions in Settings → Pages and create Actions repository variable PAGES_APPROVED with exact value true. Manually run Publish CareerAtlas (approval required). Deployment then runs daily at 06:15 Thailand time. The sitemap uses the intended GitHub Pages URL at build time; local builds without SITE_URL block crawlers. Do not use GitHub Pages as a commercial SaaS or online business; move to an appropriate host if monetization becomes the main purpose. No analytics or ad scripts installed in V1.

## Licensing
Data: O*NET® 31.1 Database, USDOL/ETA, CC BY 4.0. See docs/sources.html and https://www.onetcenter.org/license_db.html. CareerAtlas formats data, groups SOC prefixes, selects core tasks and skills and adds partial Thai titles. No agency endorsement.
