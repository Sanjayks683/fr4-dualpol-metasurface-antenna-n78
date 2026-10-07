r"""
Independent check of the generated fabrication files: parses the Gerber and Excellon files back, rasterizes them,
compares copper areas and probe points with values computed directly from fr4_design_values.py, and renders
preview images of every board as seen from the top.
Location: C:\Users\Slegion\Documents\Ansoft\Fabrication\verify_and_preview.py
Run after generate_fabrication_files.py:  py -3.11 Fabrication\verify_and_preview.py
"""
import math
import os
import re
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ns = {}
with open(os.path.join(ROOT, "fr4_design_values.py")) as f:
    exec(f.read(), ns)
V = {k: float(v[:-2]) for k, v in ns["DESIGN_VARS"] + ns["HARDWARE_VARS"] if v.endswith("mm")}
Y1 = ns["SLOT1_Y_MM"]

PX = 25.0                 # pixels per mm (0.04 mm resolution)
EXT = 36.0                # rendered window: -EXT..EXT mm
N = int(2 * EXT * PX)


def to_px(x, y):
    return ((x + EXT) * PX, (EXT - y) * PX)


def parse_primitives(path):
    """Ordered primitives of a Gerber file: ('poly', dark, Nx2 array) and ('circle', dark, (x, y, r))."""
    prims, aps, cur, dark, region, pts = [], {}, None, True, False, []
    text = open(path).read()
    fs = re.search(r"%FSLAX(\d)(\d)Y\d\d\*%", text)
    scale = 10.0 ** -int(fs.group(2)) if fs else 1e-6
    for m in re.finditer(r"%ADD(\d+)C,([\d.]+)\*%", text):
        aps[int(m.group(1))] = float(m.group(2))
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("%LPD"):
            dark = True
        elif line.startswith("%LPC"):
            dark = False
        elif line == "G36*":
            region, pts = True, []
        elif line == "G37*":
            prims.append(("poly", dark, np.array(pts[:-1] if pts[0] == pts[-1] else pts)))
            region = False
        else:
            m = re.match(r"^D(\d+)\*$", line)
            if m and int(m.group(1)) >= 10:
                cur = aps[int(m.group(1))]
                continue
            m = re.match(r"^X(-?\d+)Y(-?\d+)D0([123])\*$", line)
            if not m:
                continue
            x, y = int(m.group(1)) * scale, int(m.group(2)) * scale
            if region:
                pts.append((x, y))
            elif m.group(3) == "3":
                prims.append(("circle", dark, (x, y, cur / 2)))
    return prims


def inside(prims, xs, ys):
    """Painter's evaluation of copper at points (exact for the parsed geometry)."""
    xs, ys = np.atleast_1d(xs).astype(float), np.atleast_1d(ys).astype(float)
    state = np.zeros(xs.shape, dtype=bool)
    for kind, dark, g in prims:
        if kind == "poly":
            hit = MplPath(g).contains_points(np.c_[xs, ys])
        else:
            hit = (xs - g[0]) ** 2 + (ys - g[1]) ** 2 <= g[2] ** 2
        state[hit] = dark
    return state


def exact_area(prims, sub=200):
    """Area by coordinate compression: cells between all primitive edges are uniform unless a circle or a
    slanted polygon edge crosses them; those cells are integrated on a sub x sub grid."""
    xs, ys, crossed = set(), set(), []
    for kind, dark, g in prims:
        if kind == "poly":
            xs.update(np.round(g[:, 0], 9)); ys.update(np.round(g[:, 1], 9))
            q = np.vstack([g, g[:1]])
            for (x0, y0), (x1, y1) in zip(q[:-1], q[1:]):
                if abs(x1 - x0) > 1e-9 and abs(y1 - y0) > 1e-9:
                    crossed.append((min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)))
        else:
            x, y, r = g
            xs.update([round(x - r, 9), round(x + r, 9)]); ys.update([round(y - r, 9), round(y + r, 9)])
            crossed.append((x - r, x + r, y - r, y + r))
    xs, ys = np.array(sorted(xs)), np.array(sorted(ys))
    if len(xs) < 2:
        return 0.0
    cx, cy = np.meshgrid((xs[:-1] + xs[1:]) / 2, (ys[:-1] + ys[1:]) / 2)
    w, h = np.meshgrid(np.diff(xs), np.diff(ys))
    total = (inside(prims, cx.ravel(), cy.ravel()) * (w * h).ravel()).sum()
    # replace crossed cells by a fine integration
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            if not any(a < x1 and b > x0 and c < y1 and d > y0 for a, b, c, d in crossed):
                continue
            u = x0 + (np.arange(sub) + 0.5) / sub * (x1 - x0)
            v = y0 + (np.arange(sub) + 0.5) / sub * (y1 - y0)
            U, W = np.meshgrid(u, v)
            fine = inside(prims, U.ravel(), W.ravel()).mean() * (x1 - x0) * (y1 - y0)
            coarse = inside(prims, [(x0 + x1) / 2], [(y0 + y1) / 2])[0] * (x1 - x0) * (y1 - y0)
            total += fine - coarse
    return total


