# -*- coding: utf-8 -*-
"""Run inside the already-open HFSS desktop: Tools > Run Script.

Exports genuine Ansys report/model/field images using saved solutions only.
Opens a disposable uniquely named project copy and restores the original project.
Does not solve or alter/save the original antenna project. IronPython 2.7.
"""
import os
import csv
import json
import traceback
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

ROOT = r"C:\Users\Slegion\Documents\Ansoft"
OUT = os.path.join(ROOT, "Reports", "BECE305L", "_work", "ansys_images_20261027")
COPY = os.path.join(ROOT, "_sym_work", "rpt27", "Rpt27_Final.aedt")
DESIGN = "DualPol_Patch_3p5GHz_FR4"
previous = oDesktop.GetActiveProject()
previous_name = previous.GetName() if previous else None
previous_design = None
try:
    previous_design = previous.GetActiveDesign().GetName() if previous else None
    if previous_design and ";" in previous_design:
        previous_design = previous_design.split(";")[-1]
except:
    previous_design = DESIGN
status = {"source": COPY, "native_Ansys_exports": {}, "optional_style_errors": [], "errors": {}, "finished": False}
P = None

def save_status():
    with open(os.path.join(OUT, "export_status.json"), "w") as f:
        json.dump(status, f, indent=2)

def step(name, fn):
    try:
        value = fn()
        status["native_Ansys_exports"][name] = "ok"
        save_status()
        return value
    except:
        status["errors"][name] = traceback.format_exc()
        save_status()
        return None

def font_spec(label, size):
    return ["NAME:" + label, "Height:=", size, "Width:=", 0, "Escapement:=", 0,
            "Orientation:=", 0, "Weight:=", 400, "Italic:=", 0, "Underline:=", 0,
            "StrikeOut:=", 0, "CharSet:=", 0, "OutPrecision:=", 3, "ClipPrecision:=", 2,
            "Quality:=", 1, "PitchAndFamily:=", 34, "FaceName:=", "Arial", "R:=", 0, "G:=", 0, "B:=", 0]

def style(name, size=24):
    # Presentation settings only; unavailable properties never block an export.
    requests = [
        ("Axis", name + ":AxisX", font_spec("Text Font", size)),
        ("Axis", name + ":AxisY1", font_spec("Text Font", size)),
        ("Legend", name + ":Legend", font_spec("Font", size)),
    ]
    for tab, server, prop in requests:
        try:
            R.ChangeProperty(["NAME:AllTabs", ["NAME:" + tab, ["NAME:PropServers", server], ["NAME:ChangedProps", prop]]])
        except Exception as exc:
            status["optional_style_errors"].append(name + ": " + str(exc))
    for server, props in (("Legend", [["NAME:Show Solution Name", "Value:=", False],
                                      ["NAME:Show Variation Key", "Value:=", False]]),
                          ("Header", [["NAME:Show Design Name", "Value:=", False]])):
        try:
            R.ChangeProperty(["NAME:AllTabs", ["NAME:" + server, ["NAME:PropServers", name + ":" + server],
                              ["NAME:ChangedProps"] + props]])
        except Exception as exc:
            status["optional_style_errors"].append(name + ": " + str(exc))

def report(name, category, kind, solution, context, families, components):
    if name in list(R.GetAllReportNames()):
        R.DeleteReports([name])
    R.CreateReport(name, category, kind, solution, context, families, components, [])
    return name

def image(name, filename, width=1242, height=560):
    style(name)
    R.ExportImageToFile(name, os.path.join(OUT, filename), width, height)

def xy(name, quantities, filename, solution="Setup1 : Sweep1", category="Modal Solution Data", context=None, families=None, height=560):
    report(name, category, "Rectangular Plot", solution, context or ["Domain:=", "Sweep"],
           families or ["Freq:=", ["All"]], ["X Component:=", "Freq", "Y Component:=", quantities])
    image(name, filename, height=height)
    return name

