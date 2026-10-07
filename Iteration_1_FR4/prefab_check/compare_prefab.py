r"""
Pre-fabrication check: idealized design model vs hardware models (SMA connectors, copper, standoffs).
Location: C:\Users\Slegion\Documents\Ansoft\Iteration_1_FR4\prefab_check\compare_prefab.py
Inputs: the .s2p and metrics_Iteration1_FR4.json of the design (Iteration_1_FR4\) and of each variant folder here
(run ..\generate_all_champion_plots.py <folder> first), and assembly_tolerance\*.s2p.
Outputs: prefab_comparison.png, prefab_gain_efficiency.png, prefab_summary.csv,
assembly_tolerance\misalignment.png, spacer_tolerance.png, assembly_tolerance_summary.csv
"""
import csv
import glob
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = os.path.dirname(os.path.abspath(__file__))
design_dir = os.path.dirname(here)
S2P = "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p"
BAND = (3.30, 3.80)
# (folder, label, color, line style, line width); folder None = the design itself
CASES = [
    (None, "Design model (coax feed, perfect metal, no supports)", "k", "-", 2.2),
    ("copper", "Copper (35 um, 1 um roughness) only", "#ff7f0e", "--", 1.3),
    ("nylon_spacers", "Nylon standoffs only", "#2ca02c", "--", 1.3),
    ("prefab", "Hardware model: coax feed + copper + nylon standoffs", "#d62728", "-", 2.2),
    ("prefab_metal_spacers", "Hardware model with metal standoffs", "#9467bd", ":", 1.6),
    ("prefab_reflector_15mm", "Hardware model + 15 mm reflector", "#8c564b", "-.", 1.6),
    (os.path.join("..", "coax_feed", "edge_feed_hardware_model"), "Edge-fed hardware model (before the coax feed)",
     "#1f77b4", "--", 1.3),
]


def folder(case):
    return design_dir if case is None else os.path.join(here, case)


def read_s2p(path):
    rows = [[float(x) for x in l.split()[:9]] for l in open(path) if l.strip() and l.strip()[0] not in "!#"]
    a = np.array(rows)
    db = lambda m: 20 * np.log10(np.maximum(m, 1e-12))
    return a[:, 0], db(a[:, 1]), db(a[:, 7]), db(a[:, 3])


def s_metrics(f, s11, s22, s21):
    band = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)

    def edges(s):
        ok = s <= -10
        k = int(np.argmin(np.where(band, s, 0)))
        lo = k
        while lo > 0 and ok[lo - 1]:
            lo -= 1
        hi = k
        while hi < len(f) - 1 and ok[hi + 1]:
            hi += 1
        return (f[lo], f[hi]) if ok[k] else (np.nan, np.nan)

    return {
        "S11_worst": s11[band].max(), "S11_cov": 100.0 * np.mean(s11[band] <= -10), "S11_band": edges(s11),
        "S22_worst": s22[band].max(), "S22_cov": 100.0 * np.mean(s22[band] <= -10), "S22_band": edges(s22),
        "iso_min": -s21[band].max(), "iso_max": -s21[band].min(),
    }


def rng(values, fmt="{:.2f}"):
    return (fmt + "-" + fmt).format(min(values), max(values))


