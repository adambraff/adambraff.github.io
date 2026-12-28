# Does winning make an NFL team more valuable?

https://adambraff.github.io/tools/nfl-valuations/

An illustrated analysis and data explorer built on all 29 editions of Forbes's NFL team valuations (1998–2026), matched to records, revenue, metro areas, stadiums and sale prices. `index.html` is self-contained: the data are embedded, there is no backend, and nothing is fetched at load except the Libre Franklin web font.

## Files

- `index.html`: the published page. Generated, so edit `build/page.html` instead.
- `data/`: downloadable CSVs, with `data_dictionary.csv` and `sources.csv`.
- `build/`: the pipeline and tests. `build/logos/` holds the club logos embedded in the page (NFL.com; the Bears mark is from ESPN because NFL.com serves a throwback). They are trademarks of the clubs, used to identify teams.

## Rebuild

Python 3 with pandas, numpy, scipy, openpyxl and xlrd. No API keys.

```
export NFL_RAW=/path/to/raw NFL_OUT=/path/to/work
sh build/00_fetch.sh      # public downloads
sh build/build.sh         # writes data/*.csv and index.html
python3 build/test_build.py                        # also needs statsmodels
python3 -m http.server 8765 -d ../..               # from this folder, serves the repo root
python3 build/test_page.py                         # also needs playwright
```

To add an edition, put its rows in `build/forbes_recent.csv`, add the date to `RELEASE` and the season's national revenue to `NATIONAL` in `build/reference.py`, then move the 2025/2026 year limits in `02`, `03` and `04`.

## Rules the data follow

- Edition Y is matched to season Y−1, including the postseason that ends early in year Y.
- Values are never mixed across publishers, and gaps are never filled. Forbes printed no team revenue in 2024, so it is blank.
- Multi-season measures need every season in the window. A missed postseason is a zero, and a missing season is a blank.
- Titles, stadiums and metro areas are as of the season measured. The Rams, Chargers and Raiders change cities when they moved.
- Shared revenue is the national revenue per club that the Packers report. It is used from the 2014 season on, when their accounting basis is consistent.
- Metro areas use the Census 2025-vintage county definitions for every year. Clubs sharing a metro split its population. Green Bay includes Milwaukee, and the Bay Area combines San Francisco–Oakland and San Jose.

## Data terms

Forbes's estimates belong to Forbes. The 1998–2023 lists come from Rodney Fort's public Sports Business Data archive, which notes that some of its contents may be proprietary. Records are from nflverse. BEA, BLS and Census data are public domain. Leaked or tax-return files in the Fort archive are not used.
