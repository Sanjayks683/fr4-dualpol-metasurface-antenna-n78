"""Fabrication / boundary / mesh checks of the Iteration 4 design (batch_i4i and its follow-up batch_i4j), next to the
nominal run, the circuit-model predictions (results/fab_model_i4i.json, from fab_sensitivity_model.py) and the earlier
mesh paths (results/i4h). Reads whatever has finished in results/i4i and results/i4j; writes
results/fab_check_i4i.json and prints a table.
  fabrication cases   S11 / S22 should stay <= -10 dB across n78 (3.3-3.8 GHz)
  i4i_pad40_ds0025    isolation and matching against i4h_mesh_ds0025 (same convergence target, 27 mm air pad)
  i4i_mesh_ds0015     isolation trend with mesh refinement (nominal -> i4h_mesh_3conv -> i4h_mesh_ds0025 -> this)
  i4j stub trims      the thin-board cases with the port-1 stub shortened, against the same boards with 9.5 mm
  i4j_pad50_ds0025    air box 27 -> 40 -> 50 mm on the same convergence target
Usage:  py -3.11 fab_check_summary.py
"""
import glob
import json
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
BAND = (3.3, 3.8)


def touchstone(path):
    v = []
    for line in open(path):
        s = line.split("!")[0].split()
        if s and not s[0].startswith("#"):
            v += [float(x) for x in s]
    a = np.array(v).reshape(-1, 9)
    return a[:, 0], a[:, 1], a[:, 3], a[:, 7]


def network(path):
    """As i4_summary.network (that script runs on import)."""
    f, m11, m21, m22 = touchstone(path)
    b = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
    out = {}
    for name, m in (("S11", m11), ("S22", m22)):
        d = 20 * np.log10(m)
        out[name + "_worst_dB"] = round(float(d[b].max()), 2)
        out[name + "_dip_dB"] = round(float(d[b].min()), 2)
        out[name + "_dip_GHz"] = round(float(f[b][np.argmin(d[b])]), 3)
        out[name + "_covers_n78"] = bool((d[b] <= -10).all())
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


def solved(path):
    return {"network": network(path), "convergence": convergence(path[:-4] + ".conv")}