rows, curves = [], []
for case, label, color, ls, lw in CASES:
    d = folder(case)
    if not os.path.exists(os.path.join(d, S2P)):
        print("missing:", case)
        continue
    f, s11, s22, s21 = read_s2p(os.path.join(d, S2P))
    curves.append((label, color, ls, lw, f, s11, s22, s21))
    m = s_metrics(f, s11, s22, s21)
    row = {
        "case": case or "design",
        "label": label,
        "S11_worst_dB": round(m["S11_worst"], 2),
        "S11_n78_coverage_pct": round(m["S11_cov"], 1),
        "S11_-10dB_band_GHz": "%.3f-%.3f" % m["S11_band"],
        "S22_worst_dB": round(m["S22_worst"], 2),
        "S22_n78_coverage_pct": round(m["S22_cov"], 1),
        "S22_-10dB_band_GHz": "%.3f-%.3f" % m["S22_band"],
        "isolation_min_dB": round(m["iso_min"], 1),
        "isolation_max_dB": round(m["iso_max"], 1),
    }
    mj = os.path.join(d, "metrics_Iteration1_FR4.json")
    if os.path.exists(mj):
        j = json.load(open(mj))
        ff = j["far_field"]
        for p in ("P1", "P2"):
            row[p + "_realized_gain_dBi"] = rng(ff[p]["peak_realized_gain_dBi"])
            row[p + "_rad_eff_pct"] = rng(ff[p]["radiation_efficiency_pct"], "{:.1f}")
            row[p + "_total_eff_pct"] = rng(ff[p]["total_efficiency_pct"], "{:.1f}")
            cuts = ff[p]["cuts"]
            row[p + "_HPBW_E_H_3p5_deg"] = "%g / %g" % (cuts["E-plane 3.5GHz"]["HPBW_deg"], cuts["H-plane 3.5GHz"]["HPBW_deg"])
        row["XPD_broadside_min_dB"] = round(min(ff["P1"]["broadside_XPD_dB"] + ff["P2"]["broadside_XPD_dB"]), 1)
        fb = [c["front_to_back_dB"] for p in ("P1", "P2") for c in ff[p]["cuts"].values()]
        row["front_to_back_dB"] = rng(fb, "{:.1f}")
        row["ECC_max"] = "%.1e" % j["ECC_max_in_band"]
    rows.append(row)

fields = []
for r in rows:
    for k in r:
        if k not in fields:
            fields.append(k)
