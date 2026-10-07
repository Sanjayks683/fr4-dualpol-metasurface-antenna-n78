r"""
Edge feed vs coax feed, both in the hardware model (copper, nylon standoffs, 10 mm of connector/cable beyond the edge).
Location: C:\Users\Slegion\Documents\Ansoft\Iteration_1_FR4\coax_feed\make_feed_summary.py
Run:      py -3.11 Iteration_1_FR4\coax_feed\make_feed_summary.py  ->  feed_before_after.png, feed_summary.csv,
          tuning_summary.csv (every u-run in runs\)
Inputs:   edge_feed_hardware_model\ (the edge-fed hardware model, kept from before the change) and
          ..\prefab_check\prefab\ (the coax-fed hardware model); run ..\generate_all_champion_plots.py on both first.
"""
import csv
import glob
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
FR4 = os.path.dirname(HERE)
S2P = "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p"
BAND = (3.3, 3.8)
BLUE, ORANGE, INK = "#2a78d6", "#eb6834", "#14213D"
CASES = [("Edge feed (microstrip from the board edge, edge SMA)", os.path.join(HERE, "edge_feed_hardware_model"), BLUE),
         ("Coax feed (this design)", os.path.join(FR4, "prefab_check", "prefab"), ORANGE)]


def read_s2p(path):
    a = np.array([[float(x) for x in l.split()[:9]] for l in open(path) if l.strip() and l.strip()[0] not in "!#"])
    db = lambda m: 20 * np.log10(np.maximum(m, 1e-12))
    return a[:, 0], db(a[:, 1]), db(a[:, 7]), db(a[:, 3])


def band_edges(f, s):
    ok = s <= -10
    inb = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
    k = int(np.argmin(np.where(inb, s, 0)))
    lo = hi = k
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(f) - 1 and ok[hi + 1]:
        hi += 1
    return f[lo], f[hi]


def main():
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.2), dpi=200)
    rows = []
    for label, d, col in CASES:
        f, s11, s22, s21 = read_s2p(os.path.join(d, S2P))
        m = json.load(open(os.path.join(d, "metrics_Iteration1_FR4.json")))
        inb = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
        axes[0, 0].plot(f, s11, color=col, ls="-", lw=1.8, label=label + ": S11")
        axes[0, 0].plot(f, s22, color=col, ls="-.", lw=1.4, label=label + ": S22")
        axes[0, 1].plot(f, s21, color=col, ls="-", lw=1.6, label=label)
        row = {"feed": label, "S11_worst_dB": s11[inb].max(), "S22_worst_dB": s22[inb].max(),
               "S11_band_GHz": "%.3f-%.3f" % band_edges(f, s11), "S22_band_GHz": "%.3f-%.3f" % band_edges(f, s22),
               "isolation_min_dB": -s21[inb].max()}
        for port, ls, mk in (("P1", "-", "o"), ("P2", "-.", "s")):
            F = m["far_field"][port]
            axes[1, 0].plot(F["freq_GHz"], F["radiation_efficiency_pct"], color=col, ls=ls, marker=mk, ms=4, lw=1.6,
                            label="%s: port %s" % (label.split(" (")[0], port[1]))
            axes[1, 1].plot(F["freq_GHz"], F["peak_realized_gain_dBi"], color=col, ls=ls, marker=mk, ms=4, lw=1.6,
                            label="%s: port %s" % (label.split(" (")[0], port[1]))
            row[port + "_rad_eff_pct"] = "%.1f-%.1f" % (min(F["radiation_efficiency_pct"]), max(F["radiation_efficiency_pct"]))
            row[port + "_gain_dBi"] = "%.2f-%.2f" % (min(F["peak_realized_gain_dBi"]), max(F["peak_realized_gain_dBi"]))
            row[port + "_XPD_min_dB"] = min(F["broadside_XPD_dB"])
        rows.append(row)
    for ax in axes.ravel():
        ax.axvspan(*BAND, color="#f2e6b8", alpha=0.45, lw=0, zorder=0)
        ax.grid(True, ls=":", alpha=0.5)
        ax.set_xlabel("Frequency (GHz)")
    axes[0, 0].axhline(-10, color=INK, lw=0.8, ls="--")
    axes[0, 0].set_ylim(-35, 0)
    axes[0, 0].set_ylabel("Reflection (dB)")
    axes[0, 0].set_title("(a) Match", loc="left", fontweight="bold")
    axes[0, 1].axhline(-40, color=INK, lw=0.8, ls="--")
    axes[0, 1].set_ylim(-70, -30)
    axes[0, 1].set_ylabel("|S21| (dB)")
    axes[0, 1].set_title("(b) Port coupling", loc="left", fontweight="bold")
    axes[1, 0].set_ylabel("Radiation efficiency (%)")
    axes[1, 0].set_title("(c) Radiation efficiency", loc="left", fontweight="bold")
    axes[1, 1].set_ylabel("Peak realized gain (dBi)")
    axes[1, 1].set_title("(d) Realized gain", loc="left", fontweight="bold")
    for ax in axes.ravel():
        ax.set_xlim(2.8, 4.2) if ax in (axes[0, 0], axes[0, 1]) else ax.set_xlim(3.25, 3.85)
        ax.legend(fontsize=7.5, loc="best")
    fig.suptitle("Edge feed vs coax feed (hardware model: copper, nylon standoffs, connector/cable stub at each edge)",
                 fontsize=11, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "feed_before_after.png"))
    with open(os.path.join(HERE, "feed_summary.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    # every tuning run
    trows = []
    for p in sorted(glob.glob(os.path.join(HERE, "runs", "u*.s2p"))):
        f, s11, s22, s21 = read_s2p(p)
        inb = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
        trows.append([os.path.basename(p)[:-4], "%.2f" % s11[inb].max(), "%.2f" % s22[inb].max(),
                      "%.3f-%.3f" % band_edges(f, s11), "%.1f" % -s21[inb].max()])
    with open(os.path.join(HERE, "tuning_summary.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["run", "S11_worst_in_n78_dB", "S22_worst_in_n78_dB", "S11_minus10dB_band_GHz", "isolation_min_dB"])
        w.writerows(trows)
    for r in rows:
        print(r)
    print("Saved feed_before_after.png, feed_summary.csv, tuning_summary.csv (%d runs)" % len(trows))


if __name__ == "__main__":
    main()