def excite(port):
    S.EditSources([["IncludePortPostProcessing:=", False, "SpecifySystemPower:=", False],
                   ["Name:=", "Port1:1", "Magnitude:=", "1W" if port == 1 else "0W", "Phase:=", "0deg"],
                   ["Name:=", "Port2:1", "Magnitude:=", "1W" if port == 2 else "0W", "Phase:=", "0deg"]])

def import_csv(name, path):
    try:
        R.ImportIntoReport(name, path)
    except AttributeError:
        D.ImportIntoReport(name, path)

def imported_xy(name, path, filename, height=560):
    report(name, "Modal Solution Data", "Rectangular Plot", "Setup1 : Sweep1", ["Domain:=", "Sweep"],
           ["Freq:=", ["All"]], ["X Component:=", "Freq", "Y Component:=", ["dB(S(1,1))"]])
    R.DeleteTraces([name + ":=", ["dB(S(1,1))"]])
    import_csv(name, path)
    label = ("Peak realized gain (dBi)" if "Gain" in name else
             "Radiation efficiency (%)" if "Efficiency" in name else
             "Interport isolation (dB)" if "Feature" in name else None)
    if label:
        try:
            R.ChangeProperty(["NAME:AllTabs", ["NAME:Axis", ["NAME:PropServers", name + ":AxisY1"],
                              ["NAME:ChangedProps", ["NAME:Specify Name", "Value:=", True], ["NAME:Name", "Value:=", label]]]])
        except Exception as exc:
            status["optional_style_errors"].append(name + " axis label: " + str(exc))
    image(name, filename, height=height)

def native_geometry(tag, orientation, selection, width=1242, height=480):
    E.ExportModelImageToFile(os.path.join(OUT, tag + ".png"), width, height,
        ["NAME:SaveImageParams", "ShowAxis:=", "True", "ShowGrid:=", "False", "ShowRuler:=", "False",
         "ShowRegion:=", "False", "Selections:=", selection, "FieldPlotSelections:=", "",
         "FitToSelections:=", selection, "AutoFit:=", "True", "Orientation:=", orientation,
         "ShowOrientationGadget:=", False, "BackgroundType:=", "Plain", "BackgroundColor:=", [255,255,255]])

def read_numeric_csv(path):
    rows = list(csv.reader(open(path, "rb")))
    return rows[0], [[float(v) for v in row] for row in rows[1:] if row]

def combined_ports(kind, filename):
    first = os.path.join(OUT, kind + "_P1.csv")
    second = os.path.join(OUT, kind + "_P2.csv")
    _, a = read_numeric_csv(first)
    _, b = read_numeric_csv(second)
    assert len(a) == len(b)
    path = os.path.join(OUT, kind + "_combined.csv")
    units = "dB" if kind == "Gain" else ""
    with open(path, "wb") as f:
        writer = csv.writer(f)
        writer.writerow(["Freq [GHz]", "Port 1 [" + units + "]", "Port 2 [" + units + "]"])
        for x, y in zip(a, b):
            assert abs(x[0] - y[0]) < 1e-8
            writer.writerow([x[0], x[1], y[1]])
    imported_xy("Report_" + kind + "_Both_Ports", path, filename)

def pattern(port, plane):
    phi = "0deg" if (port == 1 and plane == "E") or (port == 2 and plane == "H") else "90deg"
    # Ludwig-3 co/cross reduce to theta/phi components on the principal planes.
    co_is_theta = (port == 1 and phi == "0deg") or (port == 2 and phi == "90deg")
    co = "dB(rETheta)" if co_is_theta else "dB(rEPhi)"
    cross = "dB(rEPhi)" if co_is_theta else "dB(rETheta)"
    name = "Report_P%d_%s_Plane_3p5GHz" % (port, plane)
    report(name, "Far Fields", "Radiation Pattern", "Setup1 : Sweep_FF", ["Context:=", "Infinite_Sphere"],
           ["Theta:=", ["All"], "Phi:=", [phi], "Freq:=", ["3.5GHz"]],
           ["Ang Component:=", "Theta", "Mag Component:=", [co, cross]])
    raw = os.path.join(OUT, "pattern_P%d_%s_raw.csv" % (port, plane))
    R.ExportToFile(name, raw)
    _, rows = read_numeric_csv(raw)
    max_co = max(row[1] for row in rows if abs(row[0]) <= 90)
    norm = os.path.join(OUT, "pattern_P%d_%s_normalized.csv" % (port, plane))
    with open(norm, "wb") as f:
        writer = csv.writer(f)
        writer.writerow(["Theta [deg]", "Co-polar [dB]", "Cross-polar [dB]"])
        writer.writerows([[row[0], row[1]-max_co, row[2]-max_co] for row in rows])
    R.DeleteTraces([name + ":=", [co, cross]])
    import_csv(name, norm)
    style(name, 26)
    R.ExportImageToFile(name, os.path.join(OUT, "pattern_P%d_%s.png" % (port, plane)), 900, 900)

