r"""
Equivalent-circuit model of both ports of the Iteration 1 FR4 antenna, fitted to HFSS and validated against
one-dimension HFSS perturbations.
Location: C:\Users\Slegion\Documents\Ansoft\Iteration_1_FR4\circuit_model\circuit_model.py
Run:      py -3.11 Iteration_1_FR4\circuit_model\circuit_model.py

Model (per port, referred to the slot center after removing the 50-Ohm feed line from the port to the slot):
    Z(f) = Z_stub(f) + R0 + j*2*pi*f*L0 + sum_k  R_k / (1 + j*Q_k*(f/f_k - f_k/f))
    Z_stub = -j*Z0*cot(beta*(l_stub + dl))      open microstrip stub beyond the slot center (exact line model)
  - section "patch": the patch mode seen through the aperture (parallel resonance, f_p)
  - section "slot":  the slot's own half-wave resonance, above the band (parallel resonance, f_s)
  - L0, R0:          residual series inductance and loss of the aperture/feed junction
The broadband match comes from a loop on the Smith chart, formed by the patch's parallel resonance and the
series resonance where the stub's capacitance cancels the inductive aperture reactance.
"""
import importlib.util
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import least_squares
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
FR4_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(FR4_DIR)
C0 = 299792458.0
BAND = (3.3, 3.8)

spec = importlib.util.spec_from_file_location("cd", os.path.join(ROOT, "calculate_dimensions.py"))
cd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd)
ns = cd.load_design_values()
V = {k: float(v[:-2]) for k, v in ns["DESIGN_VARS"] if v.endswith("mm")}
W, H, EPS = V["w_feed"] * 1e-3, V["sub1_h"] * 1e-3, ns["SUBSTRATE_EPS_R"]
EEFF = cd.microstrip_eps_eff(EPS, W, H)
Z0 = cd.microstrip_z0(EPS, W, H)
# The circuit is fitted to the analysis model: the antenna fed by microstrip from the board edges (FEED_MODEL "edge",
# lumped ports at the edges), solved in hfss_runs\c2_* with the stub lengths below. The slot-plane impedance it
# describes does not depend on how the microstrip is fed, so it applies to the coax-fed design as well.
ANALYSIS_STUB = {"stub1_l": 4.5, "stub2_l": 3.5}
PORTS = {
    # feed length from the port (board edge) to the slot center, and the open-stub length beyond it
    "P1": {"line": V["gnd_size"] / 2 * 1e-3, "stub": ANALYSIS_STUB["stub1_l"] * 1e-3, "sidx": (1, 2)},
    "P2": {"line": (V["gnd_size"] / 2 - V["slot2_y"]) * 1e-3, "stub": ANALYSIS_STUB["stub2_l"] * 1e-3, "sidx": (7, 8)},
}


def read_s2p(path):
    a = np.array([[float(x) for x in l.split()[:9]] for l in open(path) if l.strip() and l.strip()[0] not in "!#"])
    return a


def s_param(a, port):
    i, j = PORTS[port]["sidx"]
    return a[:, 0] * 1e9, a[:, i] * np.exp(1j * np.deg2rad(a[:, j]))


def beta(f):
    return 2 * np.pi * f * math.sqrt(EEFF) / C0


def to_slot_plane(f, S, L):
    """Impedance at the slot center: remove a Z0 line of length L from the 50-Ohm port impedance."""
    Zin = 50.0 * (1 + S) / (1 - S)
    t = np.tan(beta(f) * L)
    return Z0 * (Zin - 1j * Z0 * t) / (Z0 - 1j * Zin * t)


def to_port(f, Zs, L):
    t = np.tan(beta(f) * L)
    Zin = Z0 * (Zs + 1j * Z0 * t) / (Z0 + 1j * Zs * t)
    return (Zin - 50.0) / (Zin + 50.0)


PNAMES = ["dl_mm", "R0", "L0_nH", "Rp", "fp_GHz", "Qp", "Rs", "fs_GHz", "Qs"]


