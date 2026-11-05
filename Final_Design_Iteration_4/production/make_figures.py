"""Figures of the Iteration 4 design for the package, the report and the presentation (white background, simulated).

Sources (hardware model: 35 um copper, nylon standoffs, coax feed; HFSS second-order elements, mesh adapted at
3.3 / 3.55 / 3.8 GHz until dS <= 0.005 on two consecutive passes):
  ..\\results\\phase7\\i4_final_dx085\\   S-parameters, gain/efficiency, principal-plane cuts
  ..\\results\\i4g\\                       the 19 tolerance runs (tolerance.png)
  i4_design.py (the solved project's values)   geometry
Writes figures\\geometry.png, gain_efficiency.png, patterns.png, tolerance.png, and copies reflection_S11_S22.png and
isolation_S12.png from ..\\figures (the separate paper-style plots of ..\\scripts\\plot_separate_sparams.py).
"""
import glob
import json
import os
import re
import shutil

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
import numpy as np
import pandas as pd

import i4_design as d

HERE = d.HERE
EXP = os.path.dirname(HERE)
SRC = os.path.join(EXP, "results", "phase7", "i4_final_dx085")
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)
INK, MUTED, GRID, BAND = "#14213D", "#6b7785", "#e4e7eb", "#f2e6b8"
C1, C2, C3 = "#2a78d6", "#eb6834", "#2f855a"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})
V, Y1, H = d.V, d.SLOT1_Y, d.HALF
X_SEC = -V["ms_len1"] + V["sec1_x0"] + V["sec1_l"]


def style(ax):
    ax.grid(color=GRID, lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


# --- geometry ---
fig, (a, b) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1, 1.25]})
a.add_patch(Polygon([(-H, -H), (H, -H), (H, H - 2), (H - 2, H), (-H, H)], fc="#eef3ea", ec=INK, lw=1))
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        x0 = i * (V["ms_wx"] + V["ms_gap"]) - V["ms_wx"] / 2
        y0 = j * (V["ms_wy"] + V["ms_gap"]) - V["ms_wy"] / 2
        a.add_patch(Rectangle((x0, y0), V["ms_wx"], V["ms_wy"], fc="none", ec="#8aa4c8", lw=0.9, ls="--"))
a.add_patch(Rectangle((V["patch_dx"] - V["patch_l"] / 2, -V["patch_w"] / 2), V["patch_l"], V["patch_w"], fc="none", ec="#c47a10", lw=2))
a.add_patch(Rectangle((-V["slot1_w"] / 2, Y1 - V["slot1_l"] / 2), V["slot1_w"], V["slot1_l"], fc=INK))
for ye in (Y1 - V["slot1_l"] / 2, Y1 + V["slot1_l"] / 2):
    a.add_patch(Rectangle((-V["slot1_arm"] / 2, ye - V["slot1_w"] / 2), V["slot1_arm"], V["slot1_w"], fc=INK))
a.add_patch(Rectangle((-V["slot2_l"] / 2, V["slot2_y"] - V["slot2_w"] / 2), V["slot2_l"], V["slot2_w"], fc=INK))
w = V["w_feed"]
a.add_patch(Rectangle((-V["ms_len1"], Y1 - V["sec1_w"] / 2), V["sec1_l"], V["sec1_w"], fc=C1))       # narrow section
a.add_patch(Rectangle((X_SEC, Y1 - w / 2), V["stub1_l"] - X_SEC, w, fc=C1))
j2 = V["slot2_y"] + V["ms_len2"]
a.add_patch(Rectangle((-w / 2, V["slot2_y"] - V["stub2_l"]), w, V["ms_len2"] + V["stub2_l"], fc=C1))
a.add_patch(Rectangle((-V["pad2_w"] / 2, j2 - V["pad_l"]), V["pad2_w"], V["pad_l"], fc=C1))
od, ext, g = V["coax_od"], V["coax_ext"], V["coax_gap"]
a.add_patch(Rectangle((-H - ext, Y1 - od / 2), H + ext - V["ms_len1"] - g, od, fc="#9aa5b1", ec=INK, lw=0.6))
a.add_patch(Rectangle((-od / 2, j2 + g), od, H + ext - j2 - g, fc="#9aa5b1", ec=INK, lw=0.6))
a.add_patch(Rectangle((V["ms_len1"] + g, Y1 - od / 2), H + ext - V["ms_len1"] - g, od, fc="#d9dde3", ec=INK, lw=0.6, hatch="///"))
a.axvline(0, color="#c0392b", lw=0.8, ls=":")
a.annotate("%.2f x %.1f mm section" % (V["sec1_w"], V["sec1_l"]), (-V["ms_len1"] + V["sec1_l"] / 2, Y1 - 0.3), (-H + 1, Y1 - 12),
           fontsize=9, color=INK, arrowprops=dict(arrowstyle="->", lw=0.7, color=INK))
