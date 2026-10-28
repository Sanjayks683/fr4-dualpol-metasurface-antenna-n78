"""Labelled layer-by-layer figures of the final HFSS model (Sym_p9_final) and the matching component tables.
Coordinates are model millimetres read back from HFSS (objects.json); every one of the 45 model objects must appear in
some table, which is asserted at the end. Output: fig_*.png and figures.json (captions, tables) in ./out."""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from labelkit import View, FitView, render, top, front, right, iso, proj_box  # noqa: E402

OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
INV = json.load(open(os.path.join(HERE, "objects.json")))
OBJ = INV["objects"]


def pts(names):
    p = []
    for n in names:
        p += OBJ[n]["vertices"] + OBJ[n]["face_centres"]
    return p


def view(key, proj, kept=None, **kw):
    kept = kept or INV["views"][key]["kept"]
    fname = os.path.join(HERE, key + "_hi.png")
    return View(fname, proj, proj_box(proj, pts(kept)), **kw)


ALL = [n for n in OBJ if n != "Air_Box"]
P1V = ["Port1_Via_%d" % i for i in range(1, 7)]
P2V = ["Port2_Via_%d" % i for i in range(1, 6)]
DV = ["Dummy_Via_%d" % i for i in range(1, 7)]
CELLS = ["MS_Cell_%d_%d" % (i, j) for j in (2, 1, 0) for i in (0, 1, 2)]   # row by row from +y, left to right
CORNERS = [(-31, -31), (-31, 31), (31, -31), (31, 31)]
X0 = [(0, -36.5, 0), (0, 36.5, 0)]
figs = []


_wm_raw = Image.open(os.path.join(HERE, "v4_ground_plane_hi.png")).convert("RGB")
_wm = _wm_raw.crop((int(_wm_raw.width * 0.88), 0, _wm_raw.width, int(_wm_raw.height * 0.07)))
_a = np.asarray(_wm.convert("L")) < 242
_ys, _xs = np.nonzero(_a)
WATERMARK = _wm.crop((_xs.min() - 6, _ys.min() - 6, _xs.max() + 6, _ys.max() + 6))   # Ansys Student mark, as exported


def fig(key, caption, image, rows, note=None):
    out = os.path.join(OUT, "fig_%s.png" % key)
    framed = Image.new("RGB", (image.width, image.height + WATERMARK.height + 20), "white")
    framed.paste(image, (0, WATERMARK.height + 20))
    framed.paste(WATERMARK, (image.width - WATERMARK.width - 10, 10))   # keep the Student-licence watermark, clear of the drawing
    image = framed
    image.save(out, dpi=(300, 300))
    figs.append({"key": key, "caption": caption, "image": out, "rows": rows, "note": note})


def via_tags(names, dy):
    t = []
    for k, n in enumerate(names):
        c = np.mean(OBJ[n]["vertices"], 0)
        t.append(("%d" % (k + 1), (c[0], c[1], c[2]), 0, dy if k % 2 == 0 else -dy))
    return t


# ---------------------------------------------------------------- 1. assembled model (isometric)
v = view("v0_assembly_iso", iso, pad=60)
img = render(v, [
    ("A", (-34, -10, 10.1), "L"), ("B", (-4.5, 10, 9.3), None), ("C", (-34, -10, 4.8), "L"),
    ("D", (12, -12, 4), None), ("E", (-34, -10, -0.8), "L"), ("F", (35, 5, 0), "R"),
    ("G", (-40, -6, -1.9), "L"), ("H", (0, 40, -1.9), "R"), ("I", (40, -6, -1.9), "R"),
    ("J", [(31, 31, 12.5), (31, -31, 12.5)], "R")],
    axes="Isometric view, air box hidden (FR4 shown semi-transparent)")
