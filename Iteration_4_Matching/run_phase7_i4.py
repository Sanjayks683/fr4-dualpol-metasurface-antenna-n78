# ITERATION 4 COPY of Iteration_3_Symmetry\run_phase7.py: builds with Build_I4.py, then the unchanged
# Phase7_Symmetry.py; the variant list comes from phase7_i4_variants.py; results go to
# Iteration_4_Matching\results\phase7\<name>.
# ==============================================================================
# Symmetry-restoration experiment: full far-field validation (IronPython 2.7, AEDT 2025 R2 Student)
# For each variant: Build_Symmetry.py then Phase7_Symmetry.py, with the variant's overrides injected right after
# sym_design_values.py is loaded in both, exporting everything Phase 7 exports to results\phase7\<name>\.
# Metrics and plots then come from ..\Iteration_1_FR4\generate_all_champion_plots.py <that folder>.
#
# Run:  "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -ng -RunScriptAndExit run_phase7.py
# ==============================================================================
import sys, os, time, traceback
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

HERE = r"C:\Users\Slegion\Documents\Ansoft\Iteration_4_Matching"   # Build_I4.py, variants, results
WORK = r"C:\Users\Slegion\Documents\Ansoft\_sym_work"
MARKER = r'execfile(r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\sym_design_values.py")'
I3 = r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry"   # Phase7_Symmetry.py (unchanged)
execfile(os.path.join(HERE, "phase7_i4_variants.py"))   # VARIANTS, written by pick_offset.py
_only = os.environ.get("SYM_ONLY", "").split()
if _only:
    VARIANTS = [v for v in VARIANTS if v[0] in _only]
OUT = os.path.join(HERE, "results", "phase7")
if not os.path.isdir(OUT):
    os.makedirs(OUT)
log = open(os.path.join(OUT, "phase7.log"), "a", 0)
sys.stdout = log
sys.stderr = log
SRC = {}
for _s, _d in (("Build_I4.py", HERE), ("Phase7_Symmetry.py", I3)):
    SRC[_s] = open(os.path.join(_d, _s)).read()
    if MARKER not in SRC[_s]:
        raise Exception("override marker not found in " + _s)

for _vname, _vextra in VARIANTS:
    t0 = time.time()
    _pname = "Sym_" + _vname
    _extra = "\n".join([MARKER, _vextra, 'PROJECT_DIR = r"' + WORK + '"', 'PROJECT_NAME = "' + _pname + '"',
                        'RESULTS_DIR = r"' + os.path.join(OUT, _vname) + '"', ""])
    try:
        for _s in ("Build_I4.py", "Phase7_Symmetry.py"):
            print("=== %s: %s" % (_vname, _s))
            exec(SRC[_s].replace(MARKER, _extra))
        print("VARIANT %s OK  %.1f min" % (_vname, (time.time() - t0) / 60.0))
    except Exception:
        print("VARIANT %s FAILED" % _vname)
        traceback.print_exc()
        for m in oDesktop.GetMessages("", "", 2):
            print("   " + m)
        oDesktop.ClearMessages("", "", 2)
    try:
        oDesktop.CloseProject(_pname)
    except Exception:
        pass
print("ALL DONE " + time.strftime("%H:%M"))
log.close()
