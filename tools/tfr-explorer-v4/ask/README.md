# Ask about this chart (demo)

A question box for the fertility explorer, with 12 canned answers. No AI runs, nothing leaves the browser, and the published page is unchanged.

```
python3 ask/build_demo.py demo.html      # a copy of index.html with the box added; needs no data downloads
python3 ask/test_demo.py demo.html       # browser tests; needs Playwright and Chrome
```

- `ask.js` calculates every number from the page's own data when a question is asked. Only the wording is canned.
- The chart changes only when the reader selects "Show it on the chart". Undo and the browser's Back button reverse it.
- A typed question outside the 12 gets a plain "no canned answer" message.
- Not built: the server that would hold the API key, and any call to a model. Both need Adam's approval.
