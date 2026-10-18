r"""
Independent check of the production package. The main design's boards pass the full 94-check verifier
(..\..\Fabrication\verify_and_preview.py); this script reads the production Gerber and Excellon files back and proves
that each production board equals the corresponding main board except for exactly the intended changes:
  FeedBoard         + the mirror strip (x -> -x image of port 1's coax strip) and its 6 stitching vias,
                    + port 1's open stub lengthened from 5.5 to 6.0 mm (18 Oct 2026 retune)
  PatchBoard        patch shifted by patch_dx = -0.45 mm; outline, holes and top layers unchanged
  MetasurfaceBoard  identical
Expected values come from the design values, not from the generator. Writes production_preview.png.
Run after make_production_package.py:  py -3.11 Iteration_3_Symmetry\production\verify_production.py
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

src = open(os.path.join(MAIN, "verify_and_preview.py")).read()
keep = {"to_px", "parse_primitives", "inside", "exact_area", "render_gerber", "read_drill"}
nodes = [n for n in ast.parse(src).body if isinstance(n, (ast.Import, ast.ImportFrom))
         or (isinstance(n, ast.FunctionDef) and n.name in keep)
         or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("PX", "EXT", "N") for t in n.targets))]
G = {}
exec(compile(ast.Module(body=nodes, type_ignores=[]), "verify_and_preview_functions", "exec"), G)
parse, inside, exact_area, render, read_drill = (G[k] for k in ("parse_primitives", "inside", "exact_area", "render_gerber", "read_drill"))

ns = {}
exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "sym_design_values.py")).read().replace("execfile", "#"), ns)
STUB_MAIN = [float(v[:-2]) for k, v in ns["DESIGN_VARS"] if k == "stub1_l"][0]
exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "candidate_design.py")).read(), ns)
V = {k: float(v[:-2]) for k, v in ns["DESIGN_VARS"] + ns["HARDWARE_VARS"] if v.endswith("mm")}
Y1, H, EDGE, STRIP_W = ns["SLOT1_Y_MM"], V["gnd_size"] / 2, 0.25, 3.0
results = []


def check(ok, what):
    results.append(bool(ok))
    print("  [%s] %s" % ("PASS" if ok else "FAIL", what))


def f(board, ext, main=False):
    base = MAIN if main else HERE
    return os.path.join(base, board, board + ("." + ext if not ext.startswith("-") else ext))


XX, YY = np.meshgrid(np.linspace(-H, H, 701), np.linspace(-H, H, 701))
PTS = (XX.ravel(), YY.ravel())


def same_layer(board, ext, mask=None):
    a, b = inside(parse(f(board, ext)), *PTS), inside(parse(f(board, ext, True)), *PTS)
    return np.array_equal(a[mask], b[mask]) if mask is not None else np.array_equal(a, b)


print("FeedBoard:")
nb, ob = parse(f("FeedBoard", "GBL")), parse(f("FeedBoard", "GBL", True))
x0, x1 = V["ms_len1"] + V["coax_gap"], H - EDGE
d_area = exact_area(nb) - exact_area(ob)
S0, S1, WF = STUB_MAIN, V["stub1_l"], V["w_feed"]
check(abs(d_area - (x1 - x0) * STRIP_W - (S1 - S0) * WF) < 1e-6,
      "bottom copper = main + mirror strip + %.2f mm stub extension exactly (+%.4f mm2)" % (S1 - S0, d_area))
e = 0.01
check(inside(nb, [S1 - e], [Y1])[0] and not inside(nb, [S1 + e], [Y1])[0] and inside(ob, [S0 - e], [Y1])[0]
      and not inside(ob, [S0 + e], [Y1])[0], "port-1 stub ends at x = %.2f mm (main board %.2f mm)" % (S1, S0))
X, Y = np.meshgrid(np.linspace(-H + 0.01, -x0 + 0.5, 600), np.linspace(Y1 - 2.5, Y1 + 2.5, 101))
check(np.array_equal(inside(ob, X.ravel(), Y.ravel()), inside(nb, -X.ravel(), Y.ravel())),
      "mirror strip is the exact x -> -x image of port 1's coax strip (60,600 probes)")
band = ((PTS[0] >= x0 - 1e-9) & (PTS[0] <= x1 + 1e-9) & (np.abs(PTS[1] - Y1) <= STRIP_W / 2 + 1e-9)) |        ((PTS[0] >= S0 - 1e-9) & (PTS[0] <= S1 + 1e-9) & (np.abs(PTS[1] - Y1) <= WF / 2 + 1e-9))
check(np.array_equal(inside(nb, *PTS)[~band], inside(ob, *PTS)[~band]), "bottom copper identical to the main board elsewhere")
check(same_layer("FeedBoard", "GTL"), "top copper (ground plane, slots) identical to the main board")
old_pth, new_pth = read_drill(f("FeedBoard", "-PTH.DRL", True)), read_drill(f("FeedBoard", "-PTH.DRL"))
p1 = sorted((d, -x, y) for d, x, y in old_pth if abs(y - Y1) < 1e-6 and x < 0)
check(set(old_pth) <= set(new_pth) and sorted(set(new_pth) - set(old_pth)) == p1,
      "plated vias = main %d + %d mirror vias" % (len(old_pth), len(p1)))
check(read_drill(f("FeedBoard", "-NPTH.DRL")) == read_drill(f("FeedBoard", "-NPTH.DRL", True)), "mounting holes identical")

print("PatchBoard:")
npb = parse(f("PatchBoard", "GBL"))
check(abs(exact_area(npb) - V["patch_l"] * V["patch_w"]) < 1e-6, "patch area %.4f mm2 (%.2f x %.2f mm)" % (exact_area(npb), V["patch_l"], V["patch_w"]))
dx, e = V["patch_dx"], 0.01
xl, xr = dx - V["patch_l"] / 2, dx + V["patch_l"] / 2
probes = [(xl + e, 0, True), (xl - e, 0, False), (xr - e, 0, True), (xr + e, 0, False),
          (dx, V["patch_w"] / 2 - e, True), (dx, V["patch_w"] / 2 + e, False)]
check(all(inside(npb, [x], [y])[0] == w for x, y, w in probes), "patch edges at x = %.3f / %.3f mm (offset %.2f mm), y edges +-%.3f mm" % (xl, xr, dx, V["patch_w"] / 2))
check(exact_area(parse(f("PatchBoard", "GTL"))) == 0.0, "top copper empty")
check(read_drill(f("PatchBoard", "-NPTH.DRL")) == read_drill(f("PatchBoard", "-NPTH.DRL", True)), "mounting holes identical")

print("MetasurfaceBoard:")
for ext in ("GBL", "GTL", "GKO"):
    check(same_layer("MetasurfaceBoard", ext), "%s identical to the main board" % ext)
check(read_drill(f("MetasurfaceBoard", "-NPTH.DRL")) == read_drill(f("MetasurfaceBoard", "-NPTH.DRL", True)), "mounting holes identical")

print("All boards:")
for b in ("FeedBoard", "PatchBoard", "MetasurfaceBoard"):
    check(same_layer(b, "GKO"), "%s outline (70 x 70 mm, orientation chamfer) identical to the main board" % b)

fig, axes = plt.subplots(1, 3, figsize=(16, 5.6))
for ax, b in zip(axes, ("FeedBoard", "PatchBoard", "MetasurfaceBoard")):
    img = np.ones(G["render_gerber"](f(b, "GBL")).shape + (3,))
    top = render(f(b, "GTL"))
    bot = render(f(b, "GBL"))
    img[top] = (0.85, 0.66, 0.40)
    img[bot] = (0.72, 0.42, 0.10)
    ext = G["EXT"]
    ax.imshow(img, extent=(-ext, ext, -ext, ext))
    ax.set_title(b + " (top copper light, bottom copper dark)", fontsize=10)
    ax.set_xlabel("x (mm)", fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "production_preview.png"), dpi=120)
print("\n%d / %d checks pass (on top of the main package's 94/94); preview: production_preview.png" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
