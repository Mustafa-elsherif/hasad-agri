# Contributing

```bash
pip install -e ".[dev]"
pytest
ruff check . && ruff format --check .
python scripts/evaluate.py && python scripts/export.py && python scripts/plot_results.py
```

Judge a change on the validation years (starting 2004 to 2008). The test years are for the final report, and the CI checks that `results.json` matches a fresh run.
