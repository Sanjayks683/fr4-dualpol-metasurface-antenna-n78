"""Independent source, native geometry, artwork, and saved-export cross-checks."""
from pathlib import Path
import ast
import hashlib
import importlib.util
import json
import math
import os
import re
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
native = json.loads((OUT / "native_audit_normalized.json").read_text())
released = json.loads((OUT / "release_checks.json").read_text())
manifest = json.loads((OUT / "manifest.json").read_text())
checks = {}

def check(name, result, **evidence):
    checks[name] = {"passed": bool(result), **evidence}

helpers = ROOT / "Fabrication/verify_and_preview.py"
tree = ast.parse(helpers.read_text())
only = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("parse_primitives", "read_drill")]
ns = {"np": np, "re": re, "os": os}
exec(compile(ast.Module(body=only, type_ignores=[]), str(helpers), "exec"), ns)
parse, drill = ns["parse_primitives"], ns["read_drill"]

def rectangle_bbox(poly):
    a = np.asarray(poly)
    return [*a.min(axis=0), *a.max(axis=0)]

def copper_at(primitives, x, y):
    # Ray crossing is independent of the generator's rectangle construction.
    filled = False
    for kind, dark, shape in primitives:
        if kind == "circle":
            cx, cy, radius = shape
            hit = (x - cx) ** 2 + (y - cy) ** 2 <= radius ** 2
        else:
            hit = False
            for a, b in zip(shape, np.roll(shape, -1, axis=0)):
                if (a[1] > y) != (b[1] > y):
                    crossing = a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
                    if x < crossing:
                        hit = not hit
        if hit:
            filled = dark
    return filled

main, refl, rounded = (native[k] for k in ("main", "reflector15", "round"))
for label, case in native.items():
    check(label + "_native_validation", case.get("validation_return") is True)
    check(label + "_two_wave_ports", case.get("excitations") == ["Port1:1", "Wave Port", "Port2:1", "Wave Port"])
    check(label + "_no_unclassified_or_nonmodel_parts", case["object_groups"]["Unclassified"] == [] and case["object_groups"]["Non Model"] == [])
    check(label + "_patch_and_stub", case["variables"]["stub1_l"] == "6mm" and case["variables"]["patch_dx"] == "-0.45mm")
    check(label + "_three_FR4_boards", all(case["objects"][n].get("Material") == '"FR4_epoxy"' for n in ("Substrate_Feed", "Substrate_Patch", "Substrate_MS")))

shared = set(main["objects"]) & set(refl["objects"]) - {"Air_Box"}
differences = {n: [main["objects"][n], refl["objects"][n]] for n in shared if main["objects"][n] != refl["objects"][n]}
check("main_equals_reflector15_antenna_geometry", not differences and set(refl["objects"]) - set(main["objects"]) == {"Reflector"}, differences=differences)

prod = ROOT / "Iteration_3_Symmetry/production"
patch = parse(str(prod / "PatchBoard/PatchBoard.GBL"))
patch_bbox = rectangle_bbox([p for kind, dark, p in patch if kind == "poly" and dark][0])
native_patch = main["objects"]["Radiating_Patch"]["bbox_mm"]
check("patch_artwork_matches_native_HFSS", np.allclose(patch_bbox, [native_patch[i] for i in (0, 1, 3, 4)]), artwork_bbox=patch_bbox)

ms = parse(str(prod / "MetasurfaceBoard/MetasurfaceBoard.GBL"))
ms_boxes = sorted(tuple(rectangle_bbox(p)) for kind, dark, p in ms if kind == "poly" and dark)
native_boxes = sorted(tuple(main["objects"][n]["bbox_mm"][i] for i in (0, 1, 3, 4)) for n in main["objects"] if n.startswith("MS_Cell_"))
check("all_nine_metasurface_cells_match_native_HFSS", len(ms_boxes) == len(native_boxes) == 9 and np.allclose(ms_boxes, native_boxes))

