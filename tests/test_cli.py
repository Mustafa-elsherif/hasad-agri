import json

import pytest

from hasad.cli import main

DATA = {
    "last_year": 2018,
    "horizon": 5,
    "furthest": [{"country": "A", "crop": "rice", "reached": 0.1}],
    "countries": {
        "Egypt": {
            "fertilizer": [],
            "crops": {
                "wheat": {
                    "first": 2015,
                    "tonnes": [6.0, 6.5, 6.6, 6.65],
                    "attainable": 6.65,
                    "capped": [3],
                    "forecast": [6.7, 5.1, 8.8],
                }
            },
        }
    },
}


@pytest.fixture
def path(tmp_path):
    p = tmp_path / "d.json"
    p.write_text(json.dumps(DATA))
    return str(p)


def test_show(path, capsys):
    assert main(["--data", path, "show", "Egypt", "Wheat"]) == 0
    out = capsys.readouterr().out
    assert "2018  6.65  at or above attainable" in out and "2023: 6.70" in out


def test_suggests_a_close_name(path, capsys):
    assert main(["--data", path, "show", "Egipt", "wheat"]) == 1
    assert "did you mean 'Egypt'" in capsys.readouterr().err


def test_furthest(path, capsys):
    assert main(["--data", path, "furthest", "--top", "0"]) == 0
    assert "A, rice" in capsys.readouterr().out


def test_csv_export(path, capsys):
    assert main(["--data", path, "csv", "Egypt"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("crop,year") and lines[-1] == "wheat,2018,6.65,6.65,True"
    assert main(["--data", path, "csv", "Atlantis"]) == 1
