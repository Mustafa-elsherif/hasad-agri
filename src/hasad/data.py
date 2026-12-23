"""Crop yields by country and year, rebuilt from attainable yields and yield gaps.

Our World in Data publishes, for 17 crops, the attainable yield of each
country (Mueller et al. 2012) and the yearly gap to the yield FAO observed.
The observed yield is the attainable yield minus the gap. Where the gap is
zero the country reached or passed the attainable yield, so the true yield is
unknown and only a lower bound remains; those rows are kept but flagged.
"""

from __future__ import annotations

import csv
import hashlib
import math
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

COMMIT = "6155d4ca1ea14ef30e753010a25521eeb416e8a2"
BASE = f"https://raw.githubusercontent.com/owid/owid-datasets/{COMMIT}/datasets/"
FILES = {
    "yields": (
        "Attainable yields (Mueller et al. 2012)",
        "a0bb096b21922328ee0992e078600fb1c31e95ef3676afe8be3efad2406d2ef9",
    ),
    "fertilizer": (
        "Fertilizer use per hectare of land -FAO & Federico",
        "ca1ce15795afcfc6c7e12e323dbeaee3fe17b6c73f95434ae2f247a4bd5c6525",
    ),
    "wheat": (
        "Long-term wheat yields - FAO (2017) & Bayliss-Smith (1984)",
        "c3b1a87c4a71d3c7b21de9e92134a5f0aa004bacb3a37f9e6214e9e031ceca8b",
    ),
}
CROPS = (
    "barley",
    "cassava",
    "cotton",
    "groundnut",
    "maize",
    "millet",
    "oilpalm",
    "potato",
    "rapeseed",
    "rice",
    "rye",
    "sorghum",
    "soybean",
    "sugarbeet",
    "sugarcane",
    "sunflower",
    "wheat",
)
_GAP_NAME = {"soybean": "soybeans"}
GROUPS = {"World"}  # Not a country; kept apart from country rankings.


class DataError(ValueError):
    """A file is not the pinned one."""


@dataclass(frozen=True, slots=True)
class Point:
    country: str
    crop: str
    year: int
    tonnes: float  # per hectare
    attainable: float
    capped: bool  # the gap was zero, so ``tonnes`` is a lower bound


def fetch(folder: Path) -> dict[str, Path]:
    folder.mkdir(parents=True, exist_ok=True)
    paths = {}
    for key, (name, digest) in FILES.items():
        path = folder / f"{key}.csv"
        if not path.exists():
            url = BASE + urllib.parse.quote(f"{name}/{name}.csv")
            urllib.request.urlretrieve(url, path.with_suffix(".part"))  # noqa: S310 - fixed https
            path.with_suffix(".part").replace(path)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            path.unlink()
            raise DataError(f"{key}.csv does not match the pinned checksum")
        paths[key] = path
    return paths


def _number(text: str) -> float | None:
    try:
        value = float(text)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def read_yields(path: Path) -> list[Point]:
    points = []
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            for crop in CROPS:
                attainable = _number(row.get(f"{crop}_attainable", ""))
                gap = _number(row.get(f"{_GAP_NAME.get(crop, crop)}_yield_gap", ""))
                # A zero attainable yield marks a crop the country does not grow.
                if attainable is None or gap is None or attainable <= 0 or gap < 0:
                    continue
                tonnes = attainable - gap
                if tonnes <= 0:
                    continue
                points.append(
                    Point(
                        row["Entity"],
                        crop,
                        int(row["Year"]),
                        round(tonnes, 4),
                        attainable,
                        gap == 0,
                    )
                )
    return points


def read_single(path: Path) -> dict[tuple[str, int], float]:
    """Files with one value column: Entity, Year, value."""
    values = {}
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        next(reader)
        for entity, year, text, *_ in reader:
            value = _number(text)
            if value is not None:
                values[(entity, int(year))] = value
    return values
