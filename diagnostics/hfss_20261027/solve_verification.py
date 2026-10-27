# IronPython 2.7. Revalidate disposable copies; never modify original projects.
import os
import sys
import json
import traceback
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
ROOT = r"C:\Users\Slegion\Documents\Ansoft"
OUT = os.path.join(ROOT, "diagnostics", "hfss_20261027")
log = open(os.path.join(OUT, "solve_progress.txt"), "w", 0)
sys.stdout = log
sys.stderr = log
source = open(os.path.join(ROOT, "Iteration_3_Symmetry", "Phase7_Symmetry.py")).read()
marker = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\sym_design_values.py")'
assert marker in source
status = {}
for tag, padding in (("main_revalidation", "27mm"), ("boundary39", "39mm")):
    folder = os.path.join(OUT, tag)
    if not os.path.isdir(folder):
        os.makedirs(folder)
    if tag == "main_revalidation":
        project_path = os.path.join(ROOT, "_sym_work", "a27_main", "Sym_p9_final.aedt")
        project = oDesktop.OpenProject(project_path)
    else:
        project = oDesktop.OpenProject(os.path.join(ROOT, "_sym_work", "a27_main", "Sym_p9_final.aedt"))
        project_path = os.path.join(ROOT, "_sym_work", "a27_domain", "A27_Domain.aedt")
        if not os.path.isdir(os.path.dirname(project_path)):
            os.makedirs(os.path.dirname(project_path))
        project.SaveAs(project_path, True)
    project_name = project.GetName()
    extra = ('\nexecfile(r"' + os.path.join(ROOT, "Iteration_3_Symmetry", "candidate_design.py") + '")\n'
             'PROJECT_DIR = r"' + os.path.dirname(project_path) + '"\n'
             'PROJECT_NAME = "' + project_name + '"\n'
             'RESULTS_DIR = r"' + folder + '"\n'
             'DESIGN_VARS = [(k, "' + padding + '" if k == "air_pad" else v) for k, v in DESIGN_VARS]\n')
    payload = source.replace(marker, marker + extra, 1)
    print("BEGIN " + tag)
    status[tag] = {"project": project_path, "padding": padding, "state": "running"}
    with open(os.path.join(OUT, "solve_status.json"), "w") as f:
        json.dump(status, f, indent=2)
    try:
        context = {"__name__": "__main__", "oDesktop": oDesktop}
        exec(compile(payload, "Phase7_Audit_" + tag, "exec"), context)
        status[tag]["state"] = "exports_finished"
        status[tag]["export_failures"] = context.get("failures", [])
    except:
        status[tag]["state"] = "failed"
        status[tag]["exception"] = traceback.format_exc()
        print(status[tag]["exception"])
    finally:
        with open(os.path.join(OUT, "solve_status.json"), "w") as f:
            json.dump(status, f, indent=2)
        oDesktop.CloseProject(project_name)
    print("END " + tag)
print("VERIFICATION SOLVES FINISHED")
log.close()
