"""Iteration 4 feasibility screen: how deep can S11 / S22 go by retuning the feeds of the released design?

Circuit model only (no HFSS). The coax-launch model of ..\\Iteration_1_FR4\\coax_feed\\launch_model.py (launch
inductance, pad capacitance, lossy microstrip, open stub; fitted to HFSS runs within ~0.01 in |Gamma|) is inverted on
the released hardware-model result (p9_final) to get each port's slot-plane impedance Zs(f). Each port is then
re-terminated with candidate feeds:
  A. the present topology: junction-to-slot line L, open stub, launch pad;
  B. the same plus one extra line section of impedance Z2 next to the junction (a two-section matching line);
and scored on the n78 band (3.3-3.8 GHz): worst |S| (band-wide match) and deepest dip.
A Bode-Fano estimate from the antenna Q gives the bandwidth any lossless matching network could reach at -10/-15/-20 dB.
The released design and its files are not touched. Output: results\\feasibility_screen.json.

Usage:  py -3.11 Iteration_4_Matching\\feasibility_screen.py
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "Iteration_1_FR4", "coax_feed"))
import launch_model as lm  # noqa: E402

# finer grid than the fit (the model functions read these module globals at call time)
lm.FR = np.arange(3.20, 3.9001, 0.005)
lm.W = 2 * np.pi * lm.FR * 1e9
lm.BC = lm.W * np.sqrt(2.1) / lm.C
lm.INB = (lm.FR >= 3.3 - 1e-9) & (lm.FR <= 3.8 + 1e-9)
lm.N = len(lm.FR)
FR, W, INB = lm.FR, lm.W, lm.INB

R = json.load(open(os.path.join(ROOT, "Iteration_1_FR4", "coax_feed", "launch_model_results.json")))
LT, RT, CPM, C0, EE = R["Lt_nH"], R["Rt_ohm"], R["pad_C_per_mm_pF"], R["pad_C0_pF"], R["microstrip_eps_eff"]
REL = os.path.join(ROOT, "Iteration_3_Symmetry", "results", "phase7", "p9_final", "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p")
# released launches: (L junction-to-slot mm, pad width mm, stub mm, coax length from wave port to shield end mm, column)
PORTS = {"port1": (9.5, 1.53, 6.0, 45 - (9.5 + 1), 1), "port2": (5.0, 2.5, 3.75, 45 - (9 + 5.0 + 1), 7)}
_, G, STUB_Z = lm.parts(EE)


def read_s(col, coax_mm, path=REL):
    d = np.array([[float(v) for v in l.split()] for l in open(path) if l.strip() and l[0] not in "!#"])
    s = d[:, col] * np.exp(1j * np.radians(d[:, col + 1]))
    s = np.interp(FR, d[:, 0], s.real) + 1j * np.interp(FR, d[:, 0], s.imag)
    return s * np.exp(2j * lm.BC * coax_mm * 1e-3), 20 * np.log10(np.abs(s))


def invert(s, L, pad, stub):
    """Slot-plane antenna impedance without the stub (the stub belongs to the matching network)."""
    zj = lm.Z0 * (1 + s) / (1 - s)
    zl = 1 / (1 / (zj - RT - 1j * W * LT * 1e-9) - 1j * W * (C0 + CPM * (pad - 1.53)) * 1e-12)
    t = np.tanh(G * L * 1e-3)
    return lm.Z0 * (zl - lm.Z0 * t) / (lm.Z0 - zl * t) - STUB_Z(stub)


def line(z, Zc, length_mm, ee=EE):
    g = lm.A_NP + 1j * W * np.sqrt(ee) / lm.C
    t = np.tanh(g * length_mm * 1e-3)
    return Zc * (z + Zc * t) / (Zc + z * t)


def terminate(zbare, L, pad, stub, sec=None):
    z = line(zbare + STUB_Z(stub), lm.Z0, L)
    if sec:                       # extra section (impedance Z2, length l2) between the junction and the 50-ohm line
        z = line(z, sec[0], sec[1])
    cap = (C0 + CPM * (pad - 1.53)) * 1e-12
    zj = RT + 1j * W * LT * 1e-9 + 1 / (1j * W * cap + 1 / z)
    return (zj - lm.Z0) / (zj + lm.Z0)


def score(g):
    db = 20 * np.log10(np.abs(g))
    return float(db[INB].max()), float(db[INB].min())


def bode_fano(zbare):
    """Yaghjian-Best Q of the stub-less slot-plane impedance, tuned with an ideal series reactance, at 3.55 GHz."""
    i = int(np.argmin(np.abs(FR - 3.55)))
    dz = np.gradient(zbare, W)
    x = zbare.imag[i]
    q = W[i] / (2 * zbare.real[i]) * abs(dz[i].real + 1j * (dz[i].imag + abs(x) / W[i]))
    lim = {lv: float(np.pi / (q * np.log(1 / 10 ** (lv / 20)))) * 100 for lv in (-10, -15, -20)}
    return float(q), lim


def main():
    out = {}
    for name, (L0, pad0, stub0, coax, col) in PORTS.items():
        s, hfss_db = read_s(col, coax)
        zb = invert(s, L0, pad0, stub0)
        check = score(terminate(zb, L0, pad0, stub0))
        q, lim = bode_fano(zb)
        A = []
        for L in np.arange(3.0, 16.01, 0.25):
            for stub in np.arange(2.0, 9.01, 0.125):
                for pad in np.arange(1.53, 4.01, 0.25):
                    A.append((*score(terminate(zb, L, pad, stub)), float(L), float(stub), float(pad)))
        A = np.array(A)
        best_band = A[np.argmin(A[:, 0])]
        ok = A[A[:, 0] <= -10.0]
        deepest = ok[np.argmin(ok[:, 1])]
        dip20 = ok[ok[:, 1] <= -20.0]
        dip20_best = dip20[np.argmin(dip20[:, 0])] if len(dip20) else None
        B = []
        for Z2 in (30, 35, 40, 60, 70, 80):
            for l2 in np.arange(2.0, 14.01, 1.0):
                for L in np.arange(3.0, 14.01, 0.5):
                    for stub in np.arange(2.0, 9.01, 0.25):
                        for pad in (1.53, 2.0, 2.5, 3.0):
                            B.append((*score(terminate(zb, L, pad, stub, (Z2, l2))), float(Z2), float(l2), float(L),
                                      float(stub), float(pad)))
        B = np.array(B)
        best_b = B[np.argmin(B[:, 0])]
        out[name] = {
            "released": {"L": L0, "pad": pad0, "stub": stub0, "worst_dB_hfss": float(hfss_db[INB].max()),
                         "deepest_dB_hfss": float(hfss_db[INB].min()), "model_round_trip": check},
            "antenna_Q_3p55GHz": q, "bode_fano_max_bandwidth_pct": lim, "n78_needs_pct": 14.2,
            "A_best_bandwide": dict(zip(["worst_dB", "deepest_dB", "L", "stub", "pad"], best_band.tolist())),
            "A_deepest_dip_with_n78_matched": dict(zip(["worst_dB", "deepest_dB", "L", "stub", "pad"], deepest.tolist())),
            "A_dip_le_-20_and_n78_matched": None if dip20_best is None else
            dict(zip(["worst_dB", "deepest_dB", "L", "stub", "pad"], dip20_best.tolist())),
            "A_count_dip_le_-20_and_n78_matched": int(len(dip20)), "A_candidates": int(len(A)),
            "B_best_bandwide_two_section": dict(zip(["worst_dB", "deepest_dB", "Z2", "l2", "L", "stub", "pad"], best_b.tolist())),
        }
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "results", "feasibility_screen.json"), "w"), indent=1)
    for name, r in out.items():
        print("==", name)
        for k, v in r.items():
            print("  %s: %s" % (k, json.dumps(v)))


if __name__ == "__main__":
    main()
