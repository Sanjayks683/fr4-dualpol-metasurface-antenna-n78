"""Port-1 options for a -20 dB dip: two-section line on the released design, and feed retunes on the solved
metasurface-gap variants (g5: 4.25 / 4.75 mm, same 6.0 mm stub). Circuit model only."""
import os
import numpy as np
import feasibility_screen as fs

RES = os.path.join(fs.ROOT, "Iteration_3_Symmetry", "results")
VARIANTS = {"released (gap 4.5)": fs.REL, "gap 4.75": os.path.join(RES, "g5", "g5_gap475.s2p"),
            "gap 4.25": os.path.join(RES, "g5", "g5_gap425.s2p")}
L0, pad0, stub0, coax, col = fs.PORTS["port1"]
for name, path in VARIANTS.items():
    s, db = fs.read_s(col, coax, path)
    zb = fs.invert(s, L0, pad0, stub0)
    rows = []
    for L in np.arange(6.0, 13.01, 0.25):
        for stub in np.arange(4.0, 9.01, 0.125):
            for pad in (1.53, 1.78, 2.03, 2.28, 2.53):
                rows.append((*fs.score(fs.terminate(zb, L, pad, stub)), L, stub, pad, 0, 0))
    for Z2 in (35, 40, 60, 70, 80, 90):
        for l2 in np.arange(2.0, 12.01, 1.0):
            for L in np.arange(4.0, 12.01, 0.5):
                for stub in np.arange(4.0, 9.01, 0.25):
                    for pad in (1.53, 2.0, 2.5):
                        rows.append((*fs.score(fs.terminate(zb, L, pad, stub, (Z2, l2))), L, stub, pad, Z2, l2))
    r = np.array(rows)
    one = r[r[:, 5] == 0]
    print("== %s: HFSS worst %.2f dB, dip %.2f dB" % (name, db[fs.INB].max(), db[fs.INB].min()))
    for label, sel in (("present topology", one), ("with extra section", r[r[:, 5] > 0])):
        bb = sel[np.argmin(sel[:, 0])]
        d20 = sel[sel[:, 1] <= -20]
        print("  %-18s best band-wide %.2f dB (dip %.1f) L %.2f stub %.3f pad %.2f Z2 %g l2 %g" % (label, *bb))
        if len(d20):
            b = d20[np.argmin(d20[:, 0])]
            print("  %-18s dip<=-20 best worst %.2f dB (dip %.1f) L %.2f stub %.3f pad %.2f Z2 %g l2 %g  [%d configs]"
                  % ("", *b, len(d20)))