def model(f, p, stub):
    dl, R0, L0, Rp, fp, Qp, Rs, fs, Qs = p
    g = f / 1e9
    zst = -1j * Z0 / np.tan(beta(f) * (stub + dl * 1e-3))
    zp = Rp / (1 + 1j * Qp * (g / fp - fp / g))
    zs = Rs / (1 + 1j * Qs * (g / fs - fs / g))
    return zst + R0 + 1j * 2 * np.pi * f * L0 * 1e-9 + zp + zs


def fit(f, Zs, stub, p0):
    def res(p):
        d = (model(f, p, stub) - Zs) / 50.0
        return np.r_[d.real, d.imag]
    lo = [-1.0, 0.0, -5.0, 1.0, 2.6, 0.5, 0.0, 3.9, 0.5]
    hi = [3.0, 30.0, 10.0, 400.0, 4.4, 60.0, 2000.0, 8.0, 80.0]
    r = least_squares(res, p0, bounds=(lo, hi), x_scale="jac", max_nfev=20000)
    return r.x


def db(x):
    return 20 * np.log10(np.abs(x))


def band_err(f, s_model, s_ref):
    """Largest in-band difference of the complex reflection coefficients, |Gamma_model - Gamma_HFSS|.
    (A dB difference is misleading near deep nulls: -25 vs -28 dB is a 0.02 difference in |Gamma|.)"""
    b = (f >= BAND[0] * 1e9) & (f <= BAND[1] * 1e9)
    return np.max(np.abs(s_model[b] - s_ref[b]))


def worst_db(f, s):
    b = (f >= BAND[0] * 1e9) & (f <= BAND[1] * 1e9)
    return np.max(db(s[b]))


P0 = {"P1": [0.4, 2.0, 1.0, 80.0, 3.32, 6.0, 300.0, 4.6, 8.0],
      "P2": [0.4, 2.0, 1.0, 70.0, 3.46, 6.0, 300.0, 4.4, 8.0]}


