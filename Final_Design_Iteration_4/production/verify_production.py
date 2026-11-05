r"""
Independent check of the Iteration 4 production package against the solved HFSS project itself
(..\hfss\Sym_i4_final_dx085.aedt): every object's creation record (rectangles, boxes, circles, cylinders) is
evaluated with the project's own variables, and the Gerber and Excellon files are read back and compared with that
geometry. Nothing here comes from the generator: the expected copper is what HFSS solved.
  FeedBoard         bottom = the five feed sheets of the model (port-1 line + narrow section + pad, port-2 line + pad)
                    + a 3.0 mm ground strip under each coax shield (port 1, port 2, mirror rod) from the shield's inner
                    end to the board edge + via pads; plated vias = the model's 18 via boxes; top = ground plane minus
                    the model's slots and screw holes (fab keep-backs: 0.25 mm at the edge, 3.8 mm around each hole)
  PatchBoard        bottom = Radiating_Patch (patch_dx -0.85 mm); top empty
  MetasurfaceBoard  bottom = the nine MS_Cell rectangles; files byte-identical to the released board
Also checks the bill of materials against the solved stack (spacers, mirror rod) and writes production_preview.png.
Run after make_production_package.py:  py -3.11 Final_Design_Iteration_4\production\verify_production.py
"""
import ast
import csv
import hashlib
import os
import re
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import i4_design as d

HERE, ANSOFT = d.HERE, d.ANSOFT
MAIN = os.path.join(ANSOFT, "Fabrication")
src = open(os.path.join(MAIN, "verify_and_preview.py")).read()
keep = {"to_px", "parse_primitives", "inside", "exact_area", "render_gerber", "read_drill"}
nodes = [n for n in ast.parse(src).body if isinstance(n, (ast.Import, ast.ImportFrom))
         or (isinstance(n, ast.FunctionDef) and n.name in keep)
         or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("PX", "EXT", "N") for t in n.targets))]
G = {}
exec(compile(ast.Module(body=nodes, type_ignores=[]), "verify_and_preview_functions", "exec"), G)
parse, inside, exact_area, render, read_drill = (G[k] for k in ("parse_primitives", "inside", "exact_area", "render_gerber", "read_drill"))

# --- the solved model: every geometry part's creation record, evaluated with the project's variables ---
VARS = d.project_variables()
FIELDS = {"Rectangle": ("XStart", "YStart", "ZStart", "Width", "Height"), "Box": ("XPosition", "YPosition", "ZPosition", "XSize", "YSize", "ZSize"),
          "Circle": ("XCenter", "YCenter", "ZCenter", "Radius"), "Cylinder": ("XCenter", "YCenter", "ZCenter", "Radius", "Height")}
PARTS = {}
for block in re.findall(r"\$begin 'GeometryPart'(.*?)\$end 'GeometryPart'", open(d.PROJECT).read(), re.S):
    name = re.search(r"Name='([^']+)'", block).group(1)
    op = re.search(r"OperationType='(\w+)'", block)
    if not op or op.group(1) not in FIELDS:
        continue
    prm = re.search(r"\$begin '%sParameters'(.*?)\$end" % op.group(1), block, re.S).group(1)
    raw = dict(re.findall(r"(\w+)='([^']*)'", prm))
    rec = {"type": op.group(1), "axis": raw.get("WhichAxis", "Z")}
    rec.update({k: d.mm(raw[k], VARS) for k in FIELDS[op.group(1)]})
    assert PARTS.get(name, rec) == rec, "two different records for %s" % name
    PARTS[name] = rec


def sheet(name):
    """Rectangle part as (x0, x1, y0, y1) in the xy plane."""
    r = PARTS[name]
    assert r["type"] == "Rectangle" and r["axis"] == "Z", name
    x = sorted((r["XStart"], r["XStart"] + r["Width"]))
    y = sorted((r["YStart"], r["YStart"] + r["Height"]))
    return x[0], x[1], y[0], y[1]


def box(name):
    r = PARTS[name]
    assert r["type"] == "Box", name
    return [sorted((r[a + "Position"], r[a + "Position"] + r[a + "Size"])) for a in "XYZ"]


