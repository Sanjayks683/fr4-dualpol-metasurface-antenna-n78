# -*- coding: utf-8 -*-
# Layer-by-layer images of the final antenna for the course report.
# Works ONLY on Layer_Images.aedt, a copy of _sym_work/Sym_p9_final.aedt in this folder; the copy is closed without
# saving after every view, so even the copy stays as it was. For each view the objects outside that layer are deleted,
# parts are coloured by function, and an orthographic image is exported. objects.json records every object's
# material, vertices and face centres so labels can be placed on the images afterwards.
import os
import json
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

OUT =r"C:\Users\Slegion\AppData\Local\Temp\claude\C--Users-Slegion-Documents-Ansoft\550a5281-3b5a-4899-848d-3c2f7f98b55d\scratchpad\hfss_layers"
COPY = os.path.join(OUT, "Layer_Images.aedt")
PNAME = "Layer_Images"
DNAME = "DualPol_Patch_3p5GHz_FR4"
W, H = 2400, 1600
log = {"objects": {}, "groups": {}, "boundaries": {}, "excitations": [], "views": {}, "errors": []}


def err(where, e):
    log["errors"].append("%s: %s" % (where, e))


def open_copy():
    if PNAME in list(oDesktop.GetProjectList()):
        oDesktop.CloseProject(PNAME)
    proj = oDesktop.OpenProject(COPY)
    names = list(proj.GetTopDesignList())
    des = proj.SetActiveDesign(DNAME if DNAME in names else names[0])
    return proj, des, des.SetActiveEditor("3D Modeler")


def all_objects(ed):
    objs = []
    for g in ("Solids", "Sheets", "Lines"):
        try:
            members = list(ed.GetObjectsInGroup(g))
        except Exception as e:
            members = []
            err("group " + g, e)
        log["groups"][g] = members
        objs += members
    return objs


def colour(ed, names, rgb, transp=0.0):
    if not names:
        return
    try:
        ed.ChangeProperty(["NAME:AllTabs", ["NAME:Geometry3DAttributeTab", ["NAME:PropServers"] + names,
                          ["NAME:ChangedProps", ["NAME:Color", "R:=", rgb[0], "G:=", rgb[1], "B:=", rgb[2]],
                           ["NAME:Transparent", "Value:=", transp]]]])
    except Exception as e:
        err("colour " + ",".join(names[:3]), e)


def kind(n):
    """Functional category of an object, used for colours and layer selection."""
    if n.startswith("Substrate"):
        return "fr4"
    if n == "Air_Box":
        return "air"
    if "PTFE" in n:
        return "ptfe"
    if "Pin" in n or "Riser" in n:
        return "pin"
    if "Via" in n:
        return "via"
    if "Coax_Shield" in n or n.startswith("Dummy_Coax"):
        return "shield"
    if n.startswith("Spacer"):
        if "Screw" in n or "Head" in n:
            return "screw"
        if "Nut" in n:
            return "nut"
        return "spacer"
    return "copper"


COLOURS = {"fr4": ((40, 150, 80), 0.0), "copper": ((210, 125, 45), 0.0), "pin": ((230, 190, 40), 0.0),
           "via": ((120, 60, 160), 0.0), "shield": ((150, 155, 165), 0.0), "ptfe": ((245, 245, 245), 0.0),
           "spacer": ((235, 230, 200), 0.0), "screw": ((90, 90, 95), 0.0), "nut": ((55, 55, 60), 0.0),
           "air": ((120, 180, 240), 0.85)}


def export(ed, key, keep, orient, transp=None):
    """Delete everything not in keep, colour, export one orthographic image."""
    objs = all_objects(ed)
    kept = [o for o in objs if keep(o)]
    drop = [o for o in objs if not keep(o)]
    if drop:
        try:
            ed.Delete(["NAME:Selections", "Selections:=", ",".join(drop)])
        except Exception as e:
            err("delete " + key, e)
    by_kind = {}
    for o in kept:
        by_kind.setdefault(kind(o), []).append(o)
    for k, names in by_kind.items():
        rgb, t = COLOURS[k]
        if transp and k in transp:
            t = transp[k]
        colour(ed, names, rgb, t)
    done = []
    # No FitAll: it fits to the GUI window's aspect and crops the export. The zoom saved in the project frames the
    # whole model including the air box, so every layer fits with a margin; white space is trimmed afterwards.
    sizes = [("hi", (4000, 4000), False)]
    if key in CLOSE_UPS:   # small parts: also fitted versions, in two aspects; the uncropped one is used
        sizes += [("fit_sq", (3000, 3000), True), ("fit_wide", (4000, 2000), True)]
    for tag, (w, h), fit in sizes:
        path = os.path.join(OUT, "%s_%s.png" % (key, tag))
        if fit:
            try:
                ed.FitAll()
            except Exception as e:
                err("fit " + key, e)
        try:
            ed.ExportModelImageToFile(path, w, h, ["NAME:SaveImageParams", "ShowAxis:=", "False", "ShowGrid:=", "False",
                                                   "ShowRuler:=", "False", "ShowRegion:=", "False",
                                                   "Selections:=", "", "FieldPlotSelections:=", "",
                                                   "Orientation:=", orient])
            done.append(path)
        except Exception as e:
            err("export %s %s" % (key, tag), e)
    log["views"][key] = {"orientation": orient, "kept": kept, "files": done}


