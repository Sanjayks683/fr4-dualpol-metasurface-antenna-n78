# -*- coding: utf-8 -*-
r"""
Master Plotting & Verification Script for Iteration 1 (FR4 build)
Location: C:\Users\Slegion\Documents\Ansoft\Iteration_1_FR4\generate_all_champion_plots.py
Inputs are the files exported by Phase7_FarField_Validation.py into this folder, or into the folder
given as the first argument (used for the variants under variants\).
Co/cross-polarization uses Ludwig's third definition: port 1 radiates x-polarization, port 2 y-polarization.
"""

import os
import re
import sys
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

curr_dir = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
BAND = (3.30, 3.80)
F0 = 3.50
CUT_FREQS = ("3.3GHz", "3.5GHz", "3.8GHz")
PORTS = ("P1", "P2")
CO_AXIS = {"P1": "x", "P2": "y"}
# E-plane / H-plane cut angle for each port (x-polarized port 1: E-plane is phi = 0)
PLANES = {"P1": {"E-plane": "0deg", "H-plane": "90deg"}, "P2": {"E-plane": "90deg", "H-plane": "0deg"}}


def path(name):
    return os.path.join(curr_dir, name)


def safe_savefig(fig, name):
    tmp = path(name) + ".tmp.png"
    fig.savefig(tmp)
    os.replace(tmp, path(name))
    plt.close(fig)
    print("   -> Saved: " + name)


def read_s2p(name):
    """Touchstone 2-port reader (MA / DB / RI, any frequency unit)."""
    scale = {"HZ": 1e-9, "KHZ": 1e-6, "MHZ": 1e-3, "GHZ": 1.0}
    unit, fmt, rows = "GHZ", "MA", []
    with open(path(name)) as f:
        for line in f:
            s = line.strip()
            if s.startswith("#"):
                tok = s[1:].upper().split()
                unit, fmt = tok[0], tok[2]
                continue
            if not s or s.startswith("!"):
                continue
            rows.append([float(x) for x in s.split()[:9]])
    a = np.array(rows)
    pairs = a[:, 1:].reshape(len(a), 4, 2)
    if fmt == "MA":
        s = pairs[..., 0] * np.exp(1j * np.deg2rad(pairs[..., 1]))
    elif fmt == "DB":
        s = 10 ** (pairs[..., 0] / 20) * np.exp(1j * np.deg2rad(pairs[..., 1]))
    else:
        s = pairs[..., 0] + 1j * pairs[..., 1]
    # Touchstone 2-port order: S11 S21 S12 S22
    return a[:, 0] * scale[unit], s[:, 0], s[:, 1], s[:, 2], s[:, 3]


def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-12))


def parse_columns(df):
    """Map each HFSS export column to (quantity, {key: value}) e.g. ('dB(GainTotal)', {'Freq': '3.5GHz', 'Phi': '0deg'})."""
    out = {}
    for c in df.columns[1:]:
        quantity = c.split(" [")[0].split(" - ")[0].strip()
        keys = dict(re.findall(r"(\w+)='([^']*)'", c))
        out[c] = (quantity, keys)
    return out


def column(df, quantity, **keys):
    for c, (q, k) in parse_columns(df).items():
        if q == quantity and all(k.get(name) == val for name, val in keys.items()):
            return df[c].values
    raise KeyError("{} {} not in export".format(quantity, keys))


def ludwig3(df, phi_deg, **keys):
    """Return (co-x, co-y) power fractions of the total field from complex rETheta / rEPhi."""
    eth = column(df, "re(rETheta)", **keys) + 1j * column(df, "im(rETheta)", **keys)
    eph = column(df, "re(rEPhi)", **keys) + 1j * column(df, "im(rEPhi)", **keys)
    phi = np.deg2rad(phi_deg)
    ex = eth * np.cos(phi) - eph * np.sin(phi)
    ey = eth * np.sin(phi) + eph * np.cos(phi)
    tot = np.abs(eth) ** 2 + np.abs(eph) ** 2
    return np.abs(ex) ** 2 / tot, np.abs(ey) ** 2 / tot


def hpbw(theta, gain_db):
    """Contiguous -3 dB width around the main-lobe peak (|theta| <= 90)."""
    k = int(np.argmax(np.where(np.abs(theta) <= 90, gain_db, -np.inf)))
    level = gain_db[k] - 3.0
    lo = hi = k
    while lo > 0 and gain_db[lo - 1] >= level:
        lo -= 1
    while hi < len(theta) - 1 and gain_db[hi + 1] >= level:
        hi += 1
    return theta[hi] - theta[lo], theta[lo], theta[hi]


