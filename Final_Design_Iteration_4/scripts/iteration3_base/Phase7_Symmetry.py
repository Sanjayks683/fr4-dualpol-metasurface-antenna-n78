# ==============================================================================
# ANSYS HFSS Phase 7: Iteration 1 S-Parameter, Far-Field & Gain Validation (FR4 build)
# Target Design: DualPol_Patch_3p5GHz_FR4 in Project_FR4.aedt (run Build_Dual_Polarized_Patch.py first)
# Applies the Iteration 1 values from fr4_design_values.py, solves Setup1 (Sweep1 + Sweep_FF) and exports
# to Iteration_1_FR4\:
#   - S-parameters (CSV + Touchstone) and adaptive-mesh convergence
#   - for each port excited alone: principal-plane cuts (total gain, realized gain and complex
#     rETheta / rEPhi for co/cross-pol), antenna parameters vs frequency, broadside fields vs
#     frequency, and the full 3D realized-gain sphere at 3.5 GHz
# Setup1 convergence settings are owned by the build script and are not changed here.
# ==============================================================================

import os
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

execfile(r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\sym_design_values.py")

try:
    oDesktop.RestoreWindow()
except:
    pass

project_path = os.path.join(PROJECT_DIR, PROJECT_NAME + ".aedt")
if PROJECT_NAME in list(oDesktop.GetProjectList()):
    oProject = oDesktop.SetActiveProject(PROJECT_NAME)
elif os.path.exists(project_path):
    oProject = oDesktop.OpenProject(project_path)
else:
    raise Exception(project_path + " not found - run Build_Dual_Polarized_Patch.py first")

if DESIGN_NAME not in list(oProject.GetTopDesignList()):
    raise Exception("Design " + DESIGN_NAME + " not found in " + PROJECT_NAME + " - run Build_Dual_Polarized_Patch.py first")
oDesign = oProject.SetActiveDesign(DESIGN_NAME)

print("Active Design: " + oDesign.GetName())
oReportSetup = oDesign.GetModule("ReportSetup")
oSolutions = oDesign.GetModule("Solutions")

failures = []

def note_failure(step, err):
    failures.append(step)
    print("WARNING: " + step + " failed: " + str(err))

# --- Step 1: Apply Iteration 1 Dimensions ---
existing_vars = list(oDesign.GetVariables())
missing = [name for name, val in DESIGN_VARS if name not in existing_vars]
if missing:
    raise Exception("Design lacks variables " + ", ".join(missing) +
                    " from fr4_design_values.py - re-run Build_Dual_Polarized_Patch.py")
for var_name, var_val in DESIGN_VARS:
    oDesign.SetVariableValue(var_name, var_val)
    print("Set variable: " + var_name + " = " + var_val)

# --- Step 2: Solve (adaptive mesh, broadband S-parameter sweep, in-band field sweep) ---
print("Solving Iteration 1 FR4 Model Setup1 ...")
try:
    oDesktop.AddMessage("", "", 0, "Phase 7: Solving Iteration 1 FR4 Model (Setup1, Sweep1, Sweep_FF)...")
except:
    pass
oDesign.Analyze("Setup1")
oProject.Save()
print("Solve completed.")

if not os.path.exists(RESULTS_DIR):
    os.makedirs(RESULTS_DIR)

nom_var = oDesign.GetNominalVariation()

def out(name):
    return os.path.join(RESULTS_DIR, name)

# Adaptive-pass history, so the convergence state is recorded next to the results
try:
    oDesign.ExportConvergence("Setup1", nom_var, out("convergence_Iteration1_FR4.conv"), True)
    print("Exported mesh convergence.")
except Exception as e:
    note_failure("Convergence export", e)

def recreate_report(name, *args):
    if name in list(oReportSetup.GetAllReportNames()):
        oReportSetup.DeleteReports([name])
    oReportSetup.CreateReport(name, *args)

def export_report(name, filename, *args):
    try:
        recreate_report(name, *args)
        oReportSetup.ExportToFile(name, out(filename))
        print("Exported " + filename)
    except Exception as e:
        note_failure(name, e)

# --- Step 3: S-Parameters (CSV + Touchstone) ---
export_report(
    "S_Parameters_Plot", "s_parameters_Iteration1_FR4.csv",
    "Modal Solution Data", "Rectangular Plot", "Setup1 : Sweep1",
    ["Domain:=", "Sweep"],
    ["Freq:=", ["All"]],
    ["X Component:=", "Freq", "Y Component:=", ["dB(S(1,1))", "dB(S(2,2))", "dB(S(2,1))", "dB(S(1,2))"]],
    []
)

try:
    oSolutions.ExportNetworkData(nom_var, ["Setup1:Sweep1"], 3, out("DualPol_Patch_3p5GHz_Iteration1_FR4.s2p"),
                                 ["all"], True, 50, "S")
    print("Exported Touchstone S2P.")
except Exception as e:
    note_failure("Touchstone export", e)

# --- Step 4: Far fields, one port excited at a time ---
FF_SOLUTION = "Setup1 : Sweep_FF"
FIELD_COMPONENTS = ["re(rETheta)", "im(rETheta)", "re(rEPhi)", "im(rEPhi)"]

def excite(active_port):
    sources = [["IncludePortPostProcessing:=", False, "SpecifySystemPower:=", False]]
    for port in ("Port1", "Port2"):
        sources.append(["Name:=", port + ":1", "Magnitude:=", "1W" if port == active_port else "0W", "Phase:=", "0deg"])
    oSolutions.EditSources(sources)

for port in ("Port1", "Port2"):
    tag = "P" + port[-1]
    try:
        excite(port)
        print("Excitation: " + port + " = 1 W, other port terminated")
    except Exception as e:
        note_failure("EditSources " + port, e)
        continue

    # Principal-plane cuts at the band edges and center
    export_report(
        "FF_Cuts_" + tag, "farfield_cuts_" + tag + ".csv",
        "Far Fields", "Rectangular Plot", FF_SOLUTION,
        ["Context:=", "Infinite_Sphere"],
        ["Theta:=", ["All"], "Phi:=", ["0deg", "90deg"], "Freq:=", ["3.3GHz", "3.5GHz", "3.8GHz"]],
        ["X Component:=", "Theta", "Y Component:=", ["dB(GainTotal)", "dB(RealizedGainTotal)"] + FIELD_COMPONENTS],
        []
    )

    # Antenna parameters vs frequency (linear values, powers in W for 1 W incident)
    export_report(
        "Antenna_Params_" + tag, "antenna_parameters_" + tag + ".csv",
        "Far Fields", "Data Table", FF_SOLUTION,
        ["Context:=", "Infinite_Sphere"],
        ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]],
        ["X Component:=", "Freq",
         "Y Component:=", ["PeakRealizedGain", "PeakGain", "RadiatedPower", "AcceptedPower", "IncidentPower", "RadiationEfficiency"]],
        []
    )

    # Broadside realized gain and field components vs frequency (co/cross-pol at theta = 0)
    export_report(
        "Broadside_" + tag, "broadside_" + tag + ".csv",
        "Far Fields", "Data Table", FF_SOLUTION,
        ["Context:=", "Infinite_Sphere"],
        ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]],
        ["X Component:=", "Freq", "Y Component:=", ["dB(RealizedGainTotal)", "dB(GainTotal)"] + FIELD_COMPONENTS],
        []
    )

    # Full-sphere realized gain at the center frequency
    export_report(
        "FF_3D_" + tag, "farfield_3d_" + tag + ".csv",
        "Far Fields", "Rectangular Plot", FF_SOLUTION,
        ["Context:=", "Sphere_3D"],
        ["Theta:=", ["All"], "Phi:=", ["All"], "Freq:=", ["3.5GHz"]],
        ["X Component:=", "Theta", "Y Component:=", ["dB(RealizedGainTotal)"]],
        []
    )

# Leave the default excitation (port 1) in place for interactive use
try:
    excite("Port1")
except Exception as e:
    note_failure("EditSources reset", e)

oProject.Save()

if failures:
    summary = "Phase 7 finished with {} failed step(s): {}".format(len(failures), ", ".join(failures))
else:
    summary = "Phase 7 finished: all exports written to " + RESULTS_DIR + " (check the .conv file for mesh convergence)"
try:
    oDesktop.AddMessage("", "", 0, summary)
except:
    pass
print(summary)
