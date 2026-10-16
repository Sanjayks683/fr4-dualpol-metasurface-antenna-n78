"""Starting point for port 1's match with the symmetric routing (P1_ROUTE = "symmetric").

Reuses the main design's fitted coax-launch model (..\\Iteration_1_FR4\\coax_feed\\launch_model.py, fitted to its
first-order hardware-model runs, read-only here) and scans the junction-to-slot line length L, the open stub and
the launch pad. With the symmetric routing L = 2 * p1_side + p1_drop (centre-line length), and the route needs
p1_drop >= 11 mm (to pass below slot 1) and p1_side >= 3 mm (to clear the slot), so L >= 17 mm. Bends are ignored.
"""
import importlib.util
import os

import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "launch_model", os.path.join(HERE, "..", "Iteration_1_FR4", "coax_feed", "launch_model.py"))
lm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lm)


def fit():
    meas = {k: lm.read_gamma(k, v[0]) for k, v in lm.FIT_RUNS.items()
            if os.path.exists(os.path.join(lm.RUNS_DIR, k + ".s2p"))}

    def resid(x):
        r = [lm.gamma_model(x, *lm.FIT_RUNS[k]) - m for k, m in meas.items()]
        return np.concatenate([np.concatenate([d.real, d.imag]) for d in r])
    n = lm.N
    x0 = np.concatenate([np.full(n, 50.0), np.zeros(n), [1.0, 4.0, 0.13, 0.04, 3.33]])
    lo = np.concatenate([np.full(n, 1.0), np.full(n, -200.0), [0, -10, 0, -0.3, 2.8]])
    hi = np.concatenate([np.full(n, 400.0), np.full(n, 200.0), [3, 30, 0.6, 0.5, 3.9]])
    return least_squares(resid, x0, bounds=(lo, hi)).x


def main():
    x = fit()
    print("model check, main design (L 9.5, stub 5.5, no pad): worst %.2f dB" % lm.worst_db(lm.gamma_model(x, 9.5, 1.53, 5.5)))
    res = []
    for L in np.arange(17.0, 36.01, 0.5):
        for stub in np.arange(3.5, 8.01, 0.25):
            for pad in (1.53, 2.0, 2.5, 3.0, 3.5, 4.0):
                res.append((lm.worst_db(lm.gamma_model(x, L, pad, stub)), float(L), float(stub), float(pad)))
    res.sort()
    print("best launches for L >= 17 mm (worst |S11| in n78, model):")
    for r in res[:12]:
        print("  %6.2f dB   L %.1f mm  stub %.2f mm  pad %.2f mm" % r)
    print("best per L:")
    for L in np.arange(17.0, 36.01, 1.0):
        b = min(r for r in res if abs(r[1] - L) < 1e-6)
        print("  L %4.1f mm: %6.2f dB (stub %.2f, pad %.2f)" % (L, b[0], b[2], b[3]))


if __name__ == "__main__":
    main()
