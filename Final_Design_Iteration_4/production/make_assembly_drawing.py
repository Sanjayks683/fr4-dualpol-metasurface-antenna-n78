r"""
Assembly drawing of the Iteration 4 design (side section through a corner standoff, and top view of the assembled
stack), drawn from the solved project's values (i4_design.py). Adapted from
..\..\Iteration_3_Symmetry\production\make_assembly_drawing.py (released design; not changed).
Run:  py -3.11 Final_Design_Iteration_4\production\make_assembly_drawing.py  ->  production\assembly_drawing.png / .pdf
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle, FancyArrowPatch

import i4_design as d

HERE = d.HERE
V, Y1 = d.V, d.SLOT1_Y
COAX = True
X_SEC = -V["ms_len1"] + V["sec1_x0"] + V["sec1_l"]        # end of the port-1 narrow section (start of the 50-ohm line)
H = V["gnd_size"] / 2
HC = H - V["spacer_inset"]
Z = 2.0   # vertical exaggeration of the side view

FR4, CU, NYLON, METAL = "#7fae6b", "#d98c2b", "#f2f2e6", "#9a9a9a"
h1, h2, h3, a1, a2 = V["sub1_h"], V["sub2_h"], V["sub3_h"], V["air_h1"], V["air_gap"]
z_patch = a1
z_ms = a1 + h2 + a2
z_top = z_ms + h3

fig = plt.figure(figsize=(17, 11), dpi=200)
ax1 = fig.add_axes([0.04, 0.53, 0.92, 0.39])
ax2 = fig.add_axes([0.04, 0.04, 0.46, 0.46])
ax3 = fig.add_axes([0.53, 0.04, 0.44, 0.46])


def zr(z):
    return z * Z


# --- Side section (x-z), through the port-1 feed and the corner standoffs ---
def board(z0, t, label):
    ax1.add_patch(Rectangle((-H, zr(z0)), 2 * H, zr(t), fc=FR4, ec="k", lw=0.8))
    ax1.text(H + 1.5, zr(z0 + t / 2), label, va="center", fontsize=9)


board(-h1, h1, "Feed board, FR4 0.8 mm  (top: ground plane with slots; bottom: feed lines)")
board(z_patch, h2, "Patch board, FR4 0.8 mm  (patch on the UNDERSIDE)")
board(z_ms, h3, "Metasurface board, FR4 0.8 mm  (3x3 cells on the UNDERSIDE)")
ax1.add_patch(Rectangle((-H, zr(0)), 2 * H, 0.35, fc=CU, ec="none"))                       # ground
x_feed = -V["ms_len1"] if COAX else -H                                                     # microstrip start
ax1.add_patch(Rectangle((x_feed, zr(-h1) - 0.35), V["stub1_l"] - x_feed, 0.35, fc=CU, ec="none"))   # feed 1 (y = SLOT1_Y)
ax1.add_patch(Rectangle((V["patch_dx"] - V["patch_l"] / 2, zr(z_patch) - 0.35), V["patch_l"], 0.35, fc=CU, ec="none"))
for i in (-1, 0, 1):
    x0 = i * (V["ms_wx"] + V["ms_gap"]) - V["ms_wx"] / 2
    ax1.add_patch(Rectangle((x0, zr(z_ms) - 0.35), V["ms_wx"], 0.35, fc=CU, ec="none"))
for sx in (-1, 1):
    x = sx * HC
    w = V["spacer_d"] * 0.866   # hex across flats
    ax1.add_patch(Rectangle((x - w / 2, zr(0)), w, zr(a1), fc=NYLON, ec="k", lw=0.8))
    ax1.add_patch(Rectangle((x - w / 2, zr(z_patch + h2)), w, zr(a2), fc=NYLON, ec="k", lw=0.8))
    ax1.add_patch(Rectangle((x - V["screw_d"] / 2, zr(-h1)), V["screw_d"], zr(z_top + h1), fc=NYLON, ec="k", lw=0.5, ls="--"))
    ax1.add_patch(Rectangle((x - V["screw_head_d"] / 2, zr(z_top)), V["screw_head_d"], zr(V["screw_head_h"]), fc=NYLON, ec="k", lw=0.8))
    ax1.add_patch(Rectangle((x - V["screw_head_d"] / 2, zr(-h1 - V["screw_head_h"])), V["screw_head_d"], zr(V["screw_head_h"]),
                            fc=NYLON, ec="k", lw=0.8))
if COAX:
    # Semi-rigid coax (port 1) along the underside: shield on the ground strip, centre conductor bent up onto the trace
    od, x_end, x0 = V["coax_od"], -V["ms_len1"] - V["coax_gap"], -H - V["coax_ext"]
    zc = -h1 - od / 2
    # drawn behind the corner standoffs (zorder < 1): the coax lies at y = SLOT1_Y, not in the standoff plane
    ax1.add_patch(Rectangle((-H, zr(-h1) - 0.35), x_end + H, 0.35, fc=CU, ec="none", zorder=0.8))   # ground strip
    ax1.add_patch(Rectangle((x0, zr(-h1 - od) - 0.35), x_end - x0, zr(od), fc=METAL, ec="k", lw=0.8, zorder=0.8))
    ax1.add_patch(Rectangle((x0, zr(zc) - 0.3), x_feed + 0.6 - x0, 0.6, fc="#d4af37", ec="k", lw=0.4, zorder=0.85))
    ax1.add_patch(Rectangle((x_feed, zr(zc)), 0.6, zr(od / 2) - 0.35, fc="#d4af37", ec="k", lw=0.4))
    xv = x_end - V["via_d"]
    while xv > -H + 1.0:                                                                         # stitching vias
        ax1.add_patch(Rectangle((xv - 0.3, zr(-h1)), 0.6, zr(h1), fc=CU, ec="none", zorder=0.9))
        xv -= V["via_pitch"]
    ax1.text(x0 - 1, zr(zc), "semi-rigid coax\n(port 1)", ha="right", va="center", fontsize=8)
    # passive mirror cable: solid copper rod on the mirrored strip, x -> -x image of the port-1 coax (no signal)
    xd0, xd1 = V["ms_len1"] + V["coax_gap"], H + V["coax_ext"]
    ax1.add_patch(Rectangle((xd0, zr(-h1) - 0.35), H - xd0, 0.35, fc=CU, ec="none", zorder=0.8))
    ax1.add_patch(Rectangle((xd0, zr(-h1 - od) - 0.35), xd1 - xd0, zr(od), fc=METAL, ec="k", lw=0.8, hatch="//", zorder=0.8))
    xv = xd0 + V["via_d"]
    while xv < H - 1.0:
        ax1.add_patch(Rectangle((xv - 0.3, zr(-h1)), 0.6, zr(h1), fc=CU, ec="none", zorder=0.9))
        xv += V["via_pitch"]
    ax1.text(14, zr(-h1 - od) - 4.6, "mirror cable: copper rod on a via-stitched strip, no signal", ha="center", va="top", fontsize=8)
else:
    # SMA (port 1) at the -x edge, pin on the feed line
    zc = -h1 - V["sma_pin_d"] / 2
    ax1.add_patch(Rectangle((-H - V["sma_len"], zr(zc - V["sma_body"] / 2)), V["sma_len"], zr(V["sma_body"]), fc=METAL, ec="k", lw=0.8))
    ax1.add_patch(Rectangle((-H - 2, zr(zc) - 0.4), 2 + V["sma_pin_over"], 0.8, fc="#d4af37", ec="k", lw=0.5))
    ax1.text(-H - V["sma_len"] - 1, zr(zc), "SMA edge jack\n(port 1)", ha="right", va="center", fontsize=8)


def dim(x, z0, z1, text, side=1):
    ax1.add_patch(FancyArrowPatch((x, zr(z0)), (x, zr(z1)), arrowstyle="<->", mutation_scale=8, lw=0.8))
    ax1.text(x + side * 0.8, zr((z0 + z1) / 2), text, va="center", ha="left" if side > 0 else "right", fontsize=8.5)


dim(-24, 0, a1, "%.2f mm air (standoff %.2f +/- 0.1)" % (a1, a1))
dim(-24, z_patch + h2, z_ms, "%.2f mm air (standoff %.2f +/- 0.1)" % (a2, a2))
ax1.text(H + 12, zr(-h1) - 7.5, "Total stack height %.2f mm (boards and spacers;\nscrew heads and nuts add %.1f mm each)"
         % (z_top + h1, V["screw_head_h"]), va="top", fontsize=9, fontweight="bold")
ax1.text(31, zr(z_top + V["screw_head_h"]) + 0.8, "nylon M3 x 14 screw, head", ha="center", fontsize=8)
ax1.text(31, zr(-h1 - V["screw_head_h"]) - 0.8, "nylon M3 nut", ha="center", va="top", fontsize=8)
ax1.text(-31, zr(a1 / 2), "nylon\nhex\nspacer", ha="center", va="center", fontsize=7)
ax1.text(0, zr(z_patch) - 1.8, "patch", ha="center", va="top", fontsize=8, color="#8a4b00")
ax1.text(0, zr(z_ms) - 1.8, "metasurface cells", ha="center", va="top", fontsize=8, color="#8a4b00")
if COAX:
    ax1.text(2.5, zr(-h1) - 1.5, "feed line 1 (%g mm: %.2f mm wide\nsection, then 50-ohm line)" % (V["ms_len1"], V["sec1_w"]),
             ha="center", va="top", fontsize=8, color="#8a4b00")
    ax1.text(-22, zr(-h1 - V["coax_od"]) - 1.5, "shield soldered to a via-stitched ground strip", ha="center", va="top",
             fontsize=8)
else:
    ax1.text(-10, zr(-h1) - 1.5, "feed line 1 (y = %.0f mm)" % Y1, ha="center", va="top", fontsize=8, color="#8a4b00")
ax1.text(-10, zr(0) + 0.9, "ground plane (slots under the patch)", ha="center", fontsize=8, color="#8a4b00")
ax1.set_xlim(-H - 24, H + 52)
ax1.set_ylim(zr(-h1 - V["screw_head_h"]) - 11, zr(z_top + V["screw_head_h"]) + 4)
ax1.set_aspect("equal")
ax1.axis("off")
ax1.set_title("A. Side section through the corner standoffs and the port-1 feed (vertical scale x%g)" % Z,
              fontsize=11, fontweight="bold", loc="left")

# --- Top view of the assembled stack ---
c = 2.0
outline = [(-H, -H), (H, -H), (H, H - c), (H - c, H), (-H, H)]
ax2.add_patch(Polygon(outline, closed=True, fc=FR4, ec="k", lw=1.0, alpha=0.6))
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        x0 = i * (V["ms_wx"] + V["ms_gap"]) - V["ms_wx"] / 2
        y0 = j * (V["ms_wy"] + V["ms_gap"]) - V["ms_wy"] / 2
        ax2.add_patch(Rectangle((x0, y0), V["ms_wx"], V["ms_wy"], fc="none", ec="#1f5fa8", lw=0.8))
ax2.add_patch(Rectangle((V["patch_dx"] - V["patch_l"] / 2, -V["patch_w"] / 2), V["patch_l"], V["patch_w"], fc="none", ec=CU, lw=1.6, ls="--"))
ax2.add_patch(Rectangle((-V["slot1_w"] / 2, Y1 - V["slot1_l"] / 2), V["slot1_w"], V["slot1_l"], fc="k", ec="none", alpha=0.6))
ax2.add_patch(Rectangle((-V["slot2_l"] / 2, V["slot2_y"] - V["slot2_w"] / 2), V["slot2_l"], V["slot2_w"], fc="k", ec="none", alpha=0.6))
y_feed2 = V["slot2_y"] + V["ms_len2"] if COAX else H
ax2.plot([x_feed, X_SEC], [Y1, Y1], color="#3070d0", lw=1.0)              # port-1 narrow section
ax2.plot([X_SEC, V["stub1_l"]], [Y1, Y1], color="#3070d0", lw=2.5)
ax2.annotate("%.2f mm section" % V["sec1_w"], ((x_feed + X_SEC) / 2, Y1 - 0.3), (-17, Y1 - 10), fontsize=7.5, ha="right",
             arrowprops=dict(arrowstyle="->", lw=0.7))
ax2.plot([0, 0], [V["slot2_y"] - V["stub2_l"], y_feed2], color="#3070d0", lw=2.5)
for sx in (-1, 1):
    for sy in (-1, 1):
        ax2.add_patch(Circle((sx * HC, sy * HC), V["screw_head_d"] / 2, fc=NYLON, ec="k", lw=0.8))
if COAX:
    od, ext = V["coax_od"], V["coax_ext"]
    x_end, y_end = -V["ms_len1"] - V["coax_gap"], V["slot2_y"] + V["ms_len2"] + V["coax_gap"]
    ax2.add_patch(Rectangle((-H - ext, Y1 - od / 2), x_end + H + ext, od, fc=METAL, ec="k", alpha=0.75))
    ax2.add_patch(Rectangle((-od / 2, y_end), od, H + ext - y_end, fc=METAL, ec="k", alpha=0.75))
    ax2.text(-H - ext / 2, Y1 - 3.5, "Port 1\nx-pol", ha="center", va="top", fontsize=9, fontweight="bold")
    ax2.text(3.5, H + ext / 2, "Port 2  y-pol", ha="left", va="center", fontsize=9, fontweight="bold")
    ax2.text(-22, Y1 + 2.0, "coax (under the board)", ha="center", va="bottom", fontsize=7.5)
    xd0 = V["ms_len1"] + V["coax_gap"]
    ax2.add_patch(Rectangle((xd0, Y1 - od / 2), H + ext - xd0, od, fc=METAL, ec="k", alpha=0.75, hatch="//"))
    ax2.text(24, Y1 + 2.0, "mirror cable (under)", ha="center", va="bottom", fontsize=7.5)
else:
    ax2.add_patch(Rectangle((-H - V["sma_len"], Y1 - V["sma_body"] / 2), V["sma_len"], V["sma_body"], fc=METAL, ec="k"))
    ax2.add_patch(Rectangle((-V["sma_body"] / 2, H), V["sma_body"], V["sma_len"], fc=METAL, ec="k"))
    ax2.text(-H - V["sma_len"] / 2, Y1 - 5.5, "Port 1\nx-pol", ha="center", va="top", fontsize=9, fontweight="bold")
    ax2.text(5.5, H + V["sma_len"] / 2, "Port 2  y-pol", ha="left", va="center", fontsize=9, fontweight="bold")
ax2.annotate("orientation chamfer\n(all boards, same corner)", (H - 1, H - 1), (H + 2, H + 9), fontsize=8,
             arrowprops=dict(arrowstyle="->", lw=0.8))
ax2.annotate("", (-HC, -H - 4), (HC, -H - 4), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax2.text(0, -H - 5, "%.0f mm (hole centers, 3.2 mm holes)" % (2 * HC), ha="center", va="top", fontsize=8)
ax2.annotate("", (-H, -H - 10), (H, -H - 10), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax2.text(0, -H - 11, "%.0f mm square boards" % (2 * H), ha="center", va="top", fontsize=8)
ax2.set_xlim(-H - 14, H + 14)
ax2.set_ylim(-H - 17, H + 14)
ax2.set_aspect("equal")
ax2.set_xlabel("x (mm)")
ax2.set_ylabel("y (mm)")
ax2.grid(True, ls=":", alpha=0.3)
ax2.set_title("B. Top view of the assembled stack", fontsize=11, fontweight="bold", loc="left")

# --- Assembly steps ---
steps = [
    "C. Assembly",
    "",
    "0. Measure the feed board thickness: %.2f +/- 0.05 mm. A thinner" % V["sub1_h"],
    "    board can leave port 1 above -10 dB near 3.3 GHz; it is fixed",
    "    after measurement by trimming the port-1 stub (README).",
    "1. Check every spacer with calipers: %.2f +/- 0.1 mm" % V["air_h1"],
    "    (ground-patch) and %.2f +/- 0.1 mm (patch-metasurface);" % V["air_gap"],
    "    a %.2f mm spacer may be a 4.5 mm spacer + 0.25 mm washer." % V["air_gap"],
] + ([
    "2. Each port: cut the semi-rigid coax square and strip %.1f mm of" % (V["coax_gap"] + 0.6),
    "    shield and PTFE. Lay it on its ground strip (bottom side), the",
    "    shield ending %.0f mm short of the trace; solder the shield along" % V["coax_gap"],
    "    the strip, bend the centre conductor up onto the trace start",
    "    and solder it. Keep both joints small.",
    "2b. Mirror cable: solder a 2.2 mm solid copper rod, %.1f mm long," % (V["gnd_size"] / 2 + V["coax_ext"] - V["ms_len1"] - V["coax_gap"]),
    "    along the strip on the +x side ('MIRROR CABLE'), starting",
    "    %.1f mm from the board centre and overhanging the edge by %.0f mm." % (V["ms_len1"] + V["coax_gap"], V["coax_ext"]),
    "    It carries no signal; fillet it like the port-1 coax shield.",
] if COAX else [
    "2. Solder both SMA edge jacks to the feed board: centre pin on the",
    "    feed line (bottom side), ground legs on the top ground plane",
    "    and on the bottom ground pads. Keep the solder fillet small.",
]) + [
    "3. Lay the feed board ground side UP, chamfer at the +x +y corner.",
    "4. Add a %.2f mm spacer on each hole, then the patch board with" % V["air_h1"],
    "    its copper (patch) facing DOWN, chamfer on the same corner.",
    "5. Add a %.2f mm spacer on each hole, then the metasurface board," % V["air_gap"],
    "    copper (cells) facing DOWN, chamfer on the same corner.",
    "6. Insert the nylon M3 x 14 screws from the top, add the nuts",
    "    below the feed board, tighten by hand (nylon strips easily).",
    "7. Measure the gap at all four corners. Shim with 0.1-0.25 mm",
    "    nylon/PTFE washers if any corner is out of tolerance.",
    "8. Never use metal standoffs, screws or nuts (simulated: up to",
    "    1.1 dB less gain and a wider, distorted H-plane beam).",
    "9. Keep both coax cables flat on the underside up to the board",
    "    edge, then lead them away behind the antenna.",
    "",
    "Orientation check: with all chamfers aligned and the copper of the",
    "patch and metasurface boards facing down, the long patch side",
    "(%.2f mm) runs along x, the direction of the port-1 feed." % V["patch_l"],
    "The patch is printed %.2f mm off-centre toward the port-1 side" % abs(V["patch_dx"]),
    "(-x); this is intended and set by the artwork.",
    "",
    "Top view: dashed = patch %.2f x %.2f mm; blue squares =" % (V["patch_l"], V["patch_w"]),
    "metasurface cells %g x %g mm, %g mm gaps; black = ground-plane" % (V["ms_wx"], V["ms_wy"], V["ms_gap"]),
    "slots; blue lines = feed lines; circles = screw heads.",
]
ax3.axis("off")
ax3.text(0.0, 1.0, "\n".join(steps), va="top", ha="left", fontsize=8.2, family="monospace",
         transform=ax3.transAxes)
fig.suptitle("FR4 dual-polarized patch antenna (5G n78), Iteration 4 - assembly drawing", fontsize=14, fontweight="bold", y=0.99)
for ext in ("png", "pdf"):
    fig.savefig(os.path.join(HERE, "assembly_drawing." + ext))
print("Saved production\\assembly_drawing.png / .pdf")
