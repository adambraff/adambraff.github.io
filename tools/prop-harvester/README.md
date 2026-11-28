# Prop Harvester

Nomination page for the 2027 Narcissist Forecasting Contest. Visitors write a prop, get coaching and suggested rewordings, see similar props from 2016–2026, and send it to the bookie.

## Coaching
The page picks the first engine available:
1. **Claude**, when the page is opened as a Claude artifact (uses the artifact's built-in Claude access).
2. **Groq's free tier** (`openai/gpt-oss-120b`) through the Cloudflare Worker `prop-harvester-coach` (https://prop-harvester-coach.braff.workers.dev), set as `PROXY_URL` in `index.html`. The Worker's source lives in `~/Claude Cowork/prop-harvester-worker`. The API key stays in the Worker, and the Worker accepts requests only from adambraff.github.io.
3. **Simple rules**, as a fallback when neither is available or a call fails.

Groq's free-tier rate limits should comfortably cover a week of nominations; check the current limits in the Groq console.

## Data
All 275 past props are embedded in `index.html`: 2016–2025 from the `forecasting_calibration` repo, 2026 from the contest tracker. Similarity matching runs in the browser.

## Not yet built
Submissions stay on the page. The live version should post them to a Google Apps Script web app that writes to a Sheet.