def render_gerber(path):
    """Rasterize the Gerber subset written by generate_fabrication_files.py (for previews). Returns a bool image."""
    img = Image.new("1", (N, N), 0)
    dr = ImageDraw.Draw(img)
    scale, aps, cur, dark, region, pts, pos = 1e-6, {}, None, True, False, [], (0.0, 0.0)
    text = open(path).read()
    fs = re.search(r"%FSLAX(\d)(\d)Y\d\d\*%", text)
    if fs:
        scale = 10.0 ** -int(fs.group(2))
    for m in re.finditer(r"%ADD(\d+)C,([\d.]+)\*%", text):
        aps[int(m.group(1))] = float(m.group(2))
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("%LPD"):
            dark = True
        elif line.startswith("%LPC"):
            dark = False
        elif line == "G36*":
            region, pts = True, []
        elif line == "G37*":
            dr.polygon([to_px(x, y) for x, y in pts], fill=1 if dark else 0)
            region = False
        else:
            m = re.match(r"^D(\d+)\*$", line)
            if m and int(m.group(1)) >= 10:
                cur = aps[int(m.group(1))]
                continue
            m = re.match(r"^X(-?\d+)Y(-?\d+)D0([123])\*$", line)
            if not m:
                continue
            x, y, d = int(m.group(1)) * scale, int(m.group(2)) * scale, m.group(3)
            if region:
                pts.append((x, y))
            elif d == "3":
                r = cur / 2
                (cx, cy) = to_px(x, y)
                dr.ellipse([cx - r * PX, cy - r * PX, cx + r * PX, cy + r * PX], fill=1 if dark else 0)
            elif d == "1":
                dr.line([to_px(*pos), to_px(x, y)], fill=1 if dark else 0, width=max(1, int(round(cur * PX))))
            pos = (x, y)
    return np.array(img, dtype=bool)


def read_drill(path):
    if not os.path.exists(path):
        return []
    tools, cur, holes = {}, None, []
    for line in open(path):
        line = line.strip()
        m = re.match(r"^T(\d+)C([\d.]+)$", line)
        if m:
            tools[int(m.group(1))] = float(m.group(2))
            continue
        m = re.match(r"^T(\d+)$", line)
        if m:
            cur = tools.get(int(m.group(1)))
            continue
        m = re.match(r"^X(-?[\d.]+)Y(-?[\d.]+)$", line)
        if m and cur:
            holes.append((cur, float(m.group(1)), float(m.group(2))))
    return holes


def area(img):
    return img.sum() / PX ** 2


def probe(img, x, y):
    c, r = to_px(x, y)
    return bool(img[int(r), int(c)])


