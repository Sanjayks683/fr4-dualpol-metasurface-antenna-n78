r"""
Measured vs simulated comparison for the FR4 dual-polarized n78 prototype, Iteration 4 design (adapted from the
released design's ..\..\..\Iteration_3_Symmetry\production\measurement\compare_measured.py: Iteration 4 reference and
tolerance runs, and a port-1 stub-trim hint).
Location: C:\Users\Slegion\Documents\Ansoft\Final_Design_Iteration_4\production\measurement\compare_measured.py
Run:      py -3.11 Final_Design_Iteration_4\production\measurement\compare_measured.py [data folder]   (default: measurement\data)

Expected inputs in the data folder (only the .s2p is required):
  antenna.s2p                     2-port Touchstone from the VNA (any frequency unit; MA, DB or RI format)
  gain_P1.csv, gain_P2.csv        columns: freq_GHz, gain_dBi    (broadside realized gain, gain-comparison method)
  pattern_P1_E_3.5.csv  etc.      columns: angle_deg, co_dB, cross_dB  (any reference level; normalized here)
                                  port P1|P2, plane E|H, frequency 3.3|3.5|3.8 GHz
Simulated reference: the hardware model (reference\), with the shaded band spanning the hardware-model tolerance
runs (tolerance\: assembly and material m*, PCB fabrication and launch f*; SOURCES.txt).
Outputs (in the data folder): comparison_sparams.png, comparison_gain.png, comparison_patterns.png,
comparison_summary.txt / .json
Input checks: the .s2p must be a 2-port S-parameter file referenced to 50 ohm, with finite values, strictly increasing
frequencies, both n78 edges (3.3 and 3.8 GHz) inside the sweep and no in-band gap above MAX_GAP_GHZ; otherwise the
script stops before reporting anything. The exit status is 1 if any mandatory check fails, 0 if all pass.
"""
import glob
import json
import os
import re
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
FR4 = os.path.dirname(HERE)
HW = os.path.join(HERE, "reference")          # Phase 7 export of the Iteration 4 design (hardware model)
TOL = os.path.join(HERE, "tolerance")         # tolerance runs; m2_h1_<spacer>.s2p are the spacer cases
DATA = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "data")
BAND = (3.30, 3.80)
MAX_GAP_GHZ = 0.02     # largest allowed frequency step inside n78 (a VNA sweep of 201+ points over 3-4 GHz is 5 MHz)
PLANES = {"P1": {"E": "0deg", "H": "90deg"}, "P2": {"E": "90deg", "H": "0deg"}}


def read_touchstone(path):
    """Returns f (GHz), S11, S21, S12, S22 as complex arrays (2-port, Touchstone v1 column order).
    Stops with an error unless the file is a finite 2-port S-parameter set at 50 ohm on increasing frequencies."""
    scale = {"HZ": 1e-9, "KHZ": 1e-6, "MHZ": 1e-3, "GHZ": 1.0}
    unit, fmt, vals, hdr = "GHZ", "MA", [], None
    for line in open(path):
        s = line.split("!")[0].strip()
        if not s:
            continue
        if s.startswith("#"):
            tok = s[1:].upper().split()
            hdr = tok
            unit = next((t for t in tok if t in scale), "GHZ")
            fmt = next((t for t in tok if t in ("MA", "DB", "RI")), "MA")
            continue
        vals += [float(x) for x in s.split()]
    name = os.path.basename(path)
    if hdr is not None:
        if any(t in hdr for t in ("Y", "Z", "H", "G")) and "S" not in hdr:
            sys.exit("%s: not an S-parameter file (option line %s)" % (name, " ".join(hdr)))
        if "R" in hdr and abs(float(hdr[hdr.index("R") + 1]) - 50.0) > 1e-6:
            sys.exit("%s: reference impedance is %s ohm, expected 50" % (name, hdr[hdr.index("R") + 1]))
    if not vals or len(vals) % 9:
        sys.exit("%s: not a 2-port Touchstone file (%d numbers is not a multiple of 9)" % (name, len(vals)))
    a = np.array(vals).reshape(-1, 9)
    if not np.all(np.isfinite(a)):
        sys.exit("%s: contains non-finite values" % name)
    if np.any(np.diff(a[:, 0]) <= 0):
        sys.exit("%s: frequencies are not strictly increasing" % name)
    pairs = a[:, 1:].reshape(len(a), 4, 2)
    if fmt == "MA":
        s = pairs[..., 0] * np.exp(1j * np.deg2rad(pairs[..., 1]))
    elif fmt == "DB":
        s = 10 ** (pairs[..., 0] / 20) * np.exp(1j * np.deg2rad(pairs[..., 1]))
    else:
        s = pairs[..., 0] + 1j * pairs[..., 1]
    return a[:, 0] * scale[unit], s[:, 0], s[:, 1], s[:, 2], s[:, 3]


