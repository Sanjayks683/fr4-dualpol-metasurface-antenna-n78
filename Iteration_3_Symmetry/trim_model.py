"""Trim model: can a deliberate x offset of a board cancel the leftover port coupling across n78?

Per frequency, S21(d) = S0 + a*d + b*d^2 for each knob d (metasurface board ms_dx, patch board patch_dx), with a and b
from the +-0.5 mm runs of batch f5 and S0 the mean of two meshes of the untrimmed design (second-order elements,
batches f2/f3). Knobs are assumed to add (no cross term). Prints the best single-knob and two-knob trims and the
predicted worst-case isolation over n78; the predictions are then checked by solving the trimmed design.

Usage:  py -3.11 trim_model.py
"""
import itertools
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from summarize import read_s2p, db, band  # noqa: E402

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
STEP = 0.5   # mm, the f5 offsets


def s21(batch, tag):
    f, _, s, _ = read_s2p(os.path.join(R, batch, tag + ".s2p"))
    return f, s


def knob(batch, plus, minus, s0):
    f, sp = s21(batch, plus)
    _, sm = s21(batch, minus)
    a = (sp - sm) / (2 * STEP)
    b = (sp + sm - 2 * s0) / (2 * STEP ** 2)
    return a, b


def worst_iso(f, s):
    n = band(f, 3.3, 3.8)
    return float(-db(s[n]).max())


def report(name, f, s0, knobs, noise):
    n = band(f, 3.3, 3.8)
    print("\n== %s ==" % name)
    print("untrimmed: worst isolation %.1f dB (rms |S21| %.2e; mesh noise in the mean of two meshes ~%.1e)"
          % (worst_iso(f, s0), np.sqrt(np.mean(np.abs(s0[n]) ** 2)), noise / np.sqrt(2)))
    for kname, (a, b) in knobs.items():
        print("  %-9s slope rms %.2e /mm, curvature rms %.2e /mm^2" % (kname, np.sqrt(np.mean(np.abs(a[n]) ** 2)),
                                                                     np.sqrt(np.mean(np.abs(b[n]) ** 2))))
    grid = np.round(np.arange(-0.75, 0.7501, 0.025), 3)
    results = []
    names = list(knobs)
    for combo in itertools.product(grid, repeat=len(names)):
        s = s0.copy()
        for kname, d in zip(names, combo):
            a, b = knobs[kname]
            s = s + a * d + b * d * d
        results.append((worst_iso(f, s), combo))
    results.sort(reverse=True)
    for kname in names:
        single = max(r for r in results if all(abs(d) < 1e-9 for k2, d in zip(names, r[1]) if k2 != kname))
        print("  best single knob %-9s %+.3f mm -> worst isolation %.1f dB (model)" % (kname, single[1][names.index(kname)], single[0]))
    if len(names) > 1:
        best = results[0]
        print("  best both knobs  " + ", ".join("%s %+.3f mm" % (k, d) for k, d in zip(names, best[1]))
              + " -> worst isolation %.1f dB (model)" % best[0])
    return results


def main():
    # mesh noise of the second-order solution (two meshes of the same geometry)
    f, b1 = s21("f2", "f2_bo2")
    _, b2 = s21("f2", "f2_bo2_pr18")
    n = band(f, 3.3, 3.8)
    noise = float(np.sqrt(np.mean(np.abs(b1[n] - b2[n]) ** 2)))
    # dummy-coax design
    _, d1 = s21("f2", "f2_dcoax_bo2")
    _, d2 = s21("f3", "f3_dcoax_pr18")
    s0 = (d1 + d2) / 2
    have = lambda t: os.path.exists(os.path.join(R, "f5", t + ".s2p"))
    knobs = {}
    if have("f5_dc_ms_p05") and have("f5_dc_ms_m05"):
        knobs["ms_dx"] = knob("f5", "f5_dc_ms_p05", "f5_dc_ms_m05", s0)
    if have("f5_dc_pa_p05") and have("f5_dc_pa_m05"):
        knobs["patch_dx"] = knob("f5", "f5_dc_pa_p05", "f5_dc_pa_m05", s0)
    if knobs:
        report("dummy coax + trim", f, s0, knobs, noise)
    # main design (no dummy)
    s0m = (b1 + b2) / 2
    if have("f5_ms_p05") and have("f5_ms_m05"):
        report("main design + trim", f, s0m, {"ms_dx": knob("f5", "f5_ms_p05", "f5_ms_m05", s0m)}, noise)


if __name__ == "__main__":
    main()
