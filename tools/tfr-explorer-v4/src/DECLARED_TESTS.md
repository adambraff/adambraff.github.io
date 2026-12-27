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
- Added on 27 December after publication, when a reader asked why the internet line slopes up: a comparison that lets 1991 fertility have its own effect in every year. It was applied to every factor. The positive links for internet use (+0.11 to +0.03 children per 10 points, range -0.005 to +0.063) and women's college enrollment mostly vanish across all countries. Unemployment keeps its negative link in both samples. Internet use stays positive among the 30 richer countries. The chart of implied change since 2008 now uses this comparison.

## Best forecasting model (declared 27 December 2026, before fitting, after the first five-block forecast above)
- Question: which model best predicts a country's fertility rate, and its number of births, 1 to 10 years ahead from information available at the origin?
- Universe: the 156 or so countries with at least 1 million people in 2000 and WPP 2024 estimates, 1950 to 2023.
- Every model is refitted at each origin on pairs whose outcome year is no later than the origin. Penalties are chosen on the last two outcome years inside that window.
- Candidates: (1) no change; (2) repeat the recent trend; (3) damped trend, one factor per horizon; (4) ridge on own level and recent changes; (5) = 4 plus mothers' ages; (6) = 5 plus recent changes in the region and in countries at a similar level; (7) = 6 plus income, child mortality, city living, schooling, internet, unemployment and uncertainty, missing values set to the average and flagged; (8) gradient-boosted trees on the inputs of 6; (9) the same on the inputs of 7; (10) the average of 6 and 8.
- The model is chosen on origins 1985 to 1999, scoring only outcomes through 2004. If a simpler model is within 1% of the best, take the simpler one. It is then scored once on origins 2005 to 2022.
- Score: mean absolute error, averaged over countries and horizons 1 to 10; country-cluster bootstrap for differences.
- Births: predicted rate x women by age x the origin's age pattern. Women by age are carried forward from the origin with the last five years' cohort change ratios. Benchmarks: no change in births; repeat the last five years' percentage change.
- Ranges: 80% range from the errors of the same model's earlier forecasts at that horizon, outcomes no later than the origin. Coverage is reported.
- Data-vintage check: UN estimates for past years are revised later, so an ordinary backtest still uses some later knowledge. Refit the five-year version of the chosen model on what each archived UN edition (2000, 2004, 2008, 2010, 2012, 2015, 2017, 2019) printed, and score the next five-year period against WPP 2024, next to the UN's own forecast in that edition.

### Departures, forecasting model
- By the rule above, the choice was gradient-boosted trees on own past, ages and similar countries (0.167 against 0.182 for ridge on own level and changes, origins 1985 to 1999). On origins 2005 to 2022 the simple ridge had the smaller miss (0.139 against 0.146). The page shows the simple ridge. This choice was made after seeing the later scores.
- The archived 2010 edition was dropped because its package has no projections, leaving seven editions. For the 2019 edition, the outcome is the average of 2020 to 2023.
- The archived-edition test uses the level, the last five-year change and the one before it, because old editions print five-year averages.
