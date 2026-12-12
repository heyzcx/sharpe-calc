#!/usr/bin/env python3
"""Sharpe / Sortino ratio calculator for a series of periodic returns.

Reads returns from a CSV column (or stdin, one value per line) and reports
mean, volatility, annualized Sharpe and Sortino ratios, win rate, and the
best/worst period. Values may be decimals (0.012) or percents (1.2%);
a trailing % sign is stripped and the value divided by 100.

Zero dependencies, Python 3.8+.
"""
import argparse
import csv
import math
import statistics
import sys


def parse_value(raw):
    s = raw.strip()
    if not s:
        return None
    if s.endswith("%"):
        return float(s[:-1]) / 100.0
    return float(s)


def read_returns(path, column):
    values = []
    if path == "-":
        for line in sys.stdin:
            v = parse_value(line)
            if v is not None:
                values.append(v)
        return values
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    if not rows:
        return values
    idx = 0
    start = 0
    header = [c.strip() for c in rows[0]]
    if column is not None:
        if column in header:
            idx = header.index(column)
            start = 1
        else:
            try:
                idx = int(column)
            except ValueError:
                raise SystemExit(f"column {column!r} not found in header {header}")
    else:
        # No column given: if the first row is not numeric, treat as header
        # and use the last column (commonly the return column).
        try:
            parse_value(rows[0][-1])
        except (ValueError, IndexError):
            start = 1
        idx = len(rows[0]) - 1
    for row in rows[start:]:
        if idx >= len(row):
            continue
        try:
            v = parse_value(row[idx])
        except ValueError:
            continue
        if v is not None:
            values.append(v)
    return values


def compute(returns, periods_per_year, risk_free):
    n = len(returns)
    if n < 2:
        raise SystemExit("need at least 2 return values")
    rf_period = risk_free / periods_per_year
    excess = [r - rf_period for r in returns]
    mean = statistics.fmean(returns)
    stdev = statistics.stdev(returns)
    downside = [min(0.0, e) for e in excess]
    downside_dev = math.sqrt(sum(d * d for d in downside) / n)
    ann = math.sqrt(periods_per_year)
    sharpe = (statistics.fmean(excess) / stdev * ann) if stdev else float("nan")
    sortino = (
        statistics.fmean(excess) / downside_dev * ann
        if downside_dev
        else float("inf")
    )
    wins = sum(1 for r in returns if r > 0)
    total = math.prod(1.0 + r for r in returns) - 1.0
    return {
        "periods": n,
        "mean_period": mean,
        "volatility_period": stdev,
        "volatility_annual": stdev * ann,
        "sharpe_annual": sharpe,
        "sortino_annual": sortino,
        "win_rate": wins / n,
        "best": max(returns),
        "worst": min(returns),
        "total_return": total,
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("csv", help="CSV file of returns, or - for stdin (one per line)")
    p.add_argument("-c", "--column", help="column name or 0-based index (default: last)")
    p.add_argument(
        "-p", "--periods", type=int, default=252,
        help="periods per year for annualizing (252 daily, 52 weekly, 12 monthly)",
    )
    p.add_argument(
        "-r", "--risk-free", type=float, default=0.0,
        help="annual risk-free rate as decimal, e.g. 0.04",
    )
    args = p.parse_args(argv)
    returns = read_returns(args.csv, args.column)
    s = compute(returns, args.periods, args.risk_free)
    print(f"periods:           {s['periods']}")
    print(f"mean / period:     {s['mean_period']:+.4%}")
    print(f"volatility (ann):  {s['volatility_annual']:.2%}")
    print(f"Sharpe (ann):      {s['sharpe_annual']:.3f}")
    print(f"Sortino (ann):     {s['sortino_annual']:.3f}")
    print(f"win rate:          {s['win_rate']:.1%}")
    print(f"best / worst:      {s['best']:+.2%} / {s['worst']:+.2%}")
    print(f"total return:      {s['total_return']:+.2%}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
