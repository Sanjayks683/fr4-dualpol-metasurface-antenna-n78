# Opens the validated Iteration 4 design (Sym_i4_final_dx085, patch_dx -0.85 mm) in the HFSS window, runs Analyze All
# and saves, so S-parameters, far fields and reports are browsable in the GUI. HFSS stays open afterwards.
import os
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
PATH = r"C:\Users\Slegion\Documents\Ansoft\_sym_work\Sym_i4_final_dx085.aedt"
NAME = "Sym_i4_final_dx085"
oDesktop.RestoreWindow()
if NAME in list(oDesktop.GetProjectList()):
    oProject = oDesktop.SetActiveProject(NAME)
else:
    oProject = oDesktop.OpenProject(PATH)
oDesign = oProject.SetActiveDesign("DualPol_Patch_3p5GHz_FR4")
oDesktop.AddMessage(NAME, "DualPol_Patch_3p5GHz_FR4", 0, "Iteration 4 final design (patch_dx -0.85 mm): Analyze All started")
oDesign.AnalyzeAll()
oProject.Save()
oDesktop.AddMessage(NAME, "DualPol_Patch_3p5GHz_FR4", 0, "Analyze All finished and saved: results are in Project Manager > Results")
