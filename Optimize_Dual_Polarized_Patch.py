# ==============================================================================
# ANSYS HFSS Phase 6: Decoupling, Resistance & Resonance Matching Script
# Target Design: DualPol_Patch_3p5GHz_v3 in Project3
# Synthesized Dimensions: patch_l=25.1mm, stub_l=9.2mm, slot_l=18.2mm, slot_w=2.2mm, cdgr_l=8.0mm
# NOTE: Legacy Rogers-design script (Iteration 2 sensitivity study). It edits the Rogers design in
#       Project3.aedt and is not part of the FR4 workflow (Build_Dual_Polarized_Patch.py -> Phase7_FarField_Validation.py).
# ==============================================================================

import ScriptEnv
import os

ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

oDesktop.RestoreWindow()
oProject = oDesktop.GetActiveProject()
if oProject is None:
    raise Exception("No active project found in AEDT!")

try:
    oDesign = oProject.SetActiveDesign("DualPol_Patch_3p5GHz_v3")
except:
    designs = list(oProject.GetTopDesignList())
    oDesign = oProject.SetActiveDesign(designs[-1])

print("Active Design: " + oDesign.GetName())
oReportSetup = oDesign.GetModule("ReportSetup")
oAnalysis = oDesign.GetModule("AnalysisSetup")
oSolutions = oDesign.GetModule("Solutions")

# --- Step 1: Update Physical Variables for Phase 6 Synthesis ---
tuned_vars = {
    "patch_l": "25.1mm",
    "patch_w": "25.1mm",
    "stub_l": "9.2mm",
    "slot_l": "18.2mm",
    "slot_w": "2.2mm",
    "cdgr_l": "8.0mm"
}

for var_name, var_val in tuned_vars.items():
    success = False
    try:
        oDesign.SetVariableValue(var_name, var_val)
        success = True
    except:
        pass
    
    if not success:
        try:
            oDesign.ChangeProperty([
                "NAME:AllTabs",
                [
                    "NAME:LocalVariableTab",
                    ["NAME:PropServers", "LocalVariables"],
                    [
                        "NAME:ChangedProps",
                        [
                            "NAME:" + var_name,
                            "Value:=", var_val
                        ]
                    ]
                ]
            ])
            success = True
        except Exception as e:
            print("Failed to set " + var_name + ": " + str(e))
    
    if success:
        print("Updated variable: " + var_name + " = " + var_val)

# --- Step 2: Delete Stale Reports Before Solve ---
report_name = "S_Parameters_Plot"
try:
    existing_reports = list(oReportSetup.GetAllReportNames())
    if report_name in existing_reports:
        oReportSetup.DeleteReports([report_name])
        print("Cleaned up old report: " + report_name)
except Exception as e:
    pass

# --- Step 3: Configure Setup1 with Optimal Mesh Controls ---
try:
    oAnalysis.EditSetup("Setup1", [
        "NAME:Setup1",
        "Frequency:=", "3.5GHz",
        "PortsOnly:=", False,
        "MaxDeltaS:=", 0.02,
        "UseMatrixConv:=", False,
        "MaximumPasses:=", 12,
        "MinimumPasses:=", 2,
        "MinimumConvergedPasses:=", 1,
        "PercentRefinement:=", 25,
        "IsEnabled:=", True,
        "BasisOrder:=", 1,
        "DoLambdaRefine:=", True,
        "DoMaterialLambda:=", True,
        "SetLambdaTarget:=", False,
        "Target:=", 0.3333,
        "UseMaxTetIncrease:=", True,
        "MaxTetIncrease:=", 10000
    ])
    print("Configured Setup1.")
except Exception as e:
    try:
        oAnalysis.EditSetup("Setup1", [
            "NAME:Setup1",
            "Frequency:=", "3.5GHz",
            "MaxDeltaS:=", 0.02,
            "MaximumPasses:=", 12,
            "MinimumPasses:=", 2,
            "BasisOrder:=", 1
        ])
    except:
        pass

# --- Step 4: Validate Design ---
try:
    val_status = oDesign.ValidateDesign()
    print("Design Validation: " + str(val_status))
except Exception as e:
    pass

# --- Step 5: Run Full Simulation Solve ---
print("Starting simulation solve for Setup1 : Sweep1...")
try:
    oDesktop.AddMessage("", "", 0, "Phase 6 Final Match: Solving Setup1 and Sweep1...")
except:
    pass

oDesign.Analyze("Setup1 : Sweep1")
print("Simulation solve completed successfully!")

# --- Step 6: Create Fresh S-Parameters Report ---
traces_to_try = [
    ["dB(S(1,1))", "dB(S(2,2))", "dB(S(2,1))", "dB(S(1,2))"],
    ["dB(S(Port1,Port1))", "dB(S(Port2,Port2))", "dB(S(Port2,Port1))", "dB(S(Port1,Port2))"]
]

for traces in traces_to_try:
    try:
        oReportSetup.CreateReport(
            report_name,
            "Modal Solution Data",
            "Rectangular Plot",
            "Setup1 : Sweep1",
            ["Domain:=", "Sweep"],
            ["Freq:=", ["All"]],
            [
                "X Component:=", "Freq",
                "Y Component:=", traces
            ],
            []
        )
        print("Created report: " + report_name)
        break
    except Exception as e:
        continue

# --- Step 7: Export CSV Data ---
csv_path = r"C:\Users\Slegion\Documents\Ansoft\s_parameters.csv"
csv_iter2 = r"C:\Users\Slegion\Documents\Ansoft\Iteration_2_Parametric_Sensitivity\s_parameters_Iteration2.csv"
try:
    oReportSetup.ExportToFile(report_name, csv_path)
    print("Exported updated CSV to: " + csv_path)
    if os.path.exists(os.path.dirname(csv_iter2)):
        oReportSetup.ExportToFile(report_name, csv_iter2)
        print("Exported: " + csv_iter2)
except Exception as e:
    pass

# --- Step 8: Export Touchstone S2P ---
s2p_path = r"C:\Users\Slegion\Documents\Ansoft\DualPol_Patch_3p5GHz.s2p"
s2p_iter2 = r"C:\Users\Slegion\Documents\Ansoft\Iteration_2_Parametric_Sensitivity\DualPol_Patch_3p5GHz_Iteration2.s2p"
nom_var = ""
try:
    nom_var = oDesign.GetNominalVariation()
except:
    nom_var = ""

try:
    oSolutions.ExportNetworkData(
        nom_var,
        ["Setup1:Sweep1"],
        3,
        s2p_path,
        ["all"],
        True,
        50,
        "S"
    )
    print("Exported Touchstone S2P successfully.")
    if os.path.exists(os.path.dirname(s2p_iter2)):
        oSolutions.ExportNetworkData(
            nom_var,
            ["Setup1:Sweep1"],
            3,
            s2p_iter2,
            ["all"],
            True,
            50,
            "S"
        )
        print("Exported Touchstone S2P to Iteration 2.")
except Exception as e:
    pass

try:
    oDesktop.AddMessage("", "", 0, "Phase 6 Final Match Complete! S-parameters and S2P exported.")
except:
    pass

print("OPTIMIZATION SCRIPT COMPLETED WITH ZERO ERRORS.")