# --- Expected values, computed directly from the design values (not from the generator) ---
h, edge, cham, clear_d, hole_c = V["gnd_size"] / 2, 0.25, 2.0, 3.8, V["gnd_size"] / 2 - V["spacer_inset"]
inset_side = 2 * (h - edge)
leg = (h - edge) - (2 * h - cham - edge * math.sqrt(2) - (h - edge))
slot1 = V["slot1_w"] * V["slot1_l"] + 2 * V["slot1_arm"] * V["slot1_w"] - 2 * V["slot1_w"] * V["slot1_w"] / 2
slot2 = V["slot2_l"] * V["slot2_w"]
COAX = ns["FEED_MODEL"] == "coax"
if COAX:
    # short microstrips from the coax junctions + one 3.0 mm ground strip under each coax (vias lie inside them)
    x_j, y_j = -V["ms_len1"], V["slot2_y"] + V["ms_len2"]
    bottom = ((V["ms_len1"] + V["stub1_l"]) * V["w_feed"] + (V["ms_len2"] + V["stub2_l"]) * V["w_feed"]
              + (V["pad1_w"] - V["w_feed"]) * V["pad_l"] + (V["pad2_w"] - V["w_feed"]) * V["pad_l"]
              + ((h - edge) - (V["ms_len1"] + V["coax_gap"])) * 3.0 + ((h - edge) - (y_j + V["coax_gap"])) * 3.0)
else:
    # feed lines from the board edges + four 1.5 x 3.5 mm SMA ground pads
    bottom = (((h - edge) + V["stub1_l"]) * V["w_feed"] + ((h - edge) - (V["slot2_y"] - V["stub2_l"])) * V["w_feed"]
              + 4 * 1.5 * 3.5)
EXPECT = {
    ("FeedBoard", "GTL"): inset_side ** 2 - leg ** 2 / 2 - slot1 - slot2 - 4 * math.pi * (clear_d / 2) ** 2,
    ("FeedBoard", "GBL"): bottom,
    ("PatchBoard", "GBL"): V["patch_l"] * V["patch_w"],
    ("PatchBoard", "GTL"): 0.0,
    ("MetasurfaceBoard", "GBL"): 9 * V["ms_wx"] * V["ms_wy"],
    ("MetasurfaceBoard", "GTL"): 0.0,
}
# Probe points 0.01 mm either side of every critical edge: (board, layer, x, y, expected copper?, description)
E = 0.01
s1t, s1b = Y1 + V["slot1_l"] / 2, Y1 - V["slot1_l"] / 2
PROBES = []
def edge_pair(board, layer, x, y, dx, dy, what):
    """(x, y) lies on an edge; copper is expected on the side (x - dx, y - dy) and not on (x + dx, y + dy)."""
    PROBES.append((board, layer, x - dx * E, y - dy * E, True, what + " (copper side)"))
    PROBES.append((board, layer, x + dx * E, y + dy * E, False, what + " (open side)"))
