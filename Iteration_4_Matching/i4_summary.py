"""Validation summary of the Iteration 4 design, with the same metric definitions as the release summary
(..\\Iteration_3_Symmetry\\release_summary.py) and a side-by-side with the released design.

Reads (whatever has finished so far):
  results\\phase7\\i4_final   far-field run of the final design (run ..\\Iteration_1_FR4\\generate_all_champion_plots.py
                              on it first; this script does that when its metrics file is missing)
  results\\i4e\\*.s2p          the 19 tolerance / as-built cases      results\\i4f\\*.s2p   mesh-path study
Targets: both ports <= -20 dB dip and <= -10 dB across n78 (nominal), n78 covered in every tolerance case,
isolation >= 50 dB. Output: results\\i4_validation.json and a printed table.
Usage:  py -3.11 i4_summary.py [--ff i4_final_dx085 --tol i4g --mesh i4h]
"""
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(HERE, "results")
BAND = (3.3, 3.8)
REL = json.load(open(os.path.join(ROOT, "Iteration_3_Symmetry", "results", "release_validation.json")))


def touchstone(path):
    v = []
    for line in open(path):
        s = line.split("!")[0].split()
        if s and not s[0].startswith("#"):
            v += [float(x) for x in s]
    a = np.array(v).reshape(-1, 9)
    return a[:, 0], a[:, 1], a[:, 3], a[:, 7]


def network(path):
    f, m11, m21, m22 = touchstone(path)
    b = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
    out = {}
    for name, m in (("S11", m11), ("S22", m22)):
        d = 20 * np.log10(m)
        ok = d <= -10
        k = int(np.argmin(np.where(b, d, 0)))
        lo = hi = k
        while lo > 0 and ok[lo - 1]:
            lo -= 1
        while hi < len(f) - 1 and ok[hi + 1]:
            hi += 1
        out[name + "_worst_dB"] = round(float(d[b].max()), 2)
        out[name + "_dip_dB"] = round(float(d[b].min()), 2)
        out[name + "_band_GHz"] = [float(f[lo]), float(f[hi])]
        out[name + "_bw_pct"] = round(200 * (f[hi] - f[lo]) / (f[hi] + f[lo]), 1)
        out[name + "_covers_n78"] = bool(ok[b].all())
    iso = -20 * np.log10(m21)
    out["isolation_min_dB"] = round(float(iso[b].min()), 2)
    out["isolation_min_at_GHz"] = round(float(f[b][np.argmin(iso[b])]), 3)
    return out


def convergence(path):
    if not os.path.exists(path):
        return None
    t = open(path).read()
    rows = re.findall(r"^\s+(\d+)\|\s+(\d+)\|\s+([\d.N/A]+)\|", t, re.M)
    return {"passes": int(re.search(r"Completed : (\d+)", t).group(1)),
            "converged": re.search(r"Converged : (\w+)", t).group(1) == "Yes",
            "elements": int(rows[-1][1]), "final_delta_S": float(rows[-1][2])}


def far_field(folder):
    mf = os.path.join(folder, "metrics_Iteration1_FR4.json")
    if not os.path.exists(mf):
        subprocess.run([sys.executable, os.path.join(ROOT, "Iteration_1_FR4", "generate_all_champion_plots.py"), folder],
                       capture_output=True, text=True)
    m = json.load(open(mf))["far_field"]
    r = {}
    for p in ("P1", "P2"):
        d = m[p]
        cuts = d["cuts"].values()
        r[p] = {"peak_gain_dBi": [min(d["peak_realized_gain_dBi"]), max(d["peak_realized_gain_dBi"])],
                "rad_eff_pct": [min(d["radiation_efficiency_pct"]), max(d["radiation_efficiency_pct"])],
                "broadside_xpd_min_dB": min(d["broadside_XPD_dB"]),
                "front_to_back_dB": [min(c["front_to_back_dB"] for c in cuts), max(c["front_to_back_dB"] for c in cuts)],
                "hpbw_E_deg": [min(v["HPBW_deg"] for k, v in d["cuts"].items() if k.startswith("E")),
                               max(v["HPBW_deg"] for k, v in d["cuts"].items() if k.startswith("E"))],
                "hpbw_H_deg": [min(v["HPBW_deg"] for k, v in d["cuts"].items() if k.startswith("H")),
                               max(v["HPBW_deg"] for k, v in d["cuts"].items() if k.startswith("H"))]}
    out = subprocess.run([sys.executable, os.path.join(ROOT, "Iteration_3_Symmetry", "beam_xpd.py"), folder],
                         capture_output=True, text=True).stdout
    loc = [float(x) for x in re.findall(r"local ([\d.]+)", out)]
    r["beam_local_xpd_min_dB"] = min(loc) if loc else None
    return r