fig("assembly", "Assembled antenna model in HFSS with its principal parts labelled", img, [
    ["A", "Metasurface board", "Substrate_MS", "FR4, εr 4.4, tan δ 0.02", "70 × 70 × 0.8 mm; z = 9.3–10.1 mm"],
    ["B", "Metasurface cells (3 × 3)", "MS_Cell_0_0 … MS_Cell_2_2", "Copper sheet, 35 µm", "Printed on the underside of A; see Fig. 3.8"],
    ["C", "Patch board", "Substrate_Patch", "FR4", "70 × 70 × 0.8 mm; z = 4.0–4.8 mm"],
    ["D", "Radiating patch", "Radiating_Patch", "Copper sheet, 35 µm", "29.25 × 27.0 mm on the underside of C"],
    ["E", "Feed board", "Substrate_Feed", "FR4", "70 × 70 × 0.8 mm; z = −0.8–0 mm"],
    ["F", "Ground plane with two coupling slots", "Ground_Plane", "Copper sheet, 35 µm", "Top face of E (z = 0); see Fig. 3.6"],
    ["G", "Port-1 semi-rigid coax", "Port1_Coax_Shield, Port1_Coax_PTFE, Port1_Coax_Pin", "Copper, PTFE, copper", "Along y = −6 mm from x = −45 mm"],
    ["H", "Port-2 semi-rigid coax", "Port2_Coax_Shield, Port2_Coax_PTFE, Port2_Coax_Pin", "Copper, PTFE, copper", "Along x = 0 from y = +45 mm"],
    ["I", "Passive mirror cable", "Dummy_Coax_Shield", "Copper rod", "Mirror of G about x = 0; no pin, no port"],
    ["J", "Corner spacer stacks (4)", "Spacer_1 … Spacer_4", "Nylon PA66 (εr 3.2)", "At (±31, ±31) mm; see Fig. 3.9"],
])

# ---------------------------------------------------------------- 2. elevations (front xz, side yz)
SIDE = dict(axes=None)
va = view("v1_assembly_front", front, pad=60, pad_y=330)
ia = render(va, [
    ("A", (-15, 0, 10.1), "L"), ("B", (-9.5, 0, 9.3), "L"), ("C", (15, 0, 4.8), "R"), ("D", (-12, 0, 4.0), "L"),
    ("E", (20, 0, -0.4), "R"), ("F", (-22, 0, 0), "L"), ("G", (-4, 0, -0.8), "L"), ("H", (-38, 0, -1.9), "L"),
    ("I", (0, 0, -1.9), "R"), ("J", (38, 0, -1.9), "R"), ("K", (31, 0, 7), "R"), ("L", (31, 0, 11.3), "R"),
    ("M", (-31, 0, -2.0), "L")],
    dims=[((8, 0, 0), (8, 0, 4.0), "4.0 mm air"), ((8, 0, 4.8), (8, 0, 9.3), "4.5 mm air")], scale_mm=10,
    axes="(a) Front elevation, x to the right, z up")
vb = view("v2_assembly_right", right, pad=60, pad_y=330)
ib = render(vb, [
    ("A", (0, -15, 10.1), "L"), ("C", (0, 15, 4.8), "R"), ("E", (0, 22, -0.4), "R"), ("N", (0, 10, -0.8), "R"),
    ("H", (0, -6, -1.9), "L"), ("J", (0, -6, -2.6), "L"), ("I", (0, 38, -1.9), "R"), ("K", (0, -31, 7), "L"),
    ("L", (0, 31, 11.3), "R"), ("M", (0, -31, -2.0), "L")],
    dims=[((0, 8, 0), (0, 8, 4.0), "4.0 mm air"), ((0, 8, 4.8), (0, 8, 9.3), "4.5 mm air")],
    scale_mm=10, axes="(b) Side elevation, y to the right, z up")
