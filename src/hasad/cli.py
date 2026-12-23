"""``hasad show COUNTRY CROP`` prints a yield history, the gap and the forecast."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from difflib import get_close_matches
from pathlib import Path

DEFAULT = Path("docs/data.json")


def load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit(f"hasad: cannot read {path}: {exc.__class__.__name__}") from None


def show(data: dict, country: str, crop: str) -> str:
    countries = data["countries"]
    if country not in countries:
        hint = get_close_matches(country, countries, 1)
        raise KeyError(f"no country {country!r}" + (f"; did you mean {hint[0]!r}?" if hint else ""))
    crops = countries[country]["crops"]
    if crop not in crops:
        raise KeyError(f"{country} has no {crop!r}; it has {', '.join(sorted(crops))}")
    e = crops[crop]
    last = data["last_year"]
    lines = [f"{crop} in {country}, tonnes per hectare"]
    for year in range(max(e["first"], last - 9), last + 1):
        value = e["tonnes"][year - e["first"]]
        mark = "  at or above attainable" if (year - e["first"]) in e["capped"] else ""
        lines.append(f"  {year}  {'–' if value is None else f'{value:.2f}'}{mark}")
    now = e["tonnes"][-1]
    lines.append(
        f"attainable {e['attainable']:.2f}"
        + (f", {now / e['attainable']:.0%} reached" if now else "")
    )
    if "forecast" in e:
        mid, low, high = e["forecast"]
        lines.append(f"{last + data['horizon']}: {mid:.2f} (80% range {low:.2f} to {high:.2f})")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hasad", description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT)
    commands = parser.add_subparsers(dest="action", required=True)
    one = commands.add_parser("show", help="one country and crop")
    one.add_argument("country")
    one.add_argument("crop")
    rank = commands.add_parser("furthest", help="staples furthest from their attainable yield")
    rank.add_argument("--top", type=int, default=10)
    table = commands.add_parser("csv", help="every yield of one country as CSV")
    table.add_argument("country")
    args = parser.parse_args(argv)
    data = load(args.data)
    if args.action == "csv":
        item = data["countries"].get(args.country)
        if item is None:
            print(f"hasad: no country {args.country!r}", file=sys.stderr)
            return 1
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(["crop", "year", "tonnes_per_ha", "attainable", "at_or_above_attainable"])
        for crop, e in sorted(item["crops"].items()):
            for i, value in enumerate(e["tonnes"]):
                if value is not None:
                    writer.writerow(
                        [crop, e["first"] + i, value, e["attainable"], i in e["capped"]]
                    )
        return 0
    if args.action == "furthest":
        for r in data["furthest"][: max(args.top, 1)]:
            print(f"{r['reached']:>5.0%}  {r['country']}, {r['crop']}")
        return 0
    try:
        print(show(data, args.country, args.crop.lower()))
    except KeyError as exc:
        print(f"hasad: {exc.args[0]}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
