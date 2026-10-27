# Native AEDT exports from an isolated copy. No solve, save or original-project edit.
import os, json, traceback
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
ROOT = r"C:\Users\Slegion\Documents\Ansoft"
OUT = os.path.join(ROOT, "Reports", "BECE305L", "_work", "ansys_images_20261027")
P = oDesktop.OpenProject(os.path.join(ROOT, "_sym_work", "rpt27", "Sym_p9_final.aedt"))
D = P.SetActiveDesign("DualPol_Patch_3p5GHz_FR4")
E = D.SetActiveEditor("3D Modeler")
R = D.GetModule("ReportSetup")
S = D.GetModule("Solutions")
record = {"reports": list(R.GetAllReportNames()), "variations": list(S.ListVariations("Setup1:Sweep1")), "exports": {}}

def step(name, fn):
    try:
        fn()
        record["exports"][name] = "ok"
    except:
        record["exports"][name] = traceback.format_exc()
    with open(os.path.join(OUT, "probe.json"), "w") as f:
        json.dump(record, f, indent=2)

step("network", lambda: S.ExportNetworkData(D.GetNominalVariation(), ["Setup1:Sweep1"], 3, os.path.join(OUT,"current_final.s2p"), ["all"], True, 50, "S"))
for name in record["reports"]:
    if "S" in name or "VSWR" in name:
        step("existing_" + name, lambda: R.ExportImageToFile(name, os.path.join(OUT, "existing_" + name.replace(" ", "_") + ".png"), 1500, 1000))
        break
objects = list(E.GetObjectsInGroup("Solids")) + list(E.GetObjectsInGroup("Sheets"))
visible = [n for n in objects if n != "Air_Box"]
for orientation in ("isometric", "top", "front"):
    step("geometry_" + orientation, lambda: E.ExportModelImageToFile(os.path.join(OUT, "geometry_" + orientation + ".png"), 1600, 1000,
         ["NAME:SaveImageParams", "ShowAxis:=", "True", "ShowGrid:=", "False", "ShowRuler:=", "False", "ShowRegion:=", "False",
          "Selections:=", ",".join(visible), "FieldPlotSelections:=", "", "FitToSelections:=", ",".join(visible), "AutoFit:=", "True",
          "Orientation:=", orientation, "ShowOrientationGadget:=", False, "BackgroundType:=", "Plain", "BackgroundColor:=", [255,255,255]]))
step("convergence", lambda: D.ExportConvergence("Setup1", D.GetNominalVariation(), os.path.join(OUT, "current_final.conv"), True))
with open(os.path.join(OUT, "probe.json"), "w") as f:
    json.dump(record, f, indent=2)
oDesktop.CloseProject(P.GetName())
