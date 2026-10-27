# IronPython 2.7: inspect audit copies, validate, and export existing solutions only.
import os
import sys
import json
import traceback
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

OUT = r"C:\Users\Slegion\Documents\Ansoft\diagnostics\hfss_20261027"
log = open(os.path.join(OUT, "native_progress.txt"), "w", 0)
sys.stdout = log
sys.stderr = log
manifest = json.load(open(os.path.join(OUT, "manifest.json")))
all_results = {}

def capture(record, key, fn):
    try:
        record[key] = fn()
    except Exception as exc:
        record[key + "_error"] = str(exc)

for label in ("main", "reflector15", "round"):
    print("BEGIN " + label)
    result = {"copy": manifest[label]["copy"]}
    all_results[label] = result
    project = None
    try:
        project = oDesktop.OpenProject(manifest[label]["copy"])
        design = project.SetActiveDesign("DualPol_Patch_3p5GHz_FR4")
        editor = design.SetActiveEditor("3D Modeler")
        result["variables"] = dict((str(v), str(design.GetVariableValue(v))) for v in design.GetVariables())
        capture(result, "solution_type", lambda: str(design.GetSolutionType()))
        result["object_groups"] = {}
        for group in ("Solids", "Sheets", "Non Model", "Unclassified"):
            capture(result["object_groups"], group, lambda: list(editor.GetObjectsInGroup(group)))
        result["objects"] = {}
        for name in result["object_groups"].get("Solids", []) + result["object_groups"].get("Sheets", []):
            props = {}
            available_props = list(editor.GetProperties("Geometry3DAttributeTab", name))
            for prop in ("Material", "Solve Inside", "Model"):
                if prop in available_props:
                    capture(props, prop, lambda: str(editor.GetPropertyValue("Geometry3DAttributeTab", name, prop)))
            try:
                points = [list(editor.GetVertexPosition(v)) for v in editor.GetVertexIDsFromObject(name)]
                points = [[float(x) for x in p] for p in points]
                props["bbox_mm"] = [min(p[i] for p in points) for i in range(3)] + [max(p[i] for p in points) for i in range(3)]
            except Exception as exc:
                props["bbox_error"] = str(exc)
            result["objects"][name] = props
        boundary = design.GetModule("BoundarySetup")
        capture(result, "boundaries", lambda: list(boundary.GetBoundaries()))
        capture(result, "excitations", lambda: list(boundary.GetExcitations()))
        analysis = design.GetModule("AnalysisSetup")
        capture(result, "sweeps", lambda: list(analysis.GetSweeps("Setup1")))
        solutions = design.GetModule("Solutions")
        capture(result, "available_variations", lambda: list(solutions.ListVariations("Setup1:Sweep1")))
        capture(result, "nominal_variation", lambda: str(design.GetNominalVariation()))
        capture(result, "validation_return", lambda: bool(design.ValidateDesign(os.path.join(OUT, label + "_validation.txt"))))
        print(label + " validation completed")
        nominal = design.GetNominalVariation()
        capture(result, "convergence_export", lambda: design.ExportConvergence("Setup1", nominal, os.path.join(OUT, label + ".conv"), True))
        capture(result, "network_export", lambda: solutions.ExportNetworkData(nominal, ["Setup1:Sweep1"], 3, os.path.join(OUT, label + ".s2p"), ["all"], True, 50, "S"))
        capture(result, "messages", lambda: list(oDesktop.GetMessages(project.GetName(), design.GetName(), 0)))
    except:
        result["exception"] = traceback.format_exc()
        print(result["exception"])
    finally:
        with open(os.path.join(OUT, "native_audit.json"), "w") as output_file:
            json.dump(all_results, output_file, indent=2)
        # Close the disposable copy without calling Save. Original projects are never opened.
        if project is not None:
            try:
                oDesktop.CloseProject(project.GetName())
            except Exception as exc:
                print("Close: " + str(exc))
    print("END " + label)
print("AUDIT COMPLETE")
log.close()
