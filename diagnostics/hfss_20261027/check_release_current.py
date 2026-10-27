"""Read-only review of the current release; writes only this audit folder's JSON.

No solver is launched and no design, fabrication file or measured data is changed.
Run using Python 3 + NumPy. Earlier dated audits remain historical records.
"""
from pathlib import Path
import ast
import hashlib
import importlib.util
import json
import os
import re
import sys
import tempfile
import zipfile

import numpy as np

HERE = Path(r"C:\Users\Slegion\Documents\Ansoft\diagnostics\hfss_20261027")
ROOT = Path(r"C:\Users\Slegion\Documents\Ansoft")
I3 = ROOT / "Iteration_3_Symmetry"
PROD = I3 / "production"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


old = module("read_only_network_helpers", I3 / "audit_20261017/audit_results.py")
setup_helper = module("read_only_setup_helpers", I3 / "audit_20261018/audit_status.py")
release = json.loads((I3 / "results/release_validation.json").read_text())
released = ["p9_final", "p9_final_refl15", "p9_final_refl10"] + release["tolerance_cases"]
networks, setups, disagreements = {}, {}, []
for name in released:
    pattern = "phase7/" + name + "/*.s2p" if name.startswith("p9_") else "g*/" + name + ".s2p"
    files = list((I3 / "results").glob(pattern))
    assert len(files) == 1, (name, files)
    p = files[0]
    row = old.network_metrics(p)
    cp = p.with_suffix(".conv") if not name.startswith("p9_") else p.parent / "convergence_Iteration1_FR4.conv"
    row["convergence"] = old.conv(cp)
    text = cp.read_text()
    row["current_consecutive_passes"] = int(re.search(r"Current Consecutive Passes\s*:\s*(\d+)", text)[1])
    row["stub1_mm_from_convergence"] = float(re.search(r"stub1_l='([\d.]+)mm'", text)[1])
    source = release["runs"][name]["network"]
    for key, val in (("S11_worst_dB", row["s11_worst_n78_db"]),
                     ("S22_worst_dB", row["s22_worst_n78_db"]),
                     ("isolation_min_dB", row["isolation_min_n78_db"])):
        if abs(source[key] - val) > 0.0051:
            disagreements.append([name, key, source[key], val])
    networks[name] = row
    saved = ROOT / "_sym_work" / ("Sym_" + name + ".aedt")
    record = setup_helper.setup_record(saved)
    record["project_saved_stub1_mm"] = float(re.search(r"VariableProp\('stub1_l', 'UD', '', '([\d.]+)mm'\)", saved.read_text())[1])
    setups[name] = record

reference = PROD / "measurement/reference"
final = I3 / "results/phase7/p9_final"
reference_checks = {
    "network": (reference / "simulated.s2p").read_bytes() == (final / "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p").read_bytes(),
    "metrics": (reference / "simulated_metrics.json").read_bytes() == (final / "metrics_Iteration1_FR4.json").read_bytes(),
    **{port: (reference / ("farfield_cuts_" + port + ".csv")).read_bytes() == (final / ("farfield_cuts_" + port + ".csv")).read_bytes() for port in ("P1", "P2")},
}
tolerance_copies = {}
for line in (PROD / "measurement/tolerance/SOURCES.txt").read_text().splitlines():
    v = line.split()
    if len(v) > 1 and re.fullmatch(r"m\d_\w+", v[0]):
        tolerance_copies[v[0]] = (PROD / "measurement/tolerance" / (v[0] + ".s2p")).read_bytes() == (I3 / "results" / (v[1] + ".s2p")).read_bytes()

# Extract pure functions only: never run the measurement program against actual data.
mp = PROD / "measurement/compare_measured.py"
tree = ast.parse(mp.read_text())
definitions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in
               ("read_touchstone", "db", "band_samples", "metrics")]
ns = {"np": np, "sys": sys, "os": os, "BAND": (3.3, 3.8), "MAX_GAP_GHZ": 0.02}
exec(compile(ast.Module(body=definitions, type_ignores=[]), str(mp), "exec"), ns)


def probe(f):
    try:
        return {"accepted": True, "metrics": ns["metrics"](f, np.full(len(f), 0.1 + 0j),
                np.full(len(f), 0.001 + 0j), np.full(len(f), 0.1 + 0j), "synthetic function probe")}
    except (SystemExit, ValueError) as exc:
        return {"accepted": False, "reason": str(exc)}


measurement_probes = {"one_point": probe(np.array([3.5])),
                      "two_band_edges_only": probe(np.array([3.3, 3.8])),
                      "dense_complete": probe(np.linspace(3.0, 4.1, 221))}