def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-12))


def band_samples(f, name):
    """Mask of the n78 samples; stops unless the sweep spans both band edges with no in-band gap above MAX_GAP_GHZ.
    Coverage is then a statement about the band, not only about the points that happen to be in the file."""
    if f[0] > BAND[0] + 1e-9 or f[-1] < BAND[1] - 1e-9:
        sys.exit("%s: sweep %.3f-%.3f GHz does not span n78 (%.2f-%.2f GHz)" % (name, f[0], f[-1], BAND[0], BAND[1]))
    lo, hi = np.searchsorted(f, BAND[0] - 1e-9) - 1, np.searchsorted(f, BAND[1] + 1e-9)
    lo, hi = max(lo, 0), min(hi, len(f) - 1)
    gap = float(np.max(np.diff(f[lo:hi + 1])))
    if gap > MAX_GAP_GHZ + 1e-9:
        sys.exit("%s: %.0f MHz gap between samples in or at the edge of n78 (max %.0f MHz)" % (name, gap * 1e3, MAX_GAP_GHZ * 1e3))
    return (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)


def metrics(f, s11, s21, s22, name):
    b = band_samples(f, name)
    out = {}
    for name, s in (("S11", s11), ("S22", s22)):
        d = db(s)
        ok = d <= -10
        out[name + "_worst_in_band_dB"] = float(d[b].max())
        out[name + "_n78_coverage_pct"] = float(100 * ok[b].mean())
        k = int(np.argmin(np.where(b, d, 0)))
        lo = hi = k
        while lo > 0 and ok[lo - 1]:
            lo -= 1
        while hi < len(f) - 1 and ok[hi + 1]:
            hi += 1
        out[name + "_minus10dB_band_GHz"] = [float(f[lo]), float(f[hi])] if ok[k] else None
        out[name + "_min_GHz"] = float(f[int(np.argmin(d))])
    out["isolation_min_dB"] = float(-db(s21)[b].max())
    return out


if not os.path.isdir(DATA) or not glob.glob(os.path.join(DATA, "*.s2p")):
    sys.exit("No measured .s2p found in %s - see the measurement plan for the expected files." % DATA)
meas_path = os.path.join(DATA, "antenna.s2p") if os.path.exists(os.path.join(DATA, "antenna.s2p")) else glob.glob(os.path.join(DATA, "*.s2p"))[0]
fm, m11, m21, m12, m22 = read_touchstone(meas_path)
fs, s11, s21, s12, s22 = read_touchstone(os.path.join(HW, "simulated.s2p"))
tol = [read_touchstone(p) for p in sorted(glob.glob(os.path.join(TOL, "*.s2p")))]
M, S = metrics(fm, m11, m21, m22, os.path.basename(meas_path)), metrics(fs, s11, s21, s22, "simulated.s2p")

summary = {"measured_file": os.path.basename(meas_path), "measured": M, "simulated_hardware_model": S, "checks": []}


def check(name, ok, detail):
    summary["checks"].append({"check": name, "pass": bool(ok), "detail": detail})


check("Port 1 covers n78 (S11 <= -10 dB, 3.3-3.8 GHz)", M["S11_n78_coverage_pct"] == 100,
      "coverage %.0f%%, worst %.2f dB (simulated %.2f dB)" % (M["S11_n78_coverage_pct"], M["S11_worst_in_band_dB"], S["S11_worst_in_band_dB"]))
