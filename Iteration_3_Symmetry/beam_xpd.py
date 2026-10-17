"""Cross-polarization inside the beam, two ways, from a Phase 7 export folder.

  broadside-referenced: co-pol at broadside minus the largest cross-pol inside the 3 dB beam (what the main metrics
                        script reports as "max cross-pol within HPBW ... below broadside co-pol")
  local:                the smallest co-pol minus cross-pol at the same angle inside the 3 dB beam (the polarization
                        discrimination a receiver at that angle actually sees)
Principal planes, Ludwig-3, same helpers as ..\\Iteration_1_FR4\\generate_all_champion_plots.py (copied, not imported,
because that script runs on import).

Usage:  py -3.11 beam_xpd.py results/phase7/p7_trim1_hw [results/phase7/p7_current_hw ...]
"""
import os
import re
import sys

import numpy as np
import pandas as pd

CUT_FREQS = ("3.3GHz", "3.5GHz", "3.8GHz")
CO_AXIS = {"P1": "x", "P2": "y"}
PLANES = {"P1": {"E-plane": "0deg", "H-plane": "90deg"}, "P2": {"E-plane": "90deg", "H-plane": "0deg"}}


def column(df, quantity, **keys):
    for c in df.columns[1:]:
        q = c.split(" [")[0].split(" - ")[0].strip()
        k = dict(re.findall(r"(\w+)='([^']*)'", c))
        if q == quantity and all(k.get(n) == v for n, v in keys.items()):
            return df[c].values
    raise KeyError(quantity)


def ludwig3(df, phi_deg, **keys):
    eth = column(df, "re(rETheta)", **keys) + 1j * column(df, "im(rETheta)", **keys)
    eph = column(df, "re(rEPhi)", **keys) + 1j * column(df, "im(rEPhi)", **keys)
    phi = np.deg2rad(phi_deg)
    ex = eth * np.cos(phi) - eph * np.sin(phi)
    ey = eth * np.sin(phi) + eph * np.cos(phi)
    tot = np.abs(eth) ** 2 + np.abs(eph) ** 2
    return np.abs(ex) ** 2 / tot, np.abs(ey) ** 2 / tot


def hpbw(theta, g):
    k = int(np.argmax(np.where(np.abs(theta) <= 90, g, -np.inf)))
    lo = hi = k
    while lo > 0 and g[lo - 1] >= g[k] - 3:
        lo -= 1
    while hi < len(theta) - 1 and g[hi + 1] >= g[k] - 3:
        hi += 1
    return theta[lo], theta[hi]


def main():
    for folder in sys.argv[1:]:
        print("== %s" % folder)
        for port in ("P1", "P2"):
            cuts = pd.read_csv(os.path.join(folder, "farfield_cuts_%s.csv" % port))
            theta = cuts.iloc[:, 0].values.astype(float)
            order = np.argsort(theta)
            theta = theta[order]
            for plane, phi in PLANES[port].items():
                row = []
                for fq in CUT_FREQS:
                    rg = column(cuts, "dB(RealizedGainTotal)", Freq=fq, Phi=phi)[order]
                    fx, fy = ludwig3(cuts, float(phi[:-3]), Freq=fq, Phi=phi)
                    co, cr = (fx, fy) if CO_AXIS[port] == "x" else (fy, fx)
                    co_db = rg + 10 * np.log10(co[order])
                    cr_db = rg + 10 * np.log10(np.maximum(cr[order], 1e-12))
                    lo, hi = hpbw(theta, co_db)
                    m = (theta >= lo) & (theta <= hi)
                    i0 = int(np.argmin(np.abs(theta)))
                    row.append("%s: broadside-ref %.1f, local %.1f" % (fq, co_db[i0] - cr_db[m].max(), (co_db - cr_db)[m].min()))
                print("  %s %s  " % (port, plane) + " | ".join(row))


if __name__ == "__main__":
    main()
