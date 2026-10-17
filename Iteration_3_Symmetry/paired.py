"""Like-for-like comparison of the candidate and the main design: same solver settings, same mesh path.

For each pair: worst isolation over n78 and the band-average coupling (rms |S21| over n78, in dB), so the
mesh-to-mesh spread can be seen against the design-to-design difference.

Usage:  py -3.11 paired.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from summarize import read_s2p, db, band  # noqa: E402

R = os.path.join(HERE, "results")
PAIRS = [
    ("design model, 2nd order, 3.5 GHz mesh", "mesh 1", ("f2", "f2_bo2"), ("f6", "f6_trim1")),
    ("design model, 2nd order, 3.5 GHz mesh", "mesh 2", ("f2", "f2_bo2_pr18"), ("f6", "f6_trim1_pr18")),
    ("hardware model, 2nd order, 3.5 GHz mesh", "mesh 1", ("v1", "v1_hw"), ("f7", "f7_hw")),
    ("hardware model, 2nd order, 3.5 GHz mesh", "mesh 2", ("v1", "v1_hw_pr18"), ("f7", "f7_hw_pr18")),
    ("hardware model, 2nd order, 3-frequency mesh", "mesh 1", ("f11", "f11_base_mf"), ("f10", "f10_cand_mf")),
    ("hardware model, 2nd order, 3-frequency mesh", "mesh 2", ("f11", "f11_base_mf_pr18"), ("f11", "f11_cand_mf_pr18")),
]


def stats(batch, tag):
    p = os.path.join(R, batch, tag + ".s2p")
    if not os.path.exists(p):
        return None
    f, s11, s21, s22 = read_s2p(p)
    n = band(f, 3.3, 3.8)
    return float(-db(s21[n]).max()), float(-20 * np.log10(np.sqrt(np.mean(np.abs(s21[n]) ** 2))))


def main():
    print("%-44s %-7s %26s %26s" % ("setting", "mesh", "worst isolation: main/cand", "band-average: main/cand"))
    for setting, mesh, base, cand in PAIRS:
        b, c = stats(*base), stats(*cand)
        if b is None or c is None:
            print("%-44s %-7s (not solved)" % (setting, mesh))
            continue
        print("%-44s %-7s %10.1f / %4.1f  (%+5.1f) %10.1f / %4.1f  (%+5.1f)" %
              (setting, mesh, b[0], c[0], c[0] - b[0], b[1], c[1], c[1] - b[1]))


if __name__ == "__main__":
    main()
