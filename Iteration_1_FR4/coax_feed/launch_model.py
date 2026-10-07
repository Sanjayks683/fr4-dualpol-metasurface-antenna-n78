r"""
Port-1 coax-launch model for the coax-fed design, fitted to the hardware-model tuning runs in runs\.
Location: C:\Users\Slegion\Documents\Ansoft\Iteration_1_FR4\coax_feed\launch_model.py
Run:      py -3.11 Iteration_1_FR4\coax_feed\launch_model.py   ->  launch_model_results.json (and a printed summary)

Model, from the semi-rigid coax to the slot:
    coax (PTFE, lossless) -> series Lt + Rt (bare centre conductor bent up onto the trace)
    -> shunt C (launch pad: C0 + C_per_mm * (pad width - trace width))
    -> microstrip of length L (lossy, fitted effective permittivity) -> slot-plane impedance Zs(f) + stub correction.
Zs(f) is fitted per frequency (referred to a 4.5 mm stub); the open stub is an exact line with a 0.5 mm end correction
(from the slot-plane equivalent circuit, ..\circuit_model\). The spacer effect (dZs for a +-0.25 mm ground-patch spacer
error) is extracted from runs solved at both spacer heights. The search then picks the launch (L, stub, pad) with the
best worst-case match over the nominal, thin and thick spacer.
"""
import json
import os

import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS_DIR = os.path.join(HERE, "runs")
C = 299792458.0
Z0 = 50.0
DL = 0.5e-3                                   # open-stub end correction (circuit model, port 1)
A_NP = (0.105 + 0.023) / 8.686 * 100          # microstrip loss on FR4 (dielectric + rough copper), Np/m
FR = np.arange(3.25, 3.851, 0.05)
W = 2 * np.pi * FR * 1e9
BC = W * np.sqrt(2.1) / C                     # PTFE coax
INB = (FR >= 3.3 - 1e-9) & (FR <= 3.8 + 1e-9)
N = len(FR)
# nominal-spacer runs: tag -> (junction-to-slot distance L mm, pad1_w mm, stub1_l mm)
FIT_RUNS = {
    "u1_a": (4, 4.0, 4.5), "u1_b": (4, 5.0, 4.75), "u1_c": (4, 6.0, 4.75), "u1_d": (4, 5.0, 5.0), "u1_g": (4, 1.53, 4.0),
    "u2_a": (10, 2.25, 6.5), "u2_b": (10, 2.5, 6.0), "u2_c": (10, 2.0, 7.0), "u2_d": (10, 3.0, 6.5),
    "u2_e": (10, 2.0, 6.25), "u2_f": (10, 2.5, 6.75),
    "u3_a": (10, 2.5, 5.0), "u3_b": (10, 2.5, 5.25), "u3_c": (10, 2.0, 5.25), "u3_d": (10, 3.0, 5.0),
}
SPACER_PAIRS = [("u3_a", 10, 2.5, 5.0), ("u3_b", 10, 2.5, 5.25)]   # also solved with suffixes _h375 / _h425


def read_gamma(tag, L):
    """Port-1 reflection on the FR grid, referred to the coax shield end (the wave port is 10 mm beyond the board edge)."""
    d = np.array([[float(v) for v in l.split()] for l in open(os.path.join(RUNS_DIR, tag + ".s2p"))
                  if l.strip() and l[0] not in "!#"])
    s = d[:, 1] * np.exp(1j * np.radians(d[:, 2]))
    s = np.interp(FR, d[:, 0], s.real) + 1j * np.interp(FR, d[:, 0], s.imag)
    return s * np.exp(2j * BC * (10 + 35 - (L + 1)) * 1e-3)


def unpack(x):
    return x[:N] + 1j * x[N:2 * N], x[2 * N:]


def parts(ee):
    beta = W * np.sqrt(ee) / C
    return beta, A_NP + 1j * beta, (lambda s: -1j * Z0 / np.tan(beta * (s * 1e-3 + DL)))


def gamma_model(x, L, pad, stub, dzs=0.0):
    zs45, (lt, rt, cpm, c0, ee) = unpack(x)
    _, g, stub_z = parts(ee)
    zs = zs45 + dzs - stub_z(4.5) + stub_z(stub)
    t = np.tanh(g * L * 1e-3)
    zl = Z0 * (zs + Z0 * t) / (Z0 + zs * t)
    cap = (c0 + cpm * (pad - 1.53)) * 1e-12
    zj = rt + 1j * W * lt * 1e-9 + 1 / (1j * W * cap + 1 / zl)
    return (zj - Z0) / (zj + Z0)


