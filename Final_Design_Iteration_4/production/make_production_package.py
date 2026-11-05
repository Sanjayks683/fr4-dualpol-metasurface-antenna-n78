r"""
Production package of the Iteration 4 design (response to the review: S11 and S22 dips below -20 dB): Gerber X2 +
Excellon for all three boards and the bill of materials, generated from the solved project's values (i4_design.py)
with the main board generator (..\..\Fabrication\generate_fabrication_files.py, imported, unchanged).
Location: C:\Users\Slegion\Documents\Ansoft\Final_Design_Iteration_4\production\make_production_package.py
Run:      py -3.11 Final_Design_Iteration_4\production\make_production_package.py
Output:   production\<Board>\, production\<Board>_gerbers.zip, production\fab_geometry.json,
          production\bill_of_materials.csv

  FeedBoard         ground plane with the two slots (top, as released); bottom: port 1 = 0.57 x 5.5 mm narrow section
                    at the coax junction, then the 50-ohm line across slot 1 to a 9.5 mm open stub; port 2 = 3.25 mm
                    line, 3.25 mm stub, 2.53 mm launch pad; the coax ground strips with their stitching vias at the
                    new junctions, and the mirror strip + vias for the passive mirror cable
  PatchBoard        patch on the underside, shifted patch_dx = -0.85 mm in x relative to the board and its holes
  MetasurfaceBoard  the released board, copied byte for byte (only the spacer above the patch board changes)
The bottom copper is drawn from the same rectangles the validated HFSS model was built from (Build_I4.py); the main
generator draws port 1 as one full-width line, so its bottom layer is not used. verify_production.py checks every
layer against the solved project file itself.
"""
import glob
import importlib.util
import json
import os
import shutil
import zipfile

import i4_design as d

HERE = d.HERE
ANSOFT = d.ANSOFT
spec = importlib.util.spec_from_file_location("fabgen", os.path.join(ANSOFT, "Fabrication", "generate_fabrication_files.py"))
fg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fg)

V, Y1 = d.V, d.SLOT1_Y
FEED = ("ms_len1", "ms_len2", "stub1_l", "stub2_l", "pad1_w", "pad2_w")    # feed-board values changed for Iteration 4
for k, v in fg.V.items():
    if k not in FEED + ("patch_dx", "air_gap"):
        assert abs(V[k] - v) < 1e-12, "Iteration 4 differs from the board generator's values in %s" % k
assert Y1 == fg.SLOT1_Y
fg.V.update({k: V[k] for k in FEED})      # in memory only: the main generator and its files are not changed
LABEL = "ITERATION 4 (-20 dB MATCH)"


def feed_board():
    layers, npth, pth, geom = fg.feed_board()          # top copper, port-2 feed, coax strips and vias at the new junctions
    w, x_j = V["w_feed"], -V["ms_len1"]
    x_s = x_j + V["sec1_x0"] + V["sec1_l"]
    line1 = fg.rect(x_s, V["stub1_l"], Y1 - w / 2, Y1 + w / 2)                      # FeedLine_Port1
    section = fg.rect(x_j + V["sec1_x0"], x_s, Y1 - V["sec1_w"] / 2, Y1 + V["sec1_w"] / 2)   # P1_Section
    e, s = fg.HALF - fg.EDGE_CLEAR, fg.COAX_STRIP_W / 2
    x0 = V["ms_len1"] + V["coax_gap"]
    mirror = fg.rect(x0, e, Y1 - s, Y1 + s)
    vias, x = [], x0 + V["via_d"]
    while x < fg.HALF - 1.0:
        vias.append((round(x, 6), Y1))
        x += V["via_pitch"]
    bot = fg.Gerber("Copper,L2,Bot")
    for r in [line1, section, geom["feed2"]] + geom["launch_pads"] + geom["coax_ground_strips"] + [mirror]:
        bot.region(r)
    for vx, vy in geom["vias"] + vias:
        bot.flash_circle(vx, vy, fg.VIA_PAD)
    for vx, vy in vias:
        layers["GTL"].flash_circle(vx, vy, fg.VIA_PAD)
    layers["GBL"] = bot
    layers["GBO"].text(fg.text_polygons("MIRROR CABLE", 22.0, Y1 - 4.0, 1.4, mirror=True))
    layers["GBO"].text(fg.text_polygons(LABEL, 14.0, -32.6, 1.2, mirror=True))
    geom = dict(geom, feed1=line1, p1_section=section, mirror_strip=mirror, mirror_vias=vias)
    return layers, npth, pth + [(fg.VIA_DRILL, vx, vy) for vx, vy in vias], geom


