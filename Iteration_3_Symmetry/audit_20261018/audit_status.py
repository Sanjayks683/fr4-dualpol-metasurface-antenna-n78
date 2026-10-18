"""Audit current saved artifacts without modifying designs or production files.

Run with Python 3 and NumPy. Outputs only current_status.json in this folder.
"""
from pathlib import Path
import ast
import hashlib
import importlib.util
import json
import re
import zipfile

import numpy as np

HERE = Path(__file__).resolve().parent
I3 = HERE.parent
ROOT = I3.parent
spec = importlib.util.spec_from_file_location("previous_audit", I3 / "audit_20261017" / "audit_results.py")
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)


def setup_record(path):
    text = path.read_text(errors="replace")
    match = re.search(r"\$begin 'Setup1'\s*\n(.*?)\$end 'Setup1'", text, re.S)
    if not match:
        return None
    setup = match.group(1)
    def value(key):
        found = re.search(r"^\s*" + re.escape(key) + r"=(.*)$", setup, re.M)
        return found.group(1).strip().strip("'") if found else None
    result = {"project": path.name, "solve_type": value("SolveType"),
              "single_frequency": value("Frequency"), "low": value("Low"), "high": value("High"),
              "adapt_at_ghz": [float(x) for x in re.findall(r"Frequency='([\d.]+)GHz'", setup)],
              "delta_s": value("MaxDeltaS"), "minimum_converged_passes": value("MinimumConvergedPasses"),
              "basis_order": value("BasisOrder")}
    asol = path.with_suffix(".aedtresults") / "DualPol_Patch_3p5GHz_FR4.asol"
    if asol.exists():
        solution = asol.read_text(errors="replace")
        last = re.search(r"SolutionName='LastAdaptive'.*?Frequencies\(([^)]*)\)", solution, re.S)
        if last:
            result["last_adaptive_recorded_ghz"] = [float(v) / 1e9 for v in last.group(1).split(",")]
    return result


def zip_check():
    result = {}
    for board in ("FeedBoard", "PatchBoard", "MetasurfaceBoard"):
        folder = I3 / "production" / board
        with zipfile.ZipFile(I3 / "production" / (board + "_gerbers.zip")) as archive:
            files = {p.name: p.read_bytes() for p in folder.iterdir() if p.is_file()}
            names = archive.namelist()
            result[board] = {"matches_loose_files": set(names) == set(files) and all(archive.read(n) == files[n] for n in names),
                             "files": len(names), "zip_crc_error": archive.testzip()}
    return result


def measurement_coverage_probe():
    """Execute only pure functions, not the measurement program or plotting code."""
    path = I3 / "production" / "measurement" / "compare_measured.py"
    tree = ast.parse(path.read_text())
    definitions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("db", "metrics")]
    namespace = {"np": np, "BAND": (3.3, 3.8)}
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), "exec"), namespace)
    output = namespace["metrics"](np.array([3.5]), np.array([0.1 + 0j]), np.array([0.001 + 0j]), np.array([0.1 + 0j]))
    return {"synthetic_frequency_ghz": [3.5], "reported_s11_n78_coverage_percent": output["S11_n78_coverage_pct"],
            "reported_s22_n78_coverage_percent": output["S22_n78_coverage_pct"],
            "issue": "A single midband point is reported as 100% n78 coverage; the caller accepts this as a band pass.",
            "note": "Synthetic function-level probe only; no fabricated measurement data were saved."}


def main():
    networks = []
    for p in sorted((I3 / "results").rglob("*.s2p")):
        record = prev.network_metrics(p)
        if record["convergence"] is None and (p.parent / "convergence_Iteration1_FR4.conv").exists():
            record["convergence"] = prev.conv(p.parent / "convergence_Iteration1_FR4.conv")
        networks.append(record)
    cases = ("p7_final_strict", "p7_final_refl10", "p7_final_refl15")
    fields = {c: prev.far_fields(I3 / "results" / "phase7" / c) for c in cases}
    beams = {c: prev.beam_xpd(I3 / "results" / "phase7" / c) for c in cases}
    setups = [v for p in sorted((ROOT / "_sym_work").glob("*.aedt")) if (v := setup_record(p))]
    prod = I3 / "production"
    reference = prod / "measurement" / "reference"
    final = I3 / "results" / "phase7" / "p7_final_strict"
    reference_checks = {
        "network_identical": (reference / "simulated.s2p").read_bytes() == (final / "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p").read_bytes(),
        "metrics_identical": (reference / "simulated_metrics.json").read_bytes() == (final / "metrics_Iteration1_FR4.json").read_bytes(),
        **{p + "_cuts_identical": (reference / ("farfield_cuts_" + p + ".csv")).read_bytes() == (final / ("farfield_cuts_" + p + ".csv")).read_bytes() for p in ("P1", "P2")},
    }
    paper = (ROOT / "paper" / "main.tex").read_text()
    deck = json.loads((ROOT / "review_2_deck" / "deck.json").read_text())
    figure_names = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", paper)
    missing_figures = [f for f in figure_names if not any(
        (ROOT / "paper" / folder / (f + ext)).is_file()
        for folder in ("", "figures") for ext in ("", ".pdf", ".png", ".jpg", ".eps"))]
    output = {
        "date": "2026-10-18", "reviewed_commit": "f6854cc (plus existing local slide edits)",
        "network_files": networks, "phase7_far_fields": fields, "phase7_beam_local_xpd_db": beams,
        "saved_setup_records": setups,
        "wrong_default_broadband_projects": [x["project"] for x in setups if not x["project"].startswith("Audit_") and x["solve_type"] == "Broadband" and x["low"] == "2GHz" and x["high"] == "20GHz"],
        "production_reference_checks": reference_checks, "production_archives": zip_check(),
        "measured_data_files": [p.name for p in (reference.parent / "data").glob("*") if p.is_file()],
        "measurement_checker_probe": measurement_coverage_probe(),
        "paper_todo_count": len(re.findall(r"\\todo\{", paper)),
        "paper_figure_files_missing": missing_figures,
        "deck_slide_count": len(deck["order"]),
        "deck_missing_slide_files": [s for s in deck["order"] if not (ROOT / "review_2_deck" / "slides" / (s + ".html")).exists()],
    }
    (HERE / "current_status.json").write_text(json.dumps(output, indent=2) + "\n")
    selected = [n for n in networks if n["path"].startswith("results/phase7/p7_final")]
    brief = {"network_files": len(networks), "max_network_singular_value": max(n["passivity_max_singular_value"] for n in networks),
             "unconverged": [n["path"] for n in networks if n["convergence"] and n["convergence"]["Converged"] != "Yes"],
             "wrong_setup_project_count": len(output["wrong_default_broadband_projects"]),
             "final_networks": selected, "production_reference_checks": reference_checks,
             "production_archives": output["production_archives"], "measurement_checker_probe": output["measurement_checker_probe"],
             "paper_todo_count": output["paper_todo_count"], "paper_figure_files_missing": output["paper_figure_files_missing"],
             "deck_slide_count": output["deck_slide_count"], "deck_missing_slide_files": output["deck_missing_slide_files"],
             "newest_beam_xpd_min_db": {c: min(v.values()) for c, v in beams.items()}}
    print(json.dumps(brief, indent=2))


if __name__ == "__main__":
    main()
