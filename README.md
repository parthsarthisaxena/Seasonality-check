# Walk-Forward Calendar-Month Seasonality: Empirical Evaluation & Drift-Preserving Surrogate Validation

## Abstract

This research note evaluates a walk-forward, daily-bar calendar-month seasonality strategy across five liquid macro and equity index instruments (`XAUUSD`, `NIFTY50`, `WTI`, `NASDAQ`, `BANKNIFTY`) over 2009–2026. To separate genuine calendar-month alpha from secular asset drift, we construct a non-parametric null distribution using $N = 500$ calendar-month block-permuted surrogate histories per asset.

Under strictly causal execution (prior-bar $\text{ATR}_{14}$ stop sizing), the unconditioned (`RAW`) 5-asset portfolio generates $+79.2R$ across $276$ trades ($\bar{R} = +0.29$, $\text{PF} = 1.60$, $\text{MaxDD} = -10.1R$). Against drift-preserving surrogates (mean $+31.0R$), the portfolio delivers $+48.2R$ in excess return ($p = 0.048$, 95th percentile). Approximately $39.1\%$ of gross performance is attributable to secular drift rather than calendar-month timing. Split-half evaluation indicates no post-2019 alpha decay, though cross-asset correlation and unmodeled concurrent exposure warrant conservative sizing.

---

## 1. Universe & Rule Specification

Daily OHLC data is sourced via `yfinance` starting `2000-01-01`. Two walk-forward rule sets are evaluated:

| Asset | Ticker | Mode | Lookback ($L$) | Mean-Return Gate | Exit Horizon | Cost Assumption |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **XAUUSD** | `GC=F` | `v3` | 10Y | Required | Month-end close | $0.54$ pts |
| **NIFTY50** | `^NSEI` | `v3` | 10Y | Required | Month-end close | $10.0$ pts |
| **WTI** | `CL=F` | `v1` | 8Y | Not required | 15 trading days | $0.08$ pts |
| **NASDAQ** | `^NDX` | `v3` | 10Y | Required | Month-end close | $6.0$ pts |
| **BANKNIFTY** | `^NSEBANK` | `v3` | 10Y | Required | Month-end close | $25.0$ pts |

---

## 2. Signal & Execution Methodology

### 2.1 Walk-Forward Signal Construction
For each calendar year $y$ and month $m \in \{1, \dots, 12\}$, let $r_{k, m}$ denote the open-to-close return of month $m$ in year $k$:

$$r_{k, m} = \frac{C_{k, m}^{\text{last}} - O_{k, m}^{\text{first}}}{O_{k, m}^{\text{first}}}$$

Using only the strictly preceding $L$ realizations $\mathcal{H}_{y, m} = \{r_{y-L, m}, \dots, r_{y-1, m}\}$, we compute the empirical directional win rates $p^+_{y, m} = \frac{1}{L}\sum \mathbb{I}(r_{k,m} > 0)$, $p^-_{y, m} = \frac{1}{L}\sum \mathbb{I}(r_{k,m} < 0)$, and mean return $\bar{r}_{y, m}$. A directional signal $d_{y, m} \in \{-1, 0, +1\}$ is triggered at a threshold of $\theta = 0.65$:

$$d_{y, m} = \begin{cases} +1 & \text{if } p^+_{y, m} \ge 0.65 \text{ and } (\neg \text{gate} \lor \bar{r}_{y, m} > 0) \\ -1 & \text{if } p^-_{y, m} \ge 0.65 \text{ and } (\neg \text{gate} \lor \bar{r}_{y, m} < 0) \\ 0 & \text{otherwise} \end{cases}$$

### 2.2 Causal Position Sizing & Risk Normalization
* **RAW Execution:** Entry occurs at the open of the first trading day of month $m$ ($t_0$). Stop-loss distance is anchored strictly to the prior session's closed 14-day Average True Range:
  $$\Delta_{\text{SL}} = 2.0 \times \text{ATR}_{14, t_0 - 1}, \quad P_{\text{SL}} = P_{\text{entry}} - d_{y, m} \cdot \Delta_{\text{SL}}$$
