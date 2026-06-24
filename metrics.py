"""Load a trade log and summarize it, overall and broken out by year."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from . import metrics

REQUIRED_COLUMNS = {"date_close", "asset", "net_pl"}


@dataclass
class Summary:
    """A flat bag of headline numbers for a set of trades."""

    trades: int
    net_pl: float
    win_rate: float
    profit_factor: float
    expectancy: float
    gross_profit: float
    gross_loss: float
    average_win: float
    average_loss: float
    payoff_ratio: float
    largest_win: float
    largest_loss: float
    max_drawdown: float
    extras: dict = field(default_factory=dict)

    @classmethod
    def from_pnls(cls, pnls) -> "Summary":
        pnls = list(pnls)
        return cls(
            trades=len(pnls),
            net_pl=metrics.net_pl(pnls),
            win_rate=metrics.win_rate(pnls),
            profit_factor=metrics.profit_factor(pnls),
            expectancy=metrics.expectancy(pnls),
            gross_profit=metrics.gross_profit(pnls),
            gross_loss=metrics.gross_loss(pnls),
            average_win=metrics.average_win(pnls),
            average_loss=metrics.average_loss(pnls),
            payoff_ratio=metrics.payoff_ratio(pnls),
            largest_win=metrics.largest_win(pnls),
            largest_loss=metrics.largest_loss(pnls),
            max_drawdown=metrics.max_drawdown(pnls),
        )


class TradeJournal:
    """A documented book of closed positions.

    Trades are sorted by close date so the equity curve and drawdown reflect the
    real sequence in which capital was at risk.
    """

    def __init__(self, trades: pd.DataFrame):
        missing = REQUIRED_COLUMNS - set(trades.columns)
        if missing:
            raise ValueError(f"trade log missing required columns: {sorted(missing)}")
        df = trades.copy()
        df["date_close"] = pd.to_datetime(df["date_close"])
        if "date_open" in df.columns:
            df["date_open"] = pd.to_datetime(df["date_open"])
        df["net_pl"] = pd.to_numeric(df["net_pl"])
        self.trades = df.sort_values("date_close").reset_index(drop=True)

    # -- constructors -----------------------------------------------------
    @classmethod
    def from_csv(cls, path: str | Path) -> "TradeJournal":
        return cls(pd.read_csv(path))

    # -- derived views ----------------------------------------------------
    @property
    def pnls(self) -> list[float]:
        return self.trades["net_pl"].tolist()

    def summary(self) -> Summary:
        return Summary.from_pnls(self.pnls)

    def by_year(self) -> dict[int, Summary]:
        out: dict[int, Summary] = {}
        for year, group in self.trades.groupby(self.trades["date_close"].dt.year):
            out[int(year)] = Summary.from_pnls(group["net_pl"].tolist())
        return out

    def equity_curve(self, starting_equity: float = 0.0) -> pd.Series:
        curve = metrics.equity_curve(self.pnls, starting_equity)
        return pd.Series(curve, index=self.trades["date_close"], name="equity")
