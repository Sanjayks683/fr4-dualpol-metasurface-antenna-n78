"""Overnight chain, step 2: pick the final patch offset of the Iteration 4 candidate and write the validation batches.

Three solved offsets of candidate i4c_s950 (i4d_s950_dx055, i4c_s950 at -0.61, i4d_s950_dx067) give |S21|^2 as a
quadratic in patch_dx at each frequency (as offset_fit.py); the offset with the best worst-in-band isolation is used
(clamped to the solved bracket). Writes:
  results\\i4_final.json     final overrides and the fit
  phase7_i4_variants.py      far-field run of the final design (run_phase7_i4.py)
  batch_i4e.py               the 19 tolerance / as-built cases of the release set, relative to the Iteration 4 nominal
  batch_i4f.py               the release mesh-path study (as batch_g6) on the final nominal geometry
"""
import json
import os
import re

import numpy as np

import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
AP = argparse.ArgumentParser()
AP.add_argument("--dx", type=float, help="use this patch_dx (mm) instead of the fitted one")
AP.add_argument("--tol-batch", default="i4e")
AP.add_argument("--mesh-batch", default="i4f")
AP.add_argument("--ff-name", default="i4_final")
ARGS = AP.parse_args()
RUNS = {-0.55: ("i4d", "i4d_s950_dx055"), -0.61: ("i4c", "i4c_s950"), -0.67: ("i4d", "i4d_s950_dx067")}


def s21sq(batch, tag):
    d = np.array([[float(v) for v in l.split()] for l in open(os.path.join(HERE, "results", batch, tag + ".s2p"))
                  if l.strip() and l[0] not in "!#"])
    return d[:, 0], d[:, 3] ** 2


# a tune run that failed overnight is skipped; with fewer than three offsets the best solved one is used
RUNS = {x: r for x, r in RUNS.items() if os.path.exists(os.path.join(HERE, "results", r[0], r[1] + ".s2p"))}
xs = sorted(RUNS)
f, _ = s21sq(*RUNS[xs[0]])
Y = np.array([s21sq(*RUNS[x])[1] for x in xs])
band = (f >= 3.3 - 1e-9) & (f <= 3.8 + 1e-9)
solved = {x: float(-10 * np.log10(Y[i][band].max())) for i, x in enumerate(xs)}
best_solved = max(solved, key=solved.get)
fit_dx, fit_iso = best_solved, solved[best_solved]
if len(xs) == 3:
    coef = np.linalg.solve(np.vander(np.array(xs), 3), Y)
    grid = np.arange(-0.70, -0.519, 0.01)
    pred = np.array([np.clip(coef[0] * x * x + coef[1] * x + coef[2], 1e-14, None) for x in grid])
    worst = -10 * np.log10(pred[:, band].max(1))
    fit_dx, fit_iso = float(np.round(grid[np.argmax(worst)], 2)), float(worst.max())
# a fitted optimum only replaces the best solved offset if it is predicted to be clearly better (mesh scatter ~1 dB)
dx = fit_dx if fit_iso > solved[best_solved] + 1.0 else best_solved
if ARGS.dx is not None:   # re-centring decided from later runs (e.g. the 30 Oct offset-long case at -0.82 mm)
    dx = ARGS.dx
print("solved worst isolation:", solved, "| fit: dx %.2f -> %.1f dB | using dx %.2f" % (fit_dx, fit_iso, dx))

# nominal overrides: the i4c_s950 line of batch_i4c.py with the chosen offset
src = open(os.path.join(HERE, "batch_i4c.py")).read()
line = next(l for l in src.splitlines() if l.strip().startswith("('i4c_s950'"))
expr = line.strip()[len("('i4c_s950', "):-2]                      # "BASE + dv(...) + '...' + dx('-0.61mm')"
expr = re.sub(r"dx\('[-\d.]+mm'\)", "dx('%gmm')" % dx, expr)
header = src[src.index("CAND ="):src.index("VARIANTS = [")].rstrip()
json.dump({"patch_dx_mm": dx, "forced": ARGS.dx is not None, "tol_batch": ARGS.tol_batch,
           "mesh_batch": ARGS.mesh_batch, "ff_name": ARGS.ff_name, "solved_worst_isolation_dB": {str(k): v for k, v in solved.items()},
           "fit_dx_mm": fit_dx, "fit_worst_isolation_dB": fit_iso, "nominal_expr": expr},
          open(os.path.join(HERE, "results", "%s.json" % ARGS.ff_name), "w"), indent=1)

