r"""
Figures for the conference-paper draft (IEEE two-column format), built from the project's HFSS exports.
Location: C:\Users\Slegion\Documents\Ansoft\paper\make_paper_figures.py
Run:      py -3.11 paper\make_paper_figures.py      ->  paper\figures\*.pdf (vector) and *.png (preview)
Colours: validated categorical slots 1-3 (blue, orange, aqua; all-pairs CVD dE >= 9.2), always paired with line
styles and legends so every figure also reads in grayscale.
"""
import importlib.util
import json
import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FR4 = os.path.join(ROOT, "Iteration_1_FR4")
HW = os.path.join(FR4, "prefab_check", "prefab")
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)
S2P = "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p"
BLUE, ORANGE, AQUA, INK, MUTED = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#8a8a85"
BAND = (3.3, 3.8)
plt.rcParams.update({"font.size": 8, "font.family": "serif", "axes.linewidth": 0.6, "lines.linewidth": 1.4,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "legend.fontsize": 6.8,
                     "legend.frameon": False, "axes.grid": True, "grid.color": "#dddddd", "grid.linewidth": 0.5,
                     "savefig.bbox": "tight", "savefig.pad_inches": 0.02})
SINGLE, DOUBLE = 3.5, 7.16

spec = importlib.util.spec_from_file_location("cm", os.path.join(FR4, "circuit_model", "circuit_model.py"))
cm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cm)
V = dict(cm.V, **{k: float(v[:-2]) for k, v in cm.ns["HARDWARE_VARS"] if v.endswith("mm")})


def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-12))


def sp(folder):
    a = cm.read_s2p(os.path.join(folder, S2P))
    f = a[:, 0]
    c = lambda i: a[:, i] * np.exp(1j * np.deg2rad(a[:, i + 1]))
    return f, c(1), c(3), c(7)


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, name + "." + ext), dpi=300)
    plt.close(fig)
    print("saved", name)


def shade(ax):
    ax.axvspan(*BAND, color="#f2e6b8", alpha=0.45, lw=0, zorder=0)


# --- Fig. 1: geometry ---
fig, (a1, a2) = plt.subplots(1, 2, figsize=(DOUBLE, 3.1), gridspec_kw={"width_ratios": [1.0, 1.15]})
H = V["gnd_size"] / 2
y1 = cm.ns["SLOT1_Y_MM"]
a1.add_patch(plt.Polygon([(-H, -H), (H, -H), (H, H), (-H, H)], fc="#f1ead8", ec=INK, lw=0.6))
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        x0 = i * (V["ms_wx"] + V["ms_gap"]) - V["ms_wx"] / 2
        y0 = j * (V["ms_wy"] + V["ms_gap"]) - V["ms_wy"] / 2
        a1.add_patch(plt.Rectangle((x0, y0), V["ms_wx"], V["ms_wy"], fc="none", ec=MUTED, lw=0.6, ls="--"))
a1.add_patch(plt.Rectangle((-V["patch_l"] / 2, -V["patch_w"] / 2), V["patch_l"], V["patch_w"], fc="none", ec="#b8860b", lw=1.2))
a1.add_patch(plt.Rectangle((-V["slot1_w"] / 2, y1 - V["slot1_l"] / 2), V["slot1_w"], V["slot1_l"], fc=INK, ec="none"))
for ye in (y1 - V["slot1_l"] / 2, y1 + V["slot1_l"] / 2):
    a1.add_patch(plt.Rectangle((-V["slot1_arm"] / 2, ye - V["slot1_w"] / 2), V["slot1_arm"], V["slot1_w"], fc=INK, ec="none"))