feed = parse(str(prod / "FeedBoard/FeedBoard.GBL"))
check("port1_stub_ends_at_6mm_in_artwork", copper_at(feed, 5.99, -6) and not copper_at(feed, 6.01, -6))
check("port2_stub_ends_at_5p25mm_y", copper_at(feed, 0, 5.26) and not copper_at(feed, 0, 5.24))
check("launch_pad_2p5mm_width", copper_at(feed, 1.24, 13.5) and not copper_at(feed, 1.26, 13.5))
check("mirror_ground_strip_3mm_width", copper_at(feed, 20, -7.49) and not copper_at(feed, 20, -7.51))
mounting = drill(str(prod / "FeedBoard/FeedBoard-NPTH.DRL"))
check("four_M3_clearance_holes", sorted(mounting) == sorted((3.2, x, y) for x in (-31.0, 31.0) for y in (-31.0, 31.0)))
ground = parse(str(prod / "FeedBoard/FeedBoard.GTL"))
ground_bbox = rectangle_bbox([p for kind, dark, p in ground if kind == "poly" and dark][0])
native_ground = main["objects"]["Ground_Plane"]["bbox_mm"]
manufacturing_approximations = {
    "native_ground_xy_bbox_mm": [native_ground[i] for i in (0, 1, 3, 4)],
    "gerber_ground_xy_bbox_mm": ground_bbox,
    "ground_outer_bbox_exact_match": bool(np.allclose(ground_bbox, [native_ground[i] for i in (0, 1, 3, 4)])),
    "gerber_copper_edge_clearance_mm": 0.25,
    "outline": "Gerber board has a 2 mm orientation chamfer; nominal HFSS substrate is square.",
    "mounting_holes": "Gerber dielectric drill diameter is 3.2 mm and ground clearance is 3.8 mm. HFSS dielectric is cut by its 3 mm polygonal screw; ground clearance uses 3.2 mm circles.",
    "interpretation": "These are additional modeling approximations, not covered merely by checking the Gerber ZIPs or by calling the round-shield case fully as-built. Their effect on a precise 54 dB claim has not been isolated.",
}

rod = main["objects"]["Dummy_Coax_Shield"]["bbox_mm"]
rod_len, overhang = rod[3] - rod[0], rod[3] - 35
bom = (prod / "bill_of_materials.csv").read_text()
check("mirror_rod_BOM_matches_HFSS", "cut to %.1f mm" % rod_len in bom,
      hfss_length_mm=rod_len, hfss_x_endpoints_mm=[rod[0], rod[3]], hfss_overhang_mm=overhang,
      bom_length_mm=34.5, bom_overhang_mm=10)

spec = importlib.util.spec_from_file_location("audit_helpers", ROOT / "Iteration_3_Symmetry/audit_20261017/audit_results.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
export_comparisons = {}
for label, path in (("reflector15", ROOT / "Iteration_3_Symmetry/results/phase7/p9_final_refl15/DualPol_Patch_3p5GHz_Iteration1_FR4.s2p"),
                    ("round", ROOT / "Iteration_3_Symmetry/results/g4/g4_round.s2p")):
    fa, sa, za = old.read_s2p(path)
    fb, sb, zb = old.read_s2p(OUT / (label + ".s2p"))
    delta = float(np.max(np.abs(sa - sb)))
    export_comparisons[label] = {"complex_s_max_abs_difference": delta}
    check(label + "_live_export_matches_archive", np.array_equal(fa, fb) and za == zb and delta < 1e-12, **export_comparisons[label])

check("main_has_valid_saved_sweep", len(main.get("available_variations", [])) > 0 and "network_export_error" not in main)
check("22_archived_release_cases_recomputed", len(released["released_networks"]) == 22 and released["release_summary_disagreements"] == [])
check("production_references_match_archived_release", all(released["reference_matches_release"].values()))
check("all_production_archives_match_loose_files", all(v["matches_loose_files"] and v["zip_crc_error"] is None for v in released["production_archives"].values()))

sources_unchanged = {}
for label, v in manifest.items():
    p = Path(v["source"])
    sources_unchanged[label] = hashlib.sha256(p.read_bytes()).hexdigest() == v["sha256"]

output = {
    "date": "2026-10-27", "checks": checks,
    "passed": sum(v["passed"] for v in checks.values()), "total": len(checks),
    "failed": [n for n, v in checks.items() if not v["passed"]],
    "manufacturing_approximations": manufacturing_approximations,
    "source_project_hashes_unchanged_at_check": sources_unchanged,
    "airbox": {"nominal_bounds_mm": main["objects"]["Air_Box"]["bbox_mm"],
               "closest_conductor_end_clearance_mm": 16.0,
               "lambda_over_4_at_3p3_GHz_mm": 299792458 / 3.3e9 * 1000 / 4,
               "note": "Clearance to the board edge is 27 mm; clearance to the shield and rod tips is 16 mm. A separate enlarged-domain solve is under way; this geometric observation alone is not proof of a numerical error."},
    "model_idealizations": ["Nominal shields, pins, and vias use PEC; printed copper uses finite-conductivity boundaries.",
                            "Round-conductor sensitivity case uses copper shields and explicit strips/fillets.",
                            "Reflector is an aluminum impedance sheet with 35 um conductor thickness; the BOM plate is 1.5 mm mechanically thick.",
                            "Physical cables extend beyond the modeled ports and require experimental cable-control checks."],
}
(OUT / "consistency_checks.json").write_text(json.dumps(output, indent=2) + "\n")
print(json.dumps({k: output[k] for k in ("passed", "total", "failed", "source_project_hashes_unchanged_at_check")}, indent=2))
