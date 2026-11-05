r"""
Collects the files of the final design (Iteration 4, the solved HFSS project Sym_i4_final_dx085) into this folder,
then writes MANIFEST.csv (every file: bytes, SHA-256, where it came from; copies are checked against their sources)
and final_dimensions.csv (every length variable of the solved project next to the released design's value).
The production package lives here (moved from Iteration_4_Matching\production on 5 Nov 2026, git history kept).
Everything else is copied from the development folders, which keep working unchanged:
  hfss\        the solved project; its 432 MB solution data is copied too but stays local (git ignores *.aedtresults)
  results\     nominal far-field run, 19 tolerance runs, mesh paths, fabrication check, stub trim, air box
  figures\     the separate S-parameter plots and the comparison with the released design
  scripts\     the scripts that built, solved and checked the design (reference copies; they run from
               Iteration_4_Matching\, whose paths they use)
  docs\        the Iteration 4 development log
Re-run after a source changes:  py -3.11 Final_Design_Iteration_4\collect_final_design.py
"""
import csv
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ANSOFT = os.path.dirname(HERE)
I4, I3 = "Iteration_4_Matching", "Iteration_3_Symmetry"
COPY = [("hfss/Sym_i4_final_dx085.aedt", "_sym_work/Sym_i4_final_dx085.aedt")]
COPY += [("results/" + d, I4 + "/results/" + d) for d in ("phase7/i4_final_dx085", "i4g", "i4h", "i4i", "i4j",
                                                         "validation_i4_final_dx085.json", "fab_check_i4i.json",
                                                         "fab_model_i4i.json", "box_echo_fit.json")]
COPY += [("figures/" + f, I4 + "/figures/" + f) for f in ("reflection_S11_S22.png", "reflection_S11_S22.pdf", "isolation_S12.png",
                                                         "isolation_S12.pdf", "sparams_paper_style.png", "sparams_paper_style.pdf",
                                                         "i4_final_vs_released.png")]
COPY += [("scripts/" + f, I4 + "/" + f) for f in ("Build_I4.py", "run_phase7_i4.py", "phase7_i4_variants.py", "run_batch_i4.py",
                                                 "batch_i4g.py", "batch_i4h.py", "batch_i4i.py", "batch_i4j.py", "i4_summary.py",
                                                 "fab_check_summary.py", "box_echo_fit.py", "plot_separate_sparams.py",
                                                 "renorm_ports_50.py", "add_separate_reports.py", "open_final_gui.py")]
COPY += [("scripts/circuit_model/" + f, I4 + "/" + f) for f in ("fab_sensitivity_model.py", "feasibility_screen.py",
                                                               "phaseA_select.py", "phaseA_candidates.py")]
COPY += [("scripts/circuit_model/launch_model.py", "Iteration_1_FR4/coax_feed/launch_model.py"),
         ("scripts/iteration3_base/fr4_design_values.py", "fr4_design_values.py")]
COPY += [("scripts/iteration3_base/" + f, I3 + "/" + f) for f in ("sym_design_values.py", "candidate_design.py", "Phase7_Symmetry.py")]
COPY += [("docs/CHECKPOINT.md", I4 + "/CHECKPOINT.md")]
LOCAL_ONLY = ("hfss/Sym_i4_final_dx085.aedtresults", "_sym_work/Sym_i4_final_dx085.aedtresults")
WRITTEN = ("README.md", "collect_final_design.py", "final_dimensions.csv", "scripts/README.md")
SKIP_DIRS = ("__pycache__",)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def collect():
    for dst, src in COPY:
        s, d = os.path.join(ANSOFT, src), os.path.join(HERE, dst)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)
        else:
            shutil.copy2(s, d)
    dst, src = (os.path.join(HERE, LOCAL_ONLY[0]), os.path.join(ANSOFT, LOCAL_ONLY[1]))
    if os.path.isdir(src) and not os.path.isdir(dst):
        print("copying the solution data (local only, about 430 MB) ...")
        shutil.copytree(src, dst)


def source_of(rel):
    for dst, src in COPY:
        if rel == dst or rel.startswith(dst + "/"):
            return src + rel[len(dst):]
    if rel.startswith("production/"):
        return "moved from Iteration_4_Matching/production (git history kept)"
    return "written for this folder" if rel in WRITTEN else "?"