a1.add_patch(plt.Rectangle((-V["slot2_l"] / 2, V["slot2_y"] - V["slot2_w"] / 2), V["slot2_l"], V["slot2_w"], fc=INK, ec="none"))
# coax feed: semi-rigid coax under the feed board (grey) up to a short microstrip (colour); port 2 has a launch pad
xj, yj, gap, od = -V["ms_len1"], V["slot2_y"] + V["ms_len2"], V["coax_gap"], V["coax_od"]
a1.add_patch(plt.Rectangle((-H, y1 - od / 2), H + xj - gap, od, fc="#bdbdbd", ec=INK, lw=0.4))
a1.add_patch(plt.Rectangle((-od / 2, yj + gap), od, H - yj - gap, fc="#bdbdbd", ec=INK, lw=0.4))
a1.plot([xj, V["stub1_l"]], [y1, y1], color=BLUE, lw=2.2, solid_capstyle="butt")
a1.plot([0, 0], [V["slot2_y"] - V["stub2_l"], yj], color=ORANGE, lw=2.2, solid_capstyle="butt")
a1.add_patch(plt.Rectangle((-V["pad2_w"] / 2, yj - V["pad_l"]), V["pad2_w"], V["pad_l"], fc=ORANGE, ec="none"))
a1.text(-H + 1.5, y1 + 2.0, "coax (below)", fontsize=6.0, color=MUTED)
a1.axvline(0, color="#c0392b", lw=0.6, ls=":")
a1.annotate("Port 1", (-H, y1), (-H + 2, y1 - 9), fontsize=7.5, arrowprops=dict(arrowstyle="->", lw=0.6))
a1.annotate("Port 2", (0, H), (6, H - 5), fontsize=7.5, arrowprops=dict(arrowstyle="->", lw=0.6))
a1.text(1.0, -H + 2, "symmetry\nplane x = 0", color="#c0392b", fontsize=6.5)
a1.text(V["slot2_l"] / 2 + 0.8, V["slot2_y"] + 1, "slot 2", fontsize=6.5)
a1.text(1.6, y1 - 4, "slot 1", fontsize=6.5)
a1.text(-H + 1.5, H - 4, "70 x 70 mm", fontsize=6.5)
a1.set_xlim(-H - 2, H + 2)
a1.set_ylim(-H - 2, H + 2)
a1.set_aspect("equal")
a1.set_xlabel("x (mm)")
a1.set_ylabel("y (mm)")
a1.grid(False)
a1.set_title("(a) top view", fontsize=8)
layers = [(-V["sub1_h"], V["sub1_h"], "#9cc58a", "feed board, FR4 0.8 mm"),
          (V["air_h1"], V["sub2_h"], "#9cc58a", "patch board, FR4 0.8 mm"),
          (V["air_h1"] + V["sub2_h"] + V["air_gap"], V["sub3_h"], "#9cc58a", "metasurface board, FR4 0.8 mm")]
for z, t, c, lab in layers:
    a2.add_patch(plt.Rectangle((-H, z), 2 * H, t, fc=c, ec=INK, lw=0.5))
    a2.text(H + 2, z + t / 2, lab, va="center", fontsize=6.5)
a2.plot([-H, H], [0, 0], color="#b8860b", lw=1.6)
a2.plot([xj, V["stub1_l"]], [-V["sub1_h"], -V["sub1_h"]], color=BLUE, lw=1.6)
a2.add_patch(plt.Rectangle((-H, -V["sub1_h"] - od), H + xj - gap, od, fc="#bdbdbd", ec=INK, lw=0.4))
a2.text(-H + 1, -V["sub1_h"] - od - 0.25, "semi-rigid coax (port 1)", va="top", fontsize=6.0, color=MUTED)
a2.plot([-V["patch_l"] / 2, V["patch_l"] / 2], [V["air_h1"], V["air_h1"]], color="#b8860b", lw=1.6)
zms = V["air_h1"] + V["sub2_h"] + V["air_gap"]
for i in (-1, 0, 1):
    x0 = i * (V["ms_wx"] + V["ms_gap"]) - V["ms_wx"] / 2
    a2.plot([x0, x0 + V["ms_wx"]], [zms, zms], color="#b8860b", lw=1.6)
a2.text(H + 2, 0.15, "ground plane with slots", va="bottom", fontsize=6.5)
a2.text(H + 2, V["air_h1"] / 2, "air 4.0 mm", va="center", fontsize=6.5, color=MUTED)
a2.text(H + 2, V["air_h1"] + V["sub2_h"] + V["air_gap"] / 2, "air 4.5 mm", va="center", fontsize=6.5, color=MUTED)
a2.text(0, V["air_h1"] - 0.25, "patch (underside)", ha="center", va="top", fontsize=6.3)
a2.text(0, zms - 0.25, "3x3 metasurface (underside)", ha="center", va="top", fontsize=6.3)
a2.set_xlim(-H - 2, H + 60)
a2.set_ylim(-4.6, 11.5)
a2.set_xlabel("x (mm)")
a2.set_ylabel("z (mm)")
a2.grid(False)
a2.set_title("(b) stack-up (total height 10.9 mm, 0.127 $\\lambda_0$)", fontsize=8)
save(fig, "fig1_geometry")

