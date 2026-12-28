# Do expensive gyms attract wealthier members?

Who pays what for a health club, by household income, and who lives near 12,000 American gyms. Rebuilt in December 2026.

Live at https://adambraff.github.io/tools/gym-affluence/

- `index.html`: the page, self-contained apart from one Google font. Generated, so edit `build/template.html` and rerun `make_page.py`.
- `data/clubs.csv`: every club location used, with the share of households earning $200,000 or more within 1 and 3 miles, in its metro area and in its state.
- `data/lifetime_prices.csv`: Life Time's posted starting price at each club on 2026-12-27.
- `build/`: template, page data and analysis scripts.

## Rebuilding

To change copy or design: `python3 build/make_page.py build/data.json`

To refresh the data, download these into a working folder and run the scripts there in the order `ce.py`, `atus.py`, `geo2.py` (which runs `geo.py`), `export.py`:

- `bls/`: Consumer Expenditure Survey interview CSVs (`intrvw23` to `intrvw25`) and American Time Use Survey 2003–2025 respondent, activity and CPS files, unzipped. BLS asks for a contact address in the user agent.
- `acs/`: 2020–2024 ACS table-based files for B19001, the 2024 tract gazetteer, and the 2023 metro delineation file (`cbsa.xlsx`).
- `atp/`: All the Places output for each chain (run 2026-12-12).
- `overture.csv`: Planet Fitness from Overture Places, release 2026-12-16.0. All the Places has no US feed for it.
- `eq.csv`, `eqg.csv`: Equinox addresses and Census geocoder output. The Equinox feed has no coordinates; nine addresses that the geocoder missed are placed by hand in `geo.py`.

Life Time prices: `lifetime_collect.py` reads the starting price on each public club page, and `lifetime_prices.py` runs the within-metro regression. The results are already in `build/data.json` as `lt` and `ltm`; rerunning `export.py` drops them, so add them back.

Chain prices are typed into `export.py` from Gymdesk's December 2026 comparison.
