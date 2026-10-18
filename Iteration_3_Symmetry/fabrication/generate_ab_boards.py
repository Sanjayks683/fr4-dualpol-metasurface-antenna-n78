r"""
Fabrication files for the Iteration 3 side-by-side (A/B) test: the two boards that differ from the main design.
Location: C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\fabrication\generate_ab_boards.py
Run:      py -3.11 Iteration_3_Symmetry\fabrication\generate_ab_boards.py
Output:   Iteration_3_Symmetry\fabrication\<Board>\ and <Board>_gerbers.zip, ab_geometry.json

  FeedBoard_Dummy   the main feed board plus a bottom-layer ground strip and stitching vias for the dummy coax: the
                    exact mirror image (x -> -x) of port 1's coax strip and vias, as in Build_Symmetry.py
                    (create_dummy_coax). With the dummy coax left off, it is the main feed board with one extra
                    grounded strip.
  PatchBoard_Offset the main patch board with the printed patch shifted by patch_dx = -0.45 mm (candidate_design.py);
                    board outline and holes unchanged, exactly as the HFSS model (only the patch copper moves).

The main design's own boards are unchanged and stay in ..\..\Fabrication\. A full A/B set is: FeedBoard_Dummy,
the main PatchBoard, PatchBoard_Offset and the main MetasurfaceBoard (plus the main FeedBoard for a pure baseline).
Everything else (stack-up, holes, chamfer key, layer conventions) comes from the main generator, imported unchanged.
"""
import importlib.util
import json
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ANSOFT = os.path.dirname(os.path.dirname(HERE))
spec = importlib.util.spec_from_file_location("fabgen", os.path.join(ANSOFT, "Fabrication", "generate_fabrication_files.py"))
fg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fg)          # defines functions and reads ..\fr4_design_values.py; writes nothing

# candidate values, read from the experiment's own files (not hard-coded)
ns = {}
exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "sym_design_values.py")).read().replace("execfile", "#"), ns)
exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "candidate_design.py")).read(), ns)
# These control boards reproduce the pre-retune ablation, not the 6 mm production feed.
ns["DESIGN_VARS"] = [(k, "5.5mm" if k == "stub1_l" else v) for k, v in ns["DESIGN_VARS"]]
CV = {k: float(v[:-2]) for k, v in ns["DESIGN_VARS"] + ns["HARDWARE_VARS"] if v.endswith("mm")}
assert ns["DUMMY_COAX"] and ns["P1_ROUTE"] == "side"
for k in ("w_feed", "ms_len1", "stub1_l", "coax_gap", "via_d", "via_pitch", "patch_l", "patch_w", "gnd_size"):
    assert abs(CV[k] - fg.V[k]) < 1e-12, "experiment and main design differ in %s" % k
PATCH_DX = CV["patch_dx"]           # -0.45 mm


def feed_board_dummy():
    layers, npth, pth, geom = fg.feed_board()
    top, bot, bsilk = layers["GTL"], layers["GBL"], layers["GBO"]
    e = fg.HALF - fg.EDGE_CLEAR
    s = fg.COAX_STRIP_W / 2
    x0 = fg.V["ms_len1"] + fg.V["coax_gap"]                 # mirror of port 1's strip end at -(ms_len1 + coax_gap)
    strip = fg.rect(x0, e, fg.SLOT1_Y - s, fg.SLOT1_Y + s)
    bot.region(strip)
    vias = []
    x = fg.V["ms_len1"] + fg.V["coax_gap"] + fg.V["via_d"]  # as create_dummy_coax(): mirror of port 1's via positions
    while x < fg.HALF - 1.0:
        vias.append((round(x, 6), fg.SLOT1_Y))
        x += fg.V["via_pitch"]
    for vx, vy in vias:
        bot.flash_circle(vx, vy, fg.VIA_PAD)
        top.flash_circle(vx, vy, fg.VIA_PAD)
    bsilk.text(fg.text_polygons("DUMMY COAX", 22.0, fg.SLOT1_Y - 4.0, 1.4, mirror=True))
    bsilk.text(fg.text_polygons("A/B FEED - DUMMY STRIP", -14.0, -30.0, 1.2, mirror=True))
    geom = dict(geom, dummy_strip=strip, dummy_vias=vias)
    return layers, npth, pth + [(fg.VIA_DRILL, vx, vy) for vx, vy in vias], geom


def patch_board_offset():
    top, bot = fg.Gerber("Copper,L1,Top"), fg.Gerber("Copper,L2,Bot")
    patch = fg.rect(PATCH_DX - fg.V["patch_l"] / 2, PATCH_DX + fg.V["patch_l"] / 2, -fg.V["patch_w"] / 2, fg.V["patch_w"] / 2)
    bot.region(patch)
    tsilk = fg.Gerber("Legend,Top")
    tsilk.text(fg.text_polygons("PATCH BOARD B - TOP", 0.0, -27.0, 1.6))
    tsilk.text(fg.text_polygons("PATCH OFFSET %.2f MM IN X" % PATCH_DX, 0.0, -30.0, 1.2))
    return {"GTL": top, "GBL": bot, "GTO": tsilk, "GBO": fg.Gerber("Legend,Bot")}, fg.HOLES, [], {"patch": patch, "patch_dx": PATCH_DX}


BOARDS = [("FeedBoard_Dummy", feed_board_dummy), ("PatchBoard_Offset", patch_board_offset)]


def main():
    summary = {"generated": fg.TODAY, "units": "mm", "boards": {}}
    for name, fn in BOARDS:
        layers, npth, pth, geom = fn()
        d = os.path.join(HERE, name)
        os.makedirs(d, exist_ok=True)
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
        zpath = os.path.join(HERE, name + "_gerbers.zip")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for p in files:
                z.write(p, os.path.basename(p))
        summary["boards"][name] = {"files": [os.path.basename(p) for p in files], "geometry": geom, "pth_vias": pth}
        print("%-18s %d files -> %s" % (name, len(files), os.path.relpath(zpath, ANSOFT)))
    with open(os.path.join(HERE, "ab_geometry.json"), "w") as fh:
        json.dump(summary, fh, indent=1)


if __name__ == "__main__":
    main()