def patch_board():
    top, bot = fg.Gerber("Copper,L1,Top"), fg.Gerber("Copper,L2,Bot")
    dx = V["patch_dx"]
    patch = fg.rect(dx - V["patch_l"] / 2, dx + V["patch_l"] / 2, -V["patch_w"] / 2, V["patch_w"] / 2)
    bot.region(patch)
    tsilk = fg.Gerber("Legend,Top")
    tsilk.text(fg.text_polygons("PATCH BOARD - TOP", 0.0, -27.0, 1.6))
    tsilk.text(fg.text_polygons("COPPER SIDE FACES DOWN", 0.0, -30.0, 1.2))
    tsilk.text(fg.text_polygons("ITERATION 4 - PATCH OFFSET %.2f MM" % dx, 0.0, -32.6, 1.0))
    return {"GTL": top, "GBL": bot, "GTO": tsilk, "GBO": fg.Gerber("Legend,Bot")}, fg.HOLES, [], {"patch": patch, "patch_dx": dx}


def clean_labels(path):
    s = open(path).read()
    s = s.replace("Iteration 1 FR4 dual-polarized patch antenna (n78)", "FR4 dual-polarized patch antenna (n78), Iteration 4")
    s = s.replace("Iteration 1 FR4 antenna", "FR4 dual-polarized antenna (n78), Iteration 4")
    with open(path, "w", newline="\n") as fh:
        fh.write(s)


def write_board(name, fn):
    layers, npth, pth, geom = fn()
    out = os.path.join(HERE, name)
    os.makedirs(out, exist_ok=True)
    for old in glob.glob(os.path.join(out, "*")):
        os.remove(old)
    layers["GTS"] = fg.mask_open("Soldermask,Top")
    layers["GBS"] = fg.mask_open("Soldermask,Bot")
    layers["GKO"] = fg.outline_gerber()
    files = []
    for ext, g in layers.items():
        p = os.path.join(out, name + "." + ext)
        g.write(p)
        files.append(p)
    p = os.path.join(out, name + "-NPTH.DRL")
    fg.excellon(p, npth, plated=False)
    files.append(p)
    if pth:
        p = os.path.join(out, name + "-PTH.DRL")
        fg.excellon(p, pth, plated=True)
        files.append(p)
    for p in files:
        clean_labels(p)
    return files, {"geometry": geom, "pth_vias": pth}


def copy_released(name):
    """The released board's files unchanged (byte for byte)."""
    out = os.path.join(HERE, name)
    os.makedirs(out, exist_ok=True)
    for old in glob.glob(os.path.join(out, "*")):
        os.remove(old)
    files = []
    for src in sorted(glob.glob(os.path.join(d.RELEASED, name, "*"))):
        files.append(shutil.copyfile(src, os.path.join(out, os.path.basename(src))))
    return files, {"copied_from": os.path.relpath(os.path.join(d.RELEASED, name), ANSOFT)}