BATCHES = {}                    # tag -> results folder; batch_i4i first, then the follow-up batch_i4j once written
for name in ("batch_i4i", "batch_i4j"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        ns = {}
        exec(open(os.path.join(HERE, name + ".py")).read(), ns)
        BATCHES.update((t, ns["BATCH_NAME"]) for t, _ in ns["VARIANTS"])
TAGS = list(BATCHES)
FAB = TAGS[:6]
TRIM = {"i4j_h072_s800": "i4i_h072", "i4j_h072_etch_s775": "i4i_h072_etch_p05"}    # trimmed -> same board, 9.5 mm
mp = os.path.join(RES, "fab_model_i4i.json")
MODEL = {}
if os.path.exists(mp):
    j = json.load(open(mp))
    MODEL = dict(j["batch_i4i"], **j.get("batch_i4j", {}))

nom_dir = os.path.join(RES, "phase7", "i4_final_dx085")
nominal = {"network": network(glob.glob(os.path.join(nom_dir, "*.s2p"))[0]),
           "convergence": convergence(glob.glob(os.path.join(nom_dir, "*.conv"))[0])}
runs = {t: solved(os.path.join(RES, b, t + ".s2p")) for t, b in BATCHES.items() if os.path.exists(os.path.join(RES, b, t + ".s2p"))}
for t in runs:
    if t in MODEL:
        runs[t]["model_S11_worst_dB"] = MODEL[t]["S11_worst_dB"]
mesh = {os.path.splitext(os.path.basename(p))[0]: solved(p) for p in sorted(glob.glob(os.path.join(RES, "i4h", "*.s2p")))}

print("%-20s %8s %8s %8s %8s %8s %7s %5s  %s" % ("run", "S11 wst", "(model)", "S11 dip", "S22 wst", "S22 dip", "iso",
                                               "n78", "passes / elements / dS / converged"))
for t, r in [("nominal", nominal)] + [(t, runs[t]) for t in TAGS if t in runs]:
    n, c = r["network"], r["convergence"]
    model = "%8.2f" % r["model_S11_worst_dB"] if "model_S11_worst_dB" in r else "%8s" % "-"
    print("%-20s %8.2f %s %8.2f %8.2f %8.2f %7.2f %5s  %s" % (
        t, n["S11_worst_dB"], model, n["S11_dip_dB"], n["S22_worst_dB"], n["S22_dip_dB"], n["isolation_min_dB"],
        "yes" if n["S11_covers_n78"] and n["S22_covers_n78"] else "NO",
        "%d / %d / %.5f / %s" % (c["passes"], c["elements"], c["final_delta_S"], c["converged"]) if c else "-"))
missing = [t for t in TAGS if t not in runs]
if missing:
    print("not (yet) solved:", ", ".join(missing))

checks = {}
fab = [runs[t]["network"] for t in FAB if t in runs]
if fab:
    checks["fabrication"] = {"cases": len(fab), "all_cover_n78": all(x["S11_covers_n78"] and x["S22_covers_n78"] for x in fab),
                             "worst_S11_dB": max(x["S11_worst_dB"] for x in fab),
                             "worst_S22_dB": max(x["S22_worst_dB"] for x in fab),
                             "isolation_range_dB": [min(x["isolation_min_dB"] for x in fab), max(x["isolation_min_dB"] for x in fab)]}
if "i4i_pad40_ds0025" in runs and "i4h_mesh_ds0025" in mesh:
    a, b = runs["i4i_pad40_ds0025"]["network"], mesh["i4h_mesh_ds0025"]["network"]
    checks["boundary"] = {"isolation_27mm_dB": b["isolation_min_dB"], "isolation_40mm_dB": a["isolation_min_dB"],
                          "isolation_delta_dB": round(a["isolation_min_dB"] - b["isolation_min_dB"], 2),
                          "S11_worst_delta_dB": round(a["S11_worst_dB"] - b["S11_worst_dB"], 2),
                          "S22_worst_delta_dB": round(a["S22_worst_dB"] - b["S22_worst_dB"], 2),
                          "converged_40mm": (runs["i4i_pad40_ds0025"]["convergence"] or {}).get("converged")}
trend = [("nominal", nominal)] + [(k, mesh[k]) for k in ("i4h_mesh_3conv", "i4h_mesh_ds0025", "i4h_mesh_r30") if k in mesh]
if "i4i_mesh_ds0015" in runs:
    trend.append(("i4i_mesh_ds0015", runs["i4i_mesh_ds0015"]))
checks["mesh_trend"] = [{"run": k, "isolation_min_dB": r["network"]["isolation_min_dB"], "S11_worst_dB": r["network"]["S11_worst_dB"],
                         "elements": r["convergence"]["elements"], "final_delta_S": r["convergence"]["final_delta_S"],
                         "converged": r["convergence"]["converged"]} for k, r in trend if r["convergence"]]
trim = {}
for t, u in TRIM.items():
    if t in runs and u in runs:
        a, b = runs[u]["network"], runs[t]["network"]
        trim[t] = {"untrimmed": u, "S11_worst_dB": [a["S11_worst_dB"], b["S11_worst_dB"]],
                   "model_S11_worst_dB": MODEL.get(t, {}).get("S11_worst_dB"), "S22_worst_dB": [a["S22_worst_dB"], b["S22_worst_dB"]],
                   "isolation_min_dB": [a["isolation_min_dB"], b["isolation_min_dB"]],
                   "covers_n78": b["S11_covers_n78"] and b["S22_covers_n78"]}
if trim:
    checks["stub_trim"] = trim
box = [("27mm", mesh.get("i4h_mesh_ds0025")), ("40mm", runs.get("i4i_pad40_ds0025")), ("50mm", runs.get("i4j_pad50_ds0025"))]
checks["box_size_ds0025"] = [{"air_pad": k, "isolation_min_dB": r["network"]["isolation_min_dB"],
                              "S11_worst_dB": r["network"]["S11_worst_dB"], "S22_worst_dB": r["network"]["S22_worst_dB"],
                              "elements": r["convergence"]["elements"], "converged": r["convergence"]["converged"]}
                             for k, r in box if r and r["convergence"]]
for k, v in checks.items():
    print("==", k, json.dumps(v))
json.dump({"nominal": nominal, "runs": runs, "mesh_i4h": mesh, "checks": checks},
          open(os.path.join(RES, "fab_check_i4i.json"), "w"), indent=1)
