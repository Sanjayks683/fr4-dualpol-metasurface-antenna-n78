"""Attach to the HFSS window that already has Sym_i4_final_dx085 open (gRPC port 50051) and add two reports to it:
  Reflection_S11_S22   dB(S(1,1)) and dB(S(2,2)), with the minimum over n78 shown in the legend
  Isolation_S12        dB(S(1,2)), with the maximum (worst isolation) over n78 shown in the legend
Uses the existing solution (Setup1 : Sweep1), so nothing is re-solved; HFSS stays open afterwards.
Usage:  py -3.11 add_separate_reports.py
"""
from ansys.aedt.core import Desktop

PROJECT, DESIGN = "Sym_i4_final_dx085", "DualPol_Patch_3p5GHz_FR4"
N78 = ["Specified", "3.3GHz", "3.8GHz"]
REPORTS = [("Reflection_S11_S22", ["dB(S(1,1))", "dB(S(2,2))"], "min"),
           ("Isolation_S12", ["dB(S(1,2))"], "max")]

desk = Desktop(version="2025.2", non_graphical=False, new_desktop=False, port=50051, student_version=True)
oDesktop = desk.odesktop
oProject = oDesktop.SetActiveProject(PROJECT)
oDesign = oProject.SetActiveDesign(DESIGN)
oReport = oDesign.GetModule("ReportSetup")
existing = list(oReport.GetAllReportNames())
for name, traces, stat in REPORTS:
    if name in existing:
        oReport.DeleteReports([name])
    oReport.CreateReport(name, "Modal Solution Data", "Rectangular Plot", "Setup1 : Sweep1",
                         ["Domain:=", "Sweep"], ["Freq:=", ["All"]],
                         ["X Component:=", "Freq", "Y Component:=", traces])
    oReport.AddTraceCharacteristics(name, stat, [], N78)
    print("added", name)
oProject.Save()
for name, _, _ in REPORTS:
    oReport.ExportToFile(name, r"C:\Users\Slegion\AppData\Local\Temp\%s_check.csv" % name)
desk.release_desktop(close_projects=False, close_on_exit=False)
