"""Screen port-1 feed retunes of the final design against its corrected-mesh tolerance runs (circuit model only).

The coax-launch model of ..\\Iteration_1_FR4\\coax_feed\\launch_model.py (launch inductance, launch-pad capacitance,
lossy microstrip, open stub; parameters from launch_model_results.json) is inverted on each corrected run of the final
design to get its slot-plane impedance Zs(f). Every case is then re-terminated with a candidate launch
(junction-to-slot length L, stub length, pad width) and the worst port-1 match over all cases is ranked.
Also scored: a pessimistic stacked case, thin spacer and FR4 er 4.2 together (their dZs added).

Usage:  py -3.11 port1_retune_screen.py      (writes results\\port1_retune_screen.json)
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Iteration_1_FR4", "coax_feed"))
import launch_model as lm  # noqa: E402

R = json.load(open(os.path.join(HERE, "..", "Iteration_1_FR4", "coax_feed", "launch_model_results.json")))
LAUNCH = np.array([R["Lt_nH"], R["Rt_ohm"], R["pad_C_per_mm_pF"], R["pad_C0_pF"], R["microstrip_eps_eff"]])
X = np.concatenate([np.zeros(2 * lm.N), LAUNCH])          # Zs part unused when inverting
L0, PAD0, STUB0 = 9.5, 1.53, 5.5                           # current port-1 launch

CASES = {"nominal": "phase7/p8_final/DualPol_Patch_3p5GHz_Iteration1_FR4.s2p", "round": "g2/g_round.s2p",
         "h375": "g1/g_h375.s2p", "h425": "g2/g_h425.s2p", "pa030": "g2/g_pa030.s2p", "pa060": "g1/g_pa060.s2p",
         "h375_pa030": "g1/g_h375_pa030.s2p", "h375_pa060": "g2/g_h375_pa060.s2p", "eps42": "g2/g_eps42.s2p",
         "eps46": "g2/g_eps46.s2p", "ms05": "g2/g_ms05.s2p"}


def gamma_at_junction(path, L):
    d = np.array([[float(v) for v in l.split()] for l in open(path) if l.strip() and l[0] not in "!#"])
    s = d[:, 1] * np.exp(1j * np.radians(d[:, 2]))
    s = np.interp(lm.FR, d[:, 0], s.real) + 1j * np.interp(lm.FR, d[:, 0], s.imag)
    return s * np.exp(2j * lm.BC * (10 + 35 - (L + 1)) * 1e-3)


def zs45(path):
    """Slot-plane impedance referred to a 4.5 mm stub, by inverting the launch model for the current launch."""
    _, g, stub_z = lm.parts(LAUNCH[4])
    s = gamma_at_junction(path, L0)
    zj = lm.Z0 * (1 + s) / (1 - s)
    zl = 1 / (1 / (zj - LAUNCH[1] - 1j * lm.W * LAUNCH[0] * 1e-9) - 1j * lm.W * (LAUNCH[3] + LAUNCH[2] * (PAD0 - 1.53)) * 1e-12)
    t = np.tanh(g * L0 * 1e-3)
    return lm.Z0 * (zl - lm.Z0 * t) / (lm.Z0 - zl * t) - stub_z(STUB0) + stub_z(4.5)


def worst(zs, L, pad, stub):
    x = np.concatenate([zs.real, zs.imag, LAUNCH])
    return lm.worst_db(lm.gamma_model(x, L, pad, stub))


zs = {k: zs45(os.path.join(HERE, "results", v)) for k, v in CASES.items()}
zs["stack_h375_eps42"] = zs["nominal"] + (zs["h375"] - zs["nominal"]) + (zs["eps42"] - zs["nominal"])

check = {k: worst(z, L0, PAD0, STUB0) for k, z in zs.items()}
print("Current launch (L 9.5, stub 5.5, no pad): worst S11 per case (round trip of the model, should equal HFSS):")
print("  " + ", ".join("%s %.2f" % kv for kv in check.items()))

res = []
for L in np.arange(7.5, 12.01, 0.5):
    for stub in np.arange(4.5, 6.76, 0.25):
        for pad in (1.53, 2.0, 2.5, 3.0):
            v = {k: worst(z, L, pad, stub) for k, z in zs.items()}
            real = max(v[k] for k in CASES)
            res.append({"L_mm": float(L), "stub_mm": float(stub), "pad_mm": float(pad), "worst_all_cases": real,
                        "nominal": v["nominal"], "h375": v["h375"], "eps42": v["eps42"],
                        "stack_h375_eps42": v["stack_h375_eps42"]})
res.sort(key=lambda r: max(r["worst_all_cases"], r["stack_h375_eps42"] - 0.0))
cur = [r for r in res if r["L_mm"] == L0 and r["stub_mm"] == STUB0 and r["pad_mm"] == PAD0][0]
print("\nCurrent:  worst over 11 cases %.2f dB, nominal %.2f, h375 %.2f, eps42 %.2f, stacked %.2f"
      % (cur["worst_all_cases"], cur["nominal"], cur["h375"], cur["eps42"], cur["stack_h375_eps42"]))
print("Best by max(worst over cases, stacked case):")
for r in res[:12]:
    print("  L %4.1f stub %4.2f pad %4.2f | worst %.2f  nominal %.2f  h375 %.2f  eps42 %.2f  stacked %.2f"
          % (r["L_mm"], r["stub_mm"], r["pad_mm"], r["worst_all_cases"], r["nominal"], r["h375"], r["eps42"], r["stack_h375_eps42"]))
same_L = sorted([r for r in res if r["L_mm"] == L0], key=lambda r: max(r["worst_all_cases"], r["stack_h375_eps42"]))
print("Best keeping L = 9.5 mm (no coax or mirror-cable change):")
for r in same_L[:6]:
    print("  stub %4.2f pad %4.2f | worst %.2f  nominal %.2f  h375 %.2f  eps42 %.2f  stacked %.2f"
          % (r["stub_mm"], r["pad_mm"], r["worst_all_cases"], r["nominal"], r["h375"], r["eps42"], r["stack_h375_eps42"]))
json.dump({"current": cur, "best": res[:20], "best_same_L": same_L[:10], "model_check": check},
          open(os.path.join(HERE, "results", "port1_retune_screen.json"), "w"), indent=1)
