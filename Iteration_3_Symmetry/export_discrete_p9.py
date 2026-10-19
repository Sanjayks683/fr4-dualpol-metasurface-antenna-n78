# IronPython 2.7 / AEDT 2025.2. Reads the saved p9_final solution; does not solve, change or save the model.
# Exports the S-parameters of the DISCRETE sweep Sweep_FF (solved point by point at 3.3-3.8 GHz, step 0.1 GHz) so the
# isolation of the interpolating sweep Sweep1 can be checked against directly solved frequencies.
import os
import sys
import traceback
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

OUT = r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\results\g6"
if not os.path.isdir(OUT):
    os.makedirs(OUT)
log = open(os.path.join(OUT, "export_discrete_p9.log"), "w", 0)
sys.stdout = log
sys.stderr = log

name = "Sym_p9_final"
opened_here = name not in list(oDesktop.GetProjectList())
try:
    if opened_here:
        project = oDesktop.OpenProject(os.path.join(r"C:\Users\Slegion\Documents\Ansoft\_sym_work", name + ".aedt"))
    else:
        project = oDesktop.SetActiveProject(name)
    design = project.SetActiveDesign("DualPol_Patch_3p5GHz_FR4")
    design.GetModule("Solutions").ExportNetworkData(
        design.GetNominalVariation(), ["Setup1:Sweep_FF"], 3,
        os.path.join(OUT, "p9_final_discrete.s2p"), ["all"], True, 50, "S")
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
