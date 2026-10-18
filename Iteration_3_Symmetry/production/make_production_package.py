r"""
Production package of the final design (passive mirror cable + offset patch): Gerber X2 + Excellon for all three
boards, generated from the experiment's values files with the main board generator (imported, unchanged).
Location: C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\production\make_production_package.py
Run:      py -3.11 Iteration_3_Symmetry\production\make_production_package.py
Output:   production\<Board>\, production\<Board>_gerbers.zip, production\fab_geometry.json

  FeedBoard         ground plane with the two slots (top); feed lines, launch pads, the port-1 and port-2 coax ground
                    strips with stitching vias, and the mirror strip + vias for the passive dummy cable (bottom);
                    port 1's open stub is 6.0 mm (main design 5.5 mm), the 18 Oct 2026 retune
  PatchBoard        patch on the underside, shifted patch_dx = -0.45 mm in x relative to the board and its holes
  MetasurfaceBoard  3x3 cells on the underside (identical to the main design's)
"""
import glob
import importlib.util
import json
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ANSOFT = os.path.dirname(os.path.dirname(HERE))
spec = importlib.util.spec_from_file_location("fabgen", os.path.join(ANSOFT, "Fabrication", "generate_fabrication_files.py"))
fg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fg)

ns = {}
exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "sym_design_values.py")).read().replace("execfile", "#"), ns)
exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "candidate_design.py")).read(), ns)
CV = {k: float(v[:-2]) for k, v in ns["DESIGN_VARS"] + ns["HARDWARE_VARS"] if v.endswith("mm")}
assert ns["DUMMY_COAX"] and ns["P1_ROUTE"] == "side" and ns["FEED_MODEL"] == "coax"
FINAL_ONLY = ("patch_dx", "stub1_l")      # the only values where the final design differs from the main boards
for k, v in fg.V.items():
    if k not in FINAL_ONLY:
        assert abs(CV.get(k, v) - v) < 1e-12, "final design differs from the board generator's values in %s" % k
PATCH_DX = CV["patch_dx"]
fg.V["stub1_l"] = CV["stub1_l"]            # in memory only: the main generator and its files are not changed


def feed_board():
    layers, npth, pth, geom = fg.feed_board()
    top, bot = layers["GTL"], layers["GBL"]
    e, s = fg.HALF - fg.EDGE_CLEAR, fg.COAX_STRIP_W / 2
    x0 = fg.V["ms_len1"] + fg.V["coax_gap"]
    strip = fg.rect(x0, e, fg.SLOT1_Y - s, fg.SLOT1_Y + s)
    bot.region(strip)
    vias, x = [], x0 + fg.V["via_d"]
    while x < fg.HALF - 1.0:
        vias.append((round(x, 6), fg.SLOT1_Y))
        x += fg.V["via_pitch"]
    for vx, vy in vias:
        bot.flash_circle(vx, vy, fg.VIA_PAD)
        top.flash_circle(vx, vy, fg.VIA_PAD)
    layers["GBO"].text(fg.text_polygons("MIRROR CABLE", 22.0, fg.SLOT1_Y - 4.0, 1.4, mirror=True))
    return layers, npth, pth + [(fg.VIA_DRILL, vx, vy) for vx, vy in vias], dict(geom, mirror_strip=strip, mirror_vias=vias)


def patch_board():
    top, bot = fg.Gerber("Copper,L1,Top"), fg.Gerber("Copper,L2,Bot")
    patch = fg.rect(PATCH_DX - fg.V["patch_l"] / 2, PATCH_DX + fg.V["patch_l"] / 2, -fg.V["patch_w"] / 2, fg.V["patch_w"] / 2)
    bot.region(patch)
    tsilk = fg.Gerber("Legend,Top")
    tsilk.text(fg.text_polygons("PATCH BOARD - TOP", 0.0, -27.0, 1.6))
    tsilk.text(fg.text_polygons("COPPER SIDE FACES DOWN", 0.0, -30.0, 1.2))
    return {"GTL": top, "GBL": bot, "GTO": tsilk, "GBO": fg.Gerber("Legend,Bot")}, fg.HOLES, [], {"patch": patch, "patch_dx": PATCH_DX}


BOARDS = [("FeedBoard", feed_board), ("PatchBoard", patch_board), ("MetasurfaceBoard", fg.metasurface_board)]


def clean_labels(path):
    s = open(path).read()
    s = s.replace("Iteration 1 FR4 dual-polarized patch antenna (n78)", "FR4 dual-polarized patch antenna (n78)")
    s = s.replace("Iteration 1 FR4 antenna", "FR4 dual-polarized antenna (n78)")
    with open(path, "w", newline="\n") as fh:
        fh.write(s)


def main():
    summary = {"generated": fg.TODAY, "units": "mm", "board": {"outline": fg.board_outline(), "thickness": fg.V["sub1_h"],
               "holes_npth": fg.HOLES, "chamfer_corner": "+x+y", "edge_clear": fg.EDGE_CLEAR}, "boards": {}}
    for name, fn in BOARDS:
        layers, npth, pth, geom = fn()
        d = os.path.join(HERE, name)
        os.makedirs(d, exist_ok=True)
        for old in glob.glob(os.path.join(d, "*")):
            os.remove(old)
        files = []
        layers["GTS"] = fg.mask_open("Soldermask,Top")
        layers["GBS"] = fg.mask_open("Soldermask,Bot")
        layers["GKO"] = fg.outline_gerber()
        for ext, g in layers.items():
            p = os.path.join(d, name + "." + ext)
            g.write(p)
            files.append(p)
        p = os.path.join(d, name + "-NPTH.DRL")
        fg.excellon(p, npth, plated=False)
        files.append(p)
        if pth:
            p = os.path.join(d, name + "-PTH.DRL")
            fg.excellon(p, pth, plated=True)
            files.append(p)
        for p in files:
            clean_labels(p)
        zpath = os.path.join(HERE, name + "_gerbers.zip")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for p in files:
                z.write(p, os.path.basename(p))
        summary["boards"][name] = {"files": [os.path.basename(p) for p in files], "geometry": geom, "pth_vias": pth}
        print("%-17s %d files -> %s" % (name, len(files), os.path.relpath(zpath, ANSOFT)))
    with open(os.path.join(HERE, "fab_geometry.json"), "w") as fh:
        json.dump(summary, fh, indent=1)


if __name__ == "__main__":
    main()
