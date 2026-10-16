"""Summarize a symmetry-restoration batch: match, isolation and the complex change in S21 against a reference.

Usage:  py -3.11 summarize.py f1 [reference_tag]
Reads results/<batch>/*.s2p (Touchstone, magnitude/angle) and writes results/<batch>/<batch>_summary.csv.
Isolation is the worst (smallest) -|S21| in dB over n78 (3.3-3.8 GHz) and over 3.2-4.0 GHz.
"""
import csv
import glob
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def read_s2p(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            p = line.split()
            if p and p[0][0] not in "!#" and len(p) >= 9:
                rows.append([float(v) for v in p[:9]])
    a = np.array(rows)
    f = a[:, 0]

    def c(k):
        return a[:, k] * np.exp(1j * np.radians(a[:, k + 1]))
    return f, c(1), c(3), c(7)          # S11, S21, S22


def read_conv(path):
    """Final adaptive pass: (solved tetrahedra, max delta S), or (None, None) if the file is missing."""
    try:
        rows = [l.split("|") for l in open(path) if l.strip()[:1].isdigit() and "|" in l]
        last = [c.strip() for c in rows[-1]]
        return int(last[1]), last[2]
    except (OSError, IndexError, ValueError):
        return None, None


def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-12))


def band(f, lo, hi):
    return (f >= lo - 1e-9) & (f <= hi + 1e-9)


def main():
    batch = sys.argv[1]
    folder = os.path.join(HERE, "results", batch)
    files = sorted(glob.glob(os.path.join(folder, "*.s2p")))
    data = {os.path.splitext(os.path.basename(p))[0]: read_s2p(p) for p in files}
    ref_tag = sys.argv[2] if len(sys.argv) > 2 else next((t for t in data if t.endswith("_ref")), None)
    ref = data.get(ref_tag)
    out_rows = []
    hdr = ("%-22s %8s %8s %9s %9s %9s %10s %12s" %
           ("run", "S11 wst", "S22 wst", "iso n78", "@GHz", "iso wide", "iso peak", "|dS21| max"))
    print(hdr + "   tets  dS")
    for tag, (f, s11, s21, s22) in data.items():
        n78 = band(f, 3.3, 3.8)
        wide = band(f, 3.2, 4.0)
        iso = -db(s21)
        k = np.argmin(np.where(n78, iso, np.inf))
        d = ""
        dmax = float("nan")
        if ref is not None and tag != ref_tag and np.allclose(f, ref[0]):
            dmax = float(db(np.max(np.abs(s21[n78] - ref[2][n78]))))
            d = "%7.1f dB" % dmax
        row = {
            "run": tag,
            "S11_worst_n78_dB": round(float(db(s11[n78]).max()), 2),
            "S22_worst_n78_dB": round(float(db(s22[n78]).max()), 2),
            "S11_cov_n78_pct": round(100.0 * float(np.mean(db(s11[n78]) <= -10)), 1),
            "S22_cov_n78_pct": round(100.0 * float(np.mean(db(s22[n78]) <= -10)), 1),
            "iso_min_n78_dB": round(float(iso[n78].min()), 2),
            "iso_min_at_GHz": round(float(f[k]), 3),
            "iso_min_3p2_4p0_dB": round(float(iso[wide].min()), 2),
            "iso_peak_n78_dB": round(float(iso[n78].max()), 2),
            "max_abs_dS21_vs_ref_dB": None if math.isnan(dmax) else round(dmax, 1),
        }
        row["final_tets"], row["final_delta_S"] = read_conv(os.path.join(folder, tag + ".conv"))
        out_rows.append(row)
        print("%-22s %8.2f %8.2f %9.2f %9.3f %9.2f %10.2f %12s" %
              (tag, row["S11_worst_n78_dB"], row["S22_worst_n78_dB"], row["iso_min_n78_dB"], row["iso_min_at_GHz"],
               row["iso_min_3p2_4p0_dB"], row["iso_peak_n78_dB"], d) + "  %6s %s" % (row["final_tets"], row["final_delta_S"]))
    if ref is not None:
        print("\nIsolation (dB) across n78:")
        freqs = [3.3, 3.4, 3.5, 3.6, 3.7, 3.8]
        print("%-22s" % "run" + "".join("%8.2f" % x for x in freqs))
        for tag, (f, s11, s21, s22) in data.items():
            vals = [-db(s21[np.argmin(np.abs(f - x))]) for x in freqs]
            print("%-22s" % tag + "".join("%8.1f" % v for v in vals))
    with open(os.path.join(folder, batch + "_summary.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)


if __name__ == "__main__":
    main()
