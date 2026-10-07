# ==============================================================================
# Field export for the parity (symmetry) figure - IronPython 2.7, run headless:
#   ansysedtsv.exe -ng -RunScriptAndExit "C:\Users\Slegion\Documents\Ansoft\Iteration_1_FR4\field_plots\export_fields.py"
# Exports Ez on a grid in the air gap under the patch (z = air_h1/2) at 3.5 GHz, with each port excited alone,
# as complex values (real and imaginary columns), from the solved Project_FR4 design (design model).
# ==============================================================================
import os
import sys
import traceback
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
execfile(r"C:\Users\Slegion\Documents\Ansoft\fr4_design_values.py")

OUT = r"C:\Users\Slegion\Documents\Ansoft\Iteration_1_FR4\field_plots\data"
if not os.path.isdir(OUT):
    os.makedirs(OUT)
log = open(os.path.join(OUT, "export_log.txt"), "w", 0)
sys.stdout = log
sys.stderr = log

try:
    oProject = oDesktop.OpenProject(os.path.join(PROJECT_DIR, PROJECT_NAME + ".aedt"))
    oDesign = oProject.SetActiveDesign(DESIGN_NAME)
    oSolutions = oDesign.GetModule("Solutions")
    oFields = oDesign.GetModule("FieldsReporter")
    hv = dict((k, v) for k, v in DESIGN_VARS + HARDWARE_VARS)
    z_mm = float(hv["air_h1"][:-2]) / 2.0
    variation = []
    for k, v in DESIGN_VARS + HARDWARE_VARS:
        variation += [k + ":=", v]

    def excite(active):
        src = [["IncludePortPostProcessing:=", False, "SpecifySystemPower:=", False]]
        for port in ("Port1", "Port2"):
            src.append(["Name:=", port + ":1", "Magnitude:=", "1W" if port == active else "0W", "Phase:=", "0deg"])
        oSolutions.EditSources(src)

    for port in ("Port1", "Port2"):
        excite(port)
        for phase in ("0deg",):   # ExportOnGrid writes the complex field; the phase does not change the file
            oFields.CalcStack("clear")
            oFields.EnterQty("E")
            oFields.CalcOp("ScalarZ")
            fname = os.path.join(OUT, "Ez_%s_phase%s.fld" % (port, phase.replace("deg", "")))
            oFields.ExportOnGrid(fname, ["-20mm", "-20mm", "%gmm" % z_mm], ["20mm", "20mm", "%gmm" % z_mm],
                                 ["0.5mm", "0.5mm", "1mm"], "Setup1 : LastAdaptive",
                                 ["Freq:=", "3.5GHz", "Phase:=", phase] + variation, True, "Cartesian",
                                 ["0mm", "0mm", "0mm"], False)
            print("exported " + fname)
    excite("Port1")
    oDesktop.CloseProject(PROJECT_NAME)
    print("EXPORT OK")
except Exception:
    traceback.print_exc()
    for m in oDesktop.GetMessages("", "", 2):
        print("   " + m)
log.close()
