#!/usr/bin/env python3
"""Original Aqevu explainer figure.

Every number drawn here is taken from https://aqevu.xyz/docs:
  - a round is 60 seconds, only the closing price at second 60 counts
  - a board shows many price levels, each with two sides: Reaches / Doesn't reach
  - one contract pays $1 if its side is right and nothing if it is wrong
  - the fee is 5% of profit, network fees are paid by Aqevu
No performance or profit claim is made: the right-hand pane shows a losing
outcome as well as a winning one.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.lines import Line2D

BG      = "#0b0710"
PANEL   = "#140d1b"
GREEN   = "#2ecc71"
PURPLE  = "#a06cd5"
TEXT    = "#e8dced"
MUTED   = "#8d8098"
LINE    = "#3a2c46"

fig = plt.figure(figsize=(12, 8.2), dpi=200, facecolor=BG)
gs  = fig.add_gridspec(2, 2, height_ratios=[1.25, 1.0], width_ratios=[1.45, 1.0],
                       left=0.055, right=0.965, top=0.815, bottom=0.115,
                       hspace=0.42, wspace=0.20)

# ---------------------------------------------------------------- header
fig.text(0.055, 0.945, "AQEVU", color=TEXT, fontsize=27, fontweight="bold", family="DejaVu Sans")
fig.text(0.055, 0.905, "One UTC minute. Many price levels. You pick the level and the side.",
         color=MUTED, fontsize=12.5, family="DejaVu Sans")
fig.text(0.055, 0.872, "Only the closing price at second 60 counts \u2014 not where the price went before it.",
         color=MUTED, fontsize=12.5, family="DejaVu Sans")

# ---------------------------------------------------------------- panel 1: the round
ax = fig.add_subplot(gs[0, 0])
ax.set_facecolor(PANEL)
for s in ax.spines.values():
    s.set_color(LINE)
ax.set_xlim(0, 60); ax.set_ylim(0, 10)
ax.set_xticks([0, 10, 20, 30, 40, 50, 60])
ax.set_yticks([])
ax.tick_params(colors=MUTED, labelsize=9.5)
ax.set_xlabel("seconds into the round", color=MUTED, fontsize=10, labelpad=6)

# open window 0-40
ax.add_patch(Rectangle((0, 0), 40, 10, facecolor=GREEN, alpha=0.07, edgecolor="none"))
ax.axvline(40, color=GREEN, ls=(0, (4, 3)), lw=1.6, alpha=0.85)
ax.axvline(60, color=PURPLE, ls=(0, (4, 3)), lw=1.6, alpha=0.85)
ax.text(1.6, 9.30, "PREDICTIONS OPEN", color=GREEN, fontsize=10.5, fontweight="bold", ha="left")
ax.text(1.6, 8.62, "you can buy contracts", color=MUTED, fontsize=9, ha="left")
ax.text(41.6, 9.30, "CLOSED", color=MUTED, fontsize=10.5, fontweight="bold", ha="left")
ax.text(59.4, 9.30, "SETTLEMENT", color=PURPLE, fontsize=10.5, fontweight="bold", ha="right")

# price levels
levels = [(6.6, "level A"), (4.9, "level B"), (3.2, "level C")]
for y, name in levels:
    ax.plot([0, 60], [y, y], color=LINE, lw=1.2, ls=(0, (2, 4)), zorder=2)
    ax.text(0.8, y + 0.22, name, color=MUTED, fontsize=8.6, zorder=5,
            bbox=dict(boxstyle="round,pad=0.16", fc=PANEL, ec="none"))

# stylised price path crossing levels, closing above A (wins) and above C
path_x = [0, 6, 12, 18, 24, 31, 37, 44, 51, 57, 60]
path_y = [3.4, 4.2, 3.9, 5.1, 6.1, 5.6, 6.9, 7.5, 7.1, 7.8, 7.8]
ax.plot(path_x, path_y, color="#f5c542", lw=2.4, zorder=4, solid_capstyle="round")
ax.scatter([60], [7.8], s=95, color="#f5c542", zorder=6, edgecolor=BG, linewidth=1.6)
ax.annotate("closing price\ndecides the round", xy=(59.6, 7.72), xytext=(43.0, 5.55),
            color="#f5c542", fontsize=9.2, ha="right", va="center", linespacing=1.5,
            arrowprops=dict(arrowstyle="-|>", color="#f5c542", lw=1.1, alpha=0.75,
                            shrinkA=2, shrinkB=3))

ax.text(1.0, 1.35,
        "Reaches  =  green side      Doesn't reach  =  purple side\n"
        "One contract pays $1 if its side is right, and nothing if it is wrong.",
        color=MUTED, fontsize=9.3, va="bottom")
ax.set_title("Inside one round", color=TEXT, fontsize=13.5, fontweight="bold",
             loc="left", pad=11)

# ---------------------------------------------------------------- panel 2: the contract
ax2 = fig.add_subplot(gs[0, 1])
ax2.set_facecolor(PANEL)
for s in ax2.spines.values():
    s.set_color(LINE)
ax2.set_xlim(0, 10); ax2.set_ylim(0, 10)
ax2.set_xticks([]); ax2.set_yticks([])
ax2.set_title("What one contract is", color=TEXT, fontsize=13.5, fontweight="bold",
              loc="left", pad=11)

ax2.add_patch(FancyBboxPatch((0.5, 6.7), 9.0, 2.1, boxstyle="round,pad=0.12",
                             fc=PANEL, ec=GREEN, lw=1.5))
ax2.text(5.0, 8.35, "SIDE RIGHT", color=GREEN, fontsize=10, fontweight="bold", ha="center")
ax2.text(5.0, 7.35, "pays $1.00", color=TEXT, fontsize=19, fontweight="bold", ha="center")

ax2.add_patch(FancyBboxPatch((0.5, 4.1), 9.0, 2.1, boxstyle="round,pad=0.12",
                             fc=PANEL, ec=PURPLE, lw=1.5))
ax2.text(5.0, 5.75, "SIDE WRONG", color=PURPLE, fontsize=10, fontweight="bold", ha="center")
ax2.text(5.0, 4.75, "pays $0.00", color=TEXT, fontsize=19, fontweight="bold", ha="center")

ax2.text(5.0, 2.85,
         "The price of a contract is quoted in cents\nand moves every second while the round is open.",
         color=MUTED, fontsize=9.4, ha="center", linespacing=1.6)
ax2.text(5.0, 1.55,
         "USDC on Solana  \u00b7  5% fee on profit  \u00b7  Aqevu pays the network fee",
         color=MUTED, fontsize=9.0, ha="center")

# ---------------------------------------------------------------- panel 3: coins
ax3 = fig.add_subplot(gs[1, 0])
ax3.set_facecolor(PANEL)
for s in ax3.spines.values():
    s.set_color(LINE)
ax3.set_xlim(0, 10); ax3.set_ylim(0, 10)
ax3.set_xticks([]); ax3.set_yticks([])
ax3.set_title("Boards on launch \u2014 the list can change", color=TEXT,
              fontsize=13.5, fontweight="bold", loc="left", pad=11)

coins = [("BTC", "Bitcoin"), ("SOL", "Solana"), ("FARTCOIN", "memecoin"),
         ("PNUT", "memecoin"), ("MOODENG", "memecoin")]
for i, (sym, sub) in enumerate(coins):
    row, col = divmod(i, 3)
    x = 0.45 + col * 3.12
    y = 5.65 - row * 3.25
    ax3.add_patch(FancyBboxPatch((x, y), 2.82, 2.35, boxstyle="round,pad=0.10",
                                 fc="#1b1225", ec=LINE, lw=1.2))
    ax3.text(x + 1.41, y + 1.45, sym, color=TEXT, fontsize=12.5,
             fontweight="bold", ha="center")
    ax3.text(x + 1.41, y + 0.62, sub, color=MUTED, fontsize=8.6, ha="center")
ax3.text(0.45, 0.85,
         "Reaches and Doesn't reach sit on the same level; you choose both the level and the side.",
         color=MUTED, fontsize=9.2)

# ---------------------------------------------------------------- panel 4: both outcomes
ax4 = fig.add_subplot(gs[1, 1])
ax4.set_facecolor(PANEL)
for s in ax4.spines.values():
    s.set_color(LINE)
ax4.set_xlim(0, 10); ax4.set_ylim(0, 10)
ax4.set_xticks([]); ax4.set_yticks([])
ax4.set_title("Two possible endings", color=TEXT, fontsize=13.5,
              fontweight="bold", loc="left", pad=11)

ax4.plot([0.7, 9.3], [6.55, 6.55], color=LINE, lw=1.1)
ax4.text(0.7, 7.35, "Right", color=GREEN, fontsize=11.5, fontweight="bold")
ax4.text(0.7, 5.55, "your side holds at second 60 \u2192 the contract pays $1",
         color=MUTED, fontsize=9.2)
ax4.text(9.3, 7.35, "+$1.00", color=GREEN, fontsize=12.5, fontweight="bold", ha="right")

ax4.plot([0.7, 9.3], [3.55, 3.55], color=LINE, lw=1.1)
ax4.text(0.7, 4.35, "Wrong", color=PURPLE, fontsize=11.5, fontweight="bold")
ax4.text(0.7, 2.55, "your side does not hold \u2192 the contract pays nothing",
         color=MUTED, fontsize=9.2)
ax4.text(9.3, 4.35, "\u2212what you paid", color=PURPLE, fontsize=12.5,
         fontweight="bold", ha="right")

ax4.text(0.7, 1.05,
         "It is real money: you can lose what you put in.\nNothing here guarantees a profit.",
         color=MUTED, fontsize=9.0, linespacing=1.6)

# ---------------------------------------------------------------- footer
fig.text(0.055, 0.043,
         "Sources: aqevu.xyz  \u00b7  aqevu.xyz/docs  \u00b7  @aqevu1.   "
         "Aqevu is in beta; the coin list and limits can change.",
         color=MUTED, fontsize=8.8)

out = "aqevu_explainer.png"
fig.savefig(out, facecolor=BG, bbox_inches="tight", pad_inches=0.30)
print("wrote", out)
