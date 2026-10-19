r"""
Optional control feed board for measuring, on hardware, what the mirror cable and the patch offset do at the released
6.0 mm port-1 stub. It is the main design's feed board with the released 6.0 mm stub and NO mirror strip or vias.
Location: C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\production\make_control_board.py
Run:      py -3.11 Iteration_3_Symmetry\production\make_control_board.py
Output:   production\controls\FeedBoard_Control\ and production\controls\FeedBoard_Control_gerbers.zip
The production boards themselves are not regenerated or changed by this script.

Matched four-way experiment at the released geometry (simulated in ..\results\g6 and phase7\p9_final):
  neither            controls\FeedBoard_Control + main PatchBoard (..\..\Fabrication\PatchBoard)
  mirror cable only  production FeedBoard with the copper rod + main PatchBoard
  patch offset only  controls\FeedBoard_Control + production PatchBoard
  both (released)    production FeedBoard with the copper rod + production PatchBoard
"""
import importlib.util
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("prodpkg", os.path.join(HERE, "make_production_package.py"))
pp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pp)      # checks the values and sets the 6.0 mm stub in memory; main() is not run, no files written
fg = pp.fg
assert abs(fg.V["stub1_l"] - 6.0) < 1e-12, "control board must carry the released 6.0 mm stub"
NAME = "FeedBoard_Control"
OUT = os.path.join(HERE, "controls")


def feed_board_control():
    layers, npth, pth, geom = fg.feed_board()     # main feed board, released stub, no mirror strip
    layers["GBO"].text(fg.text_polygons("CONTROL - NO MIRROR STRIP", -14.0, -30.0, 1.2, mirror=True))
    return layers, npth, pth, geom


def main():
    layers, npth, pth, geom = feed_board_control()
    d = os.path.join(OUT, NAME)
    os.makedirs(d, exist_ok=True)
    files = []
    layers["GTS"] = fg.mask_open("Soldermask,Top")
    layers["GBS"] = fg.mask_open("Soldermask,Bot")
    layers["GKO"] = fg.outline_gerber()
    for ext, g in layers.items():
        p = os.path.join(d, NAME + "." + ext)
        g.write(p)
        files.append(p)
    p = os.path.join(d, NAME + "-NPTH.DRL")
    fg.excellon(p, npth, plated=False)
    files.append(p)
    if pth:
        p = os.path.join(d, NAME + "-PTH.DRL")
        fg.excellon(p, pth, plated=True)
        files.append(p)
    for p in files:
        pp.clean_labels(p)
    zpath = os.path.join(OUT, NAME + "_gerbers.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, os.path.basename(p))
    print("%s: %d files -> %s" % (NAME, len(files), os.path.relpath(zpath, HERE)))


if __name__ == "__main__":
    main()
