# IronPython 2.7. Build-only comparison of HFSS setup argument serialization.
# Writes NEW audit projects only. No existing project is opened, edited or solved.
import os
import sys
import traceback
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

ROOT = r"C:\Users\Slegion\Documents\Ansoft"
HERE = os.path.join(ROOT, "Iteration_3_Symmetry", "audit_20261018")
SRC = open(os.path.join(ROOT, "Iteration_3_Symmetry", "Build_Symmetry.py")).read()
MARKER = r'execfile(r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\sym_design_values.py")'
ORIGINAL = '    _setup_freq = ["SolveType:=", "MultiFrequency", "MultipleAdaptiveFreqsSetup:=", _mf]'
if ORIGINAL not in SRC or MARKER not in SRC:
    raise Exception("Source changed: audit markers missing")

sys.stdout = open(os.path.join(HERE, "setup_serialization_script.log"), "w", 0)
sys.stderr = sys.stdout
CASES = [
    ("Audit_Setup_Original", ORIGINAL),
    ("Audit_Setup_NamedArray", '    _setup_freq = ["SolveType:=", "MultiFrequency", ["NAME:MultipleAdaptiveFreqsSetup"] + _mf]'),
    ("Audit_Setup_LegacyNamed", '    _setup_freq = ["AdaptMultipleFreqs:=", True, ["NAME:MultipleAdaptiveFreqsSetup"] + _mf]'),
]
for audit_name, setup_line in CASES:
    extra = "\n".join([
        MARKER, 'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]',
        'SETUP_BASIS_ORDER = 2', 'SETUP_MIN_CONVERGED = 2', 'SETUP_MAX_DELTA_S = 0.005',
        'METAL_MODEL = "copper"', 'INCLUDE_SPACERS = True',
        r'execfile(r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\candidate_design.py")',
        r'PROJECT_DIR = r"C:\Users\Slegion\Documents\Ansoft\_sym_work"',
        'PROJECT_NAME = "' + audit_name + '"', "",
    ])
    try:
        exec(SRC.replace(ORIGINAL, setup_line).replace(MARKER, extra))
        print("BUILD_ONLY_OK " + audit_name)
    except Exception:
        traceback.print_exc()
    finally:
        try:
            oDesktop.CloseProject(audit_name)
        except Exception:
            pass
print("DONE: no Analyze call or existing project modification")