check("Port 2 covers n78 (S22 <= -10 dB)", M["S22_n78_coverage_pct"] == 100,
      "coverage %.0f%%, worst %.2f dB (simulated %.2f dB)" % (M["S22_n78_coverage_pct"], M["S22_worst_in_band_dB"], S["S22_worst_in_band_dB"]))
check("Isolation >= 30 dB across n78", M["isolation_min_dB"] >= 30,
      "min %.1f dB (simulated %.1f dB)" % (M["isolation_min_dB"], S["isolation_min_dB"]))
recip = float(np.max(np.abs(m21 - m12)))
check("Reciprocity |S21 - S12| < 0.01 (measurement sanity)", recip < 0.01, "max %.4f" % recip)

# Port-1 retuning hint. The port-1 response is broad and flat, so its minimum is not a reliable marker; instead the
# frequency shift is the one that best overlays the whole |S11| curve (3.0-4.1 GHz) on the simulation, and the
# spacer sensitivity comes from the same shift measured on the hardware-model spacer-tolerance runs.
FIT = (3.0, 4.1)


def shift_ghz(f_a, s_a, f_b, s_b):
    """Frequency shift d (GHz) that minimizes the RMS difference between |S_a(f)| and |S_b(f - d)| in dB."""
    grid = np.linspace(FIT[0], FIT[1], 441)
    a = np.interp(grid, f_a, db(s_a))
    shifts = np.arange(-0.3, 0.3001, 0.0025)
    err = [np.sqrt(np.mean((a - np.interp(grid - d, f_b, db(s_b))) ** 2)) for d in shifts]
    return float(shifts[int(np.argmin(err))]), float(min(err))


h_runs = {4.0: 0.0}
for p in glob.glob(os.path.join(TOL, "m2_h1_*.s2p")):
    h = float(re.search(r"h1_(\d+)", p).group(1)) / 100.0
    f_, a11, _, _, _ = read_touchstone(p)
    h_runs[h] = shift_ghz(f_, a11, fs, s11)[0]
# The shift fit compares curves over 3.0-4.1 GHz; np.interp would hold the end values flat outside a shorter sweep
# and bias the fit, so the hint is only given when the measured sweep covers that range.
fit_ok = fm[0] <= FIT[0] + 1e-9 and fm[-1] >= FIT[1] - 1e-9
if not fit_ok:
    summary["port1_retune"] = {"advice": "No spacer hint: the measured sweep (%.2f-%.2f GHz) must cover %.1f-%.1f GHz "
                                         "for the curve fit." % (fm[0], fm[-1], FIT[0], FIT[1])}
if len(h_runs) >= 3 and fit_ok:
    hs = np.array(sorted(h_runs))
    sh = np.array([h_runs[h] for h in hs])
    slope = np.polyfit(hs, sh, 1)[0]                                 # GHz per mm (negative: thicker = lower)
    df, rms = shift_ghz(fm, m11, fs, s11)
    # The response is not linear in the spacer (it moves faster for a thinner spacer), so the spacer height that
    # explains the measured shift is interpolated between the simulated runs, extrapolating with the end slopes.
    order = np.argsort(sh)
    sx, hx = sh[order], hs[order]
    if df < sx[0]:
        h_est = hx[0] + (df - sx[0]) * (hx[1] - hx[0]) / (sx[1] - sx[0])
    elif df > sx[-1]:
        h_est = hx[-1] + (df - sx[-1]) * (hx[-1] - hx[-2]) / (sx[-1] - sx[-2])
    else:
        h_est = float(np.interp(df, sx, hx))
    dh = 4.0 - h_est                         # spacer change that moves the response back onto the simulation
    summary["port1_retune"] = {"shift_GHz": df, "rms_dB_after_shift": rms, "slope_GHz_per_mm": float(slope),
                               "suggested_spacer_change_mm": float(dh)}
    summary["port1_retune"]["advice"] = (
        "Port 1's response sits %.0f MHz %s the simulation. A ground-patch spacer change of %+.2f mm would move it back "
        "(thicker spacer = lower frequency). Check the spacer heights and the FR4 permittivity before shimming."
        % (abs(df) * 1e3, "above" if df > 0 else "below", dh))

