#!/usr/bin/env python3
"""
Is the seasonality result better than what the SAME code earns on data with the same drift but NO seasonality?
==============================================================================================================
Method (works on any daily-bar monthly-seasonality backtest):
  1. Cut each asset's history into calendar-month blocks (every block keeps its own daily gaps, ranges and path).
  2. Shuffle the blocks among slots that have the SAME number of trading days, so month-of-year no longer says anything
     about returns, while the asset keeps its overall drift, volatility, fat tails and month-internal structure.
  3. Re-run your strategy on each shuffled history (hundreds of times) -> the distribution of results you would see if
     seasonality were pure luck.  Compare your real result with it.

  python seasonality_surrogate_test.py --module seasonality_backtest --n 200
  (needs seasonality_backtest.py next to this file; uses your ASSETS, backtest_asset and fetch_daily unchanged)

Read it as: 'percentile of real result' near 50% or p > 0.1  => the result is what drift alone produces;
            p < 0.01 across assets, and similar for the portfolio  => something beyond drift (still check costs, rolls).
"""
import argparse
import importlib
import numpy as np
import pandas as pd


def blocks_of(df):
    key = df.index.year * 100 + df.index.month
    out = []
    for _, g in df.groupby(key, sort=True):
        out.append(g)
    return out


def to_parts(raw):
    """Relative daily pieces: gap vs previous close, body (close/open), up (high/open), dn (low/open)."""
    pc = raw["close"].shift(1)
    gap = (raw["open"] / pc).fillna(1.0).values
    body = (raw["close"] / raw["open"]).values
    up = (raw["high"] / raw["open"]).values
    dn = (raw["low"] / raw["open"]).values
    return gap, body, up, dn


def make_surrogate(raw, rng):
    raw = raw[["open", "high", "low", "close"]]
    gap, body, up, dn = to_parts(raw)
    key = raw.index.year * 100 + raw.index.month
    codes, starts = pd.factorize(key)
    n_blocks = len(starts)
    idx_of = [np.where(codes == b)[0] for b in range(n_blocks)]
    lens = np.array([len(i) for i in idx_of])
    perm = np.arange(n_blocks)
    for L in np.unique(lens):
        slots = np.where(lens == L)[0]
        perm[slots] = rng.permutation(slots)                      # shuffle only among equal-length months
    order = np.concatenate([idx_of[perm[b]] for b in range(n_blocks)])
    g, bd, u, d = gap[order].copy(), body[order], up[order], dn[order]
    g[0] = 1.0
    open0 = float(raw["open"].iloc[0])
    close = open0 * np.cumprod(g * bd)                         # c_t = c_{t-1} * gap_t * body_t
    open_ = np.empty_like(close)
    open_[0] = open0
    open_[1:] = close[:-1] * g[1:]
    high, low = open_ * u, open_ * d
    return pd.DataFrame({"Open": open_, "High": high, "Low": low, "Close": close}, index=raw.index)


WINDOW = {"since": None, "until": None}


def total_r(sb, name, df, cfg, flt):
    t = sb.backtest_asset(name, df, cfg, use_filter=flt)
    if len(t) and WINDOW["since"]:
        t = t[t["exit_date"] >= pd.Timestamp(WINDOW["since"])]
    if len(t) and WINDOW["until"]:
        t = t[t["exit_date"] <= pd.Timestamp(WINDOW["until"])]
    return (len(t), float(t["r_mult"].sum()) if len(t) else 0.0)


def run_test(sb, names, n, filtered, seed=0, verbose=True):
    rng = np.random.default_rng(seed)
    real, raw_store = {}, {}
    for nm in names:
        cfg = sb.ASSETS[nm]
        df = sb.fetch_daily(cfg["symbol"])
        real[nm] = total_r(sb, nm, df, cfg, filtered)
        raw_store[nm] = df[["open", "high", "low", "close"]].copy()
    real_port = sum(v[1] for v in real.values())
    original_download = sb.yf.download
    sur = {nm: [] for nm in names}
    try:
        for i in range(n):
            for nm in names:
                cfg = sb.ASSETS[nm]
                s_df = make_surrogate(raw_store[nm], rng)
                sb.yf.download = lambda *a, **k: s_df.copy()      # fetch_daily now builds indicators on the surrogate
                dfi = sb.fetch_daily(cfg["symbol"])
                sur[nm].append(total_r(sb, nm, dfi, cfg, filtered)[1])
            if verbose and (i + 1) % 25 == 0:
                print(f"  {i + 1}/{n} surrogate histories done", flush=True)
    finally:
        sb.yf.download = original_download
    rows = []
    for nm in names + ["PORTFOLIO"]:
        s = np.array(sur[nm]) if nm != "PORTFOLIO" else np.sum([sur[k] for k in names], axis=0)
        r = real[nm][1] if nm != "PORTFOLIO" else real_port
        rows.append(dict(asset=nm, trades=real[nm][0] if nm != "PORTFOLIO" else sum(v[0] for v in real.values()),
                         real_R=round(r, 1), surrogate_mean=round(s.mean(), 1), surrogate_5pct=round(np.percentile(s, 5), 1),
                         surrogate_95pct=round(np.percentile(s, 95), 1), pctile_of_real=round(100 * (s < r).mean()),
                         p_one_sided=round((np.sum(s >= r) + 1) / (len(s) + 1), 3)))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default="seasonality_backtest")
    ap.add_argument("--assets", default="XAUUSD,NIFTY50,WTI")
    ap.add_argument("--n", type=int, default=200, help="surrogate histories per asset")
    ap.add_argument("--filtered", action="store_true", help="test the FILTERED variant instead of RAW")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--since", help="count only trades exiting on/after this date (e.g. 2019-01-01)")
    ap.add_argument("--until", help="count only trades exiting on/before this date (e.g. 2025-12-31)")
    a = ap.parse_args()
    WINDOW["since"], WINDOW["until"] = a.since, a.until
    sb = importlib.import_module(a.module)
    names = [x.strip() for x in a.assets.split(",")]
    print(f"Real data + {a.n} month-shuffled histories per asset; variant: {'FILTERED' if a.filtered else 'RAW'}"
          + (f"; trades exiting {a.since or 'start'} to {a.until or 'end'}" if (a.since or a.until) else ""))
    t = run_test(sb, names, a.n, a.filtered, a.seed)
    pd.set_option("display.width", 200)
    print("\n" + t.to_string(index=False))
    print("\nR = sum of trade R-multiples. 'surrogate' = same code on drift-preserving, seasonality-free histories.\n"
          "p_one_sided = share of surrogates doing at least as well as the real result (smaller = harder to explain by drift/luck).")


if __name__ == "__main__":
    main()