def main(exp_dir):
    ref = read_s2p(os.path.join(exp_dir, "c2_ref.s2p"))
    results = {"Z0_ohm": Z0, "eps_eff": EEFF, "ports": {}}
    fits = {}
    fig, axes = plt.subplots(2, 3, figsize=(17, 9.5), dpi=200)
    for row, port in enumerate(("P1", "P2")):
        f, S = s_param(ref, port)
        L, stub = PORTS[port]["line"], PORTS[port]["stub"]
        Zs = to_slot_plane(f, S, L)
        p = fit(f, Zs, stub, P0[port])
        fits[port] = p
        Sm = to_port(f, model(f, p, stub), L)
        err = band_err(f, Sm, S)
        # series resonance: upward zero crossing of the model reactance inside 3.4-4.0 GHz
        X = model(f, p, stub).imag
        zc = [f[i] / 1e9 for i in range(1, len(f)) if X[i - 1] < 0 <= X[i] and 3.3e9 <= f[i] <= 4.2e9]
        results["ports"][port] = {"params": dict(zip(PNAMES, [float(v) for v in p])),
                                  "series_resonance_GHz": zc, "max_in_band_gamma_error": float(err),
                                  "worst_in_band_dB_hfss": float(worst_db(f, S)), "worst_in_band_dB_model": float(worst_db(f, Sm))}
        print("%s fit: %s | series resonance %s GHz | max |dGamma| in n78 %.3f | worst in n78 HFSS %.2f / model %.2f dB" % (
            port, ", ".join("%s=%.3g" % kv for kv in zip(PNAMES, p)), ["%.3f" % z for z in zc], err, worst_db(f, S), worst_db(f, Sm)))
        ax = axes[row, 0]
        ax.plot(f / 1e9, db(S), "k", lw=2.2, label="HFSS")
        ax.plot(f / 1e9, db(Sm), "r--", lw=1.6, label="circuit model")
        ax.axvspan(*BAND, color="gold", alpha=0.15)
        ax.axhline(-10, color="k", ls=":", lw=0.8)
        ax.set_ylim(-35, 0)
        ax.set_title("%s: |S%s|  (in n78: max |dGamma| %.3f)" % (port, "11" if port == "P1" else "22", err), fontweight="bold")
        ax.set_xlabel("Frequency (GHz)")
        ax.set_ylabel("dB")
        ax.legend()
        ax.grid(True, ls="--", alpha=0.4)
        ax = axes[row, 1]
        Zm = model(f, p, stub)
        ax.plot(f / 1e9, Zs.real, "k", lw=2, label="R  HFSS")
        ax.plot(f / 1e9, Zs.imag, "b", lw=2, label="X  HFSS")
        ax.plot(f / 1e9, Zm.real, "r--", lw=1.4, label="R  model")
        ax.plot(f / 1e9, Zm.imag, "c--", lw=1.4, label="X  model")
        ax.axvline(p[4], color="g", ls=":", lw=1)
        ax.text(p[4], ax.get_ylim()[1] if False else 90, " patch %.2f GHz" % p[4], color="g", fontsize=8)
        for z in zc:
            ax.axvline(z, color="m", ls=":", lw=1)
            ax.text(z, -55, " series %.2f GHz" % z, color="m", fontsize=8)
        ax.axvspan(*BAND, color="gold", alpha=0.15)
        ax.axhline(0, color="k", lw=0.6)
        ax.set_ylim(-70, 110)
        ax.set_title("%s: impedance at the slot center" % port, fontweight="bold")
        ax.set_xlabel("Frequency (GHz)")
        ax.set_ylabel("Ohm")
        ax.legend(fontsize=7, loc="upper left")
        ax.grid(True, ls="--", alpha=0.4)
        ax = axes[row, 2]
        G = (Zs - 50) / (Zs + 50)
        Gm = (Zm - 50) / (Zm + 50)
        th = np.linspace(0, 2 * np.pi, 400)
        ax.plot(np.cos(th), np.sin(th), "k", lw=0.8)
        ax.plot(0.316 * np.cos(th), 0.316 * np.sin(th), "k:", lw=0.8)
        b = (f >= BAND[0] * 1e9) & (f <= BAND[1] * 1e9)
        ax.plot(G.real, G.imag, color="0.6", lw=1)
        ax.plot(G.real[b], G.imag[b], "k", lw=2.2, label="HFSS (n78 bold)")
        ax.plot(Gm.real, Gm.imag, "r--", lw=1.2, label="model")
        ax.set_aspect("equal")
        ax.set_xlim(-1.05, 1.05)
        ax.set_ylim(-1.05, 1.05)
        ax.set_title("%s: reflection at the slot center\n(dotted circle: -10 dB)" % port, fontweight="bold", fontsize=10)
        ax.legend(fontsize=7, loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "circuit_model_fit.png"))
    plt.close(fig)

    # --- Validation against one-dimension HFSS perturbations ---
    # One-dimension HFSS perturbations of the design (batch "c2": stubs +-1 mm, other dimensions +-0.5 mm)
    s1 = ANALYSIS_STUB["stub1_l"]
    runs = [("stub1_l", "c2_stub1_35", s1 - 1.0, "P1"), ("stub1_l", "c2_stub1_55", s1 + 1.0, "P1"),
            ("stub2_l", "c2_stub2_25", 2.5, "P2"), ("stub2_l", "c2_stub2_45", 4.5, "P2"),
            ("patch_l", "c2_patchl_2875", 28.75, None), ("patch_l", "c2_patchl_2975", 29.75, None),
            ("patch_w", "c2_patchw_265", 26.5, None), ("patch_w", "c2_patchw_275", 27.5, None),
            ("slot1_l", "c2_slot1_1675", 16.75, None), ("slot1_l", "c2_slot1_1775", 17.75, None),
            ("slot2_l", "c2_slot2_205", 20.5, None), ("slot2_l", "c2_slot2_225", 22.5, None)]
    val = {"prediction": [], "refit": []}
    fig, axes = plt.subplots(1, 2, figsize=(14, 5), dpi=200)
    for k, (var, tag, value, port) in enumerate(runs):
        path = os.path.join(exp_dir, tag + ".s2p")
        if not os.path.exists(path):
            print("missing", tag)
            continue
        a = read_s2p(path)
        if port:   # stub runs: predict with the reference fit, changing only the stub length
            f, S = s_param(a, port)
            L = PORTS[port]["line"]
            Sm = to_port(f, model(f, fits[port], value * 1e-3), L)
            e = band_err(f, Sm, S)
            f0, Sref = s_param(ref, port)
            change = band_err(f, S, Sref)
            val["prediction"].append({"run": tag, "variable": var, "value_mm": value, "port": port,
                                      "max_in_band_gamma_error": float(e), "hfss_gamma_change_vs_ref": float(change),
                                      "worst_dB_hfss": float(worst_db(f, S)), "worst_dB_model": float(worst_db(f, Sm))})
            print("predict %-15s %s=%s: max |dGamma| %.3f (HFSS itself moved %.3f); worst in n78 HFSS %.2f / model %.2f dB" % (
                tag, var, value, e, change, worst_db(f, S), worst_db(f, Sm)))
            ax = axes[0] if port == "P1" else axes[1]
            col = "C%d" % k
            ax.plot(f / 1e9, db(S), color=col, lw=2, label="HFSS %s = %g mm" % (var, value))
            ax.plot(f / 1e9, db(Sm), color=col, lw=1.3, ls="--", label="model prediction")
        else:      # geometry runs: refit both ports, report which elements move
            entry = {"run": tag, "variable": var, "value_mm": value}
            for p_ in ("P1", "P2"):
                f, S = s_param(a, p_)
                Zs = to_slot_plane(f, S, PORTS[p_]["line"])
                q = fit(f, Zs, PORTS[p_]["stub"], fits[p_])
                entry[p_] = dict(zip(PNAMES, [float(v) for v in q]))
            val["refit"].append(entry)
    for ax, port in zip(axes, ("P1", "P2")):
        f, S = s_param(ref, port)
        ax.plot(f / 1e9, db(S), "k", lw=2.4, label="HFSS reference")
        ax.axvspan(*BAND, color="gold", alpha=0.15)
        ax.axhline(-10, color="k", ls=":", lw=0.8)
        ax.set_ylim(-35, 0)
        ax.set_xlabel("Frequency (GHz)")
        ax.set_ylabel("dB")
        ax.set_title("%s: open-stub length predicted by the circuit (no refit)" % port, fontweight="bold")
        ax.legend(fontsize=7)
        ax.grid(True, ls="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "circuit_model_stub_prediction.png"))
    plt.close(fig)

    # Sensitivities of the fitted resonances to each dimension (central difference, per mm)
    sens = []
    for var in ("patch_l", "patch_w", "slot1_l", "slot2_l"):
        pair = [e for e in val["refit"] if e["variable"] == var]
        if len(pair) != 2:
            continue
        lo, hi = sorted(pair, key=lambda e: e["value_mm"])
        dv = hi["value_mm"] - lo["value_mm"]
        row = {"variable": var}
        for p_ in ("P1", "P2"):
            for key in ("fp_GHz", "Rp", "fs_GHz"):
                row["%s_%s_per_mm" % (p_, key)] = (hi[p_][key] - lo[p_][key]) / dv
        sens.append(row)
        print("sensitivity %-8s " % var + "  ".join("%s=%+.3f" % (k, v) for k, v in row.items() if k != "variable"))
    results["validation"] = val
    results["sensitivity_per_mm"] = sens
    json.dump(results, open(os.path.join(HERE, "circuit_model_results.json"), "w"), indent=1)
    print("Saved circuit_model_fit.png, circuit_model_stub_prediction.png, circuit_model_results.json")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "hfss_runs"))