a.text(-H - ext, Y1 - 3.2, "Port 1", fontsize=10, color=INK, va="top")
a.text(2.2, H + ext - 1, "Port 2", fontsize=10, color=INK, va="top")
a.text(H + ext, Y1 - 3.2, "mirror cable\n(no signal)", fontsize=9, color=INK, va="top", ha="right")
a.text(0.6, -H + 2, "symmetry\nplane x = 0", fontsize=9, color="#c0392b")
a.set_xlim(-H - 12, H + 12)
a.set_ylim(-H - 4, H + 12)
a.set_aspect("equal")
a.set_xlabel("x (mm)")
a.set_ylabel("y (mm)")
a.set_title("Top view (70 x 70 mm)", color=INK, fontsize=12)
style(a)
layers = [("feed board, FR4 0.8 mm (slots in the ground plane on top, feed lines below)", V["sub1_h"], "#9fc58b"),
          ("air %.2f mm" % V["air_h1"], V["air_h1"], None),
          ("patch board, FR4 0.8 mm (patch on the underside)", V["sub2_h"], "#9fc58b"),
          ("air %.2f mm" % V["air_gap"], V["air_gap"], None),
          ("metasurface board, FR4 0.8 mm (3 x 3 cells on the underside)", V["sub3_h"], "#9fc58b")]
z = -V["sub1_h"]
for label, t, c in layers:
    if c:
        b.add_patch(Rectangle((0, z), 70, t, fc=c, ec=INK, lw=0.8))
    b.text(73, z + t / 2, label, va="center", fontsize=9.5, color=INK if c else MUTED)
    z += t
b.add_patch(Rectangle((0, -0.05), 70, 0.12, fc="#c47a10"))
b.add_patch(Rectangle((35 + V["patch_dx"] - V["patch_l"] / 2, V["air_h1"] - 0.12), V["patch_l"], 0.12, fc="#c47a10"))
zm = V["air_h1"] + V["sub2_h"] + V["air_gap"]
for i in (-1, 0, 1):
    x0 = 35 + i * (V["ms_wx"] + V["ms_gap"]) - V["ms_wx"] / 2
    b.add_patch(Rectangle((x0, zm - 0.12), V["ms_wx"], 0.12, fc="#c47a10"))
b.add_patch(Rectangle((0, -V["sub1_h"] - od), 35 - V["ms_len1"] - g, od, fc="#9aa5b1", ec=INK, lw=0.6))
b.add_patch(Rectangle((35 + V["ms_len1"] + g, -V["sub1_h"] - od), 35 - V["ms_len1"] - g, od, fc="#d9dde3", ec=INK, lw=0.6, hatch="///"))
b.text(1, -V["sub1_h"] - od - 0.5, "port-1 coax", fontsize=9, va="top", color=INK)
b.text(69, -V["sub1_h"] - od - 0.5, "mirror cable", fontsize=9, va="top", ha="right", color=INK)
b.set_xlim(-2, 170)
b.set_ylim(-5.5, 12.5)
b.axis("off")
b.set_title("Stack-up (height %.2f mm, %.3f wavelength at 3.5 GHz)" % (d.STACK_H, d.STACK_H / (299.792458 / 3.5)),
            color=INK, fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "geometry.png"), dpi=160)
plt.close(fig)

# --- gain and efficiency ---
m = json.load(open(os.path.join(SRC, "metrics_Iteration1_FR4.json")))["far_field"]
fig, (g1, g2) = plt.subplots(1, 2, figsize=(11, 4.2))
for p, c, ls, lab in (("P1", C1, "-", "Port 1"), ("P2", C2, "--", "Port 2")):
    g1.plot(m[p]["freq_GHz"], m[p]["peak_realized_gain_dBi"], "o", ls=ls, color=c, lw=2, label=lab)
    g2.plot(m[p]["freq_GHz"], m[p]["radiation_efficiency_pct"], "o", ls=ls, color=c, lw=2, label=lab)
g1.set_ylabel("Peak realized gain (dBi)")
g1.set_ylim(6, 10)
g2.set_ylabel("Radiation efficiency (%)")
g2.set_ylim(70, 100)
for gx in (g1, g2):
    gx.set_xlabel("Frequency (GHz)")
    gx.legend(frameon=False)
    style(gx)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "gain_efficiency.png"), dpi=160)
plt.close(fig)


# --- patterns at 3.5 GHz (Ludwig-3 co/cross) ---
def column(df, quantity, **keys):
    for c in df.columns[1:]:
        q = c.split(" [")[0].split(" - ")[0].strip()
        k = dict(re.findall(r"(\w+)='([^']*)'", c))
        if q == quantity and all(k.get(n) == v for n, v in keys.items()):
            return df[c].values
    raise KeyError(quantity)


