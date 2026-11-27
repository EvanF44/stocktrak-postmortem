"""Plot the StockTrak portfolio value history and shade the periods where equity went below zero."""
import pandas as pd
import matplotlib.pyplot as plt

d = pd.read_csv("values.csv")
d["Date"] = pd.to_datetime(d["Date"], format="%m/%d/%Y %I:%M:%S %p")
v = d.set_index("Date")["Value"] / 1e6  # in millions

fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(v.index, v, color="#2b5d8a", lw=1.4)
ax.set_yscale("symlog", linthresh=1)  # log scale that also handles negative values
ax.axhline(0, color="grey", lw=0.8)

# shade every stretch where the account was below zero
neg = v < 0
start = None
for date, is_neg in neg.items():
    if is_neg and start is None:
        start = date
    elif not is_neg and start is not None:
        ax.axvspan(start, date, color="#d9534f", alpha=0.2)
        start = None

ax.set_ylabel("Portfolio value (C$M, symlog)")
ax.set_title("StockTrak portfolio value")
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
plt.tight_layout()
plt.savefig("equity_curve.png", dpi=150)
print("Saved equity_curve.png")
