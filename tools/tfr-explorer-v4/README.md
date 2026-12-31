# Fewer babies: a fertility rate explorer, version 4

A scrolling essay in three acts: what changed, why, and what comes next. `index.html` (about 800 KB) holds the page, fonts and results. It makes no outside requests unless a reader types a question in the question box; see `ask/README.md`. Versions 2 and 3 are unchanged.

- **Findings:** `FINDINGS.md`
- **Tests declared before fitting, and departures from them:** `src/DECLARED_TESTS.md`
- **Inputs, licenses and checksums:** `MANIFEST.csv`
- **Public data:** `data/`

## Rebuild
```
pip install -r src/requirements.txt      # also needs gcc, Node 18+, unzip and 7-Zip (7za, for the 2015 birth file)
src/acquire.sh                           # about 9 GB, mostly CDC birth records
src/run_all.sh                           # every estimate, the CSVs and index.html, a few minutes
```
Set `DATA=/some/folder` to keep downloads outside the repository. Inputs are never committed.

## Test
```
node tests/test_engine.js && node tests/test_stats.js && python3 tests/test_page.py
python3 tests/test_curve.py
python3 tests/audit_legacy.py ../fertility-explorer/gss_children_demographics.csv
```
The engine tests check that zero migration means zero flows for every country and step, that population change equals births minus deaths plus migration, and the match to the UN. The statistics tests compare the browser's regressions with Python on 70 fits. The page tests cover links, reload, Back, keyboard use, three screen sizes and every chart. `test_curve.py` clicks every dot in the specification curve and checks the estimate, range, scatterplot slope and highlighted dot against Python. It needs none of the raw data.

## Files
`countries.py` UN inputs; `panel.py`, `models.py` country comparisons; `best.py`, `best2.py` forecasting models, births, ranges and the archived-edition test; `predict.py` the first five-year test (no longer on the page); `natality.sh`, `natcount.c`, `monthly.py`, `checks.py` US births; `survey.py` General Social Survey; `unfc.py` UN forecasts; `pack.py`, `manifest.py`, `build.py` assembly. Page code is `page.html`, `engine.js`, `stats.js`, `panel.js`, `base.js`, `act1.js`, `act2.js`, `act2b.js`, `act3.js`, `main.js`.

## Address format
`#v4&c=USA&t=2.10&m=rate&g=0&y=2060`. `m=un` is the UN's migration and `m=rate` sets `g` net migrants per 1,000 residents a year. Version 3 links such as `#KOR-2.10` still work and use the UN's migration. In the country comparisons, `l` is the step, `k` the factors held fixed and `fe=c` leaves the year out of step `l=4`.
