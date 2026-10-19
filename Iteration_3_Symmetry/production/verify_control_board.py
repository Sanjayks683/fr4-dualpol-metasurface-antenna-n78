r"""
Independent check of the optional control feed board (controls\FeedBoard_Control): it must equal the main design's
feed board except for port 1's open stub, lengthened from 5.5 to the released 6.0 mm, and carry no mirror strip.
Reads the Gerber and Excellon files back with the main verifier's functions (as verify_production.py does).
Run after make_control_board.py:  py -3.11 Iteration_3_Symmetry\production\verify_control_board.py
"""
import ast
import os
import sys

import numpy as np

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
parse, inside, exact_area, read_drill = (G[k] for k in ("parse_primitives", "inside", "exact_area", "read_drill"))

ns = {}
exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "sym_design_values.py")).read().replace("execfile", "#"), ns)
S0 = [float(v[:-2]) for k, v in ns["DESIGN_VARS"] if k == "stub1_l"][0]
exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "candidate_design.py")).read(), ns)
V = {k: float(v[:-2]) for k, v in ns["DESIGN_VARS"] + ns["HARDWARE_VARS"] if v.endswith("mm")}
S1, WF, Y1, H = V["stub1_l"], V["w_feed"], ns["SLOT1_Y_MM"], V["gnd_size"] / 2
C = os.path.join(HERE, "controls", "FeedBoard_Control")
results = []


def check(ok, what):
    results.append(bool(ok))
    print("  [%s] %s" % ("PASS" if ok else "FAIL", what))


def f(ext, main=False):
    if main:
        return os.path.join(MAIN, "FeedBoard", "FeedBoard" + ("." + ext if not ext.startswith("-") else ext))
    return os.path.join(C, "FeedBoard_Control" + ("." + ext if not ext.startswith("-") else ext))


XX, YY = np.meshgrid(np.linspace(-H, H, 701), np.linspace(-H, H, 701))
PTS = (XX.ravel(), YY.ravel())
print("FeedBoard_Control against the main FeedBoard:")
nb, ob = parse(f("GBL")), parse(f("GBL", True))
d_area = exact_area(nb) - exact_area(ob)
check(abs(d_area - (S1 - S0) * WF) < 1e-6, "bottom copper = main + %.2f mm stub extension only (+%.4f mm2)" % (S1 - S0, d_area))
e = 0.01
check(inside(nb, [S1 - e], [Y1])[0] and not inside(nb, [S1 + e], [Y1])[0], "port-1 stub ends at x = %.2f mm" % S1)
band = (PTS[0] >= S0 - 1e-9) & (PTS[0] <= S1 + 1e-9) & (np.abs(PTS[1] - Y1) <= WF / 2 + 1e-9)
check(np.array_equal(inside(nb, *PTS)[~band], inside(ob, *PTS)[~band]), "bottom copper identical to the main board elsewhere (no mirror strip)")
check(np.array_equal(inside(parse(f("GTL")), *PTS), inside(parse(f("GTL", True)), *PTS)), "top copper (ground plane, slots) identical to the main board")
check(read_drill(f("-PTH.DRL")) == read_drill(f("-PTH.DRL", True)), "plated vias identical to the main board (no mirror vias)")
check(read_drill(f("-NPTH.DRL")) == read_drill(f("-NPTH.DRL", True)), "mounting holes identical")
check(np.array_equal(inside(parse(f("GKO")), *PTS), inside(parse(f("GKO", True)), *PTS)), "outline (70 x 70 mm, orientation chamfer) identical")
print("\n%d / %d checks pass" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
