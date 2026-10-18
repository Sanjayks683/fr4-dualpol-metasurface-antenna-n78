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

HERE = r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry"
WORK = r"C:\Users\Slegion\Documents\Ansoft\_sym_work"
MARKER = r'execfile(r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\sym_design_values.py")'
HW = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n')
VARIANTS = [
    ("p7_trim1_hw", HW + 'DUMMY_COAX = True\n'
     'HARDWARE_VARS = [(k, {"patch_dx": "-0.45mm"}.get(k, v)) for k, v in HARDWARE_VARS]'),
    ("p7_current_hw", HW),
    # NOTE (audit_20261018): the three p7_final* runs below were built with the flat MultipleAdaptiveFreqsSetup form,
    # which AEDT saved as the default Broadband 2-20 GHz adaptive setup, not 3.3/3.55/3.8 GHz. They are kept as a
    # record only. The p8_* runs at the end repeat them with the corrected setup (checked by read-back in the build).
    # final design on the strict mesh (adapted at 3.3/3.55/3.8 GHz, two converged passes, capped under the Student limit)
    ("p7_final_strict", HW + 'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\n'
     'SETUP_MAX_PASSES = 16\nSETUP_MAX_TET_INCREASE = 3500\n'
     'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")'),
    # final design with the optional 70 x 70 mm aluminium reflector, 15 mm and 10 mm below the feed board (strict mesh)
    ("p7_final_refl15", HW + 'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\n'
     'SETUP_MAX_PASSES = 16\nSETUP_MAX_TET_INCREASE = 3500\nINCLUDE_REFLECTOR = True\n'
     'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")'),
    ("p7_final_refl10", HW + 'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\n'
     'SETUP_MAX_PASSES = 16\nSETUP_MAX_TET_INCREASE = 3500\nINCLUDE_REFLECTOR = True\n'
     'DESIGN_VARS = [(k, "10mm" if k == "refl_h" else v) for k, v in DESIGN_VARS]\n'
     'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")'),
]
# Corrected multi-frequency adaptation (really at 3.3/3.55/3.8 GHz): two converged passes, growth capped at 3200 per
# pass so 16 passes from the ~11k initial mesh stay under 60k (the Student limit rejected 64,130).
MF8 = ('SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
       'SETUP_MAX_TET_INCREASE = 3200\n')
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
# p8_* were solved before the port-1 stub retune (stub1_l 5.5 mm); candidate_design.py now sets 6.0 mm, so pin 5.5.
S55 = 'DESIGN_VARS = [(k, "5.5mm" if k == "stub1_l" else v) for k, v in DESIGN_VARS]\n'
VARIANTS += [
    ("p8_final", HW + MF8 + CAND + S55),
    ("p8_final_refl15", HW + MF8 + 'INCLUDE_REFLECTOR = True\n' + CAND + S55),
    ("p8_final_refl10", HW + MF8 + 'INCLUDE_REFLECTOR = True\n'
     'DESIGN_VARS = [(k, "10mm" if k == "refl_h" else v) for k, v in DESIGN_VARS]\n' + CAND + S55),
    # the released final design: port-1 stub 6.0 mm (from candidate_design.py)
    ("p9_final", HW + MF8 + CAND),
    ("p9_final_refl15", HW + MF8 + 'INCLUDE_REFLECTOR = True\n' + CAND),
    ("p9_final_refl10", HW + MF8 + 'INCLUDE_REFLECTOR = True\n'
     'DESIGN_VARS = [(k, "10mm" if k == "refl_h" else v) for k, v in DESIGN_VARS]\n' + CAND),
]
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
for _s in ("Build_Symmetry.py", "Phase7_Symmetry.py"):
    SRC[_s] = open(os.path.join(HERE, _s)).read()
    if MARKER not in SRC[_s]:
        raise Exception("override marker not found in " + _s)

for _vname, _vextra in VARIANTS:
    t0 = time.time()
    _pname = "Sym_" + _vname
    _extra = "\n".join([MARKER, _vextra, 'PROJECT_DIR = r"' + WORK + '"', 'PROJECT_NAME = "' + _pname + '"',
                        'RESULTS_DIR = r"' + os.path.join(OUT, _vname) + '"', ""])
    try:
        for _s in ("Build_Symmetry.py", "Phase7_Symmetry.py"):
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
