"""Two separate paper-style S-parameter figures of the Iteration 4 final design (patch_dx -0.85 mm, simulated):
  figures/reflection_S11_S22.png/.pdf   |S11| and |S22| with the -10 / -20 dB lines and the dips marked
  figures/isolation_S12.png/.pdf        |S12| (equal to |S21|, reciprocal network) with the -50 dB line
Data: results/phase7/i4_final_dx085/*.s2p (HFSS Touchstone, magnitude/angle).
Usage:  py -3.11 plot_separate_sparams.py
"""
import glob
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
S2P = glob.glob(os.path.join(HERE, "results", "phase7", "i4_final_dx085", "*.s2p"))[0]
BAND = (3.3, 3.8)

d = np.array([[float(v) for v in l.split()] for l in open(S2P) if l.strip() and l[0] not in "!#"])
f = d[:, 0]
db = lambda m: 20 * np.log10(m)
s11, s12, s22 = db(d[:, 1]), db(d[:, 5]), db(d[:, 7])
inb = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)

plt.rcParams.update({"font.family": "Times New Roman", "mathtext.fontset": "stix", "font.size": 13,
                     "axes.linewidth": 1.0, "xtick.direction": "in", "ytick.direction": "in",
                     "xtick.top": True, "ytick.right": True})


def frame(ax, ylim, ylabel):
    ax.axvspan(*BAND, color="#e8e8e8", lw=0, zorder=0)
    ax.text(sum(BAND) / 2, ylim[1] - 0.06 * (ylim[1] - ylim[0]), "n78", ha="center", color="#555555")
    ax.set_xlim(2.8, 4.2)
    ax.set_ylim(*ylim)
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel(ylabel)


def save(fig, name):
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, "%s.%s" % (name, ext)), dpi=600)
    plt.close(fig)


# (a) reflection
fig, ax = plt.subplots(figsize=(6.4, 4.6))
frame(ax, (-35, 0), "Reflection coefficient (dB)")
for y in (-10, -20):
    ax.axhline(y, color="#666666", ls=":", lw=1.0)
ax.plot(f, s11, color="#d62728", lw=2.2, label=r"$|S_{11}|$ (port 1)")
ax.plot(f, s22, color="#1f5fbf", lw=2.2, label=r"$|S_{22}|$ (port 2)")
for s, c, dx in ((s11, "#d62728", 0.22), (s22, "#1f5fbf", -0.30)):
    k = np.flatnonzero(inb)[np.argmin(s[inb])]
    ax.annotate("%.1f dB at %.2f GHz" % (s[k], f[k]), (f[k], s[k]), (f[k] + dx, s[k] - 5.5), color=c,
                ha="center", fontsize=11.5, arrowprops=dict(arrowstyle="->", color=c, lw=1.0))
ax.legend(loc="lower right", frameon=False)
save(fig, "reflection_S11_S22")

# (b) isolation
fig, ax = plt.subplots(figsize=(6.4, 4.6))
frame(ax, (-85, -40), r"$|S_{12}|$ (dB)")
ax.axhline(-50, color="#666666", ls=":", lw=1.0)
ax.plot(f, s12, color="black", lw=2.2, label=r"$|S_{12}|$")
k = np.flatnonzero(inb)[np.argmax(s12[inb])]
ax.annotate("worst in n78: %.2f dB\n(isolation %.2f dB)" % (s12[k], -s12[k]), (f[k], s12[k]),
            (f[k] + 0.58, s12[k] + 5.0), ha="center", fontsize=11.5, arrowprops=dict(arrowstyle="->", lw=1.0))
ax.legend(loc="lower left", frameon=False)
save(fig, "isolation_S12")
print("S11 dip %.2f, S22 dip %.2f, worst S12 in n78 %.2f dB at %.3f GHz" % (s11[inb].min(), s22[inb].min(), s12[k], f[k]))
