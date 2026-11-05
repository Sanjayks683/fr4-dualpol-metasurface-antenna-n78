# ITERATION 4 COPY of Iteration_3_Symmetry\run_batch.py: builds with Build_I4.py and writes to
# Iteration_4_Matching\results\<BATCH_NAME>; projects Sym_<tag> in _sym_work (tags start with i4_).
# ==============================================================================
# Symmetry-restoration experiment: batch runner (IronPython 2.7, AEDT 2025 R2 Student)
# For each variant in the batch file it builds the antenna with Build_Symmetry.py (the variant's overrides are
# injected right after sym_design_values.py is loaded), solves Setup1 with the broadband sweep only, and writes
# the Touchstone file, the convergence record and a one-line summary to results\<BATCH_NAME>\.
# Each variant gets its own project in ..\_sym_work, so the main design (..\Project_FR4.aedt) is never opened.
#
# Run:  set SYM_BATCH=batch_f1
#       "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -ng -RunScriptAndExit run_batch.py
# ==============================================================================
import sys, os, math, time, traceback
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

HERE = r"C:\Users\Slegion\Documents\Ansoft\Iteration_4_Matching"   # batch files, Build_I4.py, results
WORK = r"C:\Users\Slegion\Documents\Ansoft\_sym_work"
MARKER = r'execfile(r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\sym_design_values.py")'

execfile(os.path.join(HERE, os.environ.get("SYM_BATCH", "batch_i4a") + ".py"))   # BATCH_NAME, VARIANTS
_only = os.environ.get("SYM_ONLY", "").split()
if _only:
    VARIANTS = [v for v in VARIANTS if v[0] in _only]
OUT = os.path.join(HERE, "results", BATCH_NAME)
if not os.path.isdir(OUT):
    os.makedirs(OUT)
log = open(os.path.join(OUT, BATCH_NAME + ".log"), "a", 0)
sys.stdout = log
sys.stderr = log


def metrics(path):
    f, s11, s21, s22 = [], [], [], []
    for line in open(path):
        p = line.split()
        if p and p[0][0] not in "!#" and len(p) >= 9:
            f.append(float(p[0]))
            s11.append(20 * math.log10(max(float(p[1]), 1e-12)))
            s21.append(20 * math.log10(max(float(p[3]), 1e-12)))
            s22.append(20 * math.log10(max(float(p[7]), 1e-12)))
    band = [i for i in range(len(f)) if 3.3 - 1e-9 <= f[i] <= 3.8 + 1e-9]
    cov1 = 100.0 * sum(1 for i in band if s11[i] <= -10) / len(band)
    cov2 = 100.0 * sum(1 for i in band if s22[i] <= -10) / len(band)
    k = max(band, key=lambda i: s21[i])
    return ("cov=%5.1f/%5.1f%% worst11=%6.2f worst22=%6.2f iso_min=%6.2f@%.3f iso_peak=%6.2f"
            % (cov1, cov2, max(s11[i] for i in band), max(s22[i] for i in band), -s21[k], f[k],
               -min(s21[i] for i in band)))


SRC = open(os.path.join(HERE, "Build_I4.py")).read()
if MARKER not in SRC:
    raise Exception("override marker not found in Build_I4.py")
print("BATCH %s: %d variants, %s" % (BATCH_NAME, len(VARIANTS), time.strftime("%Y-%m-%d %H:%M")))

for tag, overrides in VARIANTS:
    t0 = time.time()
    pname = "Sym_" + tag
    extra = "\n".join([MARKER, overrides, 'PROJECT_DIR = r"' + WORK + '"', 'PROJECT_NAME = "' + pname + '"', ""])
    try:
        exec(SRC.replace(MARKER, extra))
        oDesign = oProject.SetActiveDesign(DESIGN_NAME)
        oDesign.Analyze("Setup1 : Sweep1")
        oProject.Save()
        s2p = os.path.join(OUT, tag + ".s2p")
        oDesign.GetModule("Solutions").ExportNetworkData(oDesign.GetNominalVariation(), ["Setup1:Sweep1"], 3, s2p,
                                                         ["all"], True, 50, "S")
        conv = os.path.join(OUT, tag + ".conv")
        oDesign.ExportConvergence("Setup1", oDesign.GetNominalVariation(), conv, True)
        dS = "?"
        for line in open(conv):
            if line.strip().startswith("Current   :"):
                dS = line.split(":")[1].strip()
        print("%-22s %s dS=%s  %.1f min  | %s" % (tag, metrics(s2p), dS, (time.time() - t0) / 60.0,
                                                  overrides.replace("\n", "; ")))
    except Exception:
        print("%-22s FAILED" % tag)
        traceback.print_exc()
        for m in oDesktop.GetMessages("", "", 2):
            print("   " + m)
        oDesktop.ClearMessages("", "", 2)
    try:
        oDesktop.CloseProject(pname)
    except Exception:
        pass

print("BATCH DONE " + time.strftime("%H:%M"))
log.close()