import argparse
AP = argparse.ArgumentParser()
AP.add_argument("--ff", default="i4_final")
AP.add_argument("--tol", default="i4e")
AP.add_argument("--mesh", default="i4f")
ARGS = AP.parse_args()
summary = {"design": json.load(open(os.path.join(RES, ARGS.ff + ".json"))) if os.path.exists(os.path.join(RES, ARGS.ff + ".json")) else None}
ff_dir = os.path.join(RES, "phase7", ARGS.ff)
nominal = None
if glob.glob(os.path.join(ff_dir, "*.s2p")):
    s2p = glob.glob(os.path.join(ff_dir, "*.s2p"))[0]
    conv = glob.glob(os.path.join(ff_dir, "*.conv"))
    nominal = {"network": network(s2p), "convergence": convergence(conv[0]) if conv else None}
    try:
        nominal["far_field"] = far_field(ff_dir)
    except Exception as e:                     # far-field exports still missing or failed
        nominal["far_field_error"] = str(e)
summary["nominal"] = nominal
tol = {os.path.splitext(os.path.basename(p))[0]: {"network": network(p), "convergence": convergence(p[:-4] + ".conv")}
       for p in sorted(glob.glob(os.path.join(RES, ARGS.tol, "*.s2p")))}
mesh = {os.path.splitext(os.path.basename(p))[0]: {"network": network(p), "convergence": convergence(p[:-4] + ".conv")}
        for p in sorted(glob.glob(os.path.join(RES, ARGS.mesh, "*.s2p")))}
summary["tolerance"] = tol
summary["mesh"] = mesh
if tol:
    t = [v["network"] for v in tol.values()]
    summary["tolerance_summary"] = {
        "cases_done": len(t), "isolation_range_dB": [min(x["isolation_min_dB"] for x in t), max(x["isolation_min_dB"] for x in t)],
        "worst_S11_dB": max(x["S11_worst_dB"] for x in t), "worst_S22_dB": max(x["S22_worst_dB"] for x in t),
        "all_cover_n78": all(x["S11_covers_n78"] and x["S22_covers_n78"] for x in t),
        "not_converged": [k for k, v in tol.items() if v["convergence"] and not v["convergence"]["converged"]]}
if nominal:
    n = nominal["network"]
    summary["targets"] = {"S11_dip_le_-20": n["S11_dip_dB"] <= -20, "S22_dip_le_-20": n["S22_dip_dB"] <= -20,
                          "n78_matched_nominal": n["S11_covers_n78"] and n["S22_covers_n78"],
                          "isolation_ge_50_nominal": n["isolation_min_dB"] >= 50,
                          "n78_matched_all_tolerances": summary.get("tolerance_summary", {}).get("all_cover_n78"),
                          "isolation_ge_50_all_tolerances": (summary["tolerance_summary"]["isolation_range_dB"][0] >= 50)
                          if tol else None}
json.dump(summary, open(os.path.join(RES, "validation_%s.json" % ARGS.ff), "w"), indent=1)

rel = REL["runs"]["p9_final"]
print("== Iteration 4 vs released (simulated, hardware model)")
if nominal:
    n = nominal["network"]
    print("  S11 worst / dip   %6.2f / %6.2f dB   (released %6.2f)" % (n["S11_worst_dB"], n["S11_dip_dB"], rel["network"]["S11_worst_dB"]))
    print("  S22 worst / dip   %6.2f / %6.2f dB   (released %6.2f)" % (n["S22_worst_dB"], n["S22_dip_dB"], rel["network"]["S22_worst_dB"]))
    print("  BW P1 / P2        %5.1f / %5.1f %%     (released %.1f / %.1f)" % (n["S11_bw_pct"], n["S22_bw_pct"],
                                                                            rel["network"]["S11_bw_pct"], rel["network"]["S22_bw_pct"]))
    print("  isolation         %6.2f dB at %.3f GHz (released %.2f)" % (n["isolation_min_dB"], n["isolation_min_at_GHz"],
                                                                     rel["network"]["isolation_min_dB"]))
    if "far_field" in nominal:
        for p in ("P1", "P2"):
            a, b = nominal["far_field"][p], rel["far_field"][p]
            print("  %s gain %s dBi (rel %s) | rad eff %s %% (rel %s) | broadside XPD %.1f (rel %.1f) | F/B %s (rel %s)"
                  % (p, a["peak_gain_dBi"], b["peak_gain_dBi"], a["rad_eff_pct"], b["rad_eff_pct"],
                     a["broadside_xpd_min_dB"], b["broadside_xpd_min_dB"], a["front_to_back_dB"], b["front_to_back_dB"]))
        print("  beam-local XPD min %s dB (released %s)" % (nominal["far_field"]["beam_local_xpd_min_dB"],
                                                           rel["far_field"]["beam_local_xpd_min_dB"]))
    elif "far_field_error" in nominal:
        print("  far field not available yet:", nominal["far_field_error"][:120])
if tol:
    print("== tolerance cases done: %d / 19" % len(tol))
    for k, v in tol.items():
        n = v["network"]
        print("  %-24s S11 %6.2f  S22 %6.2f  iso %6.2f%s" % (k, n["S11_worst_dB"], n["S22_worst_dB"], n["isolation_min_dB"],
              "" if (n["S11_covers_n78"] and n["S22_covers_n78"]) else "   <-- n78 NOT covered"))
    print("  summary:", json.dumps(summary["tolerance_summary"]))
if mesh:
    print("== mesh paths:", {k: v["network"]["isolation_min_dB"] for k, v in mesh.items()})
if "targets" in summary:
    print("== targets:", summary["targets"])
