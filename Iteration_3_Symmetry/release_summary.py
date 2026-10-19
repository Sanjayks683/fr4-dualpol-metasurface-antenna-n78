"""Release-validation summary of the final design (corrected multi-frequency adaptive setup, audit_20261018).

Reads results\\phase7\\p9_* (released design with the 6.0 mm port-1 stub, nominal and reflectors, with far fields;
run generate_all_champion_plots.py on each first), results\\g3 and results\\g4 (tolerances, round conductor) and the
pre-retune runs p8_final and results\\g1 (5.5 mm stub: ablation, before/after), checks every run converged, and writes
results\\release_validation.json plus a printed table. All released numbers (production report, figures, deck) come
from this file.

Usage:  py -3.11 release_summary.py
"""
import glob
import json
import os
import re
import subprocess
import sys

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
        out[name + "_worst_at_GHz"] = round(float(f[b][np.argmax(d[b])]), 3)
        out[name + "_band_GHz"] = [float(f[lo]), float(f[hi])]
        out[name + "_bw_pct"] = round(200 * (f[hi] - f[lo]) / (f[hi] + f[lo]), 1)
        out[name + "_covers_n78"] = bool(ok[b].all())
    iso = -20 * np.log10(m21)
    out["isolation_min_dB"] = round(float(iso[b].min()), 2)
    out["isolation_min_at_GHz"] = round(float(f[b][np.argmin(iso[b])]), 3)
    out["S21_max_mag"] = round(float(m21[b].max()), 5)
    return out


def convergence(path):
    t = open(path).read()
    rows = re.findall(r"^\s+(\d+)\|\s+(\d+)\|\s+([\d.N/A]+)\|", t, re.M)
    return {"passes": int(re.search(r"Completed : (\d+)", t).group(1)),
            "converged": re.search(r"Converged : (\w+)", t).group(1) == "Yes",
            "elements": int(rows[-1][1]), "final_delta_S": float(rows[-1][2])}


def beam_local_xpd_min(folder):
    out = subprocess.run([sys.executable, os.path.join(HERE, "beam_xpd.py"), folder], capture_output=True, text=True).stdout
    return min(float(x) for x in re.findall(r"local ([\d.]+)", out))


def far_field(folder):
    m = json.load(open(os.path.join(folder, "metrics_Iteration1_FR4.json")))["far_field"]
    r = {}
    for p in ("P1", "P2"):
        d = m[p]
        cuts = d["cuts"].values()
        r[p] = {"peak_gain_dBi": [min(d["peak_realized_gain_dBi"]), max(d["peak_realized_gain_dBi"])],
                "broadside_gain_dBi": [min(d["broadside_copol_realized_gain_dBi"]), max(d["broadside_copol_realized_gain_dBi"])],
                "rad_eff_pct": [min(d["radiation_efficiency_pct"]), max(d["radiation_efficiency_pct"])],
                "total_eff_pct": [min(d["total_efficiency_pct"]), max(d["total_efficiency_pct"])],
                "broadside_xpd_min_dB": min(d["broadside_XPD_dB"]),
                "front_to_back_dB": [min(c["front_to_back_dB"] for c in cuts), max(c["front_to_back_dB"] for c in cuts)],
                "hpbw_E_deg": [min(v["HPBW_deg"] for k, v in d["cuts"].items() if k.startswith("E")),
                               max(v["HPBW_deg"] for k, v in d["cuts"].items() if k.startswith("E"))],
                "hpbw_H_deg": [min(v["HPBW_deg"] for k, v in d["cuts"].items() if k.startswith("H")),
                               max(v["HPBW_deg"] for k, v in d["cuts"].items() if k.startswith("H"))]}
    r["beam_local_xpd_min_dB"] = beam_local_xpd_min(folder)
    return r


# Released final design: port-1 stub 6.0 mm (p9, g3_s60*, g4). Pre-retune runs (stub 5.5 mm: p8, g1, g2) are kept as
# the ablation and as the before/after reference of the stub retune.
PHASE7 = {"p9_final": "Final design, nominal", "p9_final_refl15": "Reflector 15 mm below",
          "p9_final_refl10": "Reflector 10 mm below", "p8_final": "Before stub retune (5.5 mm), nominal"}