print("==================================================================")
print("   REGENERATING ALL ITERATION 1 (FR4) PLOTS & METRICS")
print("==================================================================")
metrics = {}
lines = []

# --- 1. S-parameters, isolation, ECC ---
print("[1/5] S-parameters, Smith chart and ECC...")
freq, s11, s21, s12, s22 = read_s2p("DualPol_Patch_3p5GHz_Iteration1_FR4.s2p")
band = (freq >= BAND[0] - 1e-9) & (freq <= BAND[1] + 1e-9)
i0 = int(np.argmin(np.abs(freq - F0)))
ecc = np.abs(np.conj(s11) * s12 + np.conj(s21) * s22) ** 2 / (
    (1 - np.abs(s11) ** 2 - np.abs(s21) ** 2) * (1 - np.abs(s22) ** 2 - np.abs(s12) ** 2))


def matched_band(sxx_db):
    """Contiguous S <= -10 dB band containing the minimum closest to 3.5 GHz."""
    ok = sxx_db <= -10
    if not ok[i0]:
        return None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(freq) - 1 and ok[hi + 1]:
        hi += 1
    return freq[lo], freq[hi]


for name, s in (("S11", s11), ("S22", s22)):
    sdb = db(s)
    mb = matched_band(sdb)
    metrics[name] = {
        "at_3p5_dB": round(float(sdb[i0]), 2),
        "worst_in_band_dB": round(float(sdb[band].max()), 2),
        "band_coverage_pct": round(float(100 * np.mean(sdb[band] <= -10)), 1),
        "minus10dB_band_GHz": [round(float(mb[0]), 3), round(float(mb[1]), 3)] if mb else None,
        "fractional_bw_pct": round(float(200 * (mb[1] - mb[0]) / (mb[1] + mb[0])), 1) if mb else 0.0,
    }
metrics["S21"] = {
    "at_3p5_dB": round(float(db(s21)[i0]), 2),
    "worst_isolation_in_band_dB": round(float(-db(s21)[band].max()), 2),
    "best_isolation_in_band_dB": round(float(-db(s21)[band].min()), 2),
}
metrics["ECC_max_in_band"] = float("%.2e" % ecc[band].max())
metrics["consistency"] = {"reciprocity_max_abs_S21_minus_S12": float("%.2e" % np.max(np.abs(s21 - s12)))}
z_in = 50 * (1 + np.array([s11[i0], s22[i0]])) / (1 - np.array([s11[i0], s22[i0]]))
metrics["Zin_3p5_ohm"] = {"P1": [round(z_in[0].real, 1), round(z_in[0].imag, 1)],
                          "P2": [round(z_in[1].real, 1), round(z_in[1].imag, 1)]}

fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
ax.plot(freq, db(s11), label='S11 (Port 1, x-pol)', color='#1f77b4', linewidth=2.2)
ax.plot(freq, db(s22), label='S22 (Port 2, y-pol)', color='#2ca02c', linewidth=2, linestyle='--')
ax.plot(freq, db(s21), label='S21 (Inter-Port Coupling)', color='#d62728', linewidth=2.4)
ax.axhline(-10, color='gray', linestyle=':', label='-10 dB')
ax.axhline(-30, color='purple', linestyle=':', label='-30 dB isolation target')
ax.axvspan(*BAND, color='gold', alpha=0.15, label='5G NR n78 (3.30 - 3.80 GHz)')
ax.set_title('Iteration 1 (FR4): S-Parameters', fontsize=13, fontweight='bold')
ax.set_xlabel('Frequency (GHz)', fontsize=11)
ax.set_ylabel('Magnitude (dB)', fontsize=11)
ax.set_xlim(freq.min(), freq.max())
ax.set_ylim(min(-60, np.floor(db(s21).min() / 10) * 10), 2)
ax.grid(True, linestyle='--', alpha=0.5)
ax.legend(loc='lower left', fontsize=8.5)
fig.tight_layout()
safe_savefig(fig, "s_parameters_plot_Iteration1_FR4.png")

# Smith chart
fig, ax = plt.subplots(figsize=(6.5, 6.5), dpi=300)
t = np.linspace(0, 2 * np.pi, 500)
ax.plot(np.cos(t), np.sin(t), 'k', lw=1)
for r in (0.2, 0.5, 1, 2, 5):
    ax.plot(r / (1 + r) + np.cos(t) / (1 + r), np.sin(t) / (1 + r), color='0.82', lw=0.6)
for x in (0.2, 0.5, 1, 2, 5):
    for sgn in (1, -1):
        pts = 1 + np.cos(t) / x + 1j * (sgn / x + np.sin(t) / x)
        pts = pts[np.abs(pts) <= 1.0001]
        ax.plot(pts.real, pts.imag, '.', color='0.85', ms=0.8)
