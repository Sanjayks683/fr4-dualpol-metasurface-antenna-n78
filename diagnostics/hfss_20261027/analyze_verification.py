"""Recompute the verification solves and compare them with the release exports."""
from pathlib import Path
import importlib.util
import json
import re
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("em_audit_helpers", ROOT / "Iteration_3_Symmetry/audit_20261017/audit_results.py")
helpers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helpers)
NAME = "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p"
reference = ROOT / "Iteration_3_Symmetry/results/phase7/p9_final"

def network(folder):
    f, s, z = helpers.read_s2p(folder / NAME)
    m = helpers.mask(f)
    smat = np.empty((len(f), 2, 2), complex)
    smat[:, 0, 0], smat[:, 1, 0], smat[:, 0, 1], smat[:, 1, 1] = s[:, 0], s[:, 1], s[:, 2], s[:, 3]
    return {
        "s11_worst_n78_db": float(helpers.db(s[m, 0]).max()),
        "s22_worst_n78_db": float(helpers.db(s[m, 3]).max()),
        "isolation_min_n78_db": float(-helpers.db(s[m, 1]).max()),
        "all_n78_matched": bool(np.all(helpers.db(s[m][:, [0, 3]]) <= -10)),
        "reference_ohm": z, "finite": bool(np.isfinite(s).all()),
        "reciprocity_max_abs": float(np.abs(s[:, 1] - s[:, 2]).max()),
        "passivity_max_singular_value": float(np.linalg.svd(smat, compute_uv=False).max()),
    }

def difference(a, b):
    fa, sa, za = helpers.read_s2p(a / NAME)
    fb, sb, zb = helpers.read_s2p(b / NAME)
    assert np.allclose(fa, fb) and za == zb
    m = helpers.mask(fa)
    result = {}
    for i, label in ((0, "S11"), (3, "S22"), (1, "S21")):
        result[label + "_pointwise_db_difference_max"] = float(np.max(np.abs(helpers.db(sa[m, i]) - helpers.db(sb[m, i]))))
        result[label + "_complex_difference_max"] = float(np.max(np.abs(sa[m, i] - sb[m, i])))
    return result

summary = {"scope": "New solves on isolated copies. Original HFSS projects and published release exports are preserved.", "cases": {}}
for label in ("main_revalidation", "boundary39"):
    folder = OUT / label
    needed = [folder / NAME, folder / "farfield_3d_P2.csv", folder / "convergence_Iteration1_FR4.conv"]
    if not all(p.exists() for p in needed):
        summary["cases"][label] = {"complete_exports": False}
        continue
    convpath = needed[-1]
    conv = helpers.conv(convpath)
    t = convpath.read_text()
    count = re.search(r"Current Consecutive Passes\s*:\s*(\d+)", t)
    conv["consecutive_passes"] = int(count[1]) if count else 0
    ff = helpers.far_fields(folder)
    summary["cases"][label] = {
        "complete_exports": True, "network": network(folder), "convergence": conv,
        "far_fields": ff, "minimum_local_beam_xpd_db": min(helpers.beam_xpd(folder).values()),
        "difference_from_archived_release": difference(reference, folder),
    }
if all(v.get("complete_exports") for v in summary["cases"].values()):
    summary["domain_difference"] = difference(OUT / "main_revalidation", OUT / "boundary39")
    for port in ("P1", "P2"):
        a = summary["cases"]["main_revalidation"]["far_fields"][port]
        b = summary["cases"]["boundary39"]["far_fields"][port]
        summary["domain_difference"][port + "_gain_db_max_difference"] = float(np.max(np.abs(np.array(a["peak_realized_gain_db"]) - b["peak_realized_gain_db"])))
        summary["domain_difference"][port + "_efficiency_percentage_point_max_difference"] = float(np.max(np.abs(np.array(a["radiation_efficiency_percent"]) - b["radiation_efficiency_percent"])))
(OUT / "solve_comparison.json").write_text(json.dumps(summary, indent=2) + "\n")
brief = {k: {a: b for a, b in v.items() if a != "far_fields"} for k, v in summary["cases"].items()}
print(json.dumps({"cases": brief, "domain_difference": summary.get("domain_difference")}, indent=2))
