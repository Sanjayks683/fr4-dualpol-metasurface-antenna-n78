"""Connect to the existing AEDT session through Ansys's installed API."""
import os
import sys
import json
AEDT = r"S:\ANSYS Inc\ANSYS Student\v252\AnsysEM"
os.add_dll_directory(AEDT)
os.environ["NO_PROXY"] = "localhost,127.0.0.1"
os.environ["no_proxy"] = "localhost,127.0.0.1"
sys.path.insert(0, os.path.join(AEDT, "PythonFiles", "DesktopPlugin"))
import ScriptEnv
import PyDesktopPlugin
PyDesktopPlugin.set_print_except_and_stop_on_invoke_error(False)
ScriptEnv.useNativeGRPC = False
print("Connecting with installed legacy DesktopPlugin API...", flush=True)
ScriptEnv.Initialize("", False, "", 50051)
info = {"projects": list(oDesktop.GetProjectList()),
        "active": oDesktop.GetActiveProject().GetName(),
        "script_methods": [n for n in dir(oDesktop) if "Script" in n or "Run" in n]}
print(json.dumps(info, indent=2), flush=True)
if "--export" in sys.argv:
    path = r"C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\Export_Ansys_Report_Images.py"
    if "RunScriptAndWait" in dir(oDesktop):
        oDesktop.RunScriptAndWait(path)
    elif "RunScript" in dir(oDesktop):
        oDesktop.RunScript(path)
    else:
        raise RuntimeError("The attached AEDT instance does not expose a script runner.")
# Do not call Shutdown: the existing user-owned desktop stays open.
