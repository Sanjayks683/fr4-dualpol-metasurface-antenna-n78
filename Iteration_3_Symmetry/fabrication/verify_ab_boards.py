r"""
Independent check of the A/B boards: parses the written Gerber and Excellon files back (with the parsing functions
of ..\..\Fabrication\verify_and_preview.py, extracted without running that script's own checks) and compares each
new board with the main design's board it is derived from. Expected values come from the design values, not from
the generator. Writes ab_boards_preview.png (new copper in orange).
Run after generate_ab_boards.py:  py -3.11 Iteration_3_Symmetry\fabrication\verify_ab_boards.py
"""
import ast
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ANSOFT = os.path.dirname(os.path.dirname(HERE))
MAIN = os.path.join(ANSOFT, "Fabrication")

# pull the generic functions and raster constants out of the main verifier
src = open(os.path.join(MAIN, "verify_and_preview.py")).read()
tree = ast.parse(src)
keep = {"to_px", "parse_primitives", "inside", "exact_area", "render_gerber", "read_drill"}
nodes = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))
         or (isinstance(n, ast.FunctionDef) and n.name in keep)
         or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("PX", "EXT", "N") for t in n.targets))]
G = {}
exec(compile(ast.Module(body=nodes, type_ignores=[]), "verify_and_preview_functions", "exec"), G)
parse, inside, exact_area, render, read_drill = (G[k] for k in ("parse_primitives", "inside", "exact_area", "render_gerber", "read_drill"))

ns = {}
exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "sym_design_values.py")).read().replace("execfile", "#"), ns)
exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "candidate_design.py")).read(), ns)
# Match the saved 5.5 mm ablation boards even when the released candidate changes.
ns["DESIGN_VARS"] = [(k, "5.5mm" if k == "stub1_l" else v) for k, v in ns["DESIGN_VARS"]]
V = {k: float(v[:-2]) for k, v in ns["DESIGN_VARS"] + ns["HARDWARE_VARS"] if v.endswith("mm")}
Y1 = ns["SLOT1_Y_MM"]
H = V["gnd_size"] / 2
EDGE, STRIP_W = 0.25, 3.0
results = []


def check(ok, what):
    results.append(bool(ok))
    print("  [%s] %s" % ("PASS" if ok else "FAIL", what))


def f(board, ext, new=True):
    base = HERE if new else MAIN
    return os.path.join(base, board, board + "." + ext) if not ext.endswith("DRL") else os.path.join(base, board, board + ext)


print("FeedBoard_Dummy against the main FeedBoard:")
nb, ob = parse(f("FeedBoard_Dummy", "GBL")), parse(f("FeedBoard", "GBL", new=False))
x0, x1 = V["ms_len1"] + V["coax_gap"], H - EDGE
strip_area = (x1 - x0) * STRIP_W
d_area = exact_area(nb) - exact_area(ob)
check(abs(d_area - strip_area) < 1e-6, "bottom copper grows by exactly the dummy strip: %.6f mm2 (expected %.6f)" % (d_area, strip_area))
# mirror: port 1's strip region (x < 0) in the old board equals the dummy region (x > 0) in the new board
xs = np.linspace(-H + 0.01, -x0 + 0.5, 600)
ys = np.linspace(Y1 - 2.5, Y1 + 2.5, 101)
X, Y = np.meshgrid(xs, ys)
old_left = inside(ob, X.ravel(), Y.ravel())
new_right = inside(nb, -X.ravel(), Y.ravel())
check(np.array_equal(old_left, new_right), "dummy strip is the exact mirror (x -> -x) of port 1's coax strip (60,600 probe points)")
# nothing else changed on the bottom layer: compare everywhere except the dummy strip band
XX, YY = np.meshgrid(np.linspace(-H, H, 701), np.linspace(-H, H, 701))
pts = (XX.ravel(), YY.ravel())
mask = ~((pts[0] >= x0 - 1e-9) & (pts[0] <= x1 + 1e-9) & (np.abs(pts[1] - Y1) <= STRIP_W / 2 + 1e-9))
check(np.array_equal(inside(nb, *pts)[mask], inside(ob, *pts)[mask]), "bottom copper identical to the main feed board outside the dummy strip")
check(np.array_equal(inside(parse(f("FeedBoard_Dummy", "GTL")), *pts), inside(parse(f("FeedBoard", "GTL", new=False)), *pts)),
      "top copper (ground plane and slots) identical to the main feed board")
