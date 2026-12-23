# Evaluation

Raw numbers: [`results.json`](results.json). The CI repeats them from the pinned data on every push and fails if they change.

## The yields are rebuilt, so they are checked first

Our World in Data publishes attainable yields and yield gaps, not yields. The yield is the attainable value minus the gap. For wheat, FAO's yields are also published directly. On 4,596 country-years the rebuilt and published wheat yields correlate at **0.996**, with an average difference of 0.02 tonnes per hectare. 96% agree within 0.05 tonnes.

Where the gap is zero, the yield reached the attainable level and the true value is unknown. These 4,563 points (7%) are shown on the page as lower bounds and are never used as a forecast target.

## Forecasting five years ahead

Each forecast starts from one year and predicts the yield five years later, from the last ten years of that series and the country's fertilizer use. Training uses starting years 1970 to 2003. The interval width is set on 2004 to 2008. The test starts from 2009 to 2013 and checks against the yields of 2014 to 2018: 5,013 forecasts in 131 countries.

| Method | Average error | Average error, % | 95% interval of the % |
|---|---|---|---|
| No change | 1.11 t | 17.5% | 16.0 to 19.0 |
| Ten-year trend | 1.45 t | 23.8% | 21.4 to 26.3 |
| Half the trend | 1.16 t | 19.1% | 17.4 to 21.0 |
| **Boosted trees** | **1.03 t** | 17.7% | 16.0 to 19.4 |

**The model barely beats assuming no change.** It cuts the average error in tonnes by 7%, mostly on high-yield crops, but its percentage error is the same as no change within the interval. Extending a ten-year trend is clearly worse: yields that grew fast tend to slow. Adding each crop's typical trend across countries was tried and changed nothing on the validation years, so it was left out.

![Average error by crop](by_crop.png)

The model does better than no change for barley, rapeseed, sugar beet, sunflower, millet and rye, and worse for maize, rice, sorghum, sugarcane, cotton and oil palm.

## The range is honest

The 80% range comes from the errors on the validation years (split conformal prediction). On the test, **81%** of real yields fell inside it. A range of 80% means that one forecast in five falls outside, and the page says so.

## What "attainable" means here

Mueller et al. estimated attainable yields for the year 2000, from the best-performing areas of the same climate. 238 series now exceed that level, among them wheat in Egypt, China and Canada. For them the page says the yield reached the attainable level; it does not mean nothing more is possible.

## Limits

- Country averages hide large differences between regions and farms.
- The data ends in 2018. The forecasts for 2023 have not been checked against real yields.
- Fertilizer data starts in 2002 for most countries, so earlier examples use it rarely.
- The pace and "years to 80%" assume the last ten years continue, which the test shows is often wrong.

## The range, crop by crop

The range holds overall, but not for every crop. It is too narrow for cotton (71% inside), sorghum (71%) and sunflower (75%), whose yields swing with the weather, and wider than needed for oil palm (94%) and sugarcane (90%). A range per crop would fix this at the cost of fewer validation errors for each.

## Fertilizer and yields

Between 2002 and 2014, countries that raised fertilizer use faster did not raise wheat, maize or rice yields faster in any clear way. The rank correlations are 0.11 for wheat (interval −0.14 to 0.35, 82 countries), −0.06 for maize and 0.13 for rice. This is an association across countries, not an experiment. Fertilizer use is reported for all crops together, and countries that already used much of it had less room to grow.