def slot_impedance(x, tag, L, pad, stub):
    """Invert the launch model for one run: its slot-plane impedance, referred to a 4.5 mm stub."""
    _, (lt, rt, cpm, c0, ee) = unpack(x)
    _, g, stub_z = parts(ee)
    s = read_gamma(tag, L)
    zj = Z0 * (1 + s) / (1 - s)
    zl = 1 / (1 / (zj - rt - 1j * W * lt * 1e-9) - 1j * W * (c0 + cpm * (pad - 1.53)) * 1e-12)
    t = np.tanh(g * L * 1e-3)
    return Z0 * (zl - Z0 * t) / (Z0 - zl * t) - stub_z(stub) + stub_z(4.5)


def worst_db(gam):
    return float(20 * np.log10(np.abs(gam)[INB].max()))


def main():
    meas = {k: read_gamma(k, v[0]) for k, v in FIT_RUNS.items() if os.path.exists(os.path.join(RUNS_DIR, k + ".s2p"))}

    def resid(x):
        r = [gamma_model(x, *FIT_RUNS[k]) - m for k, m in meas.items()]
        return np.concatenate([np.concatenate([d.real, d.imag]) for d in r])

    x0 = np.concatenate([np.full(N, 50.0), np.zeros(N), [1.0, 4.0, 0.13, 0.04, 3.33]])
    lo = np.concatenate([np.full(N, 1.0), np.full(N, -200.0), [0, -10, 0, -0.3, 2.8]])
    hi = np.concatenate([np.full(N, 400.0), np.full(N, 200.0), [3, 30, 0.6, 0.5, 3.9]])
    fit = least_squares(resid, x0, bounds=(lo, hi))
    x = fit.x
    lt, rt, cpm, c0, ee = x[2 * N:]
    out = {"runs_fitted": sorted(meas), "Lt_nH": lt, "Rt_ohm": rt, "pad_C_per_mm_pF": cpm, "pad_C0_pF": c0,
           "microstrip_eps_eff": ee, "rms_dGamma": float(np.sqrt(np.mean(fit.fun ** 2))), "fit_check": {}}
    print("Launch fit (%d runs): Lt %.2f nH, Rt %.1f Ohm, pad %.3f pF + %.3f pF/mm, eps_eff %.2f, rms |dGamma| %.3f"
          % (len(meas), lt, rt, c0, cpm, ee, out["rms_dGamma"]))
    for k in sorted(meas):
        out["fit_check"][k] = [worst_db(meas[k]), worst_db(gamma_model(x, *FIT_RUNS[k]))]
    # spacer effect
    dzs = {}
    for h in ("h375", "h425"):
        diffs = [slot_impedance(x, t + "_" + h, L, p, s) - slot_impedance(x, t, L, p, s)
                 for t, L, p, s in SPACER_PAIRS if os.path.exists(os.path.join(RUNS_DIR, t + "_" + h + ".s2p"))]
        dzs[h] = np.mean(diffs, axis=0)
        for t, L, p, s in SPACER_PAIRS:
            if os.path.exists(os.path.join(RUNS_DIR, t + "_" + h + ".s2p")):
                out["fit_check"][t + "_" + h] = [worst_db(read_gamma(t + "_" + h, L)), worst_db(gamma_model(x, L, p, s, dzs[h]))]
    for k, (hfss, model) in sorted(out["fit_check"].items()):
        print("  %-10s worst in n78: HFSS %6.2f dB, model %6.2f dB" % (k, hfss, model))
    # robust search
    res = []
    for L in np.arange(6.0, 14.01, 0.5):
        for stub in np.arange(4.5, 6.51, 0.25):
            for pad in (1.53, 2.0, 2.5, 3.0, 3.5):
                v = [worst_db(gamma_model(x, L, pad, stub, d)) for d in (0.0, dzs["h375"], dzs["h425"])]
                res.append((max(v), v[0], v[1], v[2], float(L), float(stub), float(pad)))
    res.sort()
    out["robust_best"] = [dict(zip(("worst", "nominal", "spacer_3p75", "spacer_4p25", "L_mm", "stub_mm", "pad_mm"), r))
                          for r in res[:10]]
    print("Robust optimum (worst of nominal / 3.75 mm / 4.25 mm spacer):")
    for r in res[:5]:
        print("  %.2f dB (%.2f / %.2f / %.2f)  L %.1f mm, stub %.2f mm, pad %.2f mm" % r)
    with open(os.path.join(HERE, "launch_model_results.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