ax.plot([-1, 1], [0, 0], color='0.82', lw=0.6)
ax.plot(0.3162 * np.cos(t), 0.3162 * np.sin(t), 'g--', lw=1, label='|S| = -10 dB')
for s, col, lab in ((s11, '#1f77b4', 'S11'), (s22, '#2ca02c', 'S22')):
    ax.plot(s.real, s.imag, color=col, lw=0.8, alpha=0.45)
    ax.plot(s.real[band], s.imag[band], color=col, lw=2.4, label=lab + ' (3.3 - 3.8 GHz)')
    for fq in (3.3, 3.5, 3.8):
        k = int(np.argmin(np.abs(freq - fq)))
        ax.plot(s.real[k], s.imag[k], 'o', color=col, ms=4)
        ax.annotate('%.1f' % fq, (s.real[k], s.imag[k]), fontsize=7, xytext=(3, 3), textcoords='offset points')
ax.set_aspect('equal')
ax.set_xlim(-1.05, 1.05)
ax.set_ylim(-1.05, 1.05)
ax.axis('off')
ax.legend(loc='lower left', fontsize=8)
ax.set_title('Iteration 1 (FR4): Input Reflection (Smith Chart)', fontsize=11, fontweight='bold')
safe_savefig(fig, "smith_chart_Iteration1_FR4.png")

# --- 2. Gain & efficiency vs frequency ---
print("[2/5] Gain and efficiency vs frequency...")
gain_fig, (ax_g, ax_e) = plt.subplots(1, 2, figsize=(13, 5), dpi=300)
metrics["far_field"] = {}
for port, col in zip(PORTS, ('#1f77b4', '#2ca02c')):
    ap = pd.read_csv(path("antenna_parameters_%s.csv" % port))
    bs = pd.read_csv(path("broadside_%s.csv" % port))
    f_ff = ap.iloc[:, 0].values

    def ap_col(name):
        return ap[[c for c in ap.columns if c.startswith(name + " ")][0]].values.astype(float)

    peak_rg = 10 * np.log10(ap_col("PeakRealizedGain"))
    eta_rad = ap_col("RadiationEfficiency")
    eta_tot = ap_col("RadiatedPower") / ap_col("IncidentPower")
    co_frac, cross_frac = ludwig3(bs, 0.0, Theta="0deg", Phi="0deg")
    if CO_AXIS[port] == "y":
        co_frac, cross_frac = cross_frac, co_frac
    rg_bs = column(bs, "dB(RealizedGainTotal)", Theta="0deg", Phi="0deg")
    co_bs = rg_bs + 10 * np.log10(co_frac)
    xpd_bs = 10 * np.log10(co_frac / cross_frac)

    ax_g.plot(f_ff, peak_rg, 'o-', color=col, label='%s peak realized gain' % port)
    ax_g.plot(f_ff, co_bs, 's--', color=col, alpha=0.7, label='%s broadside co-pol realized gain' % port)
    ax_e.plot(f_ff, 100 * eta_rad, 'o-', color=col, label='%s radiation efficiency' % port)
    ax_e.plot(f_ff, 100 * eta_tot, 's--', color=col, alpha=0.7, label='%s total efficiency (incl. mismatch)' % port)

    # Power balance: accepted power from the far-field solution vs 1 - |Sii|^2 - |Sji|^2 from the network data
    s_ii, s_ji = (s11, s21) if port == "P1" else (s22, s12)
    k_ff = [int(np.argmin(np.abs(freq - fx))) for fx in f_ff]
    p_acc_net = 1 - np.abs(s_ii[k_ff]) ** 2 - np.abs(s_ji[k_ff]) ** 2
    p_acc_ff = ap_col("AcceptedPower") / ap_col("IncidentPower")
    metrics.setdefault("consistency", {})["power_balance_max_abs_error_" + port] = float("%.2e" % np.max(np.abs(p_acc_ff - p_acc_net)))

    metrics["far_field"][port] = {
        "freq_GHz": [round(float(x), 3) for x in f_ff],
        "peak_realized_gain_dBi": [round(float(x), 2) for x in peak_rg],
        "broadside_copol_realized_gain_dBi": [round(float(x), 2) for x in co_bs],
        "broadside_XPD_dB": [round(float(x), 1) for x in xpd_bs],
        "radiation_efficiency_pct": [round(float(100 * x), 1) for x in eta_rad],
        "total_efficiency_pct": [round(float(100 * x), 1) for x in eta_tot],
    }

