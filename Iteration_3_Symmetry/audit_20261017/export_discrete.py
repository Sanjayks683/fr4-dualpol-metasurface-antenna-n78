# IronPython 2.7 / AEDT 2025.2. Read saved solutions; do not solve, change, or save models.
import os
import sys
import traceback
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

outdir = r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\audit_20261017"
log = open(os.path.join(outdir, "discrete_export_script.log"), "w", 0)
sys.stdout = log
sys.stderr = log

for name in ("Sym_p7_trim1_hw", "Sym_p7_current_hw"):
    opened_here = name not in list(oDesktop.GetProjectList())
    try:
        if opened_here:
            project = oDesktop.OpenProject(os.path.join(r"C:\Users\Slegion\Documents\Ansoft\_sym_work", name + ".aedt"))
        else:
            project = oDesktop.SetActiveProject(name)
        design = project.SetActiveDesign("DualPol_Patch_3p5GHz_FR4")
        design.GetModule("Solutions").ExportNetworkData(
            design.GetNominalVariation(), ["Setup1:Sweep_FF"], 3,
            os.path.join(outdir, name + "_discrete.s2p"), ["all"], True, 50, "S")
        print("EXPORTED " + name)
    except Exception:
        traceback.print_exc()
    finally:
        if opened_here:
            try:
                oDesktop.CloseProject(name)
            except Exception:
                traceback.print_exc()
print("DONE (no solves or saves requested)")
log.close()
