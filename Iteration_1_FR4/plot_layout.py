r"""
Layout drawing generated from fr4_design_values.py: top view (ground slots, feeds, patch, metasurface)
and side-view stack-up. Location: C:\Users\Slegion\Documents\Ansoft\Iteration_1_FR4\plot_layout.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

here = os.path.dirname(os.path.abspath(__file__))
ns = {}
with open(os.path.join(os.path.dirname(here), "fr4_design_values.py")) as f:
    exec(f.read(), ns)
v = {k: float(val[:-2]) for k, val in ns["DESIGN_VARS"] + ns["HARDWARE_VARS"] if val.endswith("mm")}
COAX = ns["FEED_MODEL"] == "coax"
y1 = ns["SLOT1_Y_MM"]
g = v["gnd_size"] / 2

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 7.2), dpi=250, gridspec_kw={"width_ratios": [1.15, 1]})

# --- Top view ---
ax.add_patch(Rectangle((-g, -g), 2 * g, 2 * g, fc="#f3e3c3", ec="k", lw=1.2, label="Ground plane / FR4 boards (70 x 70 mm)"))
ax.add_patch(Rectangle((-v["patch_l"] / 2, -v["patch_w"] / 2), v["patch_l"], v["patch_w"], fc="none", ec="#d4a000", lw=2.2,
                       label="Patch %.2f x %.2f mm (z = %.1f mm)" % (v["patch_l"], v["patch_w"], v["air_h1"])))
px = v["ms_wx"] + v["ms_gap"]
py_ = v["ms_wy"] + v["ms_gap"]
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        ax.add_patch(Rectangle((i * px - v["ms_wx"] / 2, j * py_ - v["ms_wy"] / 2), v["ms_wx"], v["ms_wy"], fc="none", ec="#7f7f7f",
                               ls="--", lw=1, label="Metasurface cell %.2f x %.2f mm, gap %.1f mm" % (v["ms_wx"], v["ms_wy"], v["ms_gap"])
                               if i == j == -1 else None))
# Slot 1 (H) and slot 2
ax.add_patch(Rectangle((-v["slot1_w"] / 2, y1 - v["slot1_l"] / 2), v["slot1_w"], v["slot1_l"], fc="k", label="Ground slots"))
for ye in (y1 + v["slot1_l"] / 2, y1 - v["slot1_l"] / 2):
    ax.add_patch(Rectangle((-v["slot1_arm"] / 2, ye - v["slot1_w"] / 2), v["slot1_arm"], v["slot1_w"], fc="k"))
ax.add_patch(Rectangle((-v["slot2_l"] / 2, v["slot2_y"] - v["slot2_w"] / 2), v["slot2_l"], v["slot2_w"], fc="k"))
# Feeds (bottom layer)
w = v["w_feed"]
x1 = -v["ms_len1"] if COAX else -g                      # microstrip starts (coax junctions, or the board edges)
y2 = v["slot2_y"] + v["ms_len2"] if COAX else g
if COAX:
    od, gap = v["coax_od"], v["coax_gap"]
    ax.add_patch(Rectangle((-g, y1 - od / 2), g + x1 - gap, od, fc="#9a9a9a", ec="k", lw=0.6, alpha=0.8,
                           label="Semi-rigid coax under the feed board"))
    ax.add_patch(Rectangle((-od / 2, y2 + gap), od, g - y2 - gap, fc="#9a9a9a", ec="k", lw=0.6, alpha=0.8))
    ax.add_patch(Rectangle((-v["pad2_w"] / 2, y2 - v["pad_l"]), v["pad2_w"], v["pad_l"], fc="#2ca02c", alpha=0.85))
ax.add_patch(Rectangle((x1, y1 - w / 2), v["stub1_l"] - x1, w, fc="#1f77b4", alpha=0.85, label="Feed 1 (bottom layer)"))
ax.add_patch(Rectangle((-w / 2, v["slot2_y"] - v["stub2_l"]), w, y2 - v["slot2_y"] + v["stub2_l"], fc="#2ca02c", alpha=0.85,
                       label="Feed 2 (bottom layer)"))
ax.annotate("Port 1", (-g, y1), xytext=(-g - 9, y1 - 6), arrowprops=dict(arrowstyle="->"), fontsize=9, fontweight="bold")
ax.annotate("Port 2", (0, g), xytext=(5, g + 5), arrowprops=dict(arrowstyle="->"), fontsize=9, fontweight="bold")
ax.axvline(0, color="r", lw=0.8, ls=":")
ax.text(0.6, -g + 2, "symmetry plane x = 0", color="r", fontsize=8, rotation=90)
ax.text(1.2, y1 - v["slot1_l"] / 2 - 3, "slot 1: %.2f mm (H arms %.1f)" % (v["slot1_l"], v["slot1_arm"]), fontsize=7.5)
ax.text(v["slot2_l"] / 2 + 0.8, v["slot2_y"] + 1, "slot 2: %.1f mm" % v["slot2_l"], fontsize=7.5)
ax.set_xlim(-g - 12, g + 6)
ax.set_ylim(-g - 4, g + 10)
ax.set_aspect("equal")
ax.set_xlabel("x (mm)")
ax.set_ylabel("y (mm)")
ax.set_title("Top View (all layers)", fontweight="bold")
ax.legend(loc="lower right", fontsize=7.2, framealpha=0.95)
ax.grid(alpha=0.25)

# --- Side view (stack-up) ---
z = [("Feed board FR4", -v["sub1_h"], v["sub1_h"], "#7fbf7f"),
     ("Air spacer", 0, v["air_h1"], "#e8f4ff"),
     ("Patch board FR4", v["air_h1"], v["sub2_h"], "#7f7fd0"),
     ("Air spacer", v["air_h1"] + v["sub2_h"], v["air_gap"], "#e8f4ff"),
     ("Metasurface board FR4", v["air_h1"] + v["sub2_h"] + v["air_gap"], v["sub3_h"], "#8fb8d8")]
for name, z0, h, col in z:
    ax2.add_patch(Rectangle((-g, z0), 2 * g, h, fc=col, ec="k", lw=0.6))
    ax2.text(g + 2, z0 + h / 2, "%s  %.1f mm" % (name, h), va="center", fontsize=8.5)
metal = [("Feed lines" + (" (+ coax below)" if COAX else ""), -v["sub1_h"], "#1f77b4"), ("Ground + slots", 0, "#b8860b"),
         ("Patch (underside)", v["air_h1"], "#d4a000"), ("Metasurface (underside)", v["air_h1"] + v["sub2_h"] + v["air_gap"], "#555555")]
for name, zm, col in metal:
    ax2.plot([-g, g] if name.startswith(("Ground", "Feed")) else [-14, 14], [zm, zm], color=col, lw=3)
    ax2.text(-g - 2, zm, "z = %.1f  %s" % (zm, name), ha="right", va="center", fontsize=8)
top = v["air_h1"] + v["sub2_h"] + v["air_gap"] + v["sub3_h"]
ax2.set_xlim(-g - 45, g + 45)
ax2.set_ylim(-3, top + 3)
ax2.set_xlabel("x (mm)")
ax2.set_ylabel("z (mm)")
ax2.set_title("Side View: Stack-up (total %.1f mm = %.3f λ0)" % (top + v["sub1_h"], (top + v["sub1_h"]) / 85.65), fontweight="bold")
ax2.set_yticks([])
fig.suptitle("Iteration 1 (FR4) Geometry — generated from fr4_design_values.py", fontsize=13, fontweight="bold")
fig.tight_layout()
out = os.path.join(here, "geometry_layout_FR4.png")
fig.savefig(out)
print("Saved", out)