def parity_field(port):
    F = D.GetModule("FieldsReporter")
    peak_parameters = json.load(open(os.path.join(OUT, "field_peak_parameters.json")))
    phase_deg = peak_parameters[str(port)]["phase_deg"]
    expression = "Report_Real_Ez"
    if not F.DoesNamedExpressionExists(expression):
        F.CalcStack("clear")
        F.EnterQty("E")
        F.CalcOp("ScalarZ")
        F.CalcOp("Real")
        F.AddNamedExpression(expression, "Fields")
    plane = "Report_Sampling_Plane"
    if plane not in list(E.GetObjectsInGroup("Sheets")):
        E.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-20mm", "YStart:=", "-20mm",
                           "ZStart:=", "air_h1/2", "Width:=", "40mm", "Height:=", "40mm", "WhichAxis:=", "Z"],
                          ["NAME:Attributes", "Name:=", plane, "Flags:=", "NonModel#", "Color:=", "(255 255 255)", "Transparency:=", 1.0])
    faces = [str(x) for x in E.GetFaceIDs(plane)]
    name = "Report_Ez_Port%d_3p5GHz" % port
    F.CreateFieldPlot(["NAME:" + name, "SolutionName:=", "Setup1 : Sweep_FF", "QuantityName:=", expression,
                      "PlotFolder:=", name, "UserSpecifyName:=", 1, "UserSpecifyFolder:=", 1,
                      "IntrinsicVar:=", "Freq='3.5GHz' Phase='%gdeg'" % phase_deg, "PlotGeomInfo:=", [1,"Surface","FacesList",len(faces)] + faces,
                      "FilterBoxes:=", [0], ["NAME:PlotOnSurfaceSettings", "Filled:=", False, "IsoValType:=", "Tone",
                      "SmoothShade:=", True, "AddGrid:=", False, "MapTransparency:=", True, "Transparency:=", 0,
                      "ArrowUniform:=", True, "ArrowSpacing:=", 0.1, "GridColor:=", [255,255,255]]], "Field")
    F.SetPlotFolderSettings(name, ["NAME:FieldsPlotSettings", "Realtimemode:=", True,
        ["NAME:ColorMapSettings", "ColorMapType:=", "Spectrum", "SpectrumType:=", "Rainbow",
         "UniformColor:=", [127,255,255], "RampColor:=", [255,127,127]],
        ["NAME:Scale3DSettings", "m_nLevels:=", 21, "m_autoScale:=", False,
         "minvalue:=", -4500.0, "maxvalue:=", 4500.0, "log:=", False,
         "IntrinsicMin:=", -4500.0, "IntrinsicMax:=", 4500.0]])
    E.ExportModelImageToFile(os.path.join(OUT, "field_parity_P%d.png" % port), 1242, 950,
        ["NAME:SaveImageParams", "ShowAxis:=", "True", "ShowGrid:=", "False", "ShowRuler:=", "False", "ShowRegion:=", "False",
         "Selections:=", plane, "FieldPlotSelections:=", name, "FitToSelections:=", plane,
         "FitToFieldPlotSelections:=", name, "AutoFit:=", "True", "Orientation:=", "top",
         "ShowOrientationGadget:=", False, "BackgroundType:=", "Plain", "BackgroundColor:=", [255,255,255]])