# Port-1 stub trim. A thin feed board or under-etch leaves S11 above -10 dB at the lower band edge; a shorter port-1
# open stub restores it (HFSS, batch i4j: 0.72 mm board, 9.5 -> 8.0 mm: -9.96 -> -11.15 dB; with under-etch,
# 9.5 -> 7.75 mm: -9.31 -> -10.74 dB; isolation stays >= 52 dB). A shorter stub raises the frequency of the S11 dip,
# so it helps only when port 1 misses the lower part of n78; copper cannot be put back, so trim in small steps.
LOW_HALF = 3.55
b11 = band_samples(fm, os.path.basename(meas_path))
miss = fm[b11 & (db(m11) > -10)]
if len(miss):
    if miss.max() < LOW_HALF:
        trim = ("Port 1 misses n78 only at the lower edge (%.3f-%.3f GHz): measure the feed board thickness, then shorten "
                "the port-1 open stub from its end in 0.25 mm steps, re-measuring after each (HFSS: 1.5 mm for a 0.72 mm "
                "board, 1.75 mm with under-etch)." % (miss.min(), miss.max()))
    elif miss.min() > LOW_HALF:
        trim = ("Port 1 misses n78 at the upper edge (%.3f-%.3f GHz): do NOT trim the stub (a shorter stub moves the "
                "match further up). Check the spacers and the FR4 permittivity first; a longer stub (copper tape on its "
                "end) moves it down." % (miss.min(), miss.max()))
    else:
        trim = ("Port 1 misses n78 at both edges (%.3f-%.3f GHz): the match is too narrow overall, so a stub trim will "
                "not fix it. Check the assembly (spacers, board thickness, the coax joints) first." % (miss.min(), miss.max()))
    summary["port1_stub_trim"] = {"missing_GHz": [float(miss.min()), float(miss.max())], "advice": trim}

# --- S-parameter figure ---
fig, axes = plt.subplots(1, 3, figsize=(17, 5.2), dpi=200)
for ax, (meas, sim, idx, title) in zip(axes, ((m11, s11, 1, "S11 (Port 1)"), (m22, s22, 4, "S22 (Port 2)"), (m21, s21, 2, "S21 (Isolation)"))):
    if tol:
        stack = np.array([np.interp(fs, t[0], db(t[idx])) for t in tol])
        ax.fill_between(fs, stack.min(0), stack.max(0), color="tab:red", alpha=0.15, label="simulated tolerance spread (%d runs)" % len(tol))
    ax.plot(fs, db(sim), "r", lw=1.8, label="simulated (hardware model)")
    ax.plot(fm, db(meas), "k", lw=2.0, label="measured")
    ax.axvspan(*BAND, color="gold", alpha=0.15)
    ax.axhline(-10 if "S21" not in title else -30, color="k", ls=":", lw=0.8)
    ax.set_xlim(2.8, 4.2)
    ax.set_ylim(-40 if "S21" not in title else -70, 0 if "S21" not in title else -20)
    ax.set_title(title, fontweight="bold")
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("dB")
    ax.grid(True, ls="--", alpha=0.4)
axes[0].legend(fontsize=7.5, loc="lower left")
fig.suptitle("FR4 dual-polarized n78 prototype (Iteration 4): measured vs simulated S-parameters", fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(DATA, "comparison_sparams.png"))
plt.close(fig)

# --- Gain (optional) ---
gain_files = {p: os.path.join(DATA, "gain_%s.csv" % p) for p in ("P1", "P2")}
if any(os.path.exists(g) for g in gain_files.values()):
    fig, ax = plt.subplots(figsize=(7.5, 4.8), dpi=200)
    sim = json.load(open(os.path.join(HW, "simulated_metrics.json")))["far_field"]
    for p, col in (("P1", "tab:blue"), ("P2", "tab:orange")):
        ax.plot(sim[p]["freq_GHz"], sim[p]["broadside_copol_realized_gain_dBi"], color=col, ls="--", marker="o",
                label="%s simulated (broadside co-pol)" % p)
        if os.path.exists(gain_files[p]):
            g = pd.read_csv(gain_files[p])
            ax.plot(g["freq_GHz"], g["gain_dBi"], color=col, lw=2, marker="s", label="%s measured" % p)
            simg = np.interp(g["freq_GHz"], sim[p]["freq_GHz"], sim[p]["broadside_copol_realized_gain_dBi"])
            diff = g["gain_dBi"].values - simg
            check("%s gain within 1.5 dB of simulation" % p, np.all(np.abs(diff) <= 1.5),
                  "measured - simulated: %+.2f to %+.2f dB" % (diff.min(), diff.max()))
    ax.axvspan(*BAND, color="gold", alpha=0.15)
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("Realized gain (dBi)")
    ax.grid(True, ls="--", alpha=0.4)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(DATA, "comparison_gain.png"))
    plt.close(fig)

