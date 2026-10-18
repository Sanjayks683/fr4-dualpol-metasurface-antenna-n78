"""Figures of the final design for the report and the presentation (clean labels, white background).

Sources (all hardware model: 35 um copper, nylon standoffs, coax feed; HFSS second-order elements, mesh adapted at
3.3 / 3.55 / 3.8 GHz with two converged passes):
  ..\\results\\phase7\\p8_final\\   S-parameters, gain/efficiency, principal-plane cuts
  ..\\sym_design_values.py + ..\\candidate_design.py   geometry
Writes figures\\geometry.png, sparams.png, gain_efficiency.png, patterns.png.
"""
import json
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
SRC = os.path.join(EXP, "results", "phase7", "p8_final")
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)
INK, MUTED, GRID, BAND = "#14213D", "#6b7785", "#e4e7eb", "#f2e6b8"
C1, C2, C3 = "#2a78d6", "#eb6834", "#2f855a"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})

ns = {}
exec(open(os.path.join(EXP, "sym_design_values.py")).read().replace("execfile", "#"), ns)
exec(open(os.path.join(EXP, "candidate_design.py")).read(), ns)
V = {k: float(v[:-2]) for k, v in ns["DESIGN_VARS"] + ns["HARDWARE_VARS"] if v.endswith("mm")}
Y1, H = ns["SLOT1_Y_MM"], V["gnd_size"] / 2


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
a.add_patch(Rectangle((-V["ms_len1"], Y1 - w / 2), V["ms_len1"] + V["stub1_l"], w, fc=C1))
j2 = V["slot2_y"] + V["ms_len2"]
a.add_patch(Rectangle((-w / 2, V["slot2_y"] - V["stub2_l"]), w, V["ms_len2"] + V["stub2_l"], fc=C1))
a.add_patch(Rectangle((-V["pad2_w"] / 2, j2 - V["pad_l"]), V["pad2_w"], V["pad_l"], fc=C1))
od, ext, g = V["coax_od"], V["coax_ext"], V["coax_gap"]
a.add_patch(Rectangle((-H - ext, Y1 - od / 2), H + ext - V["ms_len1"] - g, od, fc="#9aa5b1", ec=INK, lw=0.6))
a.add_patch(Rectangle((-od / 2, j2 + g), od, H + ext - j2 - g, fc="#9aa5b1", ec=INK, lw=0.6))
a.add_patch(Rectangle((V["ms_len1"] + g, Y1 - od / 2), H + ext - V["ms_len1"] - g, od, fc="#d9dde3", ec=INK, lw=0.6, hatch="///"))
a.axvline(0, color="#c0392b", lw=0.8, ls=":")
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
# stack-up
z = 0.0
layers = [("feed board, FR4 0.8 mm (slots in the ground plane on top, feed lines below)", V["sub1_h"], "#9fc58b"),
          ("air %.1f mm" % V["air_h1"], V["air_h1"], None),
          ("patch board, FR4 0.8 mm (patch on the underside)", V["sub2_h"], "#9fc58b"),
          ("air %.1f mm" % V["air_gap"], V["air_gap"], None),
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
b.set_ylim(-5.5, 12)
b.axis("off")
b.set_title("Stack-up (height %.1f mm, 0.127 wavelength at 3.5 GHz)" % (V["sub1_h"] + V["air_h1"] + V["sub2_h"] + V["air_gap"] + V["sub3_h"]),
            color=INK, fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "geometry.png"), dpi=160)
plt.close(fig)


# --- S-parameters ---
def read_s2p(path):
    rows = [[float(v) for v in l.split()[:9]] for l in open(path) if l.strip() and l[0] not in "!#"]
    a = np.array(rows)
    return a[:, 0], 20 * np.log10(a[:, 1]), 20 * np.log10(a[:, 3]), 20 * np.log10(a[:, 7])


f, s11, s21, s22 = read_s2p(os.path.join(SRC, "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p"))
fig, ax = plt.subplots(figsize=(9, 4.8))
ax.axvspan(3.3, 3.8, color=BAND, alpha=0.6, lw=0)
ax.axhline(-10, color=MUTED, lw=1, ls="--")
ax.plot(f, s11, color=C1, lw=2, label="|S11| (port 1)")
ax.plot(f, s22, color=C2, lw=2, label="|S22| (port 2)")
ax.plot(f, s21, color=C3, lw=2, label="|S21| (coupling)")
ax.text(3.55, -2.5, "n78", ha="center", color=MUTED)
ax.set_xlim(2.8, 4.2)
ax.set_ylim(-75, 0)
ax.set_xlabel("Frequency (GHz)")
ax.set_ylabel("dB")
ax.legend(frameon=False, loc="center right", bbox_to_anchor=(1.0, 0.55))
style(ax)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "sparams.png"), dpi=160)
plt.close(fig)

# --- gain and efficiency ---
m = json.load(open(os.path.join(SRC, "metrics_Iteration1_FR4.json")))["far_field"]
fig, (g1, g2) = plt.subplots(1, 2, figsize=(11, 4.2))
for p, c, lab in (("P1", C1, "Port 1"), ("P2", C2, "Port 2")):
    g1.plot(m[p]["freq_GHz"], m[p]["peak_realized_gain_dBi"], "o-", color=c, lw=2, label=lab)
    g2.plot(m[p]["freq_GHz"], m[p]["radiation_efficiency_pct"], "o-", color=c, lw=2, label=lab)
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
print("figures written to", OUT)


# --- reflector option: co-pol realized gain at 3.5 GHz, E-planes, without and with the reflector ---
CFG = [("p8_final", "No reflector (10.9 mm)", "#9aa5b1", "-"),
       ("p8_final_refl10", "Reflector 10 mm below (20.9 mm)", C3, "--"),
       ("p8_final_refl15", "Reflector 15 mm below (25.9 mm)", C1, "-")]
fig, axes = plt.subplots(1, 2, figsize=(11, 5), subplot_kw={"projection": "polar"})
for ax, (p, phi, title) in zip(axes, (("P1", "0deg", "Port 1, E-plane"), ("P2", "90deg", "Port 2, E-plane"))):
    for d, lab, col, ls in CFG:
        cuts = pd.read_csv(os.path.join(EXP, "results", "phase7", d, "farfield_cuts_%s.csv" % p))
        th = cuts.iloc[:, 0].values.astype(float)
        o = np.argsort(th)
        rg = column(cuts, "dB(RealizedGainTotal)", Freq="3.5GHz", Phi=phi)[o]
        ax.plot(np.deg2rad(th[o]), np.clip(rg, -30, 12), color=col, lw=2, ls=ls, label=lab)
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_ylim(-30, 12)
    ax.set_yticks([-20, -10, 0, 10])
    ax.tick_params(labelsize=8)
    ax.set_title(title, color=INK, fontsize=11, pad=12)
axes[1].legend(loc="lower right", bbox_to_anchor=(1.35, -0.12), frameon=False, fontsize=9)
fig.suptitle("Realized gain (dBi) at 3.5 GHz: optional reflector", color=INK, fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "reflector_option.png"), dpi=160)
plt.close(fig)
print("reflector figure written")
