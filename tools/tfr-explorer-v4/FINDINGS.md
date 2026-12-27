# What the evidence showed

27 December 2026. Ranges are 95%.

**What survived for uncertainty, phones and religion?** Uncertainty survived as a cause of short-term dips in US births, and phones and religion did not survive the harder country comparisons.

**Could any of these explain the size and timing of the long decline?** No factor tested here does. The estimates are associations and do not rank causes.

## Uncertainty: supported for timing, not for the long decline
- When the Baa-Treasury spread widens unexpectedly by one point, US births are 1.4% lower nine to 12 months later (0.5% to 2.3%) and 2.3% lower in the second year (1.2% to 3.4%). This was the test named in advance.
- The estimate stays between 1.2% and 1.6% when 1973-75, 1980-82, 2007-09 or 2020-21 is left out. Random dates give an effect this large about 2% of the time. Births one to two years before the shock show no clear difference.
- Unexpected rises in unemployment and in news about policy uncertainty show the same dip. The yield curve does not.
- There is no sign of catch-up within five years: the shortfall adds up to 6.1% of one year's births (2.4% to 9.7%).
- Two weaknesses. Births are already 0.6% lower in the first six months, before conceptions could respond. And the band that covers all months at once excludes zero mainly from month 14 to month 26, so the second-year dip is firmer than the exact timing.
- Credit shocks account for about 3 points of the 12% drop from 2007 to 2011 and for almost none of the 27% drop from 2007 to 2025, because spreads narrowed again.
- Across 28 richer countries, one more point of unemployment goes with 0.015 fewer children per woman (0.004 to 0.025), and all 64 sets of controls agree on the sign. Unemployment was the third measure named. The two text-based uncertainty indexes show no clear link.

## Phones: contradicted, with a weak measure
Countries with more internet use have fewer births. With country and year held fixed, the sign turns positive, but that mostly reflects starting points: countries with small families went online first and had little further to fall. Compared with countries that began at a similar rate, 10 more people in 100 online goes with 0.03 more children (range -0.005 to +0.063), which is no clear link. No open yearly series of smartphone ownership by country was found, so this tests internet use only.

## Religion: unavailable at the needed quality
More religious countries have more children. Within countries, the estimate is close to zero with a wide range, from two to six survey rounds per country.

## Other explanations
House prices, women's college enrollment, age at marriage and the size of the parents' generation give no clear link to lower births within countries. Adding all factors to a five-year forecast does not improve on recent fertility alone. No open country series on wanted family size was found.

## US survey
- **Contradicted:** version 3 said that marriage accounted for 8% of the drop and education for 39%. With survey weights, marriage goes with 3% or 31% and schooling with 32% or 19%, depending on which decade is reweighted. The unweighted audit figures (8% or 40%, 39% or 20%) reproduce exactly.
- **New:** nearly all of the drop in children among women 40 to 55, from 3.30 in the 1970s to 2.26 in the 2020s, had happened by the 1990s.
- **Replicated, with a warning:** women 40 to 54 went from having 0.5 more children than their general family ideal to 0.3 fewer. In the 2020s, 34% answered "as many as you want" and are left out, against 13% in the 2010s.

## Best forecast without later information
- The recommended model uses three things: how the fertility rate has moved over the last 1, 3, 5 and 10 years, its level, and the number of women already born who will be of childbearing age. It is refitted at every starting year on data through that year.
- Fertility rate, forecasts made 2005 to 2022, 1 to 10 years ahead, 155 countries: average miss 0.139 children, against 0.249 for no change and 0.200 for repeating the trend. Adding income, unemployment, schooling, internet use and other factors raises the miss to 0.202 in the same kind of model, and leaves machine learning unchanged at 0.146.
- Births: average miss 6.7%, against 8.7% for no change. The rate forecast alone (11.4%) and the count of women alone (8.9%) are both worse than no change.
- On the figures printed in seven old UN editions (2000 to 2019), five years ahead: 0.252 for this model, 0.256 for the UN and 0.283 for no change. The difference from the UN is within error.
- The declared rule had picked the machine-learning model on 1985 to 1999 forecasts. It lost to the simple one afterward, so the choice shown was made after seeing the later scores.
- Largest failure: from 2013, South Korea's births in 2023 are forecast 79% too high.

## Projection and UN forecast
- **Revised:** migration of zero now means none. With 2.10 children and zero migration, the US has about 356 million people in 2100.
- **Replicated:** the model matches the UN's 2100 population to 1.3% at the median and 3.3% for nine in ten. Migration is inferred from the same UN tables, so this is copying accuracy.
- **Revised:** scored on four complete periods with the figures available in 2001, assuming no change beat the UN in 36 of 59 countries then below 2.5 children (average miss 0.20 against 0.23). Above 2.5, the UN did much better (0.53 against 0.92).

## Not done
- NY Fed job-loss expectations start in 2013, too late to test.
- The legacy "interest-rate spread" was not found in the repository, so nothing here is labeled as a replication of it.
- The stored version 2 policy-uncertainty models were replaced with matched-row versions and not reproduced, because their scripts are missing.
- Country fertility figures are today's UN estimates, so the main forecasting test does not use the figures available at each origin. The archived-edition test does.
