"""Top-view sketch of the feed layer: the main design's port-1 routing against the symmetric routing.

Draws the ground-plane slots, the patch outline, both microstrips, the coax shields and the stitching vias from
sym_design_values.py (same formulas as Build_Symmetry.py). Writes feed_routing.png next to this script.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
V = {}
exec(open(os.path.join(HERE, "sym_design_values.py")).read().replace("execfile", "#"), V)
d = {k: float(v[:-2]) for k, v in V["DESIGN_VARS"] + V["HARDWARE_VARS"] if v.endswith("mm")}
Y1 = V["SLOT1_Y_MM"]
H = d["gnd_size"] / 2
w = d["w_feed"]
P1_PAD = 2.5   # launch-pad width drawn for the symmetric route (batch f4 starting point)

INK, MUTED, SLOT, LINE, COAX, VIA = "#1f2933", "#7b8794", "#d9480f", "#1c64f2", "#9aa5b1", "#3e4c59"


def rect(ax, x0, y0, wx, wy, **kw):
    ax.add_patch(Rectangle((x0, y0), wx, wy, **kw))


def common(ax, title):
    rect(ax, -H, -H, 2 * H, 2 * H, fill=False, ec=MUTED, lw=1)
    rect(ax, -d["patch_l"] / 2, -d["patch_w"] / 2, d["patch_l"], d["patch_w"], fill=False, ec=MUTED, lw=1, ls="--")
    rect(ax, -d["slot1_w"] / 2, Y1 - d["slot1_l"] / 2, d["slot1_w"], d["slot1_l"], fc=SLOT, ec="none")
    for ye in (Y1 + d["slot1_l"] / 2, Y1 - d["slot1_l"] / 2):
        rect(ax, -d["slot1_arm"] / 2, ye - d["slot1_w"] / 2, d["slot1_arm"], d["slot1_w"], fc=SLOT, ec="none")
    rect(ax, -d["slot2_l"] / 2, d["slot2_y"] - d["slot2_w"] / 2, d["slot2_l"], d["slot2_w"], fc=SLOT, ec="none")
    # Port 2 (unchanged): line along x = 0, pad, coax to the +y edge
    j2 = d["slot2_y"] + d["ms_len2"]
    rect(ax, -w / 2, d["slot2_y"] - d["stub2_l"], w, d["ms_len2"] + d["stub2_l"], fc=LINE, ec="none")
    rect(ax, -d["pad2_w"] / 2, j2 - d["pad_l"], d["pad2_w"], d["pad_l"], fc=LINE, ec="none")
    rect(ax, -d["coax_od"] / 2, j2 + d["coax_gap"], d["coax_od"], H + d["coax_ext"] - j2 - d["coax_gap"], fc=COAX, ec="none", alpha=0.8)
    y = j2 + d["coax_gap"] + d["via_d"]
    while y < H - 1:
        rect(ax, -d["via_d"] / 2, y - d["via_d"] / 2, d["via_d"], d["via_d"], fc=VIA, ec="none")
        y += d["via_pitch"]
    ax.axvline(0, color=MUTED, lw=0.6, ls=":")
    ax.set_xlim(-H - 12, H + 12)
    ax.set_ylim(-H - 12, H + 12)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=11, color=INK)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.set_xlabel("x (mm)", color=MUTED, fontsize=9)


def side(ax):
    j = -d["ms_len1"]
    rect(ax, j, Y1 - w / 2, d["ms_len1"] + d["stub1_l"], w, fc=LINE, ec="none")
    rect(ax, -H - d["coax_ext"], Y1 - d["coax_od"] / 2, H + d["coax_ext"] + j - d["coax_gap"], d["coax_od"], fc=COAX, ec="none", alpha=0.8)
    x = j - d["coax_gap"] - d["via_d"]
    while x > -H + 1:
        rect(ax, x - d["via_d"] / 2, Y1 - d["via_d"] / 2, d["via_d"], d["via_d"], fc=VIA, ec="none")
        x -= d["via_pitch"]
    common(ax, "Main design: port-1 coax from the -x edge")


def symmetric(ax):
    a, drop = d["p1_side"], d["p1_drop"]
    yl = Y1 - drop
    rect(ax, -a - w / 2, Y1 - w / 2, a + w / 2 + d["stub1_l"], w, fc=LINE, ec="none")
    rect(ax, -a - w / 2, yl - w / 2, a + w, w, fc=LINE, ec="none")
    rect(ax, -a - w / 2, yl - w / 2, w, drop + w, fc=LINE, ec="none")
    rect(ax, w / 2 - d["pad_l"], yl - w / 2, d["pad_l"], P1_PAD, fc=LINE, ec="none")
    rect(ax, -d["coax_od"] / 2, -H - d["coax_ext"], d["coax_od"], yl - d["p1_coax_gap"] + H + d["coax_ext"], fc=COAX, ec="none", alpha=0.8)
    y = yl - d["p1_coax_gap"] - d["via_d"]
    while y > -H + 1:
        rect(ax, -d["via_d"] / 2, y - d["via_d"] / 2, d["via_d"], d["via_d"], fc=VIA, ec="none")
        y -= d["via_pitch"]
    common(ax, "Symmetric routing: both coaxes on x = 0")


fig, axes = plt.subplots(1, 2, figsize=(11, 5.6))
side(axes[0])
symmetric(axes[1])
axes[0].set_ylabel("y (mm)", color=MUTED, fontsize=9)
fig.text(0.5, 0.01, "Feed layer seen from above. Orange: slots in the ground plane. Blue: microstrip. Grey: coax shields "
         "(under the board). Dashed: patch. Dotted: the x = 0 symmetry line.", ha="center", fontsize=8.5, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 0.96))
fig.savefig(os.path.join(HERE, "feed_routing.png"), dpi=150)
print("wrote feed_routing.png")
