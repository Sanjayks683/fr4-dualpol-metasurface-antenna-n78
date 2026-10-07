r"""
Port-1 re-tune on the hardware model: summary table and before/after figure.
Location: C:\Users\Slegion\Documents\Ansoft\Iteration_1_FR4\prefab_check\port1_retune\make_retune_summary.py
Inputs:   runs\t1_*.s2p, runs\t2_*.s2p (HFSS, hardware model) and runs\before_h1_*.s2p (pre-retune spacer cases)
Outputs:  retune_summary.csv, retune_before_after.png
"""
import csv
import glob
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "runs")
BAND = (3.3, 3.8)
BLUE, ORANGE, INK = "#2a78d6", "#eb6834", "#0b0b0b"
DESC = {
    "t1_ref": "Before (stub 5.0 mm), spacer 4.00 mm",
    "t1_stub47": "Stub 4.7 mm",
    "t1_stub45": "Stub 4.5 mm (adopted)",
    "t1_slot175": "Slot 1 17.5 mm",
    "t1_slot175_stub47": "Slot 1 17.5 mm + stub 4.7 mm",
    "t1_slot1775_stub45": "Slot 1 17.75 mm + stub 4.5 mm",
    "t1_pl290_stub47": "Patch 29.0 mm + stub 4.7 mm",
    "t2_stub44": "Stub 4.4 mm",
    "t2_pl290_stub45": "Patch 29.0 mm + stub 4.5 mm",
    "t2_stub45_h375": "Stub 4.5 mm, spacer 3.75 mm",
    "t2_stub45_h425": "Stub 4.5 mm, spacer 4.25 mm",
    "t2_pl290_stub47_h375": "Patch 29.0 + stub 4.7, spacer 3.75 mm",
    "t2_pl290_stub47_h425": "Patch 29.0 + stub 4.7, spacer 4.25 mm",
    "before_h1_375": "Before (stub 5.0 mm), spacer 3.75 mm",
    "before_h1_425": "Before (stub 5.0 mm), spacer 4.25 mm",
}


def load(tag):
    a = np.array([[float(x) for x in l.split()[:9]] for l in open(os.path.join(R, tag + ".s2p")) if l.strip() and l.strip()[0] not in "!#"])
    return a[:, 0], 20 * np.log10(a[:, 1]), 20 * np.log10(a[:, 3]), 20 * np.log10(a[:, 7])


rows = []
for tag in DESC:
    if not os.path.exists(os.path.join(R, tag + ".s2p")):
        continue
    f, s11, s21, s22 = load(tag)
    b = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
    at = lambda s, x: float(s[np.argmin(abs(f - x))])
    rows.append({"run": tag, "change": DESC[tag], "S11_at_3p3_dB": round(at(s11, 3.3), 2), "S11_at_3p8_dB": round(at(s11, 3.8), 2),
                 "S11_worst_in_band_dB": round(float(s11[b].max()), 2), "S11_deepest_dB": round(float(s11[b].min()), 2),
                 "S22_worst_in_band_dB": round(float(s22[b].max()), 2), "isolation_min_dB": round(float(-s21[b].max()), 1)})
with open(os.path.join(HERE, "retune_summary.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

fig, axes = plt.subplots(1, 2, figsize=(10, 4.0), sharey=True, dpi=220)
for ax, (title, cases) in zip(axes, (
        ("Before: stub 5.0 mm", [("before_h1_375", BLUE, "--", "spacer 3.75 mm"), ("t1_ref", INK, "-", "spacer 4.00 mm"),
                                 ("before_h1_425", ORANGE, "-.", "spacer 4.25 mm")]),
        ("After: stub 4.5 mm", [("t2_stub45_h375", BLUE, "--", "spacer 3.75 mm"), ("t1_stub45", INK, "-", "spacer 4.00 mm"),
                                ("t2_stub45_h425", ORANGE, "-.", "spacer 4.25 mm")]))):
    worst = []
    for tag, col, ls, lab in cases:
        f, s11, _, _ = load(tag)
        b = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
        worst.append(s11[b].max())
        ax.plot(f, s11, color=col, ls=ls, lw=1.6, label="%s (worst %.2f dB)" % (lab, s11[b].max()))
    ax.axvspan(*BAND, color="#f2e6b8", alpha=0.45, lw=0)
    ax.axhline(-10, color=INK, ls=":", lw=0.8)
    ax.set_xlim(2.9, 4.1)
    ax.set_ylim(-25, 0)
    ax.set_xlabel("Frequency (GHz)")
    ax.set_title("%s, worst case %.2f dB" % (title, max(worst)), fontsize=10, fontweight="bold")
    ax.grid(True, ls="--", alpha=0.4)
    ax.legend(fontsize=7.5, loc="lower center")
axes[0].set_ylabel("Port 1 |S11| (dB)")
fig.suptitle("Port-1 re-tune on the hardware model: robustness to the ground-patch spacer (shaded: n78)", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "retune_before_after.png"))
for r in rows:
    print(r["run"], r["S11_worst_in_band_dB"], r["isolation_min_dB"])
