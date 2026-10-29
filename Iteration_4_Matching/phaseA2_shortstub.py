"""Phase A2 fallback: port-1 feeds with a shorter open stub (further from its quarter-wave resonance, which makes the
isolation frequency-dependent in run i4_A), still with a <= -20 dB dip. HFSS-calibrated on i4_A_dx045.
Output: results\phaseA2_shortstub.json."""
import json
import os

import numpy as np

import feasibility_screen as fs
import phaseA_select as sel
from phaseA_analyze import invert_section, variant_vars
from phaseA_candidates import RES, TOL, zbare

tag = "i4_A_dx045"
v = variant_vars(tag)
s_j, _ = fs.read_s(1, 45 - (v["ms_len1"] + 1), os.path.join(fs.HERE, "results", "i4a", tag + ".s2p"))
zb = invert_section(s_j, v["ms_len1"], v["sec1_w"], v["sec1_l"], v["pad1_w"], v["stub1_l"])
z_rel = zbare("port1", fs.REL)
dz = [zbare("port1", os.path.join(RES, t)) - z_rel for t in TOL.values()]
rows = []
for sec_w in (0.42, 0.57):
    for pad in (sec_w, 2.0, 2.5, 3.0):
        for sec_l in np.arange(3.0, 13.01, 0.5):
            for ms_len1 in np.arange(9.0, 17.01, 0.5):
                lead = sel.PAD_L if pad > sec_w else 0.0
                if ms_len1 - lead - sec_l < 2.0:
                    continue
                for stub in np.arange(6.0, 9.51, 0.25):
                    w, dip = fs.score(sel.term(zb, ms_len1, sec_w, sec_l, pad, stub))
                    if dip > -20.5 or w > -11.0:
                        continue
                    wt = max(fs.score(sel.term(zb + d, ms_len1, sec_w, sec_l, pad, stub))[0] for d in dz)
                    rows.append(dict(sec_w=sec_w, pad=round(pad, 2), sec_l=float(sec_l), ms_len1=float(ms_len1),
                                     stub=float(stub), dip=dip, worst_nominal=w, worst_tol=wt))
rows.sort(key=lambda r: r["worst_tol"])
json.dump({"from_run": tag, "n": len(rows), "best": rows[:20]},
          open(os.path.join(fs.HERE, "results", "phaseA2_shortstub.json"), "w"), indent=1)
print("%d feeds with stub <= 9.5 mm, dip <= -20.5, nominal <= -11:" % len(rows))
for r in rows[:8]:
    print("  w %.2f pad %.2f sec_l %4.1f ms_len1 %4.1f stub %5.2f | dip %6.2f nominal %6.2f tol %6.2f"
          % (r["sec_w"], r["pad"], r["sec_l"], r["ms_len1"], r["stub"], r["dip"], r["worst_nominal"], r["worst_tol"]))
for cap in (8.0, 8.5, 9.0):
    sub = [r for r in rows if r["stub"] <= cap]
    if sub:
        r = sub[0]
        print("  best with stub <= %.1f: stub %.2f sec %.2fx%.1f ms_len1 %.1f pad %.2f | dip %.2f nominal %.2f tol %.2f"
              % (cap, r["stub"], r["sec_w"], r["sec_l"], r["ms_len1"], r["pad"], r["dip"], r["worst_nominal"], r["worst_tol"]))
