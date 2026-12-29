# Ask about this chart

A question box for the fertility explorer, live in `../index.html` since December 2026. After changing `ask.js` or `ask.css`, or rebuilding the page, run `python3 ask/build_demo.py --live`.

- **Suggested questions** have prepared wording and never leave the browser. The page calculates every number from its own data. Suggest only questions that the page answers well: the finding first in plain words, the caveat last. `test_demo.py` fails if one opens with a refusal or a statistical range.
- **Typed questions** go to a small Cloudflare Worker (`worker/`), which holds the API key and makes one AI call through OpenRouter. The page sends its numbers for the countries named in the question. The AI writes the wording and may point to one of the prepared charts.
- The chart changes only when the reader selects "Show it on the chart". Undo and Back reverse it.
- A number in an AI answer that matches nothing on the page is flagged to the reader.

## Limits
- Spending: a monthly limit on the OpenRouter key, plus a daily limit set as an OpenRouter guardrail. The Worker always uses the model named in `worker/wrangler.jsonc`. The Worker does not count money.
- Each visitor gets five typed questions a minute, counted roughly. Questions are limited to 300 characters.
- Off switch: `ENABLED` in `worker/wrangler.jsonc`. It answers only when this is `"on"`.
- The Worker keeps no record of questions or answers.

## Build and test
```
python3 ask/build_demo.py --live                 # put the box in index.html
python3 ask/build_demo.py demo.html              # offline demo, no AI
python3 ask/build_demo.py page.html SERVER_URL   # page connected to a server
python3 ask/test_demo.py demo.html               # needs Playwright and Chrome
cd ask/worker && npm install && npm test         # server against a fake AI
python3 ask/test_live.py ask/worker/node_modules/.bin/wrangler    # page, server and fake AI together
```
Run `python3 ask/worker/make_context.py` after changing `FINDINGS.md` or `src/page.html`.

The key is a secret named `OPENROUTER_API_KEY`, set in the Cloudflare dashboard. Never put it in a file here: this repository is public.
