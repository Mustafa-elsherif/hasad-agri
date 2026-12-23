# Model card

| | |
|---|---|
| Type | Gradient-boosted trees, 400 rounds, absolute error loss |
| Predicts | The yield of a crop in a country five years ahead |
| Inputs | Crop, the last ten years of yields, the gap to the attainable yield, fertilizer use |
| Trained on | Starting years 1970 to 2003 for the test; 1970 to 2013 for the shipped forecasts |
| Accuracy | 17.7% average error, the same as assuming no change; 81% of yields inside the 80% range |

**Meant for:** seeing trends and gaps between countries, and teaching forecasting with honest baselines.

**Not meant for:** planning food imports, prices or farm inputs.

**Data:** Our World in Data, from Mueller et al. (2012), FAO and the World Bank. See [DATA.md](DATA.md).
