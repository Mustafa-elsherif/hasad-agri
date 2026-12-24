"""Check that a fresh evaluation matches the committed one within a small tolerance.

Tree models can differ slightly between library versions and processors, so the
numbers must agree closely, not bit for bit. Counts must agree exactly.

A share measured on a small group moves in steps of one forecast in that group. On
GitHub's runners, whose processors vary from run to run, the per-crop shares of
forecasts inside the range moved by up to five forecasts, so a share that sits
beside a count of forecasts may differ by up to SLACK of them.
"""

from __future__ import annotations

import json
import pathlib
import sys

TOLERANCE = 0.01  # absolute, on errors in tonnes and on shares
SLACK = 8  # forecasts, for a share measured on a group of known size


def walk(a, b, path="", tolerance=TOLERANCE):
    if isinstance(a, dict):
        if set(a) != set(b):
            yield f"{path}: keys differ"
            return
        size = a.get("forecasts")
        for k in a:
            share = isinstance(size, int) and size > 0 and k == "inside_range"
            limit = max(TOLERANCE, SLACK / size) if share else TOLERANCE
            yield from walk(a[k], b[k], f"{path}.{k}", limit)
    elif isinstance(a, list):
        if len(a) != len(b):
            yield f"{path}: lengths differ"
            return
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            yield from walk(x, y, f"{path}[{i}]", tolerance)
    elif isinstance(a, bool) or (isinstance(a, int) and isinstance(b, int)):
        if a != b:
            yield f"{path}: {a} != {b}"
    elif isinstance(a, float | int):
        if abs(a - b) > tolerance:
            yield f"{path}: {a} vs {b}"
    elif a != b:
        yield f"{path}: {a!r} != {b!r}"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: compare_results.py COMMITTED.json FRESH.json")
        return 2
    committed, fresh = (json.loads(pathlib.Path(a).read_text(encoding="utf-8")) for a in argv)
    problems = list(walk(committed, fresh))
    for p in problems:
        print(p)
    print(f"{len(problems)} differences beyond {TOLERANCE}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
