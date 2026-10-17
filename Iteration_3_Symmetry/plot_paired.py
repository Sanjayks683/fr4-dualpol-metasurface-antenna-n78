"""Bar chart of the like-for-like isolation comparison (paired.py data) for the review deck: paired_isolation.png."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from paired import PAIRS, stats  # noqa: E402

labels = ["Design model\n3.5 GHz mesh, path 1", "Design model\n3.5 GHz mesh, path 2", "Hardware model\n3.5 GHz mesh, path 1",
          "Hardware model\n3.5 GHz mesh, path 2", "Hardware model\nstrict mesh, path 1", "Hardware model\nstrict mesh, path 2"]
main = [stats(*p[2])[0] for p in PAIRS]
cand = [stats(*p[3])[0] for p in PAIRS]
x = np.arange(len(labels))
fig, ax = plt.subplots(figsize=(13, 4.4))
w = 0.36
b1 = ax.bar(x - w / 2 - 0.01, main, w, color="#9aa5b1", label="Main design")
b2 = ax.bar(x + w / 2 + 0.01, cand, w, color="#2a78d6", label="Iteration 3 candidate")
for bars in (b1, b2):
    for r in bars:
        ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 0.4, "%.1f" % r.get_height(), ha="center", va="bottom", fontsize=11, color="#14213D")
ax.axvspan(3.5, 5.5, color="#f2e6b8", alpha=0.5, lw=0, zorder=0)
ax.text(4.5, 58.3, "strictest mesh the Student licence allows", ha="center", fontsize=11, color="#4a5568")
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=10.5, color="#14213D")
ax.set_ylabel("Worst isolation in n78 (dB)", fontsize=12, color="#14213D")
ax.set_ylim(30, 60)
ax.grid(axis="y", color="#e4e7eb")
ax.set_axisbelow(True)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.legend(loc="upper left", frameon=False, fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "paired_isolation.png"), dpi=150)
print("ok")
