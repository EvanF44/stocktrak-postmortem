"""Sensitivity analysis: how much do the few worst short trades drive the results?

Shows the full sample next to versions that (a) drop the N worst trades and
(b) cap every loss at a fixed level, to see what the strategy looks like without
its tail losses. The full-sample row is the true result; the others are what-ifs.
"""
import pandas as pd
import numpy as np

g = pd.read_csv("round_trips.csv", parse_dates=["open", "close"])
sh = g[g.side == "S"].sort_values("ret")

print("Worst 3 short trades:")
print(sh.head(3)[["sym", "open", "close", "ret", "pnl"]].to_string(index=False))
print()

def stats(r, label):
    print(f"{label:<28} {len(r):>3} {np.mean(r > 0):>8.0%} {np.median(r):>+8.1%} {np.mean(r):>+8.1%}")

print(f"{'Scenario':<28} {'N':>3} {'Hit rate':>8} {'Median':>8} {'Mean':>8}")
stats(sh.ret, "All trades (actual)")
for k in [1, 2, 3]:
    stats(sh.ret.iloc[k:], f"Excluding worst {k}")
for cap in [-0.5, -0.25]:
    stats(sh.ret.clip(lower=cap), f"Losses capped at {cap:.0%}")