w = max(ia.width, ib.width)
both = Image.new("RGB", (w, ia.height + ib.height), "white")
both.paste(ia, ((w - ia.width) // 2, 0))
both.paste(ib, ((w - ib.width) // 2, ia.height))
fig("elevations", "Front and side elevations of the layer stack with heights and hardware labelled", both, [
    ["A", "Metasurface board", "Substrate_MS", "FR4", "z = 9.3–10.1 mm"],
    ["B", "Metasurface cells", "MS_Cell_0_0 … 2_2", "Copper", "Underside of A, z = 9.3 mm"],
    ["C", "Patch board", "Substrate_Patch", "FR4", "z = 4.0–4.8 mm"],
    ["D", "Radiating patch", "Radiating_Patch", "Copper", "Underside of C, z = 4.0 mm"],
    ["E", "Feed board", "Substrate_Feed", "FR4", "z = −0.8–0 mm"],
    ["F", "Ground plane", "Ground_Plane", "Copper", "Top of E, z = 0"],
    ["G", "Port-1 microstrip", "FeedLine_Port1", "Copper", "Underside of E, z = −0.8 mm"],
    ["N", "Port-2 microstrip", "FeedLine_Port2", "Copper", "Underside of E, z = −0.8 mm"],
    ["H", "Port-1 coax", "Port1_Coax_Shield", "Copper", "2.2 mm square shield, z = −3.0 to −0.8 mm"],
    ["I", "Port-2 coax", "Port2_Coax_Shield", "Copper", "Seen end-on in (a), along y in (b)"],
    ["J", "Mirror cable", "Dummy_Coax_Shield", "Copper", "x = +10.5 to +46 mm, y = −6 mm; behind H in (b)"],
    ["K", "Nylon spacers (lower 4.0 mm, upper 4.5 mm)", "Spacer_1 … Spacer_4", "Nylon PA66", "Set the two air gaps"],
    ["L", "M3 screw head", "Part of Spacer_k", "Nylon PA66", "z = 10.1–12.5 mm"],
    ["M", "M3 nut", "Part of Spacer_k", "Nylon PA66", "z = −3.2 to −0.8 mm"],
], note="Air gaps: 4.0 mm between ground plane and patch board, 4.5 mm between patch board and metasurface board. "
        "Total height of the boards: 10.9 mm.")

# ---------------------------------------------------------------- 3. Layer 1, feed-board underside
v = view("v3_feed_underside", top, pad=60)
img = render(v, [
    ("A", (22, 22, -0.8), ("off", 1.5, -1.5)), ("B", (-5, -6, -0.8), ("off", 0, -2.6)),
    ("C", (3, -6, -0.8), ("off", 0, -2.6)), ("D", (0, 13.6, -0.8), ("off", 2.6, 0)),
    ("E", (0, 11, -0.8), ("off", -2.6, 0.6)), ("F", (0, 7, -0.8), ("off", 2.6, 0)),
    ("G", (-25, -6, -0.8), ("off", 0, 2.6)), ("H", (0, 25.6, -0.8), ("off", -2.6, 0)),
    ("I", (25, -6, -0.8), ("off", 0, 2.6)), ("J", (-19.1, -6, -0.8), ("off", 0, -2.8)),
    ("K", (0, 23.6, -0.8), ("off", 2.6, 0)), ("L", (19.1, -6, -0.8), ("off", 0, -2.8)),
    ("M", [(-31, -31, 0), (31, -31, 0)], ("off", 0, 0)), ("N", (-9.2, -6, -0.8), ("off", 0, 2.6)),
    ("O", (0, 13.9, -0.8), ("off", -2.6, -0.6)), ("P", (-45, -6, -1.9), ("off", 0, 2.6)),
    ("Q", (0, 45, -1.9), ("off", 2.6, 0))],
    tags=via_tags(P1V, 0.9) + via_tags(P2V, 0) + via_tags(DV, 0.9), lines=[((0, -36.5, 0), (0, 4, 0))],
    scale_mm=10, col_w=60, axes="Layer 1 underside, viewed from +z through the feed board; dashed: x = 0")
fig("layer1_feed", "Layer 1, feed-board underside: feed lines, coaxial feeds, mirror cable and stitching vias", img, [
    ["A", "Feed board", "Substrate_Feed", "FR4, 0.8 mm", "70 × 70 mm, centred on the origin"],
    ["B", "Port-1 microstrip line", "FeedLine_Port1", "Copper, 1.53 mm wide (50 Ω)", "y = −6 mm, x = −9.5 to 0 mm"],
    ["C", "Port-1 open stub (same copper as B)", "FeedLine_Port1", "Copper", "6.0 mm beyond the slot-1 centre"],
    ["D", "Port-2 launch pad", "FeedLine_Port2", "Copper", "2.5 × 1.5 mm at the line start"],
    ["E", "Port-2 microstrip line", "FeedLine_Port2", "Copper, 1.53 mm wide", "x = 0, y = 14.0 to 9.0 mm"],
    ["F", "Port-2 open stub", "FeedLine_Port2", "Copper", "3.75 mm beyond the slot-2 centre"],
    ["G", "Port-1 coax shield on its ground strip", "Port1_Coax_Shield", "Copper", "3 mm strip, ends 1 mm before B"],
    ["H", "Port-2 coax shield on its ground strip", "Port2_Coax_Shield", "Copper", "3 mm strip, ends 1 mm before D"],
    ["I", "Mirror-cable shield on its own strip", "Dummy_Coax_Shield", "Copper", "Mirror of G about x = 0"],
    ["J1–J6", "Port-1 stitching vias", "Port1_Via_1 … Port1_Via_6", "Copper, 0.6 mm", "Every 4 mm, x = −11.1 to −31.1 mm"],
    ["K1–K5", "Port-2 stitching vias", "Port2_Via_1 … Port2_Via_5", "Copper, 0.6 mm", "Every 4 mm, y = 15.6 to 31.6 mm"],
    ["L1–L6", "Mirror-cable stitching vias", "Dummy_Via_1 … Dummy_Via_6", "Copper, 0.6 mm", "Every 4 mm, x = 11.1 to 31.1 mm"],
    ["M", "Spacer clearance holes (4)", "Cut from Substrate_Feed", "—", "At (±31, ±31) mm"],
    ["N", "Port-1 pin-to-line junction", "Port1_Coax_Pin (riser)", "Copper, 0.51 mm pin", "Pin bends up onto B at x = −9.5 mm"],
    ["O", "Port-2 pin-to-line junction", "Port2_Coax_Pin (riser)", "Copper, 0.51 mm pin", "Pin bends up onto D at y = 14 mm"],
    ["P", "Wave port 1 (excitation)", "Port1 (coax end face)", "—", "x = −45 mm, 10 mm outside the board"],
    ["Q", "Wave port 2 (excitation)", "Port2 (coax end face)", "—", "y = +45 mm, 10 mm outside the board"],
], note="Numbers 1–6 beside the vias give the via index in each row, counted from the junction outwards.")

# ---------------------------------------------------------------- 4. Layer 1, ground plane (feed-board top)
v = view("v4_ground_plane", top, pad=60)
img = render(v, [
    ("A", (22, -22, 0), "R"), ("B", (0, -6, 0), "L"), ("C", [(0, 2.6, 0), (0, -14.6, 0)], "R"),
    ("D", (6, 9, 0), "R"), ("E", [(-31, 31, 0), (-31, -31, 0)], "L"), ("F", (-22, 22, 0), "L")],
    lines=[X0[0:2]], scale_mm=10, axes="Layer 1 top, viewed from +z; dashed: symmetry plane x = 0")
fig("layer1_ground", "Layer 1, feed-board top: ground plane with the two coupling slots", img, [
    ["A", "Ground plane", "Ground_Plane", "Copper 35 µm, 1 µm roughness", "70 × 70 mm at z = 0"],
    ["B", "Slot 1 (port 1, H-shaped)", "Cut from Ground_Plane", "—", "17.25 × 1.5 mm along y, centre (0, −6) mm"],
    ["C", "Slot-1 end arms", "Cut from Ground_Plane", "—", "2 mm arms at both ends; add coupling without length"],
    ["D", "Slot 2 (port 2)", "Cut from Ground_Plane", "—", "21.5 × 1.5 mm along x, centre (0, +9) mm"],
    ["E", "Spacer clearance holes (4)", "Cut from Ground_Plane", "—", "At (±31, ±31) mm"],
    ["F", "Feed-board FR4 seen through the openings", "Substrate_Feed", "FR4", "—"],
], note="Both slots are centred on x = 0, which gives port 1 an odd and port 2 an even field about that plane.")

# ---------------------------------------------------------------- 5. Layer 2, patch board
v = view("v5_patch_layer", top, pad=60)
img = render(v, [
    ("A", (22, -22, 4), "R"), ("B", (-8, 6, 4), "L"), ("C", [(-31, 31, 4), (-31, -31, 4)], "L")],
    tags=[("29.25 mm", (-0.45, -11.5, 4), 0, 0), ("27.0 mm", (11.0, 0, 4), 0, 0)],
    lines=[X0[0:2]], scale_mm=10, axes="Layer 2, viewed from +z; dashed: x = 0 (patch centre at x = −0.45 mm)")
fig("layer2_patch", "Layer 2, patch board: radiating patch printed on the underside", img, [
    ["A", "Patch board", "Substrate_Patch", "FR4, 0.8 mm", "70 × 70 mm, z = 4.0–4.8 mm"],
    ["B", "Radiating patch", "Radiating_Patch", "Copper 35 µm", "29.25 (x) × 27.0 (y) mm, centre (−0.45, 0) mm"],
    ["C", "Spacer clearance holes (4)", "Cut from Substrate_Patch", "—", "At (±31, ±31) mm"],
], note="The 0.45 mm offset of the patch towards −x is the printed compensation; together with the mirror cable it "
        "raises isolation from 45.8 to 54.0 dB.")

# ---------------------------------------------------------------- 6. Layer 3, metasurface board
v = view("v6_metasurface", top, pad=60)
cell_tags = []
for k, n in enumerate(CELLS):
    c = np.mean(OBJ[n]["vertices"], 0)
    cell_tags.append(("M%d" % (k + 1), (c[0], c[1], c[2]), 0, 0))
img = render(v, [("A", (22, -22, 9.3), "R"), ("B", (-9.5, 10, 9.3), "L"),
                 ("C", [(-31, 31, 9.3), (-31, -31, 9.3)], "L"), ("D", (4.75, 0, 9.3), "R")],
             tags=cell_tags, scale_mm=10, axes="Layer 3, viewed from +z")
fig("layer3_ms", "Layer 3, metasurface board: 3 × 3 array of rectangular cells", img, [
    ["A", "Metasurface board", "Substrate_MS", "FR4, 0.8 mm", "70 × 70 mm, z = 9.3–10.1 mm"],
    ["B / M1–M9", "Metasurface cells (9)", "MS_Cell_0_2, 1_2, 2_2, 0_1, 1_1, 2_1, 0_0, 1_0, 2_0",
     "Copper 35 µm", "9.0 (x) × 9.5 (y) mm each; M1–M9 run row by row from +y"],
    ["C", "Spacer clearance holes (4)", "Cut from Substrate_MS", "—", "At (±31, ±31) mm"],
    ["D", "Inter-cell gap", "—", "—", "0.5 mm; array 28.0 × 29.5 mm, centred on the origin"],
])

# ---------------------------------------------------------------- 7. one spacer stack
raw = os.path.join(HERE, "v7_spacer_stack_fit_sq.png")
v = View(raw, front, proj_box(front, pts(["Spacer_1"])), pad=60)
img = render(v, [("A", (-31, 0, 11.3), "R"), ("B", (-31, 0, 7.05), "R"), ("C", (-31, 0, 2.0), "R"),
                 ("D", (-31, 0, -2.0), "R"), ("E", (-31, 0, 9.7), "L"), ("F", (-31, 0, 4.4), "L"),
                 ("G", (-31, 0, -0.4), "L")], fs=60, scale_mm=2, axes="Front elevation of Spacer_1")
fig("spacer", "One corner spacer stack (boards hidden) with its parts labelled", img, [
    ["A", "M3 screw head", "Spacer_1 (united stack)", "Nylon PA66", "Above the metasurface board, 2.4 mm"],
    ["B", "Upper spacer", "Spacer_1", "Nylon PA66", "4.5 mm, patch board to metasurface board"],
    ["C", "Lower spacer", "Spacer_1", "Nylon PA66", "4.0 mm, feed board to patch board"],
    ["D", "M3 nut", "Spacer_1", "Nylon PA66", "Below the feed board, 2.4 mm"],
    ["E", "Screw shank in the metasurface-board hole", "Spacer_1", "Nylon PA66, 3 mm", "z = 9.3–10.1 mm"],
    ["F", "Screw shank in the patch-board hole", "Spacer_1", "Nylon PA66, 3 mm", "z = 4.0–4.8 mm"],
    ["G", "Screw shank in the feed-board hole", "Spacer_1", "Nylon PA66, 3 mm", "z = −0.8–0 mm"],
], note="Spacer_1 to Spacer_4 are identical; each is one united nylon object in HFSS. Metal hardware would cost up to "
        "1.1 dB of isolation, so nylon is specified.")

# ---------------------------------------------------------------- 8. port-1 coax-to-microstrip transition
raw = os.path.join(HERE, "v8_port1_transition_fit_sq.png")
a = np.asarray(Image.open(raw).convert("RGB")).astype(int)
purple = (a[..., 0] > 120) & (a[..., 2] > 170) & (a[..., 1] < 110)
cols = purple.any(0)
edges = np.flatnonzero(np.diff(np.r_[0, cols.astype(int), 0]))
cents = []
for c0, c1 in zip(edges[::2], edges[1::2]):   # each via occupies its own run of columns
    ys, xs = np.nonzero(purple[:, c0:c1])
    if len(xs) > 2000:
        cents.append((ys.mean(), xs.mean() + c0))
vias = sorted(P1V, key=lambda n_: np.mean(OBJ[n_]["vertices"], 0)[0])[-len(cents):]   # visible: those nearest x = 0
pairs = [(tuple(np.mean(OBJ[n_]["vertices"], 0)), (c[1], c[0])) for n_, c in zip(vias, cents)]
v = FitView(raw, iso, pairs, pad=0)
assert v.check < 25, v.check
img = render(v, [("A", (-24, -7.1, -3.0), "L"), ("B", (-11.6, -6, -1.9), ("off", -3.2, 2.4)),
                 ("C", (-10.0, -6, -1.9), ("off", -0.6, 3.4)), ("D", (-9.25, -6, -1.35), ("off", 2.4, 2.6)),
                 ("E", (-8.4, -6, -0.8), ("off", 2.6, -1.6)), ("F", (-15.1, -6, 0), "L"),
                 ("G", (-21.1, -5.25, -0.8), "L")], fs=60, axes="Isometric close-up; shield shown transparent")
fig("port1_transition", "Port-1 coaxial feed and its transition to the microstrip (close-up)", img, [
    ["A", "Coax outer shield", "Port1_Coax_Shield", "Copper (2.2 mm square model of 0.086 in cable)", "Ends 1 mm before the line"],
    ["B", "PTFE dielectric", "Port1_Coax_PTFE", "PTFE, εr 2.1, 1.68 mm", "Inside A, ~49 Ω line"],
    ["C", "Centre pin", "Port1_Coax_Pin", "Copper, 0.51 mm", "Runs to x = −9.0 mm"],
    ["D", "Pin riser (bend-up)", "Port1_Coax_Pin (united)", "Copper", "~1 nH; compensated by the 9.5 mm line"],
    ["E", "Microstrip start", "FeedLine_Port1", "Copper, 1.53 mm", "Underside of the feed board"],
    ["F", "Stitching vias", "Port1_Via_1 … _6", "Copper, 0.6 mm, 4 mm pitch", "Tie the shield strip to the ground plane"],
    ["G", "Ground strip (top face of the shield)", "Port1_Coax_Shield", "Copper, 3 mm wide", "Soldered to the shield"],
], note="Port 2 uses the same transition, rotated to run along y; its launch pad replaces the extra line length.")

# ---------------------------------------------------------------- 9. simulation domain
vbox = View(os.path.join(HERE, "v9b_simulation_front_hi.png"), front, proj_box(front, pts(list(OBJ))), pad=60)
img = render(vbox, [("A", (-50, 0, 25), "L"), ("B", [(0, 0, 37.1), (62, 0, 15)], "R"),
                    ("C", (-45, 0, -1.9), "L"), ("D", (0, 0, -1.9), "R"), ("E", (12, 0, 5), "R")],
             dims=[((35, 0, 5), (62, 0, 5), "27 mm"), ((-20, 0, 10.1), (-20, 0, 37.1), "27 mm"),
                   ((-20, 0, -0.8), (-20, 0, -27.8), "27 mm")],
             scale_mm=20, axes="Front elevation of the full simulation model")
fig("domain", "Simulation domain: air box, radiation boundary and wave ports", img, [
    ["A", "Air box (solution region)", "Air_Box", "Vacuum", "124 × 124 × 64.9 mm"],
    ["B", "Radiation boundary on all six faces", "Rad_Boundary", "—", "27 mm (≥ λ/4 at 2.8 GHz) from the antenna"],
    ["C", "Wave port 1", "Port1", "—", "Coax end face at x = −45 mm"],
    ["D", "Wave port 2 (seen end-on)", "Port2", "—", "Coax end face at y = +45 mm"],
    ["E", "Antenna (Figs. 3.3–3.10)", "All other objects", "—", "Copper sheets: Finite Conductivity, 35 µm, 1 µm"],
], note="Boundaries in the model: Metal_Ground, Metal_Patch, Metal_Feeds and Metal_Metasurface assign 35 µm copper "
        "with 1 µm roughness to the printed sheets; coax shields, pins and vias are perfect conductors.")

# ---------------------------------------------------------------- coverage: every HFSS object is in some table
listed = " ".join(" ".join(r[2] for r in f["rows"]) for f in figs)
missing = []
for n in OBJ:
    stem = n.rsplit("_", 1)[0] if n.split("_")[-1].isdigit() else n
    ok = n in listed or (n.startswith("MS_Cell") and "MS_Cell_" in listed) or \
        (n.startswith(("Port1_Via", "Port2_Via", "Dummy_Via", "Spacer_")) and stem + "_1" in listed)
    if not ok:
        missing.append(n)
assert not missing, missing
json.dump(figs, open(os.path.join(OUT, "figures.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("figures:", len(figs), "objects covered:", len(OBJ))
for f in figs:
    print(f["key"], Image.open(f["image"]).size, len(f["rows"]), "rows")