BATCH = {
    "g4_round": "As built: round copper rod/shields, strips, fillets",
    "g3_s60_h375": "Spacer -0.25 mm", "g4_h425": "Spacer +0.25 mm",
    "g4_pa030": "Patch offset -0.30 mm (0.15 short)", "g4_pa060": "Patch offset -0.60 mm (0.15 long)",
    "g4_h375_pa030": "Spacer -0.25 mm + offset -0.30 mm", "g4_h375_pa060": "Spacer -0.25 mm + offset -0.60 mm",
    "g3_s60_eps42": "FR4 er 4.2", "g4_eps46": "FR4 er 4.6",
    "g3_s60_h375_eps42": "Spacer -0.25 mm + FR4 er 4.2", "g4_h425_eps46": "Spacer +0.25 mm + FR4 er 4.6",
    "g4_ms05": "Metasurface board 0.5 mm off in x",
    "g5_gap425": "Patch-metasurface spacer -0.25 mm", "g5_gap475": "Patch-metasurface spacer +0.25 mm",
    "g5_rod_dx10": "Mirror rod inner end 1 mm further out", "g5_rod_dxm05": "Mirror rod inner end 0.5 mm closer",
    "g5_rod_dy03": "Mirror rod 0.3 mm sideways",
    "g5_h375_eps42_gap425": "Spacer -0.25 + er 4.2 + metasurface spacer -0.25 mm",
    "g5_h375_eps42_gap475": "Spacer -0.25 + er 4.2 + metasurface spacer +0.25 mm",
    "g3_s60": "Final design, nominal (S-parameter run)",
    "g_base": "Ablation (stub 5.5): neither", "g_dummy": "Ablation (stub 5.5): mirror cable only",
    "g_offset": "Ablation (stub 5.5): patch offset only",
    "g3_cur_h375_eps42": "Before stub retune: spacer -0.25 mm + FR4 er 4.2",
    "g6_abl_neither": "Ablation (stub 6.0): neither", "g6_abl_dummy": "Ablation (stub 6.0): mirror cable only",
    "g6_abl_offset": "Ablation (stub 6.0): patch offset only",
    "g6_mesh_ds0025": "Mesh check: one more refinement pass (dS 0.0025 / 3 conv. passes)",
    "g6_mesh_r30": "Mesh check: 30% refinement path, 12 passes",
}
# Fixed-geometry mesh study of the nominal design (not part of the release convergence flag: g6_mesh_r30 stops at its
# pass limit by design). g6_mesh_3conv followed exactly the same refinement as g6_mesh_ds0025 and is not repeated.
MESH_STUDY = ["p9_final", "g3_s60", "g6_mesh_ds0025", "g6_mesh_r30"]
ABLATION_S60 = {"neither": "g6_abl_neither", "mirror cable only": "g6_abl_dummy", "patch offset only": "g6_abl_offset",
                "both (released)": "p9_final"}
TOLERANCE = ["g3_s60_h375", "g4_h425", "g4_pa030", "g4_pa060", "g4_h375_pa030", "g4_h375_pa060", "g3_s60_eps42",
             "g4_eps46", "g3_s60_h375_eps42", "g4_h425_eps46", "g4_ms05", "g4_round",
             "g5_gap425", "g5_gap475", "g5_rod_dx10", "g5_rod_dxm05", "g5_rod_dy03",
             "g5_h375_eps42_gap425", "g5_h375_eps42_gap475"]

runs = {}
for name, label in PHASE7.items():
    d = os.path.join(RES, "phase7", name)
    runs[name] = {"label": label, "network": network(glob.glob(os.path.join(d, "*.s2p"))[0]),
                  "convergence": convergence(glob.glob(os.path.join(d, "*.conv"))[0]), "far_field": far_field(d)}
for name, label in BATCH.items():
    s2p = glob.glob(os.path.join(RES, "g*", name + ".s2p"))[0]
    runs[name] = {"label": label, "network": network(s2p), "convergence": convergence(s2p[:-4] + ".conv")}

