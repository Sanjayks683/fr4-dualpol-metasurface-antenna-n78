"""Renormalise both wave ports of the open Sym_i4_final_dx085 session to 50 ohm (post-processing only), so the HFSS
reports show the same S-parameters as the 50-ohm Touchstone export used for the figures and the report tables.
Only the port property page is changed ('Renorm All Modes' on, then the renormalisation impedance to 50 ohm); the
port geometry and integration lines are not re-sent. Afterwards the n78 extremes of the two reports from
add_separate_reports.py are printed for checking.
Usage:  py -3.11 renorm_ports_50.py
"""
import csv
import os

from ansys.aedt.core import Hfss

PROJECT, DESIGN = "Sym_i4_final_dx085", "DualPol_Patch_3p5GHz_FR4"
hfss = Hfss(project=PROJECT, design=DESIGN, version="2025.2", new_desktop=False, port=50051, student_version=True)
d = hfss.odesign


def set_prop(port, name, value):
    d.ChangeProperty(["NAME:AllTabs", ["NAME:HfssTab", ["NAME:PropServers", "BoundarySetup:" + port],
                                       ["NAME:ChangedProps", ["NAME:" + name, "Value:=", value]]]])


for port in ("Port1", "Port2"):
    set_prop(port, "Renorm All Modes", True)
    names = list(d.GetProperties("HfssTab", "BoundarySetup:" + port))
    imp = [n for n in names if "renorm" in n.lower() and "all modes" not in n.lower()]
    for n in imp:
        if "imp" in n.lower() and "type" not in n.lower():
            set_prop(port, n, "50ohm")
    print(port, [(n, d.GetPropertyValue("HfssTab", "BoundarySetup:" + port, n)) for n in names if "enorm" in n or "mped" in n])
hfss.save_project()

oReport = hfss.oreportsetup
for name in ("Reflection_S11_S22", "Isolation_S12"):
    path = os.path.join(os.environ["TEMP"], name + "_renorm.csv")
    oReport.ExportToFile(name, path)
    r = list(csv.reader(open(path)))
    rows = [[float(x) for x in l] for l in r[1:] if 3.3 - 1e-9 <= float(l[0]) <= 3.8 + 1e-9]
    for j in range(1, len(r[0])):
        v = [x[j] for x in rows]
        lo, hi = min(v), max(v)
        print("%-20s %-12s min %7.2f dB at %.3f GHz | max %7.2f dB at %.3f GHz"
              % (name, r[0][j].split()[0], lo, rows[v.index(lo)][0], hi, rows[v.index(hi)][0]))
hfss.release_desktop(close_projects=False, close_desktop=False)