PLANES = {"P1": {"E-plane": "0deg", "H-plane": "90deg"}, "P2": {"E-plane": "90deg", "H-plane": "0deg"}}
CO = {"P1": "x", "P2": "y"}
fig, axes = plt.subplots(1, 4, figsize=(15, 4.2), subplot_kw={"projection": "polar"})
k = 0
for p in ("P1", "P2"):
    cuts = pd.read_csv(os.path.join(SRC, "farfield_cuts_%s.csv" % p))
    th = cuts.iloc[:, 0].values.astype(float)
    o = np.argsort(th)
    for plane, phi in PLANES[p].items():
        rg = column(cuts, "dB(RealizedGainTotal)", Freq="3.5GHz", Phi=phi)[o]
        eth = column(cuts, "re(rETheta)", Freq="3.5GHz", Phi=phi) + 1j * column(cuts, "im(rETheta)", Freq="3.5GHz", Phi=phi)
        eph = column(cuts, "re(rEPhi)", Freq="3.5GHz", Phi=phi) + 1j * column(cuts, "im(rEPhi)", Freq="3.5GHz", Phi=phi)
        ph = np.deg2rad(float(phi[:-3]))
        ex, ey = eth * np.cos(ph) - eph * np.sin(ph), eth * np.sin(ph) + eph * np.cos(ph)
        tot = np.abs(eth) ** 2 + np.abs(eph) ** 2
        fx, fy = (np.abs(ex) ** 2 / tot)[o], (np.abs(ey) ** 2 / tot)[o]
        co, cr = (fx, fy) if CO[p] == "x" else (fy, fx)
        ax = axes[k]
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)
        ax.plot(np.deg2rad(th[o]), np.clip(rg + 10 * np.log10(co), -30, 12), color=C1 if p == "P1" else C2, lw=2, label="co-pol")
        ax.plot(np.deg2rad(th[o]), np.clip(rg + 10 * np.log10(np.maximum(cr, 1e-12)), -30, 12), color=MUTED, lw=1.3, ls="--", label="cross-pol")
        ax.set_ylim(-30, 12)
        ax.set_yticks([-20, -10, 0, 10])
        ax.tick_params(labelsize=8)
        ax.set_title("Port %s, %s" % (p[-1], plane), color=INK, fontsize=11, pad=12)
        k += 1
axes[0].legend(loc="lower left", bbox_to_anchor=(-0.25, -0.18), frameon=False, fontsize=9)
fig.suptitle("Realized gain (dBi) at 3.5 GHz", color=INK, fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "patterns.png"), dpi=160)
plt.close(fig)


# --- tolerance: nominal |S11| / |S22| and the spread over the 19 tolerance runs ---
def read_s2p(path):
    a = np.array([[float(v) for v in l.split()[:9]] for l in open(path) if l.strip() and l[0] not in "!#"])
    return a[:, 0], 20 * np.log10(a[:, 1]), 20 * np.log10(a[:, 3]), 20 * np.log10(a[:, 7])


f, s11, s21, s22 = read_s2p(glob.glob(os.path.join(SRC, "*.s2p"))[0])
tol = [read_s2p(p) for p in sorted(glob.glob(os.path.join(EXP, "results", "i4g", "*.s2p")))]
fig, axes = plt.subplots(1, 2, figsize=(12, 4.4), sharey=True)
for ax, col, nom, c, ls, name in ((axes[0], 1, s11, C1, "-", "|S11| (port 1)"), (axes[1], 3, s22, C2, "--", "|S22| (port 2)")):
    st = np.array([np.interp(f, t[0], t[col]) for t in tol])
    ax.axvspan(3.3, 3.8, color=BAND, alpha=0.6, lw=0)
    ax.fill_between(f, st.min(0), st.max(0), color=c, alpha=0.18, lw=0, label="%d tolerance cases" % len(tol))
    ax.plot(f, nom, color=c, ls=ls, lw=2, label="nominal")
    ax.axhline(-10, color=MUTED, lw=1, ls=":")
    ax.axhline(-20, color=MUTED, lw=1, ls=":")
    b = (f >= 3.3 - 1e-9) & (f <= 3.8 + 1e-9)
    ax.text(3.31, st.max(0)[b].max() + 0.6, "worst case in n78: %.2f dB" % st.max(0)[b].max(), fontsize=9, color=INK)
    ax.set_title(name, color=INK, fontsize=12)
    ax.set_xlim(3.0, 4.1)
    ax.set_ylim(-40, 0)
    ax.set_xlabel("Frequency (GHz)")
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    style(ax)
axes[0].set_ylabel("dB")
fig.suptitle("Matching under the assembly and material tolerances (simulated; n78 shaded)", color=INK, fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "tolerance.png"), dpi=160)
plt.close(fig)

# --- the separate paper-style S-parameter plots (made by ..\scripts\plot_separate_sparams.py; copied, not re-plotted here,
# because that script's styling would pick up this script's rcParams) ---
for name in ("reflection_S11_S22.png", "isolation_S12.png"):
    shutil.copyfile(os.path.join(EXP, "figures", name), os.path.join(OUT, name))
print("figures written to", OUT)
