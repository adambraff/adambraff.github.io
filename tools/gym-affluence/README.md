# How much does income matter in the gym business?

What American households report paying for gyms, by income, and who lives near 12,000 clubs in 19 chains.
Live at https://adambraff.github.io/tools/gym-affluence/

## Files

- `index.html`: the page. Generated; edit `build/template.html` (text and layout) or `build/app.js` (charts) instead.
- `data/markets/`: map and club data by market, loaded on demand.
- `data/*.csv`: downloads. Definitions are below.
- `build/`: analysis, page builder, checks, `sources.csv` (every input with its SHA-256, source and license), and small inputs that can't be downloaded again (`inputs/`).

## Rebuild

    python3 build/rebuild.py --cache /path/to/cache

This runs every analysis step, builds the page and runs 1,000+ numerical checks. It takes about three minutes and needs no network. `--page-only` skips the analysis. To fill an empty cache, copy `build/inputs/*` into it, then run `python3 build/analysis/fetch.py you@example.com` from inside it (BLS asks automated users for a contact address). `collect_prices.py` collects club prices again and will give different results on a different day.

Interface checks: `python3 -m http.server 8765` in this folder, then `python3 build/browser_checks.py`.

Needs Python 3.11+, pandas, numpy, scipy, statsmodels, duckdb, pyarrow, openpyxl; playwright for the interface checks.

## Definitions

- **Recurring payment**: Consumer Expenditure Survey item 830 (health clubs, fitness centers, pools, weight-loss centers, other sports and recreational organizations), bought for the household, reported as the same amount every month, summed over a household's records in one interview.
- **Interview quarters**: 2023Q2 to 2026Q1, one file per quarter. 2025Q1 is the copy in the 2024 release, because the copy in the 2025 release omits January and part of the sample. No interviews took place in October or November 2025.
- **Standard errors**: 44 BRR half-samples (sum of squared deviations divided by 44), averaged over the five income implicates, plus 1.2 times the variance between implicates.
- **`_se`** columns are standard errors. Shares in `joint_cells.csv` are fractions; other files use percentages.
- **`share_200k_*`**: percentage of households with income of $200,000 or more (ACS B19001_017 / _001) in block groups whose population center is within the distance.
- **`share_200k_workers_home_areas`**: the same share in the census tracts where workers live, weighted by jobs (LODES origin-destination files, main and auxiliary, all jobs).
- **`metro_percentile`**: share of the metro's households whose own three-mile surroundings are less affluent than the club's.
- **`steady_monthly`**: monthly dues plus one-twelfth of the annual fee. **`first_year_monthly`** adds one-twelfth of the list enrollment fee. Both are blank when a fee is unknown. Taxes, promotions and Crunch's recurring processing fee are left out; the fee has its own column.
- **`estimated_paying_households`**: ACS households in seven income groups times the national share of each group that reports a recurring payment.
- **Expected clubs**: negative binomial model fitted to 387 metropolitan areas, predicted for each metro with its tenth of the sample held out; p10 and p90 are quantiles of the predictive distribution.

## Known limits

- Overture lists more Planet Fitness clubs than the company reports.
- Planet Fitness, LA Fitness, 24 Hour Fitness, Gold's Gym, Anytime Fitness, Orangetheory, Club Pilates and Equinox have no club-level prices here.
- Onelife prices come from its club pages. Its separate join site did not load, so they are not confirmed there.
- Straight-line distances only; no drive times.
- Time Use Survey intervals use the effective sample size, not its replicate weights.
