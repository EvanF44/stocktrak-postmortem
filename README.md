# StockTrak Post-Mortem: Overnight Short Strategy

During my FARM program's StockTrak simulation (Sep 2025 – present), I ran a concentrated,
leveraged short strategy: shorting small-cap stocks after large intraday run-ups and holding
overnight to capture after-hours selling. This repo analyzes how that strategy actually performed
and whether the edge survives realistic trading costs.

![Equity curve](equity_curve.png)

## Results (84 closed short trades)

| Costs applied | Hit rate | Median trade | Mean trade |
|---|---|---|---|
| None (simulator) | 68% | +6.1% | -14.9% |
| 50% borrow, 1% slippage | 60% | +4.0% | -17.1% |
| 100% borrow, 2% slippage | 55% | +1.8% | -19.4% |
| 200% borrow, 3% slippage | 48% | -0.5% | -21.8% |

## Sensitivity: how much do the worst trades matter?

| Scenario | Trades | Hit rate | Median | Mean |
|---|---|---|---|---|
| **All trades (actual)** | 84 | 68% | +6.1% | **-14.9%** |
| Excluding worst 1 (SMX) | 83 | 69% | +6.2% | +5.0% |
| Excluding worst 3 | 81 | 70% | +6.3% | +9.4% |
| Losses capped at -50% | 84 | 68% | +6.1% | +7.3% |

One trade flips the average from positive to negative. The two worst trades also broke the
strategy's own rule: SMX was held for 14 days and SPRB for 3, instead of overnight. A strict
exit rule, not a stop-loss (overnight gaps jump past stops), is what would have limited the damage.

## Key findings
- **Win often, lose big.** Most shorts made money, but a few short squeezes (worst: -1,664%)
  dominated the results. Return distribution skew: about -8.6.
- **The edge is thin.** With realistic borrow fees and slippage, the median trade falls to about +1.8%.
- **The simulator flattered the strategy.** It filled any size at the quoted price (one short was
  about $983M of a single small cap), charged no borrow fees, and let the account go below zero
  instead of issuing margin calls.
- **Survivorship bias.** 20 short positions have no recorded cover (cleared during account resets),
  so the true hit rate is likely lower.

## Files
- `analyze_trades.py` – pairs each short with its cover (FIFO) and builds `round_trips.csv`
- `costs.py` – re-runs the trades with borrow fees and slippage
- `outliers.py` – sensitivity analysis excluding or capping the worst trades
- `plot_equity.py` – plots the portfolio value history

## Next
Market-wide backtest: does shorting every stock that rose 20%+ in a day work beyond my own trades?
