"""
Run once:  python generate_cover.py
Output  :  cover.png  — use this as your Wooble project thumbnail
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

NAVY   = "#0a1628"
ACCENT = "#c8f400"
RED    = "#e63946"
GOLD   = "#ffc300"
WHITE  = "#f5f5f0"
BLUE   = "#1a3a6b"
GRAY   = "#8a8a8a"

fig = plt.figure(figsize=(12, 7), facecolor=NAVY)
ax  = fig.add_axes([0, 0, 1, 1], facecolor=NAVY)
ax.set_xlim(0, 12); ax.set_ylim(0, 7)
ax.axis("off")

# Background glow blobs
for xy, r, alpha in [((2,5.5),3,0.06), ((10,1.5),2.5,0.05), ((6,3.5),4,0.03)]:
    circle = plt.Circle(xy, r, color=ACCENT, alpha=alpha)
    ax.add_patch(circle)

# Left panel — text
ax.text(0.5, 6.4, "WOOBLE HACKATHON SERIES · DATA TRACK",
        color=ACCENT, fontsize=7.5, fontweight="bold",
        fontstyle="italic", va="top",
        fontfamily="monospace")

ax.text(0.5, 6.0, "IPL", color=WHITE,
        fontsize=72, fontweight="black", va="top", linespacing=0.85,
        fontfamily="DejaVu Sans")
ax.text(0.5, 3.6, "CRUNCH", color=ACCENT,
        fontsize=72, fontweight="black", va="top", linespacing=0.85,
        fontfamily="DejaVu Sans")
ax.text(0.5, 1.2, "'26", color=WHITE,
        fontsize=72, fontweight="black", va="top", linespacing=0.85,
        fontfamily="DejaVu Sans")

ax.text(0.5, 0.7, "Five Seasons of IPL Data. What Actually Wins Matches.",
        color=GRAY, fontsize=10, va="top")

# Vertical divider
ax.axvline(6.2, color=BLUE, linewidth=1.5, alpha=0.6)

# Right panel — mini charts
# Bar chart (toss)
ax_toss = fig.add_axes([0.54, 0.58, 0.42, 0.28], facecolor="#0d1f3c")
ax_toss.bar(["Toss\nWinner","Toss\nLoser"], [46.7, 53.3],
            color=[ACCENT, RED], width=0.5, zorder=3)
ax_toss.set_ylim(0, 70)
ax_toss.set_title("Toss vs Win Rate (%)", color=WHITE, fontsize=8, pad=4)
ax_toss.tick_params(colors=WHITE, labelsize=7)
ax_toss.spines[:].set_visible(False)
ax_toss.yaxis.grid(True, color=BLUE, linewidth=0.5, alpha=0.5)
ax_toss.set_facecolor("#0d1f3c")

# Phase grouped bar
ax_phase = fig.add_axes([0.54, 0.25, 0.42, 0.28], facecolor="#0d1f3c")
x = np.arange(3)
ax_phase.bar(x-0.2, [70, 103, 57], 0.35, color=ACCENT, label="Win", zorder=3)
ax_phase.bar(x+0.2, [43, 65,  36], 0.35, color=RED,   label="Lose", zorder=3)
ax_phase.set_xticks(x)
ax_phase.set_xticklabels(["PP","Mid","Death"], color=WHITE, fontsize=8)
ax_phase.set_title("Avg Runs per Phase", color=WHITE, fontsize=8, pad=4)
ax_phase.tick_params(colors=WHITE, labelsize=7)
ax_phase.spines[:].set_visible(False)
ax_phase.yaxis.grid(True, color=BLUE, linewidth=0.5, alpha=0.5)
ax_phase.set_facecolor("#0d1f3c")
ax_phase.legend(fontsize=6, facecolor="#0d1f3c", labelcolor=WHITE,
                edgecolor=BLUE, loc="upper right")

# Stat badges bottom-right
for i, (label, val, col) in enumerate([
    ("MATCHES",    "300",  GOLD),
    ("DELIVERIES", "83K+", ACCENT),
    ("SEASONS",    "5",    RED),
]):
    bx = 6.5 + i * 1.9
    rect = FancyBboxPatch((bx, 0.12), 1.6, 0.75,
                          boxstyle="round,pad=0.05",
                          linewidth=1, edgecolor=col,
                          facecolor="#0d1f3c")
    ax.add_patch(rect)
    ax.text(bx+0.8, 0.65, val,  ha="center", va="center",
            color=col, fontsize=14, fontweight="bold")
    ax.text(bx+0.8, 0.28, label, ha="center", va="center",
            color=GRAY, fontsize=6.5, fontfamily="monospace")

fig.savefig("cover.png", dpi=200, bbox_inches="tight",
            facecolor=NAVY, edgecolor="none")
plt.close()
print("✅ cover.png saved — use this as your Wooble project thumbnail!")