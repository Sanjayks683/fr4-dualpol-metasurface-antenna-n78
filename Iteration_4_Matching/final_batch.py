"""Final step of Phase A: offset optimum of the short-stub feed (i4b_S, patch_dx -0.45 / -0.55 / -0.65 mm) and
batch_i4c.py with the final port-1 stub (re-screened from i4b_S_dx055: 9.25 -> 9.625 mm) at that offset, plus a
9.5 mm bracket. Same quadratic |S21|^2(dx) fit as offset_fit.py. Output: results\\offset_fit_S.json, batch_i4c.py."""
import json
import os

import numpy as np

import feasibility_screen as fs

B = os.path.join(fs.HERE, "results", "i4b")
RUNS = {-0.45: "i4b_S_dx045", -0.55: "i4b_S_dx055", -0.65: "i4b_S_dx065"}


def load(tag):
    d = np.array([[float(v) for v in l.split()] for l in open(os.path.join(B, tag + ".s2p")) if l.strip() and l[0] not in "!#"])
    return d[:, 0], d[:, 3] ** 2


xs = sorted(RUNS)
f, _ = load(RUNS[xs[0]])
Y = np.array([load(RUNS[x])[1] for x in xs])
coef = np.linalg.solve(np.vander(np.array(xs), 3), Y)
band = (f >= 3.3 - 1e-9) & (f <= 3.8 + 1e-9)
grid = np.arange(-1.0, -0.1, 0.01)
pred = np.array([np.clip(coef[0] * x * x + coef[1] * x + coef[2], 1e-14, None) for x in grid])
worst = -10 * np.log10(pred[:, band].max(1))
best = float(np.round(grid[np.argmax(worst)], 2))
best = min(max(best, -0.75), -0.35)                 # stay near the solved bracket (the fit is local)
fit = {"runs_worst_isolation_dB": {str(x): float(-10 * np.log10(Y[i][band].max())) for i, x in enumerate(xs)},
       "fitted_dx_mm": float(np.round(grid[np.argmax(worst)], 2)), "used_dx_mm": best,
       "predicted_worst_isolation_dB": float(worst.max())}
json.dump(fit, open(os.path.join(fs.HERE, "results", "offset_fit_S.json"), "w"), indent=1)
print(fit)

src = open(os.path.join(fs.HERE, "batch_i4b.py")).read()
s_line = next(l for l in src.splitlines() if l.strip().startswith("('i4b_S_dx055'"))
lines = ["# Batch i4c (written by final_batch.py): final Iteration 4 candidate. Short-stub port-1 feed of i4b with the",
         "# stub lengthened 9.25 -> 9.625 mm (re-screen of i4b_S_dx055: dip -19.9 -> about -21.1 dB) at the fitted offset;",
         "# 9.5 mm as a bracket. Everything else exactly as i4b_S.",
         'BATCH_NAME = "i4c"', src[src.index("CAND ="):src.index("VARIANTS = [")].rstrip(), "", "", "VARIANTS = ["]
for tag, stub in (("i4c_final_s9625", "9.625mm"), ("i4c_s950", "9.5mm")):
    line = s_line.replace("'i4b_S_dx055'", repr(tag)).replace("'stub1_l': '9.25mm'", "'stub1_l': '%s'" % stub)
    line = line.replace("dx('-0.55mm')", "dx('%gmm')" % best)
    assert stub in line and ("%gmm" % best) in line
    lines.append(line)
lines.append("]")
open(os.path.join(fs.HERE, "batch_i4c.py"), "w").write("\n".join(lines) + "\n")
print("wrote batch_i4c.py at patch_dx %g mm" % best)