def pts(ed, n):
    p = []
    try:
        for v in ed.GetVertexIDsFromObject(n):
            p.append([float(c) for c in ed.GetVertexPosition(int(v))])
    except Exception as e:
        err("vertices " + n, e)
    c = []
    try:
        for f in ed.GetFaceIDs(n):
            c.append([float(x) for x in ed.GetFaceCenter(int(f))])
    except Exception as e:
        err("faces " + n, e)
    return p, c


# ---- 1. inventory of the copy (objects, materials, geometry, boundaries) ----
proj, des, ed = open_copy()
for n in all_objects(ed):
    try:
        mat = ed.GetPropertyValue("Geometry3DAttributeTab", n, "Material")
    except Exception:
        mat = ""
    v, f = pts(ed, n)
    log["objects"][n] = {"material": mat, "vertices": v, "face_centres": f}
try:
    bnd = des.GetModule("BoundarySetup")
    for b in bnd.GetBoundaries():
        try:
            log["boundaries"][b] = list(bnd.GetBoundaryAssignment(b))
        except Exception as e:
            log["boundaries"][b] = []
            err("assignment " + b, e)
    log["excitations"] = list(bnd.GetExcitations())
except Exception as e:
    err("boundaries", e)
oDesktop.CloseProject(PNAME)

# ---- 2. one image per view, each from a fresh copy ----
NO_AIR = lambda o: o != "Air_Box"
FEED_BOTTOM = lambda o: (o == "Substrate_Feed" or o.startswith("FeedLine") or o.startswith("Port1_") or
                         o.startswith("Port2_") or o.startswith("Dummy") or o.endswith("_Strip"))
CLOSE_UPS = ("v7_spacer_stack", "v8_port1_transition")
STACK1 = ("Spacer_1", "Spacer_1_Upper", "Spacer_1_Screw", "Spacer_1_Head", "Spacer_1_Nut")
VIEWS = [
    ("v0_assembly_iso", NO_AIR, "isometric", {"fr4": 0.6}),
    ("v1_assembly_front", NO_AIR, "front", {"fr4": 0.3}),
    ("v2_assembly_right", NO_AIR, "right", {"fr4": 0.3}),
    ("v3_feed_underside", FEED_BOTTOM, "top", {"fr4": 0.6}),
    ("v4_ground_plane", lambda o: o in ("Ground_Plane", "Substrate_Feed"), "top", None),
    ("v5_patch_layer", lambda o: o in ("Radiating_Patch", "Substrate_Patch"), "top", {"fr4": 0.5}),
    ("v6_metasurface", lambda o: o == "Substrate_MS" or o.startswith("MS_Cell"), "top", {"fr4": 0.5}),
    ("v7_spacer_stack", lambda o: o in STACK1, "front", None),
    ("v8_port1_transition", lambda o: o.startswith("Port1_") or o == "FeedLine_Port1", "isometric",
     {"shield": 0.55, "ptfe": 0.4}),
    ("v9_simulation_box", lambda o: True, "isometric", {"fr4": 0.6, "air": 0.8}),
]
for key, keep, orient, transp in VIEWS:
    try:
        proj, des, ed = open_copy()
        export(ed, key, keep, orient, transp)
    except Exception as e:
        err("view " + key, e)
    finally:
        try:
            oDesktop.CloseProject(PNAME)
        except Exception:
            pass

with open(os.path.join(OUT, "objects.json"), "w") as fh:
    json.dump(log, fh, indent=1)
with open(os.path.join(OUT, "DONE.txt"), "w") as fh:
    fh.write("views: %d, errors: %d\n" % (len(log["views"]), len(log["errors"])))