F, P, M = "FeedBoard", "PatchBoard", "MetasurfaceBoard"
edge_pair(F, "GTL", V["slot1_w"] / 2, Y1, -1, 0, "slot 1 bar +x edge")
edge_pair(F, "GTL", -V["slot1_w"] / 2, Y1, 1, 0, "slot 1 bar -x edge")
edge_pair(F, "GTL", V["slot1_arm"] / 2, s1t, -1, 0, "slot 1 top arm +x end")
edge_pair(F, "GTL", 0.0, s1t + V["slot1_w"] / 2, -1 * 0, -1, "slot 1 top arm outer edge")
edge_pair(F, "GTL", 0.0, s1b - V["slot1_w"] / 2, 0, 1, "slot 1 bottom arm outer edge")
edge_pair(F, "GTL", V["slot2_l"] / 2, V["slot2_y"], -1, 0, "slot 2 +x end")
edge_pair(F, "GTL", -V["slot2_l"] / 2, V["slot2_y"], 1, 0, "slot 2 -x end")
edge_pair(F, "GTL", 0.0, V["slot2_y"] + V["slot2_w"] / 2, 0, -1, "slot 2 +y edge")
edge_pair(F, "GTL", 0.0, V["slot2_y"] - V["slot2_w"] / 2, 0, 1, "slot 2 -y edge")
PROBES.append((F, "GTL", hole_c, hole_c, False, "screw clearance at (+31, +31)"))
PROBES.append((F, "GTL", 20.0, -20.0, True, "solid ground"))
edge_pair(F, "GBL", V["stub1_l"], Y1, 1, 0, "feed 1 stub end")
edge_pair(F, "GBL", 0.0, Y1 + V["w_feed"] / 2, 0, 1, "feed 1 +y edge at the slot")
edge_pair(F, "GBL", 0.0, Y1 - V["w_feed"] / 2, 0, -1, "feed 1 -y edge at the slot")
edge_pair(F, "GBL", 0.0, V["slot2_y"] - V["stub2_l"], 0, -1, "feed 2 stub end")
edge_pair(F, "GBL", V["w_feed"] / 2, V["slot2_y"], 1, 0, "feed 2 +x edge at the slot")
edge_pair(F, "GBL", -V["w_feed"] / 2, V["slot2_y"], -1, 0, "feed 2 -x edge at the slot")
if COAX:
    edge_pair(F, "GBL", x_j, Y1, -1, 0, "feed 1 start at the coax junction")
    edge_pair(F, "GBL", x_j + V["pad_l"] / 2, Y1 + V["pad1_w"] / 2, 0, 1, "port-1 launch pad +y edge")
    edge_pair(F, "GBL", V["pad2_w"] / 2, y_j - V["pad_l"] / 2, 1, 0, "port-2 launch pad +x edge")
    edge_pair(F, "GBL", x_j - V["coax_gap"], Y1, 1, 0, "port-1 coax ground strip end")
    edge_pair(F, "GBL", -20.0, Y1 + 1.5, 0, 1, "port-1 coax ground strip +y edge")
    edge_pair(F, "GBL", 0.0, y_j, 0, 1, "feed 2 start at the coax junction")
    edge_pair(F, "GBL", 0.0, y_j + V["coax_gap"], 0, -1, "port-2 coax ground strip end")
    edge_pair(F, "GBL", 1.5, 25.0, 1, 0, "port-2 coax ground strip +x edge")
    PROBES.append((F, "GBL", -34.7, Y1, True, "port-1 coax strip reaches the -x edge (0.25 mm keep-back)"))
    PROBES.append((F, "GBL", 0.0, 34.7, True, "port-2 coax strip reaches the +y edge"))
else:
    PROBES.append((F, "GBL", -34.7, Y1, True, "feed 1 reaches the -x edge (0.25 mm keep-back)"))
    PROBES.append((F, "GBL", 0.0, 34.7, True, "feed 2 reaches the +y edge"))
edge_pair(P, "GBL", V["patch_l"] / 2, 0.0, 1, 0, "patch +x edge")
edge_pair(P, "GBL", -V["patch_l"] / 2, 0.0, -1, 0, "patch -x edge")
edge_pair(P, "GBL", 0.0, V["patch_w"] / 2, 0, 1, "patch +y edge")
edge_pair(P, "GBL", 0.0, -V["patch_w"] / 2, 0, -1, "patch -y edge")
for i in (-1, 0, 1):
    x0 = i * (V["ms_wx"] + V["ms_gap"]) - V["ms_wx"] / 2
    edge_pair(M, "GBL", x0, 0.0, -1, 0, "cell column %d -x edge" % i)
    edge_pair(M, "GBL", x0 + V["ms_wx"], 0.0, 1, 0, "cell column %d +x edge" % i)
    y0 = i * (V["ms_wy"] + V["ms_gap"]) - V["ms_wy"] / 2
    edge_pair(M, "GBL", 0.0, y0, 0, -1, "cell row %d -y edge" % i)
    edge_pair(M, "GBL", 0.0, y0 + V["ms_wy"], 0, 1, "cell row %d +y edge" % i)

ok = True
images = {}
prims = {}
for board in ("FeedBoard", "PatchBoard", "MetasurfaceBoard"):
    d = os.path.join(HERE, board)
    for layer in ("GTL", "GBL", "GTO", "GBO", "GKO", "GTS", "GBS"):
        path = os.path.join(d, board + "." + layer)
        images[(board, layer)] = render_gerber(path)
        prims[(board, layer)] = parse_primitives(path)
    images[(board, "NPTH")] = read_drill(os.path.join(d, board + "-NPTH.DRL"))
    images[(board, "PTH")] = read_drill(os.path.join(d, board + "-PTH.DRL"))

