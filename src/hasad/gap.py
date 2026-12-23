"""How long until a series reaches a share of its attainable yield, at its recent pace."""

from __future__ import annotations

import math


def years_to_reach(now: float, attainable: float, trend_per_year: float, share: float = 0.8):
    """Years until ``now`` grows to ``share`` of ``attainable`` at a constant log trend.

    ``0`` when already there, ``None`` when the trend is flat or falling.
    """
    goal = share * attainable
    if now >= goal:
        return 0
    if trend_per_year <= 0:
        return None
    return math.ceil(math.log(goal / now) / trend_per_year)
