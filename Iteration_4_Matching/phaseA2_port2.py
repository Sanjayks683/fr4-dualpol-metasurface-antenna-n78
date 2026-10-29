"""Phase A2, port 2: re-screen the port-2 feed around the retune using an HFSS run of batch i4a (calibrated model).
Usage: py -3.11 phaseA2_port2.py [run tag, default i4_A_dx045] -> results\phaseA2_port2.json"""
import json
import os
import sys

import numpy as np

import feasibility_screen as fs
from phaseA_candidates import RES, TOL, zbare

tag = sys.argv[1] if len(sys.argv) > 1 else "i4_A_dx045"
L0, stub0, pad0 = 3.25, 3.375, 2.78                     # the port-2 retune in every i4a run
s, db = fs.read_s(7, 45 - (9 + L0 + 1), os.path.join(fs.HERE, "results", "i4a", tag + ".s2p"))
zb = fs.invert(s, L0, pad0, stub0)
z_rel = zbare("port2", fs.REL)
dz = [zbare("port2", os.path.join(RES, t)) - z_rel for t in TOL.values()]
print("%s port 2: HFSS worst %.2f dip %.2f; round trip %s" % (tag, db[fs.INB].max(), db[fs.INB].min(),
                                                               fs.score(fs.terminate(zb, L0, pad0, stub0))))
rows = []
for L in np.arange(2.5, 6.01, 0.25):
    for stub in np.arange(2.75, 4.51, 0.125):
        for pad in np.arange(1.53, 3.81, 0.25):
            w, dip = fs.score(fs.terminate(zb, L, pad, stub))
            if dip > -21.0 or w > -14.5:
                continue
            wt = max(fs.score(fs.terminate(zb + d, L, pad, stub))[0] for d in dz)
            rows.append(dict(L=float(L), stub=float(stub), pad=float(round(pad, 2)), dip=dip, worst_nominal=w,
                             worst_tol=wt))
rows.sort(key=lambda r: r["worst_tol"])
json.dump({"from_run": tag, "n": len(rows), "best": rows[:20]},
          open(os.path.join(fs.HERE, "results", "phaseA2_port2.json"), "w"), indent=1)
print("%d port-2 feeds with dip <= -21 and nominal <= -14.5:" % len(rows))
for r in rows[:8]:
    print("  L %4.2f stub %5.3f pad %4.2f | dip %6.2f nominal %6.2f tol %6.2f" % tuple(r[k] for k in
          ("L", "stub", "pad", "dip", "worst_nominal", "worst_tol")))
near = [r for r in rows if abs(r["L"] - L0) < 0.01 and abs(r["pad"] - pad0) < 0.02]
print("same L and pad, stub only:", [(r["stub"], round(r["dip"], 2), round(r["worst_nominal"], 2), round(r["worst_tol"], 2)) for r in near[:4]])
