import ScriptEnv
import traceback
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
root = r"C:\Users\Slegion\Documents\Ansoft\diagnostics\license_20261024"
previous = oDesktop.GetActiveProject().GetName()
log = open(root + r"\smoke_test.txt", "w")
try:
    p = oDesktop.NewProject()
    p.InsertDesign("HFSS", "License_Test_Cavity", "Eigenmode", "")
    d = p.SetActiveDesign("License_Test_Cavity")
    e = d.SetActiveEditor("3D Modeler")
    e.CreateBox(["NAME:BoxParameters", "XPosition:=", "0mm", "YPosition:=", "0mm", "ZPosition:=", "0mm", "XSize:=", "40mm", "YSize:=", "40mm", "ZSize:=", "40mm"], ["NAME:Attributes", "Name:=", "Cavity", "MaterialValue:=", '"vacuum"', "SolveInside:=", True])
    faces = list(e.GetFaceIDs("Cavity"))
    d.GetModule("BoundarySetup").AssignPerfectE(["NAME:CavityWalls", "Faces:=", [int(f) for f in faces], "InfGroundPlane:=", False])
    d.GetModule("AnalysisSetup").InsertSetup("HfssEigen", ["NAME:LicenseSetup", "MinimumFrequency:=", "1GHz", "NumModes:=", 1, "MaxDeltaFreq:=", 1, "ConvergeOnRealFreq:=", True, "MaximumPasses:=", 3, "MinimumPasses:=", 1, "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 20, "IsEnabled:=", True, "BasisOrder:=", 1])
    p.SaveAs(root + r"\License_Smoke_Test.aedt", True)
    log.write("Test project: " + p.GetName() + "\n")
    log.flush()
    d.Analyze("LicenseSetup")
    d.ExportConvergence("LicenseSetup", "", root + r"\cavity.conv")
    log.write("Analyze returned.\n")
    for msg in oDesktop.GetMessages(p.GetName(), d.GetName(), 0):
        log.write(str(msg) + "\n")
    p.Save()
except:
    log.write(traceback.format_exc())
finally:
    log.close()
    oDesktop.SetActiveProject(previous)