# vias: old set plus the mirror of port 1's vias
old_pth, new_pth = read_drill(f("FeedBoard", "-PTH.DRL", new=False)), read_drill(f("FeedBoard_Dummy", "-PTH.DRL"))
p1 = sorted((d, x, y) for d, x, y in old_pth if abs(y - Y1) < 1e-6 and x < 0)
added = sorted(set(new_pth) - set(old_pth))
check(set(old_pth) <= set(new_pth), "all %d vias of the main feed board kept" % len(old_pth))
check(sorted((d, -x, y) for d, x, y in p1) == added, "%d added vias = mirror images of port 1's %d coax vias" % (len(added), len(p1)))
check(read_drill(f("FeedBoard_Dummy", "-NPTH.DRL")) == read_drill(f("FeedBoard", "-NPTH.DRL", new=False)), "mounting holes identical")
gap = x0 - V["stub1_l"]
check(gap > 4.9, "dummy strip starts %.2f mm beyond port 1's stub end (no coupling to the feed line)" % gap)

print("PatchBoard_Offset against the main PatchBoard:")
npb, opb = parse(f("PatchBoard_Offset", "GBL")), parse(f("PatchBoard", "GBL", new=False))
check(abs(exact_area(npb) - V["patch_l"] * V["patch_w"]) < 1e-6 and abs(exact_area(opb) - V["patch_l"] * V["patch_w"]) < 1e-6,
      "patch area unchanged: %.4f mm2" % exact_area(npb))
dx = V["patch_dx"]
e = 0.01
xl, xr = dx - V["patch_l"] / 2, dx + V["patch_l"] / 2
probes = [(xl + e, 0, True), (xl - e, 0, False), (xr - e, 0, True), (xr + e, 0, False),
          (dx, V["patch_w"] / 2 - e, True), (dx, V["patch_w"] / 2 + e, False)]
got = [inside(npb, [x], [y])[0] == want for x, y, want in probes]
check(all(got), "patch edges at x = %.3f / %.3f mm (shift %.2f mm), y edges unchanged (6 probes, +-0.01 mm)" % (xl, xr, dx))
check(read_drill(f("PatchBoard_Offset", "-NPTH.DRL")) == read_drill(f("PatchBoard", "-NPTH.DRL", new=False)), "mounting holes identical (board not moved)")

# preview: new copper in orange over the main board's copper
fig, axes = plt.subplots(1, 2, figsize=(12, 6.2))
for ax, (new, old, title) in zip(axes, [(("FeedBoard_Dummy", "GBL"), ("FeedBoard", "GBL"), "FeedBoard_Dummy, bottom copper (seen from top)"),
                                        (("PatchBoard_Offset", "GBL"), ("PatchBoard", "GBL"), "PatchBoard_Offset, patch copper (seen from top)")]):
    a, b = render(f(*new)), render(f(*old, new=False))
    img = np.ones(a.shape + (3,))
    img[b] = (0.62, 0.66, 0.72)
    img[a & ~b] = (0.92, 0.41, 0.20)
    img[~a & b] = (0.16, 0.47, 0.84)
    ext = G["EXT"]
    ax.imshow(img, extent=(-ext, ext, -ext, ext))
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("x (mm)", fontsize=9)
axes[0].set_ylabel("y (mm)", fontsize=9)
fig.text(0.5, 0.02, "Grey: copper shared with the main design.  Orange: copper only on the new board.  Blue: copper only on the main board.",
         ha="center", fontsize=9, color="#4a5568")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(os.path.join(HERE, "ab_boards_preview.png"), dpi=130)
print("\n%d / %d checks pass; preview: ab_boards_preview.png" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
