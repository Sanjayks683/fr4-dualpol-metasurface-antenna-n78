"""Phase A feed candidates for the -20 dB-dip target (circuit model, no HFSS).

For each port and each metasurface gap (released 4.5 mm: p9_final; 4.75 mm: g5_gap475) the slot-plane impedance is
extracted, every feed in the grid is scored on the nominal case and on the solved tolerance cases of the released
design (their impedance change dZs is added to the variant's nominal), and the feeds with a <= -20 dB dip in n78 are
ranked by their worst-case match over all cases. Output: results\\phaseA_candidates.json.
"""
import json
import os

import numpy as np

import feasibility_screen as fs

RES = os.path.join(fs.ROOT, "Iteration_3_Symmetry", "results")
NOMINAL = {"gap4.5": fs.REL, "gap4.75": os.path.join(RES, "g5", "g5_gap475.s2p")}
# released-design tolerance runs (6.0 mm stub, gap 4.5): their dZs relative to p9_final is applied to each variant
TOL = {"h375": "g3/g3_s60_h375.s2p", "eps42": "g3/g3_s60_eps42.s2p", "h375_eps42": "g3/g3_s60_h375_eps42.s2p",
       "h425": "g4/g4_h425.s2p", "eps46": "g4/g4_eps46.s2p", "pa030": "g4/g4_pa030.s2p", "pa060": "g4/g4_pa060.s2p",
       "round": "g4/g4_round.s2p", "ms05": "g4/g4_ms05.s2p", "gap425": "g5/g5_gap425.s2p",
       "h375_eps42_gap425": "g5/g5_h375_eps42_gap425.s2p"}
GRID = {"port1": dict(L=np.arange(8.0, 11.01, 0.25), stub=np.arange(5.0, 8.51, 0.125), pad=[1.53]),
        "port2": dict(L=np.arange(3.0, 6.01, 0.25), stub=np.arange(2.5, 5.01, 0.125),
                      pad=np.arange(1.53, 3.51, 0.25))}


def zbare(port, path):
    L0, pad0, stub0, coax, col = fs.PORTS[port]
    s, _ = fs.read_s(col, coax, path)
    return fs.invert(s, L0, pad0, stub0)


def main():
    out = {}
    for port, grid in GRID.items():
        z_rel = zbare(port, fs.REL)
        dz = {k: zbare(port, os.path.join(RES, v)) - z_rel for k, v in TOL.items()}
        for gap, path in NOMINAL.items():
            zn = zbare(port, path)
            rows = []
            for L in grid["L"]:
                for stub in grid["stub"]:
                    for pad in grid["pad"]:
                        w_nom, dip = fs.score(fs.terminate(zn, L, pad, stub))
                        if dip > -20.0 or w_nom > -10.0:
                            continue
                        w_tol = max(fs.score(fs.terminate(zn + d, L, pad, stub))[0] for d in dz.values())
                        rows.append({"L": float(L), "stub": float(stub), "pad": float(pad), "dip_dB": dip,
                                     "worst_nominal_dB": w_nom, "worst_over_tolerances_dB": w_tol})
            rows.sort(key=lambda r: r["worst_over_tolerances_dB"])
            L0, pad0, stub0, _, _ = fs.PORTS[port]
            rel_nom = fs.score(fs.terminate(zn, L0, pad0, stub0))
            rel_tol = max(fs.score(fs.terminate(zn + d, L0, pad0, stub0))[0] for d in dz.values())
            out["%s_%s" % (port, gap)] = {"released_feed": {"worst_nominal_dB": rel_nom[0], "dip_dB": rel_nom[1],
                                                            "worst_over_tolerances_dB": rel_tol},
                                          "n_candidates": len(rows), "best": rows[:8]}
    json.dump(out, open(os.path.join(fs.HERE, "results", "phaseA_candidates.json"), "w"), indent=1)
    for k, v in out.items():
        print("== %s  released feed: nominal %.2f, dip %.2f, worst over tolerances %.2f  | %d feeds with a <=-20 dB dip"
              % (k, v["released_feed"]["worst_nominal_dB"], v["released_feed"]["dip_dB"],
                 v["released_feed"]["worst_over_tolerances_dB"], v["n_candidates"]))
        for r in v["best"][:5]:
            print("   L %5.2f stub %5.3f pad %4.2f | dip %6.2f  nominal %6.2f  tolerances %6.2f"
                  % (r["L"], r["stub"], r["pad"], r["dip_dB"], r["worst_nominal_dB"], r["worst_over_tolerances_dB"]))


if __name__ == "__main__":
    main()
