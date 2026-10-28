"""Re-export the HFSS report images whose legends hid data (Fig. 4.3, 4.6) and give the four pattern plots one radial scale
(Fig. 4.4). Works only on the disposable Rpt27_Final copy open in the running AEDT; the antenna project is not touched.
Run with a Python that has pywin32."""
import json
import traceback
from pathlib import Path

import pythoncom
import win32com.client

OUT = Path(__file__).resolve().parent / "ansys"
OUT.mkdir(exist_ok=True)
rot = pythoncom.GetRunningObjectTable()
ctx = pythoncom.CreateBindCtx(0)
desk = None
for m in rot:
    if m.GetDisplayName(ctx, None).startswith("ElectronicsDesktop.2025.2"):
        desk = win32com.client.Dispatch(rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch))
assert desk is not None, "No running AEDT found."
active = desk.GetActiveProject().GetName()
p = desk.SetActiveProject("Rpt27_Final")
assert p.GetName() == "Rpt27_Final"
r = p.SetActiveDesign("DualPol_Patch_3p5GHz_FR4").GetModule("ReportSetup")
log = {"changed": [], "errors": []}


def setp(report, child, prop, value):
    try:
        r.GetChildObject(report).GetChildObject(child).SetPropValue(prop, value)
        got = r.GetChildObject(report).GetChildObject(child).GetPropValue(prop)
        log["changed"].append([report, child, prop, str(got)])
    except Exception:
        log["errors"].append([report, child, prop, traceback.format_exc()])


# Legends covered the Port 2 curve (gain, efficiency) and the "Both" curve (feature comparison). Docking draws a
# full-height frame, so keep the in-plot legend (as in Fig. 4.1/4.2) and give the y axis headroom above the data.
for rep, lo, hi, step in (("Peak realized gain", 7.6, 9.2, 0.2), ("Radiation efficiency", 85, 92, 1),
                          ("Mirror rod and patch offset comparison", 40, 75, 5)):
    setp(rep, "Legend", "DockMode", "None")
    setp(rep, "Legend", "Border Width", 1)
    setp(rep, "Legend", "Grid Line Width", 1)
    setp(rep, "AxisY1", "Specify Min", True)
    setp(rep, "AxisY1", "Min", str(lo))
    setp(rep, "AxisY1", "Specify Max", True)
    setp(rep, "AxisY1", "Max", str(hi))
    setp(rep, "AxisY1", "Specify Spacing", True)
    setp(rep, "AxisY1", "Spacing", str(step))
    setp(rep, "AxisY1", "Number Format", "Decimal")
    setp(rep, "AxisY1", "Field Precision", 1 if step < 1 else 0)
# One radial scale for all four cuts: 0 to -80 dB, rings every 20 dB (deepest null is -74.3 dB).
for rep in ["Port %d %s plane at 3.5 GHz" % (a, b) for a in (1, 2) for b in "EH"]:
    for child in ("CircleAxis", "PolarGrid"):
        setp(rep, child, "Auto Scale", False)
        setp(rep, child, "Min Scale", -80)
        setp(rep, child, "Max Scale", 0)
        setp(rep, child, "Spacing", 20)

exports = [("Peak realized gain", "gain_both_ports.png", 1242, 550),
           ("Radiation efficiency", "efficiency_both_ports.png", 1242, 550),
           ("Mirror rod and patch offset comparison", "feature_comparison.png", 1242, 765)]
exports += [("Port %d %s plane at 3.5 GHz" % (a, b), "pattern_P%d_%s.png" % (a, b), 900, 900) for a in (1, 2) for b in "EH"]
for rep, name, w, h in exports:
    try:
        r.ExportImageToFile(rep, str(OUT / name), w, h)
        log["changed"].append([rep, "exported", name])
    except Exception:
        log["errors"].append([rep, "export", traceback.format_exc()])
p.Save()
desk.SetActiveProject(active)
(OUT / "fix_charts_log.json").write_text(json.dumps(log, indent=2))
print(json.dumps(log, indent=1))
