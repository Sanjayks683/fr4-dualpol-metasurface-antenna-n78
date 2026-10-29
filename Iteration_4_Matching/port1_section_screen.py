"""Port 1 with one extra line section (impedance Z2, length l2) between the coax junction and the 50-ohm line:
feeds with a <= -20 dB dip in n78, ranked by the worst match over the released design's tolerance cases
(their dZs applied to each metasurface-gap variant). Circuit model only; output results\port1_section_screen.json."""
import json
import os

import numpy as np

import feasibility_screen as fs
from phaseA_candidates import NOMINAL, RES, TOL, zbare

z_rel = zbare("port1", fs.REL)
dz = {k: zbare("port1", os.path.join(RES, v)) - z_rel for k, v in TOL.items()}
out = {}
for gap, path in NOMINAL.items():
    zn = zbare("port1", path)
    rows = []
    for Z2 in (30, 35, 40, 45, 60, 65, 70, 75, 80, 90):
        for l2 in np.arange(2.0, 12.01, 1.0):
            for L in np.arange(3.0, 11.01, 0.5):
                for stub in np.arange(5.0, 10.01, 0.25):
                    if stub > L + l2 - 1.5:          # stub end must stay clear of the mirror cable (starts at L + l2 + 1)
                        continue
                    for pad in (1.53, 2.0, 2.5):
                        w_nom, dip = fs.score(fs.terminate(zn, L, pad, stub, (Z2, l2)))
                        if dip > -20.0 or w_nom > -10.5:
                            continue
                        w_tol = max(fs.score(fs.terminate(zn + d, L, pad, stub, (Z2, l2)))[0] for d in dz.values())
                        rows.append({"Z2": Z2, "l2": float(l2), "L": float(L), "stub": float(stub), "pad": pad,
                                     "junction_to_slot_mm": float(L + l2), "dip_dB": dip, "worst_nominal_dB": w_nom,
                                     "worst_over_tolerances_dB": w_tol})
    rows.sort(key=lambda r: r["worst_over_tolerances_dB"])
    out[gap] = {"n_candidates": len(rows), "best": rows[:10]}
    print("== port1 %s: %d section feeds with a <=-20 dB dip" % (gap, len(rows)))
    for r in rows[:6]:
        print("   Z2 %2d l2 %4.1f L %4.1f stub %5.2f pad %4.2f (junction %4.1f mm) | dip %6.2f nominal %6.2f tolerances %6.2f"
              % (r["Z2"], r["l2"], r["L"], r["stub"], r["pad"], r["junction_to_slot_mm"], r["dip_dB"],
                 r["worst_nominal_dB"], r["worst_over_tolerances_dB"]))
json.dump(out, open(os.path.join(fs.HERE, "results", "port1_section_screen.json"), "w"), indent=1)
