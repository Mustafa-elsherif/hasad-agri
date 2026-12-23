"""Draw the README chart from docs/results.json."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DOCS = Path(__file__).resolve().parent.parent / "docs"


def main() -> None:
    crops = json.loads((DOCS / "results.json").read_text())["test"]["by_crop"]
    names = sorted(crops, key=lambda c: crops[c]["no_change_pct_error"])
    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
    for i, crop in enumerate(names):
        a, b = crops[crop]["no_change_pct_error"], crops[crop]["model_pct_error"]
        ax.plot([a, b], [i, i], color="#c9c0a0", linewidth=2)
        ax.plot(a, i, "o", color="#b9ac77", markersize=7)
        ax.plot(b, i, "o", color="#3f7a3a" if b < a else "#c2662d", markersize=7)
    ax.set_yticks(range(len(names)), names)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_title(
        "Average error five years ahead: no change (pale) and the model (green better, "
        "orange worse)",
        loc="left",
        fontsize=9,
    )
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.savefig(DOCS / "by_crop.png", dpi=160, facecolor="white")


if __name__ == "__main__":
    main()
