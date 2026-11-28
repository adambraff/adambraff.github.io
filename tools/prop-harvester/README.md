# Prop Harvester

Nomination page for the 2027 Narcissist Forecasting Contest. Visitors draft a prop, see similar props from 2016–2026, get coaching notes on wording, and browse the full archive.

## Status: prototype
- Past props (2016–2025) come from the `forecasting_calibration` repo's `data.json`; 2026 props come from the contest tracker's Apps Script feed. All 275 are embedded in `index.html`, with outcomes and the crowd's average forecast.
- Duplicate matching runs in the browser (word overlap). No API needed.
- Coaching notes come from simple rules for now. The live version would call Claude through a Cloudflare Worker that holds the API key.
- Submissions stay on the page. The live version posts to a Google Apps Script web app that writes to a Sheet.
- Topic categories are assigned by keyword and are rough.