def manifest():
    rows, bad = [], []
    for root, dirs, files in os.walk(HERE):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not x.endswith(".aedtresults"))
        for name in sorted(files):
            rel = os.path.relpath(os.path.join(root, name), HERE).replace(os.sep, "/")
            if rel == "MANIFEST.csv":
                continue
            src = source_of(rel)
            digest = sha256(os.path.join(HERE, rel))
            if src not in ("?", "written for this folder") and not src.startswith("moved"):
                if sha256(os.path.join(ANSOFT, src)) != digest:
                    bad.append(rel)
            rows.append((rel, os.path.getsize(os.path.join(HERE, rel)), digest, src))
    with open(os.path.join(HERE, "MANIFEST.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["path", "bytes", "sha256", "source"])
        w.writerows(rows)
    unknown = [r[0] for r in rows if r[3] == "?"]
    return rows, bad, unknown


DESC = {
    "gnd_size": "board size (square)", "sub1_h": "feed board thickness", "sub2_h": "patch board thickness",
    "sub3_h": "metasurface board thickness", "air_h1": "ground-to-patch air gap (spacer)",
    "air_gap": "patch-to-metasurface air gap (spacer)", "air_pad": "radiation-box padding (simulation only)",
    "w_feed": "50-ohm microstrip width", "patch_l": "patch length (x)", "patch_w": "patch width (y)",
    "slot1_l": "slot 1 (port 1) length, along y", "slot1_w": "slot 1 width", "slot1_arm": "slot 1 end-arm length",
    "slot2_l": "slot 2 (port 2) length, along x", "slot2_w": "slot 2 width", "slot2_y": "slot 2 centre, y",
    "stub1_l": "port-1 open stub beyond slot 1", "stub2_l": "port-2 open stub beyond slot 2",
    "ms_len1": "port 1: coax junction to slot centre", "ms_len2": "port 2: coax junction to slot centre",
    "pad_l": "launch pad length", "pad1_w": "port-1 launch pad width (= section width: no pad)",
    "pad2_w": "port-2 launch pad width", "sec1_w": "port-1 narrow section width", "sec1_l": "port-1 narrow section length",
    "sec1_x0": "port-1 section start, from the coax junction", "ms_wx": "metasurface cell size, x",
    "ms_wy": "metasurface cell size, y", "ms_gap": "gap between metasurface cells", "patch_dx": "printed patch offset, x",
    "patch_dy": "printed patch offset, y", "ms_dx": "metasurface assembly offset, x (tolerance runs)",
    "ms_dy": "metasurface assembly offset, y (tolerance runs)", "coax_od": "semi-rigid coax outer diameter",
    "coax_diel_d": "coax PTFE diameter", "coax_pin_d": "coax centre conductor diameter",
    "coax_gap": "bare centre conductor between shield end and trace", "coax_ext": "coax and mirror rod past the board edge",
    "via_d": "stitching via size in the model", "via_pitch": "stitching via pitch",
    "dummy_dx": "mirror rod placement error along x (tolerance runs)", "dummy_dy": "mirror rod placement error along y (tolerance runs)",
    "spacer_d": "standoff diameter", "spacer_inset": "hole centre inset from the board edge", "screw_d": "M3 screw diameter",
    "screw_head_d": "screw head diameter", "screw_head_h": "screw head height",
    "refl_h": "optional reflector spacing (not used)", "refl_size": "optional reflector size (not used)",
}


def dimensions():
    sys.path.insert(0, os.path.join(HERE, "production"))
    import i4_design as d
    with open(os.path.join(HERE, "final_dimensions.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["variable", "final_mm", "released_mm", "status", "meaning"])
        for k in sorted(d.V, key=lambda k: (k not in d.CHANGES and k not in d.NEW, k)):
            status = "changed" if k in d.CHANGES else "new" if k in d.NEW else ""
            w.writerow([k, "%g" % d.V[k], "" if k in d.NEW else "%g" % d.REL[k], status, DESC.get(k, "")])
    return len(d.V)


if __name__ == "__main__":
    collect()
    n = dimensions()
    rows, bad, unknown = manifest()
    print("%d files in MANIFEST.csv (%.1f MB), %d dimensions in final_dimensions.csv" % (len(rows), sum(r[1] for r in rows) / 1e6, n))
    print("copies that differ from their source:", bad or "none")
    print("files of unknown origin:", unknown or "none")
    sys.exit(1 if bad or unknown else 0)