def poly(x0, x1, y0, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


H, Y1, EDGE = d.HALF, d.SLOT1_Y, 0.25
STRIP_W, VIA_PAD, VIA_DRILL, HOLE_CLEAR = 3.0, 0.7, 0.4, 3.8          # fabrication rules of the board generator
results = []


def check(ok, what):
    results.append(bool(ok))
    print("  [%s] %s" % ("PASS" if ok else "FAIL", what))


def f(board, ext, released=False):
    base = d.RELEASED if released else HERE
    return os.path.join(base, board, board + ("." + ext if not ext.startswith("-") else ext))


# probe grid offset off the 1 um coordinate lattice, so no probe lies exactly on an edge
g = np.arange(-H, H + 1e-9, 0.05) + 0.01234
XX, YY = np.meshgrid(g, g)
PTS = (XX.ravel(), YY.ravel())


def same_as(prims_a, prims_b, mask=None):
    a, b = inside(prims_a, *PTS), inside(prims_b, *PTS)
    if mask is not None:
        a, b = a[mask], b[mask]
    return int(np.count_nonzero(a != b))


def run_length(prims, x, y, axis):
    """Copper extent through (x, y) along x or y, by bisection on the read-back layer: (start, end) in mm."""
    def cu(t):
        return inside(prims, [t if axis == "x" else x], [y if axis == "x" else t])[0]
    c = x if axis == "x" else y
    assert cu(c), "no copper at (%.3f, %.3f)" % (x, y)
    ends = []
    for direction in (-1, 1):
        lo, hi = c, c + direction * 0.01
        while cu(hi) and abs(hi) < H + 1:
            lo, hi = hi, hi + direction * 0.25
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if cu(mid) else (lo, mid)
        ends.append((lo + hi) / 2)
    return ends[0], ends[1]


print("Solved model: %s (%d geometry parts)" % (os.path.relpath(d.PROJECT, ANSOFT), len(PARTS)))
FEED_SHEETS = sorted(n for n, r in PARTS.items() if r["type"] == "Rectangle" and abs(r["ZStart"] + VARS["sub1_h"]) < 1e-9)
print("  feed-layer sheets:", ", ".join(FEED_SHEETS))

print("FeedBoard:")
check(FEED_SHEETS == ["FeedLine_Port1", "FeedLine_Port2", "LaunchPad_Port1", "LaunchPad_Port2", "P1_Section"],
      "the model's feed layer is exactly the port-1 line, narrow section and pad and the port-2 line and pad")
shields = {}
for n in ("Port1_Coax_Shield", "Port2_Coax_Shield", "Dummy_Coax_Shield"):
    (bx0, bx1), (by0, by1), (bz0, bz1) = box(n)
    along_x = bx1 - bx0 > by1 - by0
    lo, hi = (bx0, bx1) if along_x else (by0, by1)
    inner = lo if abs(lo) < abs(hi) else hi
    axis_c = (by0 + by1) / 2 if along_x else (bx0 + bx1) / 2
    outer = (H - EDGE) * (1 if inner > 0 else -1)
    s = sorted((inner, outer))
    shields[n] = {"along_x": along_x, "inner": inner, "axis": axis_c, "top_z": bz1, "width": (by1 - by0) if along_x else (bx1 - bx0),
                  "strip": poly(s[0], s[1], axis_c - STRIP_W / 2, axis_c + STRIP_W / 2) if along_x
                  else poly(axis_c - STRIP_W / 2, axis_c + STRIP_W / 2, s[0], s[1])}
check(all(abs(v["top_z"] + VARS["sub1_h"]) < 1e-9 for v in shields.values()),
      "all three coax shields (port 1, port 2, mirror rod) lie against the board underside (z = -sub1_h)")
vias = sorted((round((b[0][0] + b[0][1]) / 2, 6), round((b[1][0] + b[1][1]) / 2, 6))
              for b in (box(n) for n in PARTS if re.fullmatch(r"(Port1|Port2|Dummy)_Via_\d+", n)))
expected_bot = [("poly", True, poly(*sheet(n))) for n in FEED_SHEETS] + [("poly", True, v["strip"]) for v in shields.values()] \
    + [("circle", True, (x, y, VIA_PAD / 2)) for x, y in vias]
bot = parse(f("FeedBoard", "GBL"))
diff = same_as(bot, expected_bot)
check(diff == 0, "bottom copper = model feed sheets + coax ground strips + via pads at all %d probes (%d differ)" % (PTS[0].size, diff))
a_g, a_e = exact_area(bot), exact_area(expected_bot)
check(abs(a_g - a_e) < 1e-6, "bottom copper area %.4f mm2 = model %.4f mm2" % (a_g, a_e))
sec = sheet("P1_Section")
x0, x1 = run_length(bot, -VARS["ms_len1"] + 0.3, Y1, "x")
y0, y1 = run_length(bot, (sec[0] + sec[1]) / 2, Y1, "y")
check(abs(y1 - y0 - VARS["sec1_w"]) < 1e-6 and abs(sec[0] + VARS["ms_len1"]) < 1e-9 and abs(sec[1] - sec[0] - VARS["sec1_l"]) < 1e-9,
      "port-1 narrow section read back %.3f mm wide over x = %.3f to %.3f mm (model %.2f x %.2f mm from the junction)"
      % (y1 - y0, sec[0], sec[1], VARS["sec1_w"], VARS["sec1_l"]))
l1 = sheet("FeedLine_Port1")
y0, y1 = run_length(bot, (l1[0] + l1[1]) / 2, Y1, "y")
x0, x1 = run_length(bot, 0.0, Y1, "x")
check(abs(y1 - y0 - VARS["w_feed"]) < 1e-6 and abs(x1 - VARS["stub1_l"]) < 1e-6 and abs(l1[0] - sec[1]) < 1e-9,
      "port-1 50-ohm line read back %.3f mm wide from x = %.3f mm, open stub ends at x = %.3f mm (model %.2f)"
      % (y1 - y0, l1[0], x1, VARS["stub1_l"]))
x0, x1 = run_length(bot, 0.0, VARS["slot2_y"], "y")
yj = VARS["slot2_y"] + VARS["ms_len2"]
y0, y1 = run_length(bot, 0.0, yj - VARS["pad_l"] / 2, "x")
check(abs(x0 - (VARS["slot2_y"] - VARS["stub2_l"])) < 1e-6 and abs(y1 - y0 - VARS["pad2_w"]) < 1e-6,
      "port-2 stub ends at y = %.3f mm (model %.2f), launch pad read back %.3f mm wide (model %.2f)"
      % (x0, VARS["slot2_y"] - VARS["stub2_l"], y1 - y0, VARS["pad2_w"]))
check(all(abs(v["width"] - VARS["coax_od"]) < 1e-9 and STRIP_W >= v["width"] for v in shields.values()),
      "each ground strip (%.1f mm) is wider than its %.1f mm shield, centred on it, from the shield's inner end (%s) to the edge"
      % (STRIP_W, VARS["coax_od"], ", ".join("%.2f" % abs(v["inner"]) for v in shields.values())))
pth = sorted((round(x, 6), round(y, 6)) for _, x, y in read_drill(f("FeedBoard", "-PTH.DRL")))
drills = set(dd for dd, _, _ in read_drill(f("FeedBoard", "-PTH.DRL")))
check(pth == vias and drills == {VIA_DRILL}, "plated vias = the model's %d via boxes, positions to 1 um (%.1f mm drill, %.1f mm pad)"
      % (len(vias), VIA_DRILL, VIA_PAD))
screws = sorted((round(PARTS[n]["XCenter"], 6), round(PARTS[n]["YCenter"], 6)) for n in PARTS if n.endswith("_Screw"))
npth = read_drill(f("FeedBoard", "-NPTH.DRL"))
check(sorted((round(x, 6), round(y, 6)) for _, x, y in npth) == screws and all(dd > VARS["screw_d"] for dd, _, _ in npth)
      and npth == read_drill(f("FeedBoard", "-NPTH.DRL", True)),
      "mounting holes at the model's 4 screw positions (%.1f mm for M%.0f), identical to the released board" % (npth[0][0], VARS["screw_d"]))
top = parse(f("FeedBoard", "GTL"))
cuts = [n for n in ("Slot1_Cut", "Slot1_ArmTop", "Slot1_ArmBottom", "Slot2_Cut")]
gx0, gx1, gy0, gy1 = sheet("Ground_Plane")
model_top = [("poly", True, poly(gx0, gx1, gy0, gy1))] + [("poly", False, poly(*sheet(n))) for n in cuts] + \
    [("circle", False, (PARTS[n]["XCenter"], PARTS[n]["YCenter"], PARTS[n]["Radius"])) for n in PARTS if n.startswith("Gnd_Hole_")]
holes = [(PARTS[n]["XCenter"], PARTS[n]["YCenter"]) for n in PARTS if n.startswith("Gnd_Hole_")]
band = (np.abs(PTS[0]) > H - EDGE - 0.05) | (np.abs(PTS[1]) > H - EDGE - 0.05) | (PTS[0] + PTS[1] > 2 * H - 2.0 - EDGE * 1.5 - 0.05)
for hx, hy in holes:
    band |= np.hypot(PTS[0] - hx, PTS[1] - hy) < HOLE_CLEAR / 2 + 0.05
diff = same_as(top, model_top, ~band)
extra = int(np.count_nonzero(inside(top, *PTS) & ~inside(model_top, *PTS)))
check(diff == 0 and extra == 0, "top copper = model ground plane minus its 4 slot cuts and 4 screw holes (%d differ outside the "
      "edge and hole keep-backs; %d copper probes where the model has none)" % (diff, extra))
check(same_as(top, parse(f("FeedBoard", "GTL", True))) == 0, "top copper (ground plane, slots) identical to the released feed board")

print("PatchBoard:")
pb = parse(f("PatchBoard", "GBL"))
patch = [("poly", True, poly(*sheet("Radiating_Patch")))]
px0, px1, py0, py1 = sheet("Radiating_Patch")
check(same_as(pb, patch) == 0 and abs(exact_area(pb) - exact_area(patch)) < 1e-6,
      "patch = model Radiating_Patch: x %.3f to %.3f mm (offset %.2f mm), y +-%.3f mm, area %.4f mm2"
      % (px0, px1, (px0 + px1) / 2, py1, exact_area(pb)))
check(exact_area(parse(f("PatchBoard", "GTL"))) == 0.0, "top copper empty")
check(read_drill(f("PatchBoard", "-NPTH.DRL")) == read_drill(f("PatchBoard", "-NPTH.DRL", True)), "mounting holes identical to the released board")

print("MetasurfaceBoard:")
cells = [("poly", True, poly(*sheet(n))) for n in sorted(PARTS) if n.startswith("MS_Cell_")]
mb = parse(f("MetasurfaceBoard", "GBL"))
check(len(cells) == 9 and same_as(mb, cells) == 0 and abs(exact_area(mb) - exact_area(cells)) < 1e-6,
      "cells = the model's 9 MS_Cell rectangles (area %.4f mm2)" % exact_area(mb))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
names = sorted(os.listdir(os.path.join(d.RELEASED, "MetasurfaceBoard")))
check(names == sorted(os.listdir(os.path.join(HERE, "MetasurfaceBoard"))) and all(
    sha(os.path.join(HERE, "MetasurfaceBoard", n)) == sha(os.path.join(d.RELEASED, "MetasurfaceBoard", n)) for n in names),
    "all %d files byte-identical to the released metasurface board" % len(names))

print("All boards:")
for b in ("FeedBoard", "PatchBoard", "MetasurfaceBoard"):
    check(same_as(parse(f(b, "GKO")), parse(f(b, "GKO", True))) == 0, "%s outline (70 x 70 mm, orientation chamfer) identical to the released board" % b)

print("Bill of materials against the solved stack:")
bom = " ".join(" ".join(r) for r in csv.reader(open(os.path.join(HERE, "bill_of_materials.csv"))))
check("%.1f mm long" % VARS["air_h1"] in bom and "%.2f mm long" % VARS["air_gap"] in bom,
      "spacers %.1f mm (ground-patch) and %.2f mm (patch-metasurface)" % (VARS["air_h1"], VARS["air_gap"]))
check("cut to %.1f mm" % d.ROD_L in bom and "%.1f mm off centre" % (VARS["ms_len1"] + VARS["coax_gap"]) in bom,
      "mirror rod %.1f mm, from %.1f mm off centre (the model's Dummy_Coax_Shield inner end %.2f mm)"
      % (d.ROD_L, VARS["ms_len1"] + VARS["coax_gap"], shields["Dummy_Coax_Shield"]["inner"]))

fig, axes = plt.subplots(1, 3, figsize=(16, 5.6))
for ax, b in zip(axes, ("FeedBoard", "PatchBoard", "MetasurfaceBoard")):
    img = np.ones(render(f(b, "GBL")).shape + (3,))
    img[render(f(b, "GTL"))] = (0.85, 0.66, 0.40)
    img[render(f(b, "GBL"))] = (0.72, 0.42, 0.10)
    ext = G["EXT"]
    ax.imshow(img, extent=(-ext, ext, -ext, ext))
    ax.set_title(b + " (top copper light, bottom copper dark)", fontsize=10)
    ax.set_xlabel("x (mm)", fontsize=9)
fig.suptitle("Iteration 4 production boards (read back from the Gerber files)", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "production_preview.png"), dpi=120)
print("\n%d / %d checks pass against the solved project; preview: production_preview.png" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
