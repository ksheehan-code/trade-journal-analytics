"""Render a trade journal into a Markdown performance report."""

from __future__ import annotations

from .journal import Summary, TradeJournal


def _money(x: float) -> str:
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def _pf(x: float) -> str:
    return "inf" if x == float("inf") else f"{x:.2f}x"


def _summary_rows(label: str, s: Summary) -> str:
    return (
        f"| {label} | {s.trades} | {_money(s.net_pl)} | {s.win_rate:.0%} | "
        f"{_money(s.gross_profit)} | {_money(-s.gross_loss)} | {_pf(s.profit_factor)} | "
        f"{_money(s.average_win)} | {_money(-s.average_loss)} |"
    )


def render(journal: TradeJournal, title: str = "Trade Journal - Performance Report") -> str:
    s = journal.summary()
    years = journal.by_year()

    lines: list[str] = []
    lines.append(f"# {title}\n")
    lines.append(
        "Realized, pretax results from a single personal account. "
        "Every figure below is computed from `data/trades.csv` by `tradejournal`; "
        "nothing is hand-entered.\n"
    )

    lines.append("## Headline\n")
    lines.append(f"- **Net realized P/L:** {_money(s.net_pl)}")
    lines.append(f"- **Positions:** {s.trades}")
    lines.append(f"- **Win rate:** {s.win_rate:.0%}")
    lines.append(f"- **Profit factor:** {_pf(s.profit_factor)}")
    lines.append(f"- **Expectancy / trade:** {_money(s.expectancy)}")
    lines.append(f"- **Payoff ratio (avg win / avg loss):** {_pf(s.payoff_ratio)}")
    lines.append(f"- **Max drawdown:** {_money(-s.max_drawdown)}")
    lines.append(f"- **Best / worst single trade:** {_money(s.largest_win)} / {_money(-s.largest_loss)}\n")

    lines.append("## Performance by year\n")
    header = (
        "| Period | Trades | Net P/L | Win rate | Gross profit | Gross loss | "
        "Profit factor | Avg win | Avg loss |"
    )
    sep = "|" + "---|" * 9
    lines.append(header)
    lines.append(sep)
    for year in sorted(years):
        lines.append(_summary_rows(str(year), years[year]))
    lines.append(_summary_rows("**Combined**", s))
    lines.append("")

    lines.append("## Trade log\n")
    lines.append("| Close | Asset | Market | Dir | Net P/L | Thesis | Outcome |")
    lines.append("|---|---|---|---|---|---|---|")
    for _, row in journal.trades.iterrows():
        lines.append(
            f"| {row['date_close']:%Y-%m-%d} | {row['asset']} | {row.get('market','')} | "
            f"{row.get('direction','')} | {_money(row['net_pl'])} | "
            f"{row.get('thesis','')} | {row.get('outcome','')} |"
        )
    lines.append("")

    lines.append("## Method & scope\n")
    lines.append(
        "Discretionary approach driven by technical structure and macro context; "
        "not systematic or backtested. The sample is small by design and fully disclosed: "
        "each position carried a written thesis going in and a graded outcome coming out. "
        "Past results do not indicate future returns. This is a personal record, not "
        "investment advice.\n"
    )
    return "\n".join(lines)