for ax, title, ylab in ((ax_g, 'Realized Gain vs Frequency', 'Realized Gain (dBi)'),
                        (ax_e, 'Efficiency vs Frequency', 'Efficiency (%)')):
    ax.axvspan(*BAND, color='gold', alpha=0.12)
    ax.set_title(title, fontsize=11, fontweight='bold')
    ax.set_xlabel('Frequency (GHz)')
    ax.set_ylabel(ylab)
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.legend(fontsize=8)
ax_e.set_ylim(0, 100)
gain_fig.tight_layout()
safe_savefig(gain_fig, "gain_efficiency_vs_frequency_FR4.png")

# --- 3. Principal-plane co/cross-pol patterns ---
print("[3/5] Co/cross-polarization patterns...")
pat_fig = plt.figure(figsize=(13, 12), dpi=300)
styles = {"3.3GHz": ('-', 1.4), "3.5GHz": ('-', 2.4), "3.8GHz": ('-', 1.4)}
colors = {"3.3GHz": '#9467bd', "3.5GHz": '#1f77b4', "3.8GHz": '#ff7f0e'}
for row, port in enumerate(PORTS):
    cuts = pd.read_csv(path("farfield_cuts_%s.csv" % port))
    theta = cuts.iloc[:, 0].values.astype(float)
    order = np.argsort(theta)
    theta = theta[order]
    metrics["far_field"][port]["cuts"] = {}
    for colnum, (plane, phi) in enumerate(PLANES[port].items()):
        ax = pat_fig.add_subplot(2, 2, 2 * row + colnum + 1, projection='polar')
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)
        for fq in CUT_FREQS:
            rg = column(cuts, "dB(RealizedGainTotal)", Freq=fq, Phi=phi)[order]
            fx, fy = ludwig3(cuts, float(phi[:-3]), Freq=fq, Phi=phi)
            fx, fy = fx[order], fy[order]
            co, cross = (fx, fy) if CO_AXIS[port] == "x" else (fy, fx)
            co_db = rg + 10 * np.log10(co)
            cross_db = rg + 10 * np.log10(np.maximum(cross, 1e-12))
            ls, lw = styles[fq]
            ax.plot(np.deg2rad(theta), np.clip(co_db, -30, 12), ls, color=colors[fq], lw=lw, label='Co-pol %s' % fq)
            if fq == "3.5GHz":
                ax.plot(np.deg2rad(theta), np.clip(cross_db, -30, 12), '--', color='#d62728', lw=1.4, label='Cross-pol 3.5GHz')
            width, lo, hi = hpbw(theta, co_db)
            i_front = int(np.argmin(np.abs(theta)))
            i_back = int(np.argmin(np.abs(np.abs(theta) - 180)))
            metrics["far_field"][port]["cuts"]["%s %s" % (plane, fq)] = {
                "HPBW_deg": round(float(width), 0),
                "broadside_copol_dBi": round(float(co_db[i_front]), 2),
                "front_to_back_dB": round(float(rg[i_front] - rg[i_back]), 1),
                "max_cross_within_HPBW_rel_dB": round(float(np.max((cross_db - co_db[i_front])[(theta >= lo) & (theta <= hi)])), 1),
            }
        ax.set_ylim(-30, 12)
        ax.set_yticks([-20, -10, 0, 10])
        ax.set_title("Port %s (%s-pol) - %s (phi = %s)" % (port[-1], CO_AXIS[port], plane, phi[:-3]),
                     fontsize=10, fontweight='bold', pad=14)
        ax.legend(loc='lower center', bbox_to_anchor=(0.5, -0.32), fontsize=7.5, ncol=2)
pat_fig.suptitle("Iteration 1 (FR4): Realized-Gain Patterns, Ludwig-3 Co/Cross-Polarization (dBi)", fontsize=13, fontweight='bold')
pat_fig.tight_layout()
safe_savefig(pat_fig, "radiation_patterns_FR4.png")

# --- 4. 3D realized gain from the full-sphere export ---
print("[4/5] 3D realized gain (simulated full sphere)...")
sph = pd.read_csv(path("farfield_3d_P1.csv"))
th = sph.iloc[:, 0].values.astype(float)
phis = []
vals = []
for c, (q, k) in parse_columns(sph).items():
    phis.append(float(k["Phi"][:-3]))
    vals.append(sph[c].values.astype(float))