# --- Fig. 2: S-parameters, hardware model vs design model ---
fd, d11, d21, d22 = sp(FR4)
fh, h11, h21, h22 = sp(HW)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(SINGLE, 4.0), sharex=True)
for ax in (a1, a2):
    shade(ax)
a1.plot(fh, db(h11), color=BLUE, ls="-", label="$|S_{11}|$ hardware model")
a1.plot(fh, db(h22), color=ORANGE, ls="-.", label="$|S_{22}|$ hardware model")
a1.plot(fd, db(d11), color=BLUE, ls=":", lw=1.0, label="$|S_{11}|$ design model")
a1.plot(fd, db(d22), color=ORANGE, ls=":", lw=1.0, label="$|S_{22}|$ design model")
a1.axhline(-10, color=INK, lw=0.6, ls="--")
a1.set_ylim(-40, 0)
a1.set_ylabel("Reflection (dB)")
a1.legend(loc="lower left", ncol=1)
a2.plot(fh, db(h21), color=AQUA, ls="-", label="$|S_{21}|$ hardware model")
a2.plot(fd, db(d21), color=AQUA, ls=":", lw=1.0, label="$|S_{21}|$ design model")
a2.axhline(-40, color=INK, lw=0.6, ls="--")
a2.set_ylim(-70, -30)
a2.set_ylabel("Coupling (dB)")
a2.set_xlabel("Frequency (GHz)")
a2.set_xlim(2.8, 4.2)
a2.legend(loc="lower left")
save(fig, "fig2_sparams")

# --- Fig. 3: equivalent circuit vs HFSS, and stub-length prediction ---
res = json.load(open(os.path.join(FR4, "circuit_model", "circuit_model_results.json")))
ref = cm.read_s2p(os.path.join(FR4, S2P))
fig, (a1, a2) = plt.subplots(2, 1, figsize=(SINGLE, 4.2))
for port, col, ls in (("P1", BLUE, "-"), ("P2", ORANGE, "-.")):
    f, S = cm.s_param(ref, port)
    p = [res["ports"][port]["params"][k] for k in cm.PNAMES]
    Zs = cm.to_slot_plane(f, S, cm.PORTS[port]["line"])
    Zm = cm.model(f, p, cm.PORTS[port]["stub"])
    a1.plot(f / 1e9, Zs.real, color=col, ls=ls, label="R, %s (HFSS)" % port)
    a1.plot(f / 1e9, Zm.real, color=INK, ls=":", lw=0.9)
    a1.plot(f / 1e9, Zs.imag, color=col, ls=ls, lw=0.9, alpha=0.7, label="X, %s (HFSS)" % port)
    a1.plot(f / 1e9, Zm.imag, color=INK, ls=":", lw=0.9)
a1.plot([], [], color=INK, ls=":", lw=0.9, label="circuit model")
shade(a1)
a1.axhline(0, color=INK, lw=0.5)
a1.set_xlim(2.8, 4.2)
a1.set_ylabel("Impedance at slot ($\\Omega$)")
a1.set_ylim(-45, 135)
a1.legend(loc="upper left", ncol=3, fontsize=5.8, columnspacing=0.8, handlelength=1.8)
a1.set_title("(a) impedance referred to the slot centre", fontsize=8)
rd = os.path.join(FR4, "circuit_model", "hfss_runs")
f, S = cm.s_param(ref, "P1")
shade(a2)
s1 = cm.ANALYSIS_STUB["stub1_l"]
a2.plot(f / 1e9, db(S), color=INK, lw=1.6, label="HFSS, %g mm (design)" % s1)
for tag, val, col, ls in (("c2_stub1_35", s1 - 1.0, BLUE, "-"), ("c2_stub1_55", s1 + 1.0, ORANGE, "-.")):
    pth = os.path.join(rd, tag + ".s2p")
    if not os.path.exists(pth):
        continue
    fr, Sr = cm.s_param(cm.read_s2p(pth), "P1")
    p = [res["ports"]["P1"]["params"][k] for k in cm.PNAMES]
    Sm = cm.to_port(fr, cm.model(fr, p, val * 1e-3), cm.PORTS["P1"]["line"])
    a2.plot(fr / 1e9, db(Sr), color=col, ls=ls, label="HFSS, %g mm" % val)
    a2.plot(fr / 1e9, db(Sm), color=col, ls=":", lw=1.0, label="circuit, %g mm" % val)