# --- Patterns (optional) ---
pat_files = sorted(glob.glob(os.path.join(DATA, "pattern_P[12]_[EH]_*.csv")))
if pat_files:
    cuts = {p: pd.read_csv(os.path.join(HW, "farfield_cuts_%s.csv" % p)) for p in ("P1", "P2")}

    def sim_cut(port, plane, freq):
        df = cuts[port]
        phi = PLANES[port][plane]
        key = "Freq='%sGHz' Phi='%s'" % (freq, phi)
        col = lambda q: df[[c for c in df.columns if c.startswith(q) and key in c][0]].values
        eth = col("re(rETheta)") + 1j * col("im(rETheta)")
        eph = col("re(rEPhi)") + 1j * col("im(rEPhi)")
        ph = np.deg2rad(float(phi[:-3]))
        ex = eth * np.cos(ph) - eph * np.sin(ph)
        ey = eth * np.sin(ph) + eph * np.cos(ph)
        co, cx = (ex, ey) if port == "P1" else (ey, ex)
        g = col("dB(RealizedGainTotal)")
        tot = np.abs(eth) ** 2 + np.abs(eph) ** 2
        cod = g + 10 * np.log10(np.abs(co) ** 2 / tot + 1e-15)
        cxd = g + 10 * np.log10(np.abs(cx) ** 2 / tot + 1e-15)
        th = df.iloc[:, 0].values
        return th, cod - cod.max(), cxd - cod.max()

    n = len(pat_files)
    fig, axes = plt.subplots(1, n, figsize=(4.6 * n, 4.6), dpi=170, subplot_kw={"projection": "polar"}, squeeze=False)
    for ax, path in zip(axes[0], pat_files):
        port, plane, freq = re.search(r"pattern_(P[12])_([EH])_([\d.]+)\.csv", os.path.basename(path)).groups()
        m = pd.read_csv(path)
        ref = m["co_dB"].max()
        th, co, cx = sim_cut(port, plane, freq)
        ax.plot(np.deg2rad(th), np.maximum(co, -40), "r", lw=1.4, label="sim co")
        ax.plot(np.deg2rad(th), np.maximum(cx, -40), "r:", lw=1.2, label="sim cross")
        ax.plot(np.deg2rad(m["angle_deg"]), np.maximum(m["co_dB"] - ref, -40), "k", lw=1.8, label="meas co")
        ax.plot(np.deg2rad(m["angle_deg"]), np.maximum(m["cross_dB"] - ref, -40), "k:", lw=1.4, label="meas cross")
        ax.set_theta_zero_location("N")
        ax.set_rlim(-40, 0)
        ax.set_title("%s %s-plane %s GHz" % (port, plane, freq), fontsize=10, fontweight="bold")
    axes[0][0].legend(fontsize=7, loc="lower left", bbox_to_anchor=(-0.15, -0.15))
    fig.tight_layout()
    fig.savefig(os.path.join(DATA, "comparison_patterns.png"))
    plt.close(fig)

json.dump(summary, open(os.path.join(DATA, "comparison_summary.json"), "w"), indent=1)
lines = ["Measured file: " + summary["measured_file"], ""]
for c in summary["checks"]:
    lines.append("[%s] %s: %s" % ("PASS" if c["pass"] else "FAIL", c["check"], c["detail"]))
for key in ("port1_retune", "port1_stub_trim"):
    if key in summary:
        lines += ["", summary[key]["advice"]]
open(os.path.join(DATA, "comparison_summary.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(0 if all(c["pass"] for c in summary["checks"]) else 1)
