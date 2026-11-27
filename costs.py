"""Re-run the closed short trades with borrow fees and slippage to see how much edge survives."""
import pandas as pd
import numpy as np

g = pd.read_csv("round_trips.csv", parse_dates=["open", "close"])
sh = g[g.side == "S"]

print(f"{'Borrow/yr':>10} {'Slip/side':>10} {'Hit rate':>9} {'Median':>8} {'Mean':>8}")
for borrow, slip in [(0, 0), (0.5, 0.01), (1.0, 0.02), (2.0, 0.03)]:
    cost = borrow * sh.days / 360 + 2 * slip   # borrow fee for days held + slippage in and out
    r = sh.ret - cost
    print(f"{borrow:>10.0%} {slip:>10.0%} {np.mean(r > 0):>9.0%} {r.median():>+8.1%} {r.mean():>+8.1%}")