o = np.argsort(phis)
PHI = np.deg2rad(np.array(phis)[o])
R_dB = np.array(vals)[o]                      # shape (n_phi, n_theta)
THETA, PHI_G = np.meshgrid(np.deg2rad(th), PHI)
R = np.clip(R_dB, -25, 12) + 25
X, Y, Z = R * np.sin(THETA) * np.cos(PHI_G), R * np.sin(THETA) * np.sin(PHI_G), R * np.cos(THETA)
norm = plt.Normalize(vmin=-15, vmax=max(8.0, R_dB.max()))
fig3d = plt.figure(figsize=(9, 8), dpi=300)
ax3d = fig3d.add_subplot(1, 1, 1, projection='3d')
ax3d.plot_surface(X, Y, Z, facecolors=plt.cm.jet(norm(R_dB)), shade=False, rstride=1, cstride=1, alpha=0.95)
ff1 = metrics["far_field"]["P1"]
k35 = ff1["freq_GHz"].index(3.5)
ax3d.set_title("3D Realized Gain, Port 1 excited (f = 3.50 GHz, HFSS full sphere)\n"
               "Peak Realized Gain: {:.2f} dBi | Radiation eff. {:.1f}% | Total eff. {:.1f}%".format(
                   ff1["peak_realized_gain_dBi"][k35], ff1["radiation_efficiency_pct"][k35], ff1["total_efficiency_pct"][k35]),
               fontsize=10.5, fontweight='bold', pad=20)
ax3d.set_xlabel("X")
ax3d.set_ylabel("Y")
ax3d.set_zlabel("Z (Broadside)")
ax3d.view_init(elev=25, azim=45)
m = plt.cm.ScalarMappable(cmap=plt.cm.jet, norm=norm)
m.set_array(R_dB)
plt.colorbar(m, ax=ax3d, shrink=0.6, pad=0.1).set_label("Realized Gain (dBi)")
safe_savefig(fig3d, "radiation_pattern_3d_gain_FR4.png")

# --- 5. Metrics files ---
print("[5/5] Writing metrics...")
with open(path("metrics_Iteration1_FR4.json"), "w") as f:
    json.dump(metrics, f, indent=2)


def fmt_band(m):
    return "{:.3f}-{:.3f} GHz ({:.1f}%)".format(*m["minus10dB_band_GHz"], m["fractional_bw_pct"]) if m["minus10dB_band_GHz"] else "none at 3.5 GHz"


lines += [
    "Iteration 1 (FR4) metrics computed from exported HFSS data",
    "S11: {:.2f} dB at 3.5 GHz, worst in n78 {:.2f} dB, n78 coverage {:.0f}%, -10 dB band {}".format(
        metrics["S11"]["at_3p5_dB"], metrics["S11"]["worst_in_band_dB"], metrics["S11"]["band_coverage_pct"], fmt_band(metrics["S11"])),
    "S22: {:.2f} dB at 3.5 GHz, worst in n78 {:.2f} dB, n78 coverage {:.0f}%, -10 dB band {}".format(
        metrics["S22"]["at_3p5_dB"], metrics["S22"]["worst_in_band_dB"], metrics["S22"]["band_coverage_pct"], fmt_band(metrics["S22"])),
    "Isolation: {:.2f} dB at 3.5 GHz, worst in n78 {:.2f} dB".format(-metrics["S21"]["at_3p5_dB"], metrics["S21"]["worst_isolation_in_band_dB"]),
    "ECC (from S-parameters), max in n78: {:.1e}".format(metrics["ECC_max_in_band"]),
    "Consistency: reciprocity max|S21-S12| = {:.1e}; power balance max error P1 {:.1e}, P2 {:.1e} (fraction of 1 W)".format(
        metrics["consistency"]["reciprocity_max_abs_S21_minus_S12"],
        metrics["consistency"]["power_balance_max_abs_error_P1"], metrics["consistency"]["power_balance_max_abs_error_P2"]),
]
for port in PORTS:
    ff = metrics["far_field"][port]
    lines.append("{}: peak realized gain {} dBi; broadside co-pol {} dBi; XPD {} dB; rad. eff {} %; total eff {} % (at {} GHz)".format(
        port, ff["peak_realized_gain_dBi"], ff["broadside_copol_realized_gain_dBi"], ff["broadside_XPD_dB"],
        ff["radiation_efficiency_pct"], ff["total_efficiency_pct"], ff["freq_GHz"]))
    for key, cut in ff["cuts"].items():
        lines.append("    {} {}: HPBW {:.0f} deg, F/B {:.1f} dB, max cross-pol within HPBW {:.1f} dB below broadside co-pol".format(
            port, key, cut["HPBW_deg"], cut["front_to_back_dB"], -cut["max_cross_within_HPBW_rel_dB"]))
with open(path("metrics_Iteration1_FR4.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\n" + "\n".join(lines))
