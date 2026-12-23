# Data

All three files come from the [Our World in Data datasets repository](https://github.com/owid/owid-datasets) at commit `6155d4c`, under CC BY 4.0.

| File | Original source |
|---|---|
| Attainable yields and yield gaps, 17 crops, 1961 to 2018 | Mueller, N. D. et al. (2012), *Closing yield gaps through nutrient and water management*, Nature 490, 254–257; gaps computed by Our World in Data from FAO yields |
| Fertilizer use per hectare of arable land | World Bank World Development Indicators, from 2002; Federico (2008) for earlier years in a few countries |
| Wheat yields | FAO (2017) and Bayliss-Smith (1984); used only to check the rebuilt yields |

`python scripts/evaluate.py` downloads them into `data/` and checks each against its SHA-256 checksum. `docs/data.json` holds derived values for the page.

A zero attainable yield in the source marks a crop the country does not grow. Those rows are dropped.