a2.axhline(-10, color=INK, lw=0.6, ls="--")
a2.set_ylim(-44, 0)
a2.set_xlim(2.8, 4.2)
a2.set_xlabel("Frequency (GHz)")
a2.set_ylabel("$|S_{11}|$ (dB)")
a2.legend(loc="lower left", fontsize=5.8)
a2.set_title("(b) port-1 stub length $l_{s1}$: circuit prediction, no refit", fontsize=8)
fig.tight_layout(h_pad=0.6)
save(fig, "fig3_circuit")

# --- Fig. 4: radiation patterns at 3.5 GHz (hardware model, Ludwig-3 co/cross) ---
PLANES = {"P1": {"E": "0deg", "H": "90deg"}, "P2": {"E": "90deg", "H": "0deg"}}


def cut(port, plane, freq="3.5"):
    df = pd.read_csv(os.path.join(HW, "farfield_cuts_%s.csv" % port))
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
    return df.iloc[:, 0].values, g + 10 * np.log10(np.abs(co) ** 2 / tot + 1e-15), g + 10 * np.log10(np.abs(cx) ** 2 / tot + 1e-15)


fig, axes = plt.subplots(1, 4, figsize=(DOUBLE, 2.15), subplot_kw={"projection": "polar"})
floor, top = -30, 10
for ax, (port, plane) in zip(axes, (("P1", "E"), ("P1", "H"), ("P2", "E"), ("P2", "H"))):
    th, co, cx = cut(port, plane)
    col = BLUE if port == "P1" else ORANGE
    ax.plot(np.deg2rad(th), np.clip(co, floor, top), color=col, lw=1.3, label="co-pol")
    ax.plot(np.deg2rad(th), np.clip(cx, floor, top), color=INK, lw=0.9, ls="--", label="cross-pol")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_rlim(floor, top)
    ax.set_rticks([-20, -10, 0, 10])
    ax.tick_params(labelsize=5.5, pad=0)
    ax.set_title("Port %s, %s-plane" % (port[1], plane), fontsize=7.5, pad=8)
axes[0].legend(loc="lower left", bbox_to_anchor=(-0.35, -0.25), fontsize=6.2)
fig.tight_layout(w_pad=1.2)
save(fig, "fig4_patterns")

# --- Fig. 5: gain and efficiency (two panels, one axis each) ---
mh = json.load(open(os.path.join(HW, "metrics_Iteration1_FR4.json")))["far_field"]
md = json.load(open(os.path.join(FR4, "metrics_Iteration1_FR4.json")))["far_field"]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(SINGLE, 3.6), sharex=True)
for port, col, mk in (("P1", BLUE, "o"), ("P2", ORANGE, "s")):
    a1.plot(mh[port]["freq_GHz"], mh[port]["peak_realized_gain_dBi"], color=col, marker=mk, ms=4, label="port %s, hardware model" % port[1])
    a1.plot(md[port]["freq_GHz"], md[port]["peak_realized_gain_dBi"], color=col, marker=mk, ms=3, mfc="white", ls=":", lw=1.0,
            label="port %s, design model" % port[1])
    a2.plot(mh[port]["freq_GHz"], mh[port]["radiation_efficiency_pct"], color=col, marker=mk, ms=4)
    a2.plot(md[port]["freq_GHz"], md[port]["radiation_efficiency_pct"], color=col, marker=mk, ms=3, mfc="white", ls=":", lw=1.0)
a1.set_ylabel("Realized gain (dBi)")
a1.set_ylim(7.5, 9.0)
h, l = a1.get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=2, fontsize=6.2, bbox_to_anchor=(0.55, 1.07))
a2.set_ylabel("Radiation efficiency (%)")
a2.set_ylim(78, 92)
a2.set_xlabel("Frequency (GHz)")
fig.tight_layout(h_pad=0.4)
save(fig, "fig5_gain_efficiency")
