"""Air-box convergence of the Iteration 4 design on the dS 0.0025 target: 27 / 40 / 50 mm air pad (i4h_mesh_ds0025,
i4i_pad40_ds0025, i4j_pad50_ds0025). Prints the complex change of S21 / S11 / S22 between the boxes next to the
mesh-to-mesh change in the 27 mm box, then splits S21 into a box-independent part T(f) and one radiation-boundary echo,
    S21_p(f) = T(f) + (27 / p)^n * G(f) * exp(-2j k eta p)        p = air pad
(the echo falls with distance as p^-n and turns with the round trip; eta = path factor, 1 = normal incidence). For each
(n, eta) on a grid, T and G follow per frequency from a 3 x 2 least-squares solve. The fits that match the three boxes
within the mesh-to-mesh change bound the reflection-free isolation; three boxes cannot pin it down further.
Writes results/box_echo_fit.json.
Usage:  py -3.11 box_echo_fit.py
"""
import glob
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
BOXES = {27: os.path.join(RES, "i4h", "i4h_mesh_ds0025.s2p"), 40: os.path.join(RES, "i4i", "i4i_pad40_ds0025.s2p"),
         50: os.path.join(RES, "i4j", "i4j_pad50_ds0025.s2p")}
MESH = {"nominal": glob.glob(os.path.join(RES, "phase7", "i4_final_dx085", "*.s2p"))[0],      # all in the 27 mm box
        "i4h_mesh_3conv": os.path.join(RES, "i4h", "i4h_mesh_3conv.s2p"), "i4h_mesh_ds0025": BOXES[27]}
N_GRID, ETA_GRID = (0.0, 0.5, 1.0, 2.0, 3.0, 4.0), (0.6, 0.8, 1.0, 1.2, 1.4)


def touchstone(path):
    """Frequency (GHz) and complex S11, S21, S22 (the files are '# GHz S MA R 50')."""
    v = []
    for line in open(path):
        s = line.split("!")[0].split()
        if s and not s[0].startswith("#"):
            v += [float(x) for x in s]
    a = np.array(v).reshape(-1, 9)
    s = lambda c: a[:, c] * np.exp(1j * np.radians(a[:, c + 1]))
    return a[:, 0], {"S11": s(1), "S21": s(3), "S22": s(7)}


f, _ = touchstone(BOXES[27])
band = (f >= 3.3 - 1e-9) & (f <= 3.8 + 1e-9)
f = f[band]
k = 2 * np.pi * f * 1e9 / 299792458.0
pads = np.array(sorted(BOXES)) * 1e-3
box = {p: {n: s[band] for n, s in touchstone(path)[1].items()} for p, path in BOXES.items()}
mesh = {m: touchstone(path)[1]["S21"][band] for m, path in MESH.items()}


def echo_fit(n, eta, s):
    """T, G and the rms residual of the one-echo model for echo decay n and path factor eta."""
    a = (27.0 / (pads * 1e3)) ** n
    T, G, res = np.zeros(len(f), complex), np.zeros(len(f), complex), 0.0
    for i in range(len(f)):
        A = np.column_stack([np.ones(3), a * np.exp(-2j * k[i] * eta * pads)])
        x = np.linalg.lstsq(A, s[:, i], rcond=None)[0]
        T[i], G[i] = x
        res += np.sum(abs(A @ x - s[:, i]) ** 2)
    return T, G, float(np.sqrt(res / s.size))


def iso_min(s21):
    iso = -20 * np.log10(abs(s21))
    return round(float(iso.min()), 2), round(float(f[np.argmin(iso)]), 3)


out = {"note": "simulated (HFSS); dS 0.0025 target; |dS| = mean over n78 of the complex difference", "boxes": {},
       "box_change": {}, "mesh_change_27mm": {}, "echo_fit": []}
for p in sorted(box):
    out["boxes"]["%dmm" % p] = {"isolation_min_dB": iso_min(box[p]["S21"])}
    print("%d mm box: isolation min %.2f dB at %.3f GHz" % ((p,) + iso_min(box[p]["S21"])))
for a, b in ((40, 27), (50, 40), (50, 27)):
    out["box_change"]["%d-%d" % (a, b)] = {n: round(float(abs(box[a][n] - box[b][n]).mean()), 5) for n in ("S21", "S11", "S22")}
    print("box %d - %d mm: |dS21| %.5f  |dS11| %.5f  |dS22| %.5f" % ((a, b) + tuple(abs(box[a][n] - box[b][n]).mean()
                                                                       for n in ("S21", "S11", "S22"))))
for a, b in (("i4h_mesh_3conv", "nominal"), ("i4h_mesh_ds0025", "nominal"), ("i4h_mesh_ds0025", "i4h_mesh_3conv")):
    out["mesh_change_27mm"]["%s - %s" % (a, b)] = round(float(abs(mesh[a] - mesh[b]).mean()), 5)
    print("mesh %s - %s (27 mm): |dS21| %.5f" % (a, b, abs(mesh[a] - mesh[b]).mean()))
scatter = max(out["mesh_change_27mm"].values())

s21 = np.array([box[p]["S21"] for p in sorted(box)])
print("\none-echo fit of S21: reflection-free isolation min (dB) and rms residual, echo decay n x path factor eta")
print("        " + "".join("   eta %.1f        " % e for e in ETA_GRID))
for n in N_GRID:
    row = []
    for eta in ETA_GRID:
        T, G, rms = echo_fit(n, eta, s21)
        m, at = iso_min(T)
        out["echo_fit"].append({"n": n, "eta": eta, "rms": round(rms, 5), "isolation_min_dB": m, "at_GHz": at})
        row.append("%6.2f (%.5f)" % (m, rms))
    print("n %.1f   " % n + "  ".join(row))
ok = [r for r in out["echo_fit"] if r["rms"] <= scatter]
best = min(out["echo_fit"], key=lambda r: r["rms"])
out["estimate"] = {"mesh_scatter_dS21": scatter, "fits_within_scatter": len(ok), "of": len(out["echo_fit"]),
                   "isolation_min_range_dB": [min(r["isolation_min_dB"] for r in ok), max(r["isolation_min_dB"] for r in ok)],
                   "best_fit": best}
print("\nfits within the mesh-to-mesh change (%.5f): %d of %d; reflection-free isolation min %.2f-%.2f dB; best fit "
      "%.2f dB (n %.1f, eta %.1f, rms %.5f)" % (scatter, len(ok), len(out["echo_fit"]), out["estimate"]["isolation_min_range_dB"][0],
                                              out["estimate"]["isolation_min_range_dB"][1], best["isolation_min_dB"],
                                              best["n"], best["eta"], best["rms"]))
json.dump(out, open(os.path.join(RES, "box_echo_fit.json"), "w"), indent=1)
