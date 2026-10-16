"""How much of the run-to-run change in S21 is signal and how much is mesh noise?

Compares the complex S21 of each run in a folder with that folder's reference run, over n78.
Perturbations that keep the x = 0 mirror symmetry (y offsets, spacer height) cannot change the parity
argument, so their change in S21 bounds the noise floor; x offsets break the symmetry and are the signal.

Usage:  py -3.11 noise_check.py <folder> <reference_tag>
"""
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from summarize import read_s2p, db, band  # noqa: E402


def main():
    folder, ref_tag = sys.argv[1], sys.argv[2]
    runs = {os.path.splitext(os.path.basename(p))[0]: read_s2p(p) for p in sorted(glob.glob(os.path.join(folder, "*.s2p")))}
    f, _, s21r, _ = runs[ref_tag]
    n78 = band(f, 3.3, 3.8)
    print("reference %s: |S21| %.2e to %.2e over n78 (isolation %.1f to %.1f dB)" %
          (ref_tag, np.abs(s21r[n78]).min(), np.abs(s21r[n78]).max(), -db(s21r[n78]).max(), -db(s21r[n78]).min()))
    print("%-20s %10s %10s %10s %9s" % ("run", "rms|dS21|", "max|dS21|", "/|S21ref|", "iso min"))
    for tag, (fr, _, s21, _) in runs.items():
        if tag == ref_tag or not np.allclose(fr, f):
            continue
        d = s21[n78] - s21r[n78]
        print("%-20s %10.2e %10.2e %10.2f %9.2f" % (tag, np.sqrt(np.mean(np.abs(d) ** 2)), np.abs(d).max(),
                                                     np.sqrt(np.mean(np.abs(d) ** 2)) / np.sqrt(np.mean(np.abs(s21r[n78]) ** 2)),
                                                     -db(s21[n78]).max()))


if __name__ == "__main__":
    main()
