r"""
Design-evolution figure: S11, S22 and S21 of the Iteration 1 milestones on one set of axes.
Location: C:\Users\Slegion\Documents\Ansoft\Iteration_1_FR4\design_exploration\plot_design_evolution.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(os.path.dirname(here))
MILESTONES = [
    ("1. Rogers original (not matched)", os.path.join(root, "Iteration_1_Dual_Dip_Flagship", "DualPol_Patch_3p5GHz_Iteration1.s2p"), "0.6", ":"),
    ("2. Direct FR4 port", os.path.join(here, "..", "direct_port_baseline", "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p"), "#8c564b", "--"),
    ("3. T-slot layout, air-spaced patch", os.path.join(here, "milestone_T_slot_first.s2p"), "#9467bd", "-."),
    ("4. H-shaped slot 1", os.path.join(here, "milestone_H_slot.s2p"), "#ff7f0e", "--"),
    ("5. Before metasurface tuning", os.path.join(here, "milestone_before_metasurface_tuning.s2p"), "#2ca02c", ":"),
    ("6. Before hardware re-tune (stub 5.0 mm)", os.path.join(here, "milestone_before_hardware_retune.s2p"), "#17becf", "-."),
    ("7. Edge feed, after the re-tune (stub 4.5 mm)", os.path.join(here, "milestone_edge_feed.s2p"), "#d62728", ":"),
    ("8. Final Iteration 1 (FR4, coax feed)", os.path.join(here, "..", "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p"), "#1f77b4", "-"),
]


def read(path):
    a = np.array([[float(x) for x in l.split()[:9]] for l in open(path) if l.strip() and l.strip()[0] not in "!#"])
    return a[:, 0], 20 * np.log10(a[:, 1]), 20 * np.log10(a[:, 7]), 20 * np.log10(a[:, 3])


fig, axes = plt.subplots(1, 3, figsize=(16, 5), dpi=250)
for label, path, color, ls in MILESTONES:
    f, s11, s22, s21 = read(path)
    lw = 2.6 if label.startswith("7.") else 1.5
    for ax, y in zip(axes, (s11, s22, s21)):
        ax.plot(f, y, color=color, ls=ls, lw=lw, label=label)
for ax, title in zip(axes, ("S11 (Port 1)", "S22 (Port 2)", "S21 (Inter-Port Coupling)")):
    ax.axvspan(3.3, 3.8, color="gold", alpha=0.15)
    ax.axhline(-10 if "S21" not in title else -30, color="k", lw=0.8, ls=":")
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("Magnitude (dB)")
    ax.set_xlim(2.8, 4.2)
    ax.grid(True, ls="--", alpha=0.4)
axes[0].set_ylim(-35, 0)
axes[1].set_ylim(-35, 0)
axes[2].set_ylim(-70, 0)
axes[0].legend(fontsize=7.5, loc="lower left")
fig.suptitle("Iteration 1 Design Evolution (shaded: 5G NR n78)", fontsize=13, fontweight="bold")
fig.tight_layout()
out = os.path.join(here, "design_evolution.png")
fig.savefig(out)
print("Saved", out)
