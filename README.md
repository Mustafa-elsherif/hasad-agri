# Hasad · حصاد

Forecasts crop yields by country and shows where the gap to attainable yields is closing.

[![ci](https://github.com/Mustafa-elsherif/hasad-agri/actions/workflows/ci.yml/badge.svg)](https://github.com/Mustafa-elsherif/hasad-agri/actions/workflows/ci.yml)
[![security](https://github.com/Mustafa-elsherif/hasad-agri/actions/workflows/security.yml/badge.svg)](https://github.com/Mustafa-elsherif/hasad-agri/actions/workflows/security.yml)
[![licence](https://img.shields.io/badge/licence-MIT-f6e27a)](LICENSE)

For 17 crops in 136 countries, Hasad shows how much each harvest yields per hectare, how close that is to what the climate allows with current methods, and where it may be in five years. The largest gaps point to where better seed, water and fertilizer would feed the most people.

[**Open the explorer**](https://mustafa-elsherif.github.io/hasad-agri/) · [Evaluation](docs/evaluation.md) · [Model card](docs/model_card.md)

![The explorer over an Egyptian wheat harvest: rice in India, with its attainable yield and a five-year forecast range](docs/images/explorer.webp)

*Hasad* (حصاد) is Arabic for harvest. The explorer is glass laid over a real one: two women in Egypt lifting a sheaf of cut wheat, sharp in the header and out of focus behind every panel. Headings and figures are set in Fraunces, a soft old-style serif, with Karla for the text.

<p align="center"><img src="docs/images/phone.webp" width="300" alt="The explorer on a phone"></p>

## Results

![Five years ahead, against assuming no change. Mean error in tonnes per hectare, over 5,013 forecasts. Shorter is better.](docs/diagrams/results.webp)

| | |
|---|---|
| Rebuilt yields against FAO's published wheat yields | correlation 0.996 on 4,596 country-years |
| Five-year forecasts tested | 5,013, in 131 countries, for 2014 to 2018 |
| Average error | 1.03 t per hectare, against 1.11 t for assuming no change |
| Real yields inside the 80% range | 81% |
| Staple furthest from its potential in 2018 | rice in Congo, at 10% |

The model **barely beats the simplest forecast**. Its percentage error equals that of assuming no change, while extending recent trends does clearly worse. The value is in the honest range and the gap analysis, not in precise predictions. Details are in the [evaluation](docs/evaluation.md).

## Run it

```bash
git clone https://github.com/Mustafa-elsherif/hasad-agri && cd hasad-agri
pip install .
hasad show Egypt wheat
hasad furthest --top 10
hasad csv Kenya > kenya.csv
python -m http.server --directory docs 8000     # the explorer
```

To rebuild everything from the pinned source files:

```bash
pip install -e ".[dev]"
python scripts/evaluate.py      # backtest, about 7 seconds
python scripts/export.py        # forecasts and the page's data
```

## How it works

![How it works. Yield gaps: Published gaps for 17 crops, checked by hash. Yields rebuilt: They match FAO wheat yields with a correlation of 0.996. Five-year examples: Only what was known at the time. Trees and a range: 81% of real yields fall inside it. Years to potential: How long until 80% of what the climate allows.](docs/diagrams/how-it-works.webp)

| Step | File |
|---|---|
| Pinned, checked source files; yields rebuilt from gaps | [`data.py`](src/hasad/data.py) |
| Check against published wheat yields | [`check.py`](src/hasad/check.py) |
| Five-year examples, baselines, model and range | [`forecast.py`](src/hasad/forecast.py) |
| Years to 80% of attainable | [`gap.py`](src/hasad/gap.py) |

See [architecture](docs/architecture.md), [data](docs/DATA.md) and the [model card](docs/model_card.md).

## بالعربية

حصاد يعرض إنتاجية 17 محصولا في 136 دولة بالطن للهكتار، ومدى قربها مما يسمح به المناخ بالطرق الحالية، وتوقعا لخمس سنوات قادمة مع مدى صادق. الفجوات الأكبر تدل على الأماكن التي تطعم فيها البذور والمياه والأسمدة الأفضل أكبر عدد من الناس. التوقع لا يتفوق كثيرا على افتراض ثبات الإنتاج، والصفحة تقول ذلك بوضوح.

## Credits

Data: Our World in Data, from Mueller et al. (2012), FAO and the World Bank, CC BY 4.0. Photograph: wheat harvest in Egypt by Doaa Adel, CC BY-SA 4.0. Typefaces: Fraunces and Karla, SIL Open Font License. See [CREDITS.md](CREDITS.md). Code: MIT, Mustafa ElSherif.