bad = [k for k, v in runs.items() if not v["convergence"]["converged"] and not k.startswith("g6_mesh")]
nom = runs["p9_final"]["network"]
mesh = {k: {"isolation_min_dB": runs[k]["network"]["isolation_min_dB"], "S11_worst_dB": runs[k]["network"]["S11_worst_dB"],
            "S22_worst_dB": runs[k]["network"]["S22_worst_dB"], "elements": runs[k]["convergence"]["elements"],
            "final_delta_S": runs[k]["convergence"]["final_delta_S"], "converged": runs[k]["convergence"]["converged"]}
        for k in MESH_STUDY}
fp = os.path.join(RES, "fields_p9", "parity_metrics.json")
tol = [runs[k]["network"] for k in TOLERANCE]
summary = {
    "design": "final design: mirror cable, patch offset -0.45 mm, port-1 stub 6.0 mm (candidate_design.py)",
    "setup": "HFSS 2025 R2 Student, hardware model (35 um rough copper, nylon standoffs, coax), 2nd-order elements, "
             "MultiFrequency adaptation at 3.3/3.55/3.8 GHz (verified in each saved project), dS 0.005, "
             "2 consecutive converged passes, max 16 passes, 3200 tets/pass",
    "all_converged": not bad, "not_converged": bad,
    "tolerance_cases": TOLERANCE,
    "nominal_and_tolerance_isolation_range_dB": [min([nom["isolation_min_dB"]] + [t["isolation_min_dB"] for t in tol]),
                                                 max([nom["isolation_min_dB"]] + [t["isolation_min_dB"] for t in tol])],
    "tolerance_worst_S11_dB": max(t["S11_worst_dB"] for t in tol),
    "tolerance_worst_S22_dB": max(t["S22_worst_dB"] for t in tol),
    "tolerance_all_cover_n78": all(t["S11_covers_n78"] and t["S22_covers_n78"] for t in tol),
    "mesh_study_nominal": mesh,
    "mesh_study_isolation_range_dB": [min(m["isolation_min_dB"] for m in mesh.values()),
                                      max(m["isolation_min_dB"] for m in mesh.values())],
    "ablation_stub_6mm_isolation_dB": {k: runs[v]["network"]["isolation_min_dB"] for k, v in ABLATION_S60.items()},
    "field_parity_3p5GHz": json.load(open(fp)) if os.path.exists(fp) else None,
    "runs": runs,
}
json.dump(summary, open(os.path.join(RES, "release_validation.json"), "w"), indent=1)

print("%-52s %8s %8s %6s %6s %8s %7s %7s" % ("Run", "S11", "S22", "BW1%", "BW2%", "Iso", "elems", "dS"))
for k, v in runs.items():
    n, c = v["network"], v["convergence"]
    print("%-52s %8.2f %8.2f %6.1f %6.1f %8.2f %7d %7.4f%s" % (v["label"], n["S11_worst_dB"], n["S22_worst_dB"], n["S11_bw_pct"],
          n["S22_bw_pct"], n["isolation_min_dB"], c["elements"], c["final_delta_S"], "" if c["converged"] else "  NOT CONVERGED"))
for k in ("p9_final", "p9_final_refl15", "p9_final_refl10"):
    print(k, json.dumps(runs[k]["far_field"]))
print("isolation range, nominal + %d tolerance cases: %s dB; worst S11/S22 in tolerance: %.2f / %.2f dB; all cover n78: %s"
      % (len(TOLERANCE), summary["nominal_and_tolerance_isolation_range_dB"], summary["tolerance_worst_S11_dB"],
         summary["tolerance_worst_S22_dB"], summary["tolerance_all_cover_n78"]))
print("all release runs converged:", summary["all_converged"], summary["not_converged"])
print("mesh study (nominal geometry):", json.dumps(summary["mesh_study_isolation_range_dB"]),
      {k: (m["isolation_min_dB"], m["elements"], m["converged"]) for k, m in mesh.items()})
print("ablation at 6.0 mm stub:", summary["ablation_stub_6mm_isolation_dB"])
print("field parity at 3.5 GHz:", summary["field_parity_3p5GHz"])
