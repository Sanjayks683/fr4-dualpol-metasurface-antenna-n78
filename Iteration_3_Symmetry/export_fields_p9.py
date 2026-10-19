# ==============================================================================
# Field export for the parity figure of the RELEASED design (IronPython 2.7, AEDT 2025.2), run headless:
#   ansysedtsv.exe -ng -RunScriptAndExit "C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\export_fields_p9.py"
# Exports complex Ez on a grid in the air gap under the patch (z = air_h1/2) at 3.5 GHz, each port excited alone, from
# the saved p9_final solution. Its mesh was adapted at 3.3/3.55/3.8 GHz, so the 3.5 GHz fields come from the discrete
# sweep Sweep_FF (fields saved at 3.3-3.8 GHz), not LastAdaptive. Reads the saved solution; does not solve or save.
# ==============================================================================
import os
import sys
import traceback
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

NAME = "Sym_p9_final"
DESIGN = "DualPol_Patch_3p5GHz_FR4"
OUT = r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\results\fields_p9"
if not os.path.isdir(OUT):
    os.makedirs(OUT)
log = open(os.path.join(OUT, "export_log.txt"), "w", 0)
sys.stdout = log
sys.stderr = log

opened_here = NAME not in list(oDesktop.GetProjectList())
try:
    if opened_here:
        oProject = oDesktop.OpenProject(os.path.join(r"C:\Users\Slegion\Documents\Ansoft\_sym_work", NAME + ".aedt"))
    else:
        oProject = oDesktop.SetActiveProject(NAME)
    oDesign = oProject.SetActiveDesign(DESIGN)
    oSolutions = oDesign.GetModule("Solutions")
    oFields = oDesign.GetModule("FieldsReporter")
    variation = []
    values = {}
    for k in oDesign.GetVariables():
        v = oDesign.GetVariableValue(k)
        values[k] = v
        variation += [k + ":=", v]
    print("variables: stub1_l=%s patch_dx=%s air_h1=%s" % (values.get("stub1_l"), values.get("patch_dx"), values.get("air_h1")))
    z_mm = float(values["air_h1"].replace("mm", "")) / 2.0

    def excite(active):
        src = [["IncludePortPostProcessing:=", False, "SpecifySystemPower:=", False]]
        for port in ("Port1", "Port2"):
            src.append(["Name:=", port + ":1", "Magnitude:=", "1W" if port == active else "0W", "Phase:=", "0deg"])
        oSolutions.EditSources(src)

    for port in ("Port1", "Port2"):
        excite(port)
        oFields.CalcStack("clear")
        oFields.EnterQty("E")
        oFields.CalcOp("ScalarZ")
        fname = os.path.join(OUT, "Ez_%s.fld" % port)
        oFields.ExportOnGrid(fname, ["-20mm", "-20mm", "%gmm" % z_mm], ["20mm", "20mm", "%gmm" % z_mm],
                             ["0.5mm", "0.5mm", "1mm"], "Setup1 : Sweep_FF",
                             ["Freq:=", "3.5GHz", "Phase:=", "0deg"] + variation, True, "Cartesian",
                             ["0mm", "0mm", "0mm"], False)
        print("exported " + fname)
    excite("Port1")
    print("EXPORT OK")
except Exception:
    traceback.print_exc()
    for m in oDesktop.GetMessages("", "", 2):
        print("   " + m)
finally:
    if opened_here:
        try:
            oDesktop.CloseProject(NAME)
        except Exception:
            traceback.print_exc()
log.close()
