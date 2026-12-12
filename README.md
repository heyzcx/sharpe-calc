# sharpe-calc

Sharpe / Sortino ratio calculator for a series of periodic returns.
Reads a CSV column (decimals like `0.012` or percents like `1.2%`) and
reports mean return, annualized volatility, Sharpe and Sortino ratios,
win rate, best/worst period, and compounded total return.

Zero-dependency Python CLI — standard library only, Python 3.8+.

## Install

No install needed. Clone and run:

```bash
git clone https://github.com/heyzcx/sharpe-calc.git
cd sharpe-calc
python3 sharpe_calc.py --help
```

## Usage

```bash
# daily returns in the "ret" column, annualized over 252 trading days
python3 sharpe_calc.py returns.csv -c ret

# monthly returns, 4% annual risk-free rate
python3 sharpe_calc.py monthly.csv -p 12 -r 0.04

# pipe values in, one per line
printf '1.2%%\n-0.4%%\n0.8%%\n' | python3 sharpe_calc.py -
```

Options:

- `-c, --column` — column name or 0-based index (default: last column;
  a non-numeric first row is treated as a header)
- `-p, --periods` — periods per year for annualizing (252 daily,
  52 weekly, 12 monthly; default 252)
- `-r, --risk-free` — annual risk-free rate as a decimal, e.g. `0.04`

## Example

Input `returns.csv`:

```csv
date,ret
2026-12-07,1.2%
2026-12-08,-0.4%
2026-12-09,0.8%
2026-12-10,0.3%
2026-12-11,-0.9%
```

```text
$ python3 sharpe_calc.py returns.csv -c ret
periods:           5
mean / period:     +0.2000%
volatility (ann):  13.61%
Sharpe (ann):      3.703
Sortino (ann):     7.208
win rate:          60.0%
best / worst:      +1.20% / -0.90%
total return:      +0.99%
```

## Tests

```bash
python3 -m unittest test_sharpe_calc
```

## Notes

- Sharpe uses the sample standard deviation of excess returns;
  Sortino uses downside deviation against the per-period risk-free rate.
- Short series annualize to noisy numbers — treat the ratios as
  descriptive, not predictive.
