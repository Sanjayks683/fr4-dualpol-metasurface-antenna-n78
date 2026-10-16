"""Isolation across the band: current design, + dummy coax, + dummy coax and patch trim (second-order elements).

Each design was solved on two mesh paths; the line is their mean in dB and the shaded band spans the two, so the
mesh noise is visible. Writes isolation_comparison.png next to this script.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from summarize import read_s2p, db  # noqa: E402

R = os.path.join(HERE, "results")
INK, MUTED, GRID = "#14213D", "#7b8794", "#e4e7eb"
SERIES = [
    ("Current design", "#7b8794", [("f2", "f2_bo2"), ("f2", "f2_bo2_pr18")]),
    ("+ dummy coax", "#eb6834", [("f2", "f2_dcoax_bo2"), ("f3", "f3_dcoax_pr18")]),
    ("+ dummy coax, patch board -0.45 mm", "#2a78d6", [("f6", "f6_trim1"), ("f6", "f6_trim1_pr18")]),
]
EXTRA = [a for a in sys.argv[1:]]   # optional "batch/tag" pairs, e.g. f7/f7_hw f7/f7_hw_pr18, plotted as a 4th series

fig, ax = plt.subplots(figsize=(8.2, 4.6))
ax.axvspan(3.3, 3.8, color="#f2e6b8", alpha=0.45, lw=0, zorder=0)
ax.text(3.55, 65.6, "n78", ha="center", va="top", fontsize=9, color=MUTED)
ax.axhline(50, color=MUTED, lw=1, ls="--", zorder=1)
ax.text(3.995, 49.7, "50 dB", ha="right", va="top", fontsize=8.5, color=MUTED)
series = list(SERIES)
if EXTRA:
    series.append(("Same, hardware model (copper, nylon standoffs)", "#0b7a5e", [tuple(e.split("/")) for e in EXTRA]))
for label, color, runs in series:
    curves = []
    for batch, tag in runs:
        f, _, s21, _ = read_s2p(os.path.join(R, batch, tag + ".s2p"))
        sel = (f >= 3.2 - 1e-9) & (f <= 4.0 + 1e-9)
        curves.append(-db(s21[sel]))
    fx = f[sel]
    c = np.array(curves)
    n78 = (fx >= 3.3 - 1e-9) & (fx <= 3.8 + 1e-9)
    w = c[:, n78].min(1)
    label += "  (worst in n78: %.1f-%.1f dB)" % (w.min(), w.max())
    ax.fill_between(fx, c.min(0), c.max(0), color=color, alpha=0.18, lw=0, zorder=2)
    ax.plot(fx, c.mean(0), color=color, lw=2, label=label, zorder=3)
ax.set_xlim(3.2, 4.0)
ax.set_ylim(40, 66)
ax.set_xlabel("Frequency (GHz)", color=INK, fontsize=10)
ax.set_ylabel("Port isolation, -|S21| (dB)", color=INK, fontsize=10)
ax.grid(color=GRID, lw=0.8)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
for sp in ("left", "bottom"):
    ax.spines[sp].set_color(MUTED)
ax.tick_params(colors=MUTED, labelsize=9)
ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="none", framealpha=0.9, fontsize=8.5)
ax.set_title("Isolation with single-ended feeds (HFSS, second-order elements, two meshes each)", fontsize=10.5,
             color=INK, loc="left")
fig.tight_layout()
out = os.path.join(HERE, "isolation_comparison.png")
fig.savefig(out, dpi=160)
print("wrote", out)