BOM = [
    ("Feed board PCB (FeedBoard_gerbers.zip): FR4 0.8 mm +/- 0.05 mm, 2 layers, 1 oz copper, 70 x 70 mm", 1, 5,
     "Ask for the tighter thickness (the standard +/- 10 %% allows 0.72 mm, where port 1 reaches -9.96 dB at 3.3 GHz), "
     "or measure the delivered boards. Port 1 starts with a %.2f mm wide, %.1f mm long section: keep the fab's etch "
     "compensation on" % (V["sec1_w"], V["sec1_l"])),
    ("Patch board PCB (PatchBoard_gerbers.zip): FR4 0.8 mm, 2 layers (top copper empty), 1 oz, 70 x 70 mm", 1, 5,
     "Patch printed %.2f mm off-centre toward -x by design; silkscreen 'ITERATION 4'" % abs(V["patch_dx"])),
    ("Metasurface board PCB (MetasurfaceBoard_gerbers.zip): FR4 0.8 mm, 2 layers (top copper empty), 1 oz, 70 x 70 mm", 1, 5,
     "Identical to the released metasurface board; released boards can be used"),
    ("Semi-rigid (or hand-formable) coax cable assembly, 0.086 in (RG-405 / UT-085 type: 2.2 mm OD, PTFE, 50 Ohm), SMA "
     "connector on one end, other end cut square, at least 100 mm long", 2, 6,
     "The shield lies on the 3.0 mm ground strip on the underside of the feed board; a jack (female) SMA end lets lab "
     "cables connect directly"),
    ("Mirror cable: solid copper rod, 2.2 mm diameter, cut to %.1f mm" % d.ROD_L, 1, 3,
     "Soldered along the 'MIRROR CABLE' strip from %.1f mm off centre, %.0f mm overhanging the board edge; carries no "
     "signal. A 0.086 in semi-rigid offcut works only with both ends soldered shut (an open-ended piece resonates near "
     "3 GHz)" % (V["ms_len1"] + V["coax_gap"], V["coax_ext"])),
    ("Nylon 6/6 spacer, unthreaded, M3 clearance bore, hex 5-5.5 mm across flats or round <= 6 mm OD, %.1f mm long"
     % V["air_h1"], 4, 12, "Ground-to-patch gap: %.1f +/- 0.1 mm target. Check the assembled gap with calipers" % V["air_h1"]),
    ("Nylon 6/6 spacer, unthreaded, M3 clearance bore, %.2f mm long (or a 4.5 mm spacer + 0.25 mm nylon/PTFE washer)"
     % V["air_gap"], 4, 12, "Patch-to-metasurface gap: %.2f +/- 0.1 mm target (released design: 4.5 mm)" % V["air_gap"]),
    ("Nylon M3 x 14 mm screw (pan or hex head)", 4, 10, "Never metal"),
    ("Nylon M3 hex nut", 4, 10, "Never metal"),
    ("Nylon or PTFE M3 shim washers, 0.1 mm, 0.2 mm and 0.25 mm thick", 0, "10 of each", "For the %.2f mm gap, levelling "
     "the stack and retuning after measurement" % V["air_gap"]),
    ("50 Ohm SMA termination (gender to suit the cable assemblies)", 1, 1, "Terminates the port not being measured"),
    ("RF absorber foam sheet or tubes rated for 3-4 GHz, about 30 x 30 cm", 0, 1,
     "Measurement only: wrap the first 10-15 cm of each test cable (README, Measurement)"),
    ("Scalpel and magnifier (post-fabrication port-1 stub trim, only if needed)", 0, 1,
     "README, 'If port 1 misses n78': trim the open stub end in 0.25 mm steps"),
]


def write_bom():
    import csv
    with open(os.path.join(HERE, "bill_of_materials.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["item", "description", "qty_per_antenna", "suggested_order_qty", "notes"])
        for i, row in enumerate(BOM, 1):
            w.writerow([i] + list(row))


def main():
    summary = {"generated": fg.TODAY, "units": "mm", "source_project": os.path.relpath(d.PROJECT, ANSOFT),
               "board": {"outline": fg.board_outline(), "thickness": V["sub1_h"], "holes_npth": fg.HOLES,
                         "chamfer_corner": "+x+y", "edge_clear": fg.EDGE_CLEAR},
               "stack": {"air_h1": V["air_h1"], "air_gap": V["air_gap"], "height": round(d.STACK_H, 3),
                         "mirror_rod_length": d.ROD_L}, "boards": {}}
    for name, make in (("FeedBoard", lambda: write_board("FeedBoard", feed_board)),
                       ("PatchBoard", lambda: write_board("PatchBoard", patch_board)),
                       ("MetasurfaceBoard", lambda: copy_released("MetasurfaceBoard"))):
        files, info = make()
        zpath = os.path.join(HERE, name + "_gerbers.zip")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for p in files:
                z.write(p, os.path.basename(p))
        summary["boards"][name] = dict(info, files=[os.path.basename(p) for p in files])
        print("%-17s %d files -> %s" % (name, len(files), os.path.relpath(zpath, ANSOFT)))
    with open(os.path.join(HERE, "fab_geometry.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
    write_bom()
    print("bill_of_materials.csv: %d items" % len(BOM))


if __name__ == "__main__":
    main()
