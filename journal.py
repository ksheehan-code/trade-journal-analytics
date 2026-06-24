"""Command-line interface: summarize a trade log and write a report + charts.

    python -m tradejournal data/trades.csv --outdir reports
"""

from __future__ import annotations

import argparse
from pathlib import Path

from . import report, viz
from .journal import TradeJournal


def _fmt_money(x: float) -> str:
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze a documented trade log.")
    parser.add_argument("csv", type=Path, help="Path to the trade log CSV.")
    parser.add_argument("--outdir", type=Path, default=Path("reports"), help="Where to write outputs.")
    parser.add_argument("--title", default="Trade Journal - Performance Report")
    parser.add_argument("--no-charts", action="store_true", help="Skip figure generation.")
    args = parser.parse_args(argv)

    journal = TradeJournal.from_csv(args.csv)
    s = journal.summary()

    print(f"\n  {args.title}")
    print("  " + "-" * 40)
    print(f"  Positions        {s.trades}")
    print(f"  Net realized P/L {_fmt_money(s.net_pl)}")
    print(f"  Win rate         {s.win_rate:.0%}")
    print(f"  Profit factor    {s.profit_factor:.2f}x")
    print(f"  Expectancy       {_fmt_money(s.expectancy)} / trade")
    print(f"  Payoff ratio     {s.payoff_ratio:.2f}x")
    print(f"  Max drawdown     {_fmt_money(-s.max_drawdown)}\n")

    args.outdir.mkdir(parents=True, exist_ok=True)
    report_path = args.outdir / "report.md"
    report_path.write_text(report.render(journal, args.title))
    print(f"  wrote {report_path}")

    if not args.no_charts:
        eq = viz.equity_curve(journal, args.outdir / "equity_curve.png")
        bars = viz.per_trade_pnl(journal, args.outdir / "per_trade_pnl.png")
        print(f"  wrote {eq}")
        print(f"  wrote {bars}")
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