with tempfile.TemporaryDirectory(dir=HERE, prefix="parser_probe_") as td:
    def parse_case(name, text):
        p = Path(td) / (name + ".s2p")
        p.write_text(text)
        try:
            result = ns["read_touchstone"](str(p))
            return {"accepted": True, "points": len(result[0])}
        except (SystemExit, ValueError) as exc:
            return {"accepted": False, "reason": str(exc)}
    ma = "3.5 0.1 0 0.001 0 0.001 0 0.1 0\n"
    measurement_probes.update({
        "wrong_impedance": parse_case("r75", "# GHz S MA R 75\n" + ma),
        "nonfinite": parse_case("nan", "# GHz S MA R 50\n" + ma.replace("0.1", "nan", 1)),
        "repeated_frequency": parse_case("duplicate", "# GHz S MA R 50\n" + ma + ma),
        "malformed": parse_case("broken", "# GHz S MA R 50\n3.5 0.1\n"),
    })

fields = old.far_fields(final)
beams = old.beam_xpd(final)
nominal_repeat = old.compare(I3 / "results/g3/g3_s60.s2p", final / "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p")

# A prior control run must stay at its original stub length after candidate defaults change.
g3 = {}
exec((I3 / "batch_g3.py").read_text(), g3)
des = {}
exec((I3 / "sym_design_values.py").read_text(), des)
extra = dict(g3["VARIANTS"])["g3_cur_h375_eps42"]
des["execfile"] = lambda p: exec(Path(p).read_text(), des)
exec(extra, des)
control_current_stub = dict(des["DESIGN_VARS"])["stub1_l"]
control_saved = old.conv(I3 / "results/g3/g3_cur_h375_eps42.conv")
control_text = (I3 / "results/g3/g3_cur_h375_eps42.conv").read_text()
control_saved_stub = re.search(r"stub1_l='([^']+)'", control_text)[1]

paper = (ROOT / "paper/main.tex").read_text()
deck = json.loads((ROOT / "review_2_deck/deck.json").read_text())
output = {
    "date": "2026-10-27", "scope": "Independent review of saved release exports; no new EM solve or physical measurements.",
    "released_networks": networks, "release_summary_disagreements": disagreements,
    "saved_setups": setups, "reference_matches_release": reference_checks,
    "tolerance_reference_matches_sources": tolerance_copies, "production_archives": setup_helper.zip_check(),
    "measured_data_files": [p.name for p in (PROD / "measurement/data").glob("*") if p.is_file()],
    "measurement_function_probes": measurement_probes, "far_fields_recomputed": fields,
    "beam_local_xpd_min_db": min(beams.values()), "nominal_repeat": nominal_repeat,
    "historical_control_reproducibility": {"current_script_stub": control_current_stub,
        "saved_control_stub": control_saved_stub, "matches": control_current_stub == control_saved_stub},
    "paper_todo_count": len(re.findall(r"\\todo\{", paper)),
    "deck_slide_count": len(deck["order"]),
    "deck_missing_files": [s for s in deck["order"] if not (ROOT / "review_2_deck/slides" / (s + ".html")).is_file()],
}
(HERE / "release_checks.json").write_text(json.dumps(output, indent=2) + "\n")
brief = {"released_cases_checked": len(networks),
    "all_converged_two_passes": all(x["convergence"]["Converged"] == "Yes" and x["current_consecutive_passes"] >= 2 for x in networks.values()),
    "all_released_stubs_6mm": all(x["stub1_mm_from_convergence"] == 6.0 for x in networks.values()),
    "all_setups_correct": all(x["solve_type"] == "MultiFrequency" and x["adapt_at_ghz"] == [3.3, 3.55, 3.8] and
        x.get("last_adaptive_recorded_ghz") == [3.3, 3.55, 3.8] and x["basis_order"] == "2" for x in setups.values()),
    "summary_disagreements": disagreements, "all_reference_files_match": all(reference_checks.values()) and all(tolerance_copies.values()),
    "all_archives_match": all(v["matches_loose_files"] and v["zip_crc_error"] is None for v in output["production_archives"].values()),
    "passivity_max_singular_value": max(x["passivity_max_singular_value"] for x in networks.values()),
    "nominal": {k: networks["p9_final"][k] for k in ("s11_worst_n78_db", "s22_worst_n78_db", "isolation_min_n78_db")},
    "tolerance_worst_s11_db": max(networks[n]["s11_worst_n78_db"] for n in release["tolerance_cases"]),
    "measured_data_files": output["measured_data_files"], "measurement_function_probes": measurement_probes,
    "nominal_repeat": nominal_repeat, "historical_control_reproducibility": output["historical_control_reproducibility"],
    "beam_local_xpd_min_db": min(beams.values()), "paper_todo_count": output["paper_todo_count"],
    "deck_missing_files": output["deck_missing_files"]}
print(json.dumps(brief, indent=2))
