# Tests declared before fitting (27 December 2026)

Written before any v4 estimate was computed. Later changes are listed at the end with reasons.

## Country panel
- Outcome: annual period TFR, UN WPP 2024 estimates, 1990 to 2023. Never 2024 or later.
- Universe: countries and territories with at least 1 million people in 2000 (World Bank), no aggregates. Second family: the 30 countries that belonged to the OECD in 2000.
- Country-years weighted equally. Population weighting is a sensitivity check.
- Primary lag: the explanation is measured one year before the births. Same-year versions are labeled.
- Focal measures: economic uncertainty = World Uncertainty Index (country text index), second measure country EPU, third unemployment rate; housing = OECD price-to-income index; phones = share of people using the internet (a stand-in, because no open country panel of smartphone ownership was found); secularization = share calling religion very or rather important, WVS/EVS waves; opportunity cost = women's gross tertiary enrollment; partnership = women's mean age at first marriage (Eurostat, Europe only); cultural transmission = TFR 28 years earlier. Preferences: no comparable open country panel, so US survey evidence only.
- Seven optional controls: log GDP per person, log under-5 mortality, urban share, unemployment, women's tertiary enrollment, internet use, World Uncertainty Index. A focal measure is never its own control. Marriage age is held out as a pathway and tested separately.
- Default adjustment set: log GDP per person, log under-5 mortality, urban share (plausible prior causes of both).
- Each family uses one frozen set of rows with every control present.
- Standard errors clustered by country and by year; t reference with (smaller cluster count - 1) degrees of freedom.
- Specification curve: every subset of controls, country effects or country and year effects, lag 0 or 1, two samples.

## Prediction
- Forecast TFR five years ahead from origins 2000 to 2018. Training uses only pairs whose outcome date is no later than the origin.
- Benchmarks: persistence; continuing the last five years' change; a pooled autoregression. Then ridge regression with five blocks: development, insecurity, internet, women's education, parents' generation TFR. Penalty tuned on earlier origins only.
- Average (Shapley) contribution of blocks to held-out error over the autoregression.

## US monthly births
- Outcome: 100 x log of resident births per 1,000 women aged 15 to 44, per day, five-year age groups weighted to the 2000 female population. NCHS natality files 1968 to 2025.
- Exposure: one-month-ahead innovation in the Moody's Baa minus 10-year Treasury spread from a three-lag autoregression estimated only on earlier months, per 100 basis points.
- Main estimate: average response 9 to 12 months later, relative to the average of the 12 months before the shock.
- Regression: calendar-month indicators, linear and squared trend, 12 lags of the outcome, three lags of the spread. Second set adds three lags each of unemployment, 10-year yield and inflation.
- Newey-West errors with lag of the horizon plus 12. Joint bands from a moving-block bootstrap with 36-month blocks.
- Check before the shock: months 13 to 24 before.
- Omissions: 2020 to 2021; 1973 to 1975; 1980 to 1982; 2007 to 2009.
- Other exposures, same design: inverted 10-year minus 3-month spread, US news EPU, unemployment change. NY Fed job-loss expectations are shown but too short (2013 on) to test.

## UN forecast
- Scored periods: 2000-04, 2005-09, 2010-14, 2015-19. 2020-24 is shown and not scored because 2024 is a projection in WPP 2024.
- Persistence = the 1995-2000 average as published in the 2000 revision. Trend = repeat the change from 1990-95 to 1995-2000 each five years, floor 1.0.

## Departures from the plan
- Forecast origins start in 2005, not 2000. The earlier years leave too few training pairs with every factor present.
- The country results name unemployment first on the page. It was declared as the third measure of insecurity, and the first two (both text indexes) show no clear link once shared years are removed. The page shows all three.
- Survey resampling was corrected during the work: the first version drew as many sampling units as each stratum holds, which understates the ranges when a stratum has two. The final version draws one fewer and rescales.
- Added after seeing the main monthly result: the random-date check, the planted-response check and the historical contribution.
- NY Fed job-loss expectations are described but not plotted.
