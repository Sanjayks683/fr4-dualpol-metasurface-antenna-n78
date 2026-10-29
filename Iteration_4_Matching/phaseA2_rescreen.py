"""Phase A2: re-screen port 1 around candidate A using its HFSS result (HFSS-calibrated circuit model).

The i4_A run is inverted through the same layout chain (phaseA_analyze.invert_section), which absorbs the model error
at A's geometry; feeds near A are then re-terminated, so local changes are predicted far better than from the
released result. Scored on n78: worst nominal, dip, and worst over the released tolerance cases (their dZs).
Goal: keep a <= -20 dB dip but use the excess depth (-31 dB) to widen the band and recover tolerance margin.
Usage:  py -3.11 phaseA2_rescreen.py [run tag, default i4_A_dx045]  -> results\\phaseA2_rescreen.json
"""
import json
import os
import sys

import numpy as np

import feasibility_screen as fs
import phaseA_select as sel
from phaseA_analyze import batch_of, invert_section, variant_vars
from phaseA_candidates import RES, TOL, zbare

tag = sys.argv[1] if len(sys.argv) > 1 else "i4_A_dx045"
path = os.path.join(fs.HERE, "results", batch_of(tag), tag + ".s2p")
v = variant_vars(tag)
s_j, hfss_db = fs.read_s(1, 45 - (v["ms_len1"] + 1), path)
zb = invert_section(s_j, v["ms_len1"], v["sec1_w"], v["sec1_l"], v["pad1_w"], v["stub1_l"])
z_rel = zbare("port1", fs.REL)
dz = [zbare("port1", os.path.join(RES, t)) - z_rel for t in TOL.values()]
own = fs.score(sel.term(zb, v["ms_len1"], v["sec1_w"], v["sec1_l"], v["pad1_w"], v["stub1_l"]))
print("%s round trip: worst %.2f dip %.2f (HFSS %.2f / %.2f)" % (tag, own[0], own[1], hfss_db[fs.INB].max(),
                                                                hfss_db[fs.INB].min()))
rows = []
for sec_w in (0.42, 0.57):
    for pad in (sec_w, 2.0, 2.5):
        for sec_l in np.arange(max(2.0, v["sec1_l"] - 4), v["sec1_l"] + 4.01, 0.5):
            for ms_len1 in np.arange(v["ms_len1"] - 2.5, v["ms_len1"] + 2.51, 0.5):
                lead = sel.PAD_L if pad > sec_w else 0.0
                if ms_len1 - lead - sec_l < 2.0:
                    continue
                for stub in np.arange(v["stub1_l"] - 1.5, v["stub1_l"] + 0.751, 0.125):
                    if stub > ms_len1 - 1.5:
                        continue
                    w, dip = fs.score(sel.term(zb, ms_len1, sec_w, sec_l, pad, stub))
                    if dip > -20.5 or w > -11.0:
                        continue
                    wt = max(fs.score(sel.term(zb + d, ms_len1, sec_w, sec_l, pad, stub))[0] for d in dz)
                    rows.append(dict(sec_w=sec_w, pad=round(pad, 2), sec_l=float(sec_l), ms_len1=float(ms_len1),
                                     stub=float(stub), dip=dip, worst_nominal=w, worst_tol=wt))
rows.sort(key=lambda r: r["worst_tol"])
json.dump({"from_run": tag, "n": len(rows), "best": rows[:20]},
          open(os.path.join(fs.HERE, "results", "rescreen_%s.json" % tag), "w"), indent=1)
print("%d feeds with dip <= -20.5 and nominal <= -11 dB; best by worst-over-tolerances:" % len(rows))
for r in rows[:10]:
    print("  w %.2f pad %.2f sec_l %4.1f ms_len1 %4.1f stub %6.3f | dip %6.2f nominal %6.2f tol %6.2f"
          % (r["sec_w"], r["pad"], r["sec_l"], r["ms_len1"], r["stub"], r["dip"], r["worst_nominal"], r["worst_tol"]))
same = [r for r in rows if r["sec_w"] == v["sec1_w"] and r["pad"] == v["pad1_w"] and r["sec_l"] == v["sec1_l"]
        and r["ms_len1"] == v["ms_len1"]]
print("same section and line, stub only:")
for r in sorted(same, key=lambda r: r["worst_tol"])[:5]:
    print("  stub %6.3f | dip %6.2f nominal %6.2f tol %6.2f" % (r["stub"], r["dip"], r["worst_nominal"], r["worst_tol"]))
