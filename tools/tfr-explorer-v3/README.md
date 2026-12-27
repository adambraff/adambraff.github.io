# Fertility Rate Explorer, version 3

One self-contained `index.html` (about 565 KB) with fonts, data and code embedded and no outside requests. Version 2 is unchanged in `tools/tfr-explorer-v2/`.

## Sections
1. **Blanket and population projection.** One stripe per year of births. Fertility and migration sliders drive a cohort-component projection to 2100 for the world and 161 countries.
2. **Delay.** How a rising age at birth lowers the yearly fertility rate, plus a Bongaarts-Feeney adjustment for 11 countries.
3. **Beat the UN.** Forecast fertility from 2000 to 2023 and compare with the UN's 2000 revision (27 countries).
4. **Hold the mix.** US women 40 to 55, reweighted to the 1970s mix of marriage, education and religion.
5. **Ideal and actual family size.** General Social Survey responses, filtered in the browser.

## Checks
Given the UN's own fertility path, the projection is within 0.4% of the UN's 2050 population for the median country and within 1.2% in 2100 (3.3% for nine in ten). Run `node test.js` to repeat this.

## Rebuilding
Scripts are in `src/`. File paths inside them are set for the machine that built the page.
1. Download the four WPP 2024 CSVs named in `data.py` and the archived 2000, 2002 and 2004 editions from https://population.un.org/wpp/.
2. Run `data.py`, `un.py`, `gss.py`, `pack.py`, then `build.py index.html`.

`gss.py` reads `tools/fertility-explorer/gss_children_demographics.csv`, which has no survey weights.