try:
    assert os.path.exists(COPY)
    if "Rpt27_Final" in list(oDesktop.GetProjectList()):
        P = oDesktop.SetActiveProject("Rpt27_Final")
    else:
        P = oDesktop.OpenProject(COPY)
    assert P.GetName() == "Rpt27_Final", "Export project must be the disposable copy."
    D = P.SetActiveDesign(DESIGN)
    E = D.SetActiveEditor("3D Modeler")
    R = D.GetModule("ReportSetup")
    S = D.GetModule("Solutions")
    assert D.GetVariableValue("stub1_l") == "6mm"
    status["available_sweeps"] = list(S.ListVariations("Setup1:Sweep1"))
    assert status["available_sweeps"], "The copied project has no saved sweep."
    oDesktop.AddMessage(P.GetName(), DESIGN, 0, "Exporting native report figures from a copy. No new solve is run.")
    visible = [n for n in list(E.GetObjectsInGroup("Solids")) + list(E.GetObjectsInGroup("Sheets")) if n != "Air_Box" and not n.startswith("Report_Sampling")]
    copper = [n for n in visible if n not in ("Substrate_Feed","Substrate_Patch","Substrate_MS") and not n.startswith("Spacer_")]
    step("geometry_top", lambda: native_geometry("geometry_top", "top", ",".join(copper), height=560))
    step("geometry_front", lambda: native_geometry("geometry_front", "front", ",".join(visible), height=430))
    step("geometry_isometric", lambda: native_geometry("geometry_isometric", "isometric", ",".join(visible), height=990))
    step("matching", lambda: xy("Report_Input_Matching", ["dB(S(1,1))","dB(S(2,2))"], "matching.png"))
    step("coupling", lambda: xy("Report_Interport_Coupling", ["dB(S(2,1))","dB(S(1,2))"], "coupling.png"))
    step("vswr", lambda: xy("Report_VSWR", ["(1+mag(S(1,1)))/(1-mag(S(1,1)))", "(1+mag(S(2,2)))/(1-mag(S(2,2)))"], "vswr.png", height=720))
    step("ablation", lambda: imported_xy("Report_Feature_Comparison", os.path.join(OUT,"feature_comparison.csv"), "feature_comparison.png", height=765))
    for port in (1,2):
        excite(port)
        for kind, expression in (("Gain","dB(PeakRealizedGain)"),("Efficiency","100*RadiationEfficiency")):
            name = "Report_%s_Port%d" % (kind,port)
            def export_port_metric():
                report(name, "Far Fields", "Rectangular Plot", "Setup1 : Sweep_FF", ["Context:=","Infinite_Sphere"],
                       ["Freq:=",["All"],"Theta:=",["0deg"],"Phi:=",["0deg"]], ["X Component:=","Freq","Y Component:=",[expression]])
                R.ExportToFile(name, os.path.join(OUT,"%s_P%d.csv" % (kind,port)))
                image(name, "%s_P%d.png" % (kind.lower(),port))
            step("%s_P%d" % (kind,port), export_port_metric)
        for plane in ("E","H"):
            step("pattern_P%d_%s" % (port,plane), lambda: pattern(port,plane))
        step("field_parity_P%d" % port, lambda: parity_field(port))
    step("gain_combined", lambda: combined_ports("Gain", "gain_both_ports.png"))
    step("efficiency_combined", lambda: combined_ports("Efficiency", "efficiency_both_ports.png"))
    excite(1)
    step("source_network_export", lambda: S.ExportNetworkData(D.GetNominalVariation(), ["Setup1:Sweep1"], 3,
         os.path.join(OUT,"current_final.s2p"), ["all"], True, 50, "S"))
    status["report_names"] = list(R.GetAllReportNames())
    P.Save()
    status["finished"] = True
except:
    status["errors"]["fatal"] = traceback.format_exc()
finally:
    save_status()
    if previous_name:
        try:
            previous = oDesktop.SetActiveProject(previous_name)
            if previous_design:
                previous.SetActiveDesign(previous_design)
        except:
            pass
    oDesktop.AddMessage("", "", 0, "Native report-image export finished. See Reports/BECE305L/_work/ansys_images_20261027/export_status.json.")
