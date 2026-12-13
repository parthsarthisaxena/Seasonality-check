# Walk-Forward Seasonality Backtest

A walk-forward, daily-bar backtest and permutation-test framework for evaluating calendar-month seasonality across five macro and equity index markets (`XAUUSD`, `NIFTY50`, `WTI`, `NASDAQ`, `BANKNIFTY`).

### Key Findings (2009–2026, Causal ATR)
* **Raw Portfolio:** `+79.2R` across 276 trades (`+0.29R` avg, Profit Factor `1.60`, MaxDD `-10.1R`).
* **Drift vs. Alpha:** Beats 500 drift-preserving, month-shuffled surrogates (`+31.0R` drift baseline) by **`+48.2R`** (`p = 0.048`, 95th percentile). Roughly 39% of gross return comes from secular drift.
* **No Post-2019 Decay:** Excess return over drift strengthened from `+0.12R/trade` (2009–2018) to `+0.22R/trade` (2019–2026).
* **Filters Hurt Expectancy:** The 5-day breakout filter cuts high-sample returns (`XAUUSD` and `NASDAQ`), making `RAW` the preferred baseline.

---

## Strategy Overview

Each month, the model checks the strictly preceding $L$ years of that same calendar month. If the historical directional win rate is $\ge 65\%$ (and mean return confirms direction on `v3`), it enters at the first trading day's open with a stop-loss set to $2.0 \times \text{ATR}_{14}$ from the **prior session's close** (strictly causal).

| Asset | Ticker | Rule | Lookback | Exit | Cost |
| :--- | :--- | :---: | :---: | :--- | :---: |
| **XAUUSD** | `GC=F` | `v3` | 10Y | Month-end close | 0.54 pts |
| **NIFTY50** | `^NSEI` | `v3` | 10Y | Month-end close | 10.0 pts |
| **WTI** | `CL=F` | `v1` | 8Y | 15 trading days | 0.08 pts |
| **NASDAQ** | `^NDX` | `v3` | 10Y | Month-end close | 6.0 pts |
| **BANKNIFTY** | `^NSEBANK` | `v3` | 10Y | Month-end close | 25.0 pts |

---

## Backtest Results

Returns are reported in **$R$-multiples** (net PnL divided by initial $2 \times \text{ATR}$ stop distance) to normalize risk across assets with different volatility profiles.

| Asset | Variant | Trades | Win Rate | Avg R | Total R | PF | MaxDD |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **XAUUSD** | `RAW` / `FLT` | 81 / 50 | 44.4% / 42.0% | +0.27 / +0.25 | **+21.8** / +12.5 | 1.52 / 1.48 | -11.2R / -5.7R |
| **NIFTY50** | `RAW` / `FLT` | 23 / 15 | 56.5% / 66.7% | +0.52 / +0.66 | **+12.0** / +9.9 | 2.18 / 3.59 | -2.4R / -1.0R |
| **WTI** | `RAW` / `FLT` | 50 / 30 | 54.0% / 53.3% | +0.19 / +0.19 | **+9.5** / +5.7 | 1.51 / 1.49 | -4.5R / -3.2R |
| **NASDAQ** | `RAW` / `FLT` | 84 / 63 | 50.0% / 47.6% | +0.25 / +0.10 | **+21.4** / +6.5 | 1.50 / 1.21 | -5.6R / -10.1R |
| **BANKNIFTY** | `RAW` / `FLT` | 38 / 21 | 50.0% / 71.4% | +0.38 / +0.94 | **+14.4** / +19.8 | 1.79 / 4.73 | -6.8R / -1.2R |
| **PORTFOLIO** | **`RAW`** | **276** | **49.6%** | **+0.29** | **+79.2** | **1.60** | **-10.1R** |
| **PORTFOLIO** | **`FLT`** | **179** | **51.4%** | **+0.30** | **+54.4** | **1.70** | **-8.4R** |

---

## Surrogate Validation (Drift vs. Alpha)

To test whether the strategy beats pure upward drift, `seasonality_surrogate_test.py` shuffles calendar-month blocks **only among months with the same number of trading days**. This destroys calendar-month timing while preserving overall drift, volatility, fat tails, and intra-month structure.

### Full Sample (`RAW`, $N = 500$ Surrogates)

| Asset | Real R | Drift Baseline | Excess R | Drift Share | Percentile | `p`-value |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **XAUUSD** | +21.8 | +7.8 | **+14.0** | 35.8% | 85th | 0.156 |
| **NIFTY50** | +12.0 | +3.2 | **+8.8** | 26.7% | 82nd | 0.180 |
| **WTI** | +9.5 | +0.5 | **+9.0** | 5.3% | 81st | 0.196 |
| **NASDAQ** | +21.4 | +11.9 | **+9.5** | 55.6% | 76th | 0.246 |
| **BANKNIFTY** | +14.4 | +7.6 | **+6.8** | 52.8% | 75th | 0.248 |
| **PORTFOLIO** | **+79.2** | **+31.0** | **+48.2** | **39.1%** | **95th** | **0.048** |

### Split-Half Stability (`RAW`, $N = 500$ Surrogates)

| Window | Trades | Real R | Drift Baseline | Excess R | Excess / Trade | `p`-value |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Pre-2019** (`2009–2018`) | 135 | +27.5 | +11.1 | **+16.4** | +0.12R | 0.186 |
| **Post-2019** (`2019–2026`) | 141 | +51.6 | +19.9 | **+31.7** | +0.22R | 0.070 |

---

## Known Limitations

* **Correlated Shuffling:** `NIFTY50` and `BANKNIFTY` are shuffled independently, which slightly understates portfolio null variance and makes `p = 0.048` modestly optimistic.
* **Daily MTM & Sharpe:** Capital compounding is currently sequential by `exit_date`, which masks overlapping monthly positions. Daily mark-to-market accounting and annualized Sharpe are planned next.
* **Futures Rolls & Costs:** `GC=F` and `CL=F` are stitched `yfinance` series without roll-yield adjustment, and transaction costs are modeled as fixed points rather than basis points.

---

## Quick Start

```bash
pip install numpy pandas matplotlib yfinance

# Run walk-forward backtest and save equity chart
python seasonality_backtest.py

# Run 500-iteration surrogate test (full sample)
python seasonality_surrogate_test.py --assets XAUUSD,NIFTY50,WTI,NASDAQ,BANKNIFTY --n 500

# Run split-half stability checks
python seasonality_surrogate_test.py --assets XAUUSD,NIFTY50,WTI,NASDAQ,BANKNIFTY --n 500 --until 2018-12-31
python seasonality_surrogate_test.py --assets XAUUSD,NIFTY50,WTI,NASDAQ,BANKNIFTY --n 500 --since 2019-01-01
```

---

*For quantitative research and educational purposes only. Historical performance does not guarantee future results.*