"""tradejournal - reproducible performance analytics for a documented trade log.

The headline numbers on a track record should be derivable from the raw log by
anyone, not taken on trust. This package loads a CSV of closed positions and
computes win rate, profit factor, expectancy, payoff ratio, drawdown and a
by-year breakdown, plus an equity curve and per-trade chart.
"""

from .journal import Summary, TradeJournal
from . import metrics

__version__ = "0.1.0"
__all__ = ["TradeJournal", "Summary", "metrics"]