print("Copper areas (Gerber raster vs design values):")
for key, exp in EXPECT.items():
    got = exact_area(prims[key])
    tol = 0.05
    good = abs(got - exp) <= tol
    ok &= good
    print("  [%s] %-17s %s  %8.2f mm2 (expected %8.2f)" % ("OK" if good else "FAIL", key[0], key[1], got, exp))
print("Probe points:")
for board, layer, x, y, want, what in PROBES:
    got = bool(inside(prims[(board, layer)], [x], [y])[0])
    ok &= got == want
    print("  [%s] %-17s %s (%6.2f, %6.2f) %s" % ("OK" if got == want else "FAIL", board, layer, x, y, what))
print("Drill files:")
for board in ("FeedBoard", "PatchBoard", "MetasurfaceBoard"):
    npth = images[(board, "NPTH")]
    good = sorted((round(abs(x), 3), round(abs(y), 3), d) for d, x, y in npth) == [(hole_c, hole_c, 3.2)] * 4
    ok &= good
    print("  [%s] %-17s %d NPTH 3.2 mm at (+-%.0f, +-%.0f); %d PTH vias" % (
        "OK" if good else "FAIL", board, len(npth), hole_c, hole_c, len(images[(board, "PTH")])))
for board in ("FeedBoard", "PatchBoard", "MetasurfaceBoard"):
    pts = ([-34.9, 0.0, 34.9, 33.0], [-34.9, 0.0, -34.9, 34.9])
    good = bool(inside(prims[(board, "GTS")], *pts).all() and inside(prims[(board, "GBS")], *pts).all())
    ok &= good
    print("  [%s] %-17s solder mask fully open on both sides" % ("OK" if good else "FAIL", board))

# --- Previews (top view) ---
fig, axes = plt.subplots(1, 3, figsize=(18, 6.6), dpi=200)
titles = {"FeedBoard": "Feed board (top: ground + slots; bottom: feed lines)",
          "PatchBoard": "Patch board (bottom copper: patch)",
          "MetasurfaceBoard": "Metasurface board (bottom copper: 3x3 cells)"}
extent = [-EXT, EXT, -EXT, EXT]
for ax, board in zip(axes, ("FeedBoard", "PatchBoard", "MetasurfaceBoard")):
    ax.set_facecolor("#2e6b3a")   # FR4
    top, bot = images[(board, "GTL")], images[(board, "GBL")]
    rgba = np.zeros((N, N, 4))
    rgba[top] = (0.85, 0.55, 0.2, 0.85)
    ax.imshow(rgba, extent=extent, zorder=2)
    rgba = np.zeros((N, N, 4))
    rgba[bot] = (0.3, 0.6, 1.0, 0.75)
    ax.imshow(rgba, extent=extent, zorder=3)
    for lay, col in (("GTO", (1, 1, 1, 1)), ("GBO", (0.85, 0.85, 0.85, 1))):
        rgba = np.zeros((N, N, 4))
        rgba[images[(board, lay)]] = col
        ax.imshow(rgba, extent=extent, zorder=4)
    rgba = np.zeros((N, N, 4))
    rgba[images[(board, "GKO")]] = (1, 1, 0, 1)
    ax.imshow(rgba, extent=extent, zorder=5)
    for d_, x, y in images[(board, "NPTH")] + images[(board, "PTH")]:
        ax.add_patch(plt.Circle((x, y), d_ / 2, color="black", zorder=6))
    ax.set_xlim(-EXT, EXT)
    ax.set_ylim(-EXT, EXT)
    ax.set_aspect("equal")
    ax.set_title(titles[board], fontsize=10, fontweight="bold")
    ax.set_xlabel("x (mm)  [port 1 feed enters from -x]")
    ax.set_ylabel("y (mm)  [port 2 feed enters from +y]")
    ax.grid(True, ls=":", alpha=0.3)
fig.suptitle("Fabrication artwork rendered from the Gerber files (top view; orange = top copper, blue = bottom copper, "
             "white = silkscreen, yellow = outline, black = holes)", fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "fabrication_preview.png"))
print("Saved Fabrication\\fabrication_preview.png")
print("ALL FABRICATION CHECKS PASSED" if ok else "FABRICATION CHECK FAILURES")
sys.exit(0 if ok else 1)