EPS = lambda e: "'SUBSTRATE_MATERIAL = \"FR4_eps%s\"\\nSUBSTRATE_EPS_R = %s\\n'" % (str(e).replace(".", ""), e)
HV = lambda **kw: "hv(**%r)" % kw
DV = lambda **kw: "dv(**%r)" % kw
pa_s, pa_l = "%gmm" % round(dx + 0.15, 2), "%gmm" % round(dx - 0.15, 2)
CASES = [   # most demanding first, so an interrupted night still covers them
    ("i4e_h375_eps42", DV(air_h1="3.75mm") + " + " + EPS(4.2)),
    ("i4e_h375_eps42_gapm", DV(air_h1="3.75mm", air_gap="4.5mm") + " + " + EPS(4.2)),
    ("i4e_h375_eps42_gapp", DV(air_h1="3.75mm", air_gap="5mm") + " + " + EPS(4.2)),
    ("i4e_round", "'COAX_SHAPE = \"round\"\\n'"),
    ("i4e_h375", DV(air_h1="3.75mm")),
    ("i4e_eps42", EPS(4.2)),
    ("i4e_h425", DV(air_h1="4.25mm")),
    ("i4e_eps46", EPS(4.6)),
    ("i4e_h425_eps46", DV(air_h1="4.25mm") + " + " + EPS(4.6)),
    ("i4e_pa_short", HV(patch_dx=pa_s)),
    ("i4e_pa_long", HV(patch_dx=pa_l)),
    ("i4e_h375_pa_short", DV(air_h1="3.75mm") + " + " + HV(patch_dx=pa_s)),
    ("i4e_h375_pa_long", DV(air_h1="3.75mm") + " + " + HV(patch_dx=pa_l)),
    ("i4e_ms05", HV(ms_dx="0.5mm")),
    ("i4e_gap_m025", DV(air_gap="4.5mm")),
    ("i4e_gap_p025", DV(air_gap="5mm")),
    ("i4e_rod_dx10", HV(dummy_dx="1mm")),
    ("i4e_rod_dxm05", HV(dummy_dx="-0.5mm")),
    ("i4e_rod_dy03", HV(dummy_dy="0.3mm")),
]
assert len(CASES) == 19
HELPERS = ('\n\ndef hv(**kw):\n    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\\n" % dict(kw)\n')


def write(name, title, cases):
    cases = [(name + tag[3:], extra) for tag, extra in cases]   # i4e_x / i4f_x -> <name>_x
    lines = ["# %s (written by pick_offset.py, final patch_dx %g mm)" % (title, dx), 'BATCH_NAME = "%s"' % name,
             header, HELPERS, "NOMINAL = " + expr, "", "VARIANTS = ["]
    for tag, extra in cases:
        lines.append("    (%r, NOMINAL + %s)," % (tag, extra))
    lines.append("]")
    open(os.path.join(HERE, "batch_%s.py" % name), "w").write("\n".join(lines) + "\n")


write(ARGS.tol_batch, "Tolerance batch: the 19 tolerance / as-built cases of the release set around the Iteration 4 nominal", CASES)
write(ARGS.mesh_batch, "Mesh batch: mesh-path study of the Iteration 4 nominal (as batch_g6)", [
    ("i4f_mesh_ds0025", "'SETUP_MAX_DELTA_S = 0.0025\\nSETUP_MAX_PASSES = 17\\n'"),
    ("i4f_mesh_3conv", "'SETUP_MIN_CONVERGED = 3\\nSETUP_MAX_PASSES = 17\\n'"),
    ("i4f_mesh_r30", "'SETUP_PERCENT_REFINEMENT = 30\\nSETUP_MAX_TET_INCREASE = 4500\\nSETUP_MAX_PASSES = 12\\n'"),
])
# far-field run: the batch BASE settings without the separate dv/dx helper names (run_phase7_i4 execs plain text)
ns = {}
exec(header + HELPERS, ns)
nominal_text = eval(expr, ns)
open(os.path.join(HERE, "phase7_i4_variants.py"), "w").write(
    "# Far-field run of the Iteration 4 final design (written by pick_offset.py, patch_dx %g mm)\n"
    "VARIANTS = [(%r, %r)]\n" % (dx, ARGS.ff_name, nominal_text))
print("wrote batch_%s.py (19 cases), batch_%s.py (3 mesh paths), phase7_i4_variants.py (%s)" % (ARGS.tol_batch, ARGS.mesh_batch, ARGS.ff_name))