with open(os.path.join(here, "prefab_summary.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r)

# --- S-parameter comparison ---
fig, axes = plt.subplots(1, 3, figsize=(17, 5.2), dpi=220)
for label, color, ls, lw, f, s11, s22, s21 in curves:
    for ax, y in zip(axes, (s11, s22, s21)):
        ax.plot(f, y, color=color, ls=ls, lw=lw, label=label)
for ax, title in zip(axes, ("S11 (Port 1)", "S22 (Port 2)", "S21 (Inter-Port Coupling)")):
    ax.axvspan(*BAND, color="gold", alpha=0.15)
    ax.axhline(-10 if "S21" not in title else -30, color="k", lw=0.8, ls=":")
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("Magnitude (dB)")
    ax.set_xlim(2.8, 4.2)
    ax.grid(True, ls="--", alpha=0.4)
axes[0].set_ylim(-35, 0)
axes[1].set_ylim(-40, 0)
axes[2].set_ylim(-70, -20)
axes[0].legend(fontsize=7, loc="lower left")
fig.suptitle("Pre-Fabrication Check: Design Model vs Hardware Models (shaded: n78)", fontsize=13, fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(here, "prefab_comparison.png"))
plt.close(fig)

# --- Gain and efficiency ---
fig, axes = plt.subplots(1, 2, figsize=(13, 5.8), dpi=220)
for case, label, color, ls, lw in CASES:
    mj = os.path.join(folder(case), "metrics_Iteration1_FR4.json")
    if case in ("sma_ports", "copper", "nylon_spacers") or not os.path.exists(mj):
        continue
    ff = json.load(open(mj))["far_field"]
    for p, mk in (("P1", "o"), ("P2", "s")):
        axes[0].plot(ff[p]["freq_GHz"], ff[p]["peak_realized_gain_dBi"], color=color, ls=ls, lw=lw, marker=mk, ms=4,
                     label=label + " - " + p)
        axes[1].plot(ff[p]["freq_GHz"], ff[p]["radiation_efficiency_pct"], color=color, ls=ls, lw=lw, marker=mk, ms=4)
axes[0].set_title("Peak Realized Gain", fontweight="bold")
axes[0].set_ylabel("dBi")
axes[1].set_title("Radiation Efficiency", fontweight="bold")
axes[1].set_ylabel("%")
for ax in axes:
    ax.set_xlabel("Frequency (GHz)")
    ax.grid(True, ls="--", alpha=0.4)
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, fontsize=7.5, loc="lower center", ncol=2)
fig.tight_layout(rect=(0, 0.2, 1, 1))
fig.savefig(os.path.join(here, "prefab_gain_efficiency.png"))
plt.close(fig)

# --- Assembly tolerance on the hardware model (S-parameters only): board misalignment and spacer height ---
TOL = [
    ("m1_ref", "Hardware model, as designed"),
    ("m1_patch_dx_025", "Patch board +0.25 mm in x"),
    ("m1_patch_dx_05", "Patch board +0.5 mm in x"),
    ("m1_ms_dx_025", "Metasurface board +0.25 mm in x"),
    ("m1_ms_dx_05", "Metasurface board +0.5 mm in x"),
    ("m1_both_dx_025", "Both boards +0.25 mm in x"),
    ("m1_opp_dx_025", "Patch +0.25 mm, metasurface -0.25 mm in x"),
    ("m1_patch_dy_05", "Patch board +0.5 mm in y"),
    ("m1_ms_dy_05", "Metasurface board +0.5 mm in y"),
    ("m2_h1_375", "Ground-patch spacer 3.75 mm (-0.25)"),
    ("m2_h1_385", "Ground-patch spacer 3.85 mm (-0.15)"),
    ("m2_h1_415", "Ground-patch spacer 4.15 mm (+0.15)"),
    ("m2_h1_425", "Ground-patch spacer 4.25 mm (+0.25)"),
]
tol_dir = os.path.join(here, "assembly_tolerance")
trows, tcurves = [], {}
for tag, desc in TOL:
    path = os.path.join(tol_dir, tag + ".s2p")
    if not os.path.exists(path):
        continue
    f, s11, s22, s21 = read_s2p(path)
    m = s_metrics(f, s11, s22, s21)
    trows.append({"run": tag, "change": desc,
                  "S11_worst_dB": round(m["S11_worst"], 2), "S11_n78_coverage_pct": round(m["S11_cov"], 1),
                  "S22_worst_dB": round(m["S22_worst"], 2), "S22_n78_coverage_pct": round(m["S22_cov"], 1),
                  "isolation_min_dB": round(m["iso_min"], 1), "isolation_max_dB": round(m["iso_max"], 1)})
    tcurves[tag] = (desc, f, s11, s22, s21)
if trows:
    with open(os.path.join(tol_dir, "assembly_tolerance_summary.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(trows[0]))
        w.writeheader()
        w.writerows(trows)
    for r in trows:
        print(r)
    for prefix, title, name in (("m1_", "Assembly Misalignment of the Patch / Metasurface Boards", "misalignment.png"),
                                ("m2_", "Ground-Patch Spacer Height Tolerance", "spacer_tolerance.png")):
        tags = ["m1_ref"] + [t for t, _ in TOL if t.startswith(prefix) and t != "m1_ref"]
        tags = [t for t in tags if t in tcurves]
        if len(tags) < 2:
            continue
        fig, axes = plt.subplots(1, 3, figsize=(17, 5.2), dpi=220)
        for t in tags:
            desc, f, s11, s22, s21 = tcurves[t]
            lw, color = (2.4, "k") if t == "m1_ref" else (1.2, None)
            for ax, y in zip(axes, (s11, s22, s21)):
                ax.plot(f, y, lw=lw, color=color, label=desc)
        for ax, sub in zip(axes, ("S11 (Port 1)", "S22 (Port 2)", "S21 (Inter-Port Coupling)")):
            ax.axvspan(*BAND, color="gold", alpha=0.15)
            ax.axhline(-10 if "S21" not in sub else -30, color="k", lw=0.8, ls=":")
            ax.set_title(sub, fontsize=11, fontweight="bold")
            ax.set_xlabel("Frequency (GHz)")
            ax.set_ylabel("Magnitude (dB)")
            ax.set_xlim(2.8, 4.2)
            ax.grid(True, ls="--", alpha=0.4)
        axes[0].set_ylim(-35, 0)
        axes[1].set_ylim(-40, 0)
        axes[2].set_ylim(-70, -20)
        axes[0].legend(fontsize=7, loc="lower left")
        fig.suptitle(title + " (hardware model, shaded: n78)", fontsize=13, fontweight="bold")
        fig.tight_layout()
        fig.savefig(os.path.join(tol_dir, name))
        plt.close(fig)