* **FILTERED Execution:** `v3` requires a 5-day high/low close breakout within the first 7 trading days (entering on the next bar's open); `v1` requires prior 5-day directional move $\le 1.5 \times \text{ATR}_{14}$ and $\text{ADX}_{14} \ge 18.0$.
* **Return Normalization:** Each trade's net PnL is normalized by initial stop risk to yield its $R$-multiple:
  $$R_i = \frac{d_i (P_{\text{exit}, i} - P_{\text{entry}, i}) - c_i}{\Delta_{\text{SL}, i}}$$

---

## 3. Empirical Results (2009–2026)

### 3.1 Trade-Level Performance (Causal ATR)

| Asset | Variant | Span | $n$ | Win Rate | Mean $R$ | Total $R$ | Profit Factor | Max DD ($R$) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **XAUUSD** | `v3 RAW` | 2010–2026 | 81 | 44.4% | $+0.27$ | **$+21.8$** | 1.52 | $-11.2R$ |
| **XAUUSD** | `v3 FLT` | 2010–2026 | 50 | 42.0% | $+0.25$ | $+12.5$ | 1.48 | $-5.7R$ |
| **NIFTY50** | `v3 RAW` | 2017–2026 | 23 | 56.5% | $+0.52$ | **$+12.0$** | 2.18 | $-2.4R$ |
| **NIFTY50** | `v3 FLT` | 2017–2026 | 15 | 66.7% | $+0.66$ | $+9.9$ | 3.59 | $-1.0R$ |
| **WTI** | `v1 RAW` | 2009–2026 | 50 | 54.0% | $+0.19$ | **$+9.5$** | 1.51 | $-4.5R$ |
| **WTI** | `v1 FLT` | 2009–2026 | 30 | 53.3% | $+0.19$ | $+5.7$ | 1.49 | $-3.2R$ |
| **NASDAQ** | `v3 RAW` | 2010–2026 | 84 | 50.0% | $+0.25$ | **$+21.4$** | 1.50 | $-5.6R$ |
| **NASDAQ** | `v3 FLT` | 2010–2026 | 63 | 47.6% | $+0.10$ | $+6.5$ | 1.21 | $-10.1R$ |
| **BANKNIFTY** | `v3 RAW` | 2018–2026 | 38 | 50.0% | $+0.38$ | **$+14.4$** | 1.79 | $-6.8R$ |
| **BANKNIFTY** | `v3 FLT` | 2018–2026 | 21 | 71.4% | $+0.94$ | $+19.8$ | 4.73 | $-1.2R$ |
| **PORTFOLIO** | **`RAW`** | **2009–2026** | **276** | **49.6%** | **$+0.29$** | **$+79.2$** | **1.60** | **$-10.1R$** |
| **PORTFOLIO** | **`FLT`** | **2009–2026** | **179** | **51.4%** | **$+0.30$** | **$+54.4$** | **1.70** | **$-8.4R$** |

* **Filter Assessment:** The `v3` 5-day breakout filter degrades portfolio expectancy on high-sample assets (`XAUUSD` $-9.3R$, `NASDAQ` $-14.9R$ with MaxDD nearly doubling to $-10.1R$). Apparent filter gains on `NIFTY50` ($n=15$) and `BANKNIFTY` ($n=21$) reflect small-sample bull-regime overlap and are not retained as the primary specification.
* **Annualized Sharpe & Portfolio Metrics:** The current simulation engine (`simulate_capital`) aggregates trade-level $R$-multiples sequentially by `exit_date` rather than marking open positions to market daily. Consequently, **annualized Sharpe ($\text{SR} = \frac{\mu_d}{\sigma_d}\sqrt{252}$), Sortino, and daily-marked volatility are intentionally omitted** until daily mark-to-market (MTM) portfolio accounting and volatility targeting are implemented.

---

## 4. Statistical Validation: Drift-Preserving Surrogate Test

### 4.1 Null Hypothesis ($H_0$)
A rolling win-rate rule on upward-drifting assets naturally acts as a long-bias filter. To test whether calendar-month timing adds alpha beyond secular drift, `seasonality_surrogate_test.py` tests:

$$H_0: \text{Observed Total } R \text{ is indistinguishable from the same strategy applied to drift-preserving, seasonality-free histories.}$$

Each asset's daily series is decomposed into relative price increments (overnight gap $O_t / C_{t-1}$, body $C_t / O_t$, upper/lower wicks $H_t / O_t, L_t / O_t$), partitioned into calendar-month blocks, and randomly permuted **exclusively among months with identical trading-day counts**. This destroys calendar-month alignment while preserving total drift, volatility clustering, fat tails, and intra-month path structure.

### 4.2 Full-Sample Surrogate Results (`RAW`, $N = 500$)

| Asset | $n$ | Real $R$ | Surrogate Mean (Drift) | Excess $R$ | Drift Share | 5th–95th Pct | Pctile | $p_{\text{one-sided}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **XAUUSD** | 81 | $+21.8$ | $+7.8$ | $+14.0$ | 35.8% | $-12.6$ to $+30.4$ | 85th | 0.156 |
| **NIFTY50** | 23 | $+12.0$ | $+3.2$ | $+8.8$ | 26.7% | $-12.8$ to $+25.3$ | 82nd | 0.180 |
| **WTI** | 50 | $+9.5$ | $+0.5$ | $+9.0$ | 5.3% | $-16.0$ to $+17.8$ | 81st | 0.196 |
| **NASDAQ** | 84 | $+21.4$ | $+11.9$ | $+9.5$ | 55.6% | $-8.7$ to $+36.3$ | 76th | 0.246 |
| **BANKNIFTY** | 38 | $+14.4$ | $+7.6$ | $+6.8$ | 52.8% | $-8.4$ to $+28.6$ | 75th | 0.248 |
| **PORTFOLIO** | **276** | **$+79.2$** | **$+31.0$** | **$+48.2$** | **39.1%** | **$-12.0$ to $+76.3$** | **95th** | **0.048** |

### 4.3 Split-Half Regime Stability (`RAW`, $N = 500$)

| Evaluation Window | $n$ | Real $R$ | Surrogate Mean | Excess $R$ | Excess $R$ / Trade | $p_{\text{one-sided}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Pre-2019** (`--until 2018-12-31`) | 135 | $+27.5$ | $+11.1$ | $+16.4$ | $+0.12R$ | 0.186 |
| **Post-2019** (`--since 2019-01-01`) | 141 | $+51.6$ | $+19.9$ | $+31.7$ | $+0.22R$ | 0.070 |

---

## 5. Risk, Execution & Methodological Caveats

1. **Cross-Asset Correlation in Surrogate Shuffling:** `seasonality_surrogate_test.py` currently permutes each asset's month blocks independently. Because `NIFTY50` and `BANKNIFTY` share high return correlation, independent shuffling understates the variance of the portfolio null distribution, making the reported $p = 0.048$ slightly optimistic. Coupled block-shuffling (or dropping `BANKNIFTY`, which contributes only $+0.09R$/trade excess post-2019) is required for a strict portfolio $p$-value.
2. **Concurrent Exposure & Sizing:** Sequential compounding by `exit_date` masks simultaneous monthly overlap. When 3–5 signals trigger in the same month, realized portfolio risk scales accordingly. Production deployment should replace fixed-fraction risk with daily MTM **volatility targeting** (e.g., 10% annualized portfolio volatility).
3. **Futures Roll Yield & Continuous Series:** `GC=F` and `CL=F` are front-month stitched series from `yfinance` and do not adjust for roll yield (contango/backwardation), which can materially impact multi-week holds in energy futures.
4. **Fixed-Point Transaction Costs:** Flat point deductions (`cost_pts`) do not scale with nominal price levels across 2009–2026. Migrating to percentage/basis-point (bps) slippage is recommended for multi-decade index backtests.
5. **Parameter Heterogeneity:** `WTI` uses an 8-year lookback and 15-day exit (`v1`), whereas the remaining assets use a 10-year lookback and month-end exit (`v3`). While economically motivated by energy mean-reversion, rule heterogeneity introduces mild degrees-of-freedom risk.

---

## 6. Reproducibility

```bash
# Install dependencies
pip install numpy pandas matplotlib yfinance

# Run walk-forward backtest & generate capital curve
python seasonality_backtest.py

# Run 500-iteration drift-preserving surrogate test (full sample)
python seasonality_surrogate_test.py --assets XAUUSD,NIFTY50,WTI,NASDAQ,BANKNIFTY --n 500

# Run split-half regime stability checks
python seasonality_surrogate_test.py --assets XAUUSD,NIFTY50,WTI,NASDAQ,BANKNIFTY --n 500 --until 2018-12-31
python seasonality_surrogate_test.py --assets XAUUSD,NIFTY50,WTI,NASDAQ,BANKNIFTY --n 500 --since 2019-01-01
```

*Disclaimer: This repository is strictly for quantitative research and educational purposes. Historical backtests and permutation tests do not guarantee future performance.*