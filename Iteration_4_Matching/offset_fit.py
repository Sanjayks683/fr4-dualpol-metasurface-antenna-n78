"""Patch-offset optimum from the three i4_A runs (patch_dx -0.25 / -0.45 / -0.65 mm), then write batch_i4b.py.

If S21 depends linearly on the offset (S21 = a + b*dx, complex), |S21|^2 is a quadratic in dx at each frequency, fixed
exactly by three runs. The fit predicts |S21(dx)| over n78 for any dx; the offset that maximises the worst in-band
isolation is chosen. batch_i4b brackets the offset for the short-stub feed and checks the long-stub feed at the fitted offset. Output: results\\offset_fit.json, batch_i4b.py.
"""
import json
import os

import numpy as np

import feasibility_screen as fs

RUNS = {-0.25: "i4_A_dx025", -0.45: "i4_A_dx045", -0.65: "i4_A_dx065"}
B = os.path.join(fs.HERE, "results", "i4a")


def s21_sq(tag):
    d = np.array([[float(v) for v in l.split()] for l in open(os.path.join(B, tag + ".s2p")) if l.strip() and l[0] not in "!#"])
    return d[:, 0], d[:, 3] ** 2


xs = sorted(RUNS)
f, _ = s21_sq(RUNS[xs[0]])
Y = np.array([s21_sq(RUNS[x])[1] for x in xs])                 # 3 x nf
V = np.vander(np.array(xs), 3)                                  # rows [dx^2, dx, 1]
coef = np.linalg.solve(V, Y)                                    # 3 x nf: quadratic coefficients per frequency
band = (f >= 3.3 - 1e-9) & (f <= 3.8 + 1e-9)
grid = np.arange(-1.3, 0.001, 0.01)
pred = np.array([np.clip(coef[0] * x * x + coef[1] * x + coef[2], 1e-14, None) for x in grid])   # ng x nf
worst_iso = -10 * np.log10(pred[:, band].max(1))
best = float(grid[np.argmax(worst_iso)])
fit = {"best_dx_mm": round(best, 2), "predicted_worst_isolation_dB": float(worst_iso.max()),
       "runs_worst_isolation_dB": {str(x): float(-10 * np.log10(Y[i][band].max())) for i, x in enumerate(xs)},
       "predicted_curve_at_best": {"%.2f" % ff: float(-10 * np.log10(p)) for ff, p in
                                   zip(f[band][::10], pred[np.argmax(worst_iso)][band][::10])}}
json.dump(fit, open(os.path.join(fs.HERE, "results", "offset_fit.json"), "w"), indent=1)
print("runs: worst isolation %s" % fit["runs_worst_isolation_dB"])
print("fitted optimum patch_dx %.2f mm -> predicted worst in-band isolation %.1f dB" % (best, worst_iso.max()))
print("predicted S21 at the optimum:", fit["predicted_curve_at_best"])

# ---------------------------------------------------------------- batch i4b
r1 = json.load(open(os.path.join(fs.HERE, "results", "phaseA2_rescreen.json")))["best"]
long_stub = next(r for r in r1 if r["sec_l"] == 9.0 and r["ms_len1"] == 13.5 and r["stub"] == 10.875)
short = json.load(open(os.path.join(fs.HERE, "results", "phaseA2_shortstub.json")))["best"][0]
P2 = dict(ms_len2="3.25mm", stub2_l="3.25mm", pad2_w="2.53mm", air_gap="4.75mm")


def mm(v):
    return "%gmm" % round(v, 3)


def feed(r):
    return dict(ms_len1=mm(r["ms_len1"]), stub1_l=mm(r["stub"]), pad1_w=mm(r["pad"])), \
        ('DESIGN_VARS = DESIGN_VARS + [("sec1_w", "%s"), ("sec1_l", "%s"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = %g\n'
         % (mm(r["sec_w"]), mm(r["sec_l"]), r["sec_l"]))


# The fit tops out at 48.9 dB for the 11.25 mm stub (i4_A): its quarter-wave resonance makes the imbalance
# frequency-dependent, so batch i4b brackets the offset for the short-stub feed (S) and checks the long one (L) once.
variants = []
for name, r, dxs in (("S", short, (-0.55, -0.45, -0.65)), ("L", long_stub, (best,))):
    d, extra = feed(r)
    for dx in dxs:
        variants.append(("i4b_%s_dx%03d" % (name, round(-dx * 100)), dict(P2, **d), extra, mm(round(dx, 2))))
lines = ["# Batch i4b (written by offset_fit.py): refined feeds of Iteration 4 at the fitted patch offset.",
         "# L = long-stub port-1 feed re-screened from the i4_A HFSS run, S = short-stub fallback; port 2 re-screened.",
         'BATCH_NAME = "i4b"']
src = open(os.path.join(fs.HERE, "batch_i4a.py")).read()
lines.append(src[src.index("CAND ="):src.index("VARIANTS = [")].rstrip())
lines.append("\n\nVARIANTS = [")
for name, d, extra, ddx in variants:
    lines.append("    (%r, BASE + dv(**%r) + %r + dx(%r))," % (name, d, extra, ddx))
lines.append("]")
open(os.path.join(fs.HERE, "batch_i4b.py"), "w").write("\n".join(lines) + "\n")
print("wrote batch_i4b.py:", ", ".join("%s (%s)" % (v[0], v[3]) for v in variants))
print("long-stub feed:", long_stub)
print("short-stub feed:", short)
