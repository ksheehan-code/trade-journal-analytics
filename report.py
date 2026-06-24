"""Pure functions for trade-performance metrics.

Every function takes an iterable of realized per-trade P/L values (floats, in the
account currency) and returns a single number. Keeping these dependency-free and
side-effect-free makes them trivial to unit-test and to reason about: the numbers
on a published track record should be reproducible from first principles, not
pulled from a black box.

Conventions
-----------
- A "win" is a strictly positive P/L; a "loss" is strictly negative. Scratch
  trades (exactly 0) count toward the trade total but toward neither bucket.
- `gross_loss` is returned as a positive magnitude, matching the standard
  definition ``profit_factor = gross_profit / gross_loss``.
"""

from __future__ import annotations

from math import inf
from typing import Iterable, Sequence


def _as_list(pnls: Iterable[float]) -> list[float]:
    return [float(x) for x in pnls]


def wins(pnls: Iterable[float]) -> list[float]:
    """Return the strictly-positive P/L values."""
    return [x for x in _as_list(pnls) if x > 0]


def losses(pnls: Iterable[float]) -> list[float]:
    """Return the strictly-negative P/L values."""
    return [x for x in _as_list(pnls) if x < 0]


def net_pl(pnls: Iterable[float]) -> float:
    """Total realized P/L across all trades."""
    return sum(_as_list(pnls))


def gross_profit(pnls: Iterable[float]) -> float:
    """Sum of winning trades."""
    return sum(wins(pnls))


def gross_loss(pnls: Iterable[float]) -> float:
    """Sum of losing trades, returned as a positive magnitude."""
    return -sum(losses(pnls))


def win_rate(pnls: Iterable[float]) -> float:
    """Fraction of trades that were winners, in [0, 1]."""
    p = _as_list(pnls)
    if not p:
        return 0.0
    return len(wins(p)) / len(p)


def profit_factor(pnls: Iterable[float]) -> float:
    """Gross profit divided by gross loss.

    Returns ``inf`` when there are winners but no losers, and ``0.0`` when there
    are neither (an empty or all-scratch book).
    """
    gl = gross_loss(pnls)
    if gl == 0:
        return inf if gross_profit(pnls) > 0 else 0.0
    return gross_profit(pnls) / gl


def expectancy(pnls: Iterable[float]) -> float:
    """Average realized P/L per trade (net P/L / number of trades)."""
    p = _as_list(pnls)
    if not p:
        return 0.0
    return net_pl(p) / len(p)


def average_win(pnls: Iterable[float]) -> float:
    w = wins(pnls)
    return sum(w) / len(w) if w else 0.0


def average_loss(pnls: Iterable[float]) -> float:
    """Average losing trade, returned as a positive magnitude."""
    losing = losses(pnls)
    return -sum(losing) / len(losing) if losing else 0.0


def payoff_ratio(pnls: Iterable[float]) -> float:
    """Average win divided by average loss (a.k.a. win/loss ratio).

    This is the asymmetry that lets a 50% hit rate stay profitable.
    """
    al = average_loss(pnls)
    if al == 0:
        return inf if average_win(pnls) > 0 else 0.0
    return average_win(pnls) / al


def largest_win(pnls: Iterable[float]) -> float:
    w = wins(pnls)
    return max(w) if w else 0.0


def largest_loss(pnls: Iterable[float]) -> float:
    """Worst single trade, returned as a positive magnitude."""
    losing = losses(pnls)
    return -min(losing) if losing else 0.0


def equity_curve(pnls: Sequence[float], starting_equity: float = 0.0) -> list[float]:
    """Running cumulative equity after each trade, in input order."""
    curve: list[float] = []
    running = starting_equity
    for x in _as_list(pnls):
        running += x
        curve.append(running)
    return curve


def max_drawdown(pnls: Sequence[float]) -> float:
    """Largest peak-to-trough drop in the cumulative equity curve.

    Returned as a positive magnitude in currency units. Computed in trade order.
    """
    curve = equity_curve(pnls)
    if not curve:
        return 0.0
    peak = curve[0]
    worst = 0.0
    for value in curve:
        peak = max(peak, value)
        worst = max(worst, peak - value)
    return worst
