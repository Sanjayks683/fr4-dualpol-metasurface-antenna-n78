r"""
Parity figure of the RELEASED design: vertical electric field Ez in the air gap under the patch at 3.5 GHz, each port
excited alone, with the x = 0 symmetry plane marked, plus the odd/even energy split about that plane.
Inputs:   results\fields_p9\Ez_Port{1,2}.fld from export_fields_p9.py (HFSS complex export, hardware model)
Outputs:  results\fields_p9\field_parity_final.png / .pdf and parity_metrics.json (paper\ is not touched)
Same method as ..\Iteration_1_FR4\field_plots\plot_fields.py (base design), so the two can be compared.
"""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "fields_p9")
ns = {}
exec(open(os.path.join(HERE, "sym_design_values.py")).read().replace("execfile", "#"), ns)
exec(open(os.path.join(HERE, "candidate_design.py")).read(), ns)
V = {k: float(v[:-2]) for k, v in ns["DESIGN_VARS"] + ns["HARDWARE_VARS"] if v.endswith("mm")}
Y1 = ns["SLOT1_Y_MM"]
DIV = LinearSegmentedColormap.from_list("div", ["#1f5fae", "#2a78d6", "#efeee9", "#eb6834", "#b84a1f"])


def read_fld(path):
    """HFSS ExportOnGrid file: x y z (m) then the value; a complex export carries real and imaginary columns."""
    rows = []
    for line in open(path):
        p = line.split()
        if len(p) >= 4:
            try:
                rows.append([float(v) for v in p[:5]])
            except ValueError:
                pass
    a = np.array(rows)
    val = a[:, 3] + 1j * a[:, 4] if a.shape[1] >= 5 else a[:, 3]
    xs, ys = np.unique(np.round(a[:, 0] * 1e3, 6)), np.unique(np.round(a[:, 1] * 1e3, 6))
    grid = np.full((len(ys), len(xs)), np.nan, dtype=complex)
    grid[np.searchsorted(ys, np.round(a[:, 1] * 1e3, 6)), np.searchsorted(xs, np.round(a[:, 0] * 1e3, 6))] = val
    return xs, ys, grid


fields, metrics = {}, {}
for port in ("Port1", "Port2"):
    xs, ys, ez = read_fld(os.path.join(OUT, "Ez_%s.fld" % port))
    assert np.allclose(xs, -xs[::-1]), "grid not symmetric about x = 0"
    ez = np.nan_to_num(ez)
    mirror = ez[:, ::-1]
    odd = np.sum(np.abs(ez - mirror) ** 2)
    even = np.sum(np.abs(ez + mirror) ** 2)
    metrics[port] = {"odd_fraction_about_x0": float(odd / (odd + even)), "even_fraction_about_x0": float(even / (odd + even))}
    fields[port] = (xs, ys, ez)
    print(port, metrics[port])

fig, axes = plt.subplots(1, 2, figsize=(7.16, 3.45), sharey=True, gridspec_kw={"wspace": 0.08})
for ax, port in zip(axes, ("Port1", "Port2")):
    xs, ys, ez = fields[port]
    k = np.argmax(np.abs(ez))
    snap = np.real(ez * np.exp(-1j * np.angle(ez.flat[k])))
    snap /= np.max(np.abs(snap))
    im = ax.imshow(snap, origin="lower", extent=[xs[0], xs[-1], ys[0], ys[-1]], cmap=DIV, vmin=-1, vmax=1)
    ax.add_patch(plt.Rectangle((V["patch_dx"] - V["patch_l"] / 2, -V["patch_w"] / 2), V["patch_l"], V["patch_w"],
                               fc="none", ec="k", lw=0.8))
    ax.add_patch(plt.Rectangle((-V["slot1_w"] / 2, Y1 - V["slot1_l"] / 2), V["slot1_w"], V["slot1_l"], fc="none", ec="k", lw=0.6, ls="--"))
    ax.add_patch(plt.Rectangle((-V["slot2_l"] / 2, V["slot2_y"] - V["slot2_w"] / 2), V["slot2_l"], V["slot2_w"], fc="none", ec="k", lw=0.6, ls="--"))
    ax.axvline(0, color="k", lw=0.8, ls=":")
    m = metrics[port]
    label = "odd" if port == "Port1" else "even"
    frac = m["odd_fraction_about_x0"] if port == "Port1" else m["even_fraction_about_x0"]
    ax.set_title("(%s) %s excited\n%.2f%% of $|E_z|^2$ is %s about x = 0" % ("a" if port == "Port1" else "b",
                 port.replace("Port", "Port "), 100 * frac, label), fontsize=8)
    ax.set_xlabel("x (mm)", fontsize=8)
    if port == "Port1":
        ax.set_ylabel("y (mm)", fontsize=8)
    ax.tick_params(labelsize=7)
cb = fig.colorbar(im, ax=axes, shrink=0.85, pad=0.02)
cb.set_label("$E_z$ (normalised, at the phase of its peak)", fontsize=7.5)
cb.ax.tick_params(labelsize=7)
fig.text(0.01, 0.01, "Ez at z = %.0f mm (mid air gap under the patch), 3.5 GHz, HFSS hardware model of the released design. "
         "Solid: patch (printed 0.45 mm toward -x); dashed: slots; dotted: symmetry plane." % (V["air_h1"] / 2), fontsize=6.0)
for ext in ("png", "pdf"):
    fig.savefig(os.path.join(OUT, "field_parity_final." + ext), dpi=300, bbox_inches="tight")
json.dump(metrics, open(os.path.join(OUT, "parity_metrics.json"), "w"), indent=1)
print("saved field_parity_final.png/.pdf and parity_metrics.json")
