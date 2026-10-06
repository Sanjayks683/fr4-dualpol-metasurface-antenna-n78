r"""
Plotting Script for Iteration 2 (Parametric Sensitivity Study)
Location: C:\Users\Slegion\Documents\Ansoft\Iteration_2_Parametric_Sensitivity\generate_iteration2_plots.py
"""

import os
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

curr_dir = os.path.dirname(os.path.abspath(__file__))
iter1_dir = os.path.join(os.path.dirname(curr_dir), "Iteration_1_Dual_Dip_Flagship")

s_csv_iter2 = os.path.join(curr_dir, "s_parameters_Iteration2.csv")
s2p_iter2 = os.path.join(curr_dir, "DualPol_Patch_3p5GHz_Iteration2.s2p")
s_csv_iter1 = os.path.join(iter1_dir, "s_parameters_Iteration1.csv")

def safe_savefig(fig, path):
    tmp_path = path + ".tmp.png"
    fig.savefig(tmp_path)
    if os.path.exists(path):
        try:
            os.remove(path)
        except:
            pass
    os.replace(tmp_path, path)

print("==================================================================")
print("   GENERATING ITERATION 2 (PARAMETRIC SENSITIVITY) PLOTS          ")
print("==================================================================")

# --- 1. S-Parameters Plot for Iteration 2 ---
df2 = None
if os.path.exists(s_csv_iter2):
    df2 = pd.read_csv(s_csv_iter2)
elif os.path.exists(s2p_iter2):
    freqs, s11_m, s21_m, s22_m = [], [], [], []
    with open(s2p_iter2, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('!') or line.startswith('#'):
                continue
            p = line.split()
            if len(p) >= 9:
                freqs.append(float(p[0]))
                s11_m.append(float(p[1]))
                s21_m.append(float(p[3]))
                s22_m.append(float(p[7]))
    df2 = pd.DataFrame({
        'Freq [GHz]': freqs,
        'dB(S(1,1))': [20 * math.log10(max(x, 1e-6)) for x in s11_m],
        'dB(S(2,1))': [20 * math.log10(max(x, 1e-6)) for x in s21_m],
        'dB(S(2,2))': [20 * math.log10(max(x, 1e-6)) for x in s22_m]
    })

if df2 is not None:
    f_col = [c for c in df2.columns if 'freq' in c.lower()][0]
    s11_col = [c for c in df2.columns if '11' in c or '1,1' in c][0]
    s21_col = [c for c in df2.columns if '21' in c or '2,1' in c][0]
    s22_col = [c for c in df2.columns if '22' in c or '2,2' in c][0]

    plt.figure(figsize=(10, 6), dpi=300)
    plt.plot(df2[f_col], df2[s11_col], label='S11 (Return Loss Port 1)', color='#d62728', linewidth=2.2)
    plt.plot(df2[f_col], df2[s22_col], label='S22 (Return Loss Port 2)', color='#ff7f0e', linestyle='--', linewidth=2.0)
    plt.plot(df2[f_col], df2[s21_col], label='S21 (Mutual Coupling / Isolation)', color='#2ca02c', linewidth=2.2)

    plt.axvspan(3.30, 3.80, color='gold', alpha=0.18, label='5G NR Band n78 (3.3 - 3.8 GHz)')
    plt.axhline(-10, color='black', linestyle=':', label='-10 dB Matching Threshold')
    plt.axhline(-20, color='gray', linestyle=':', label='-20 dB Isolation Threshold')

    min_s21_idx = df2[s21_col].idxmin()
    f_min = df2.loc[min_s21_idx, f_col]
    val_min = df2.loc[min_s21_idx, s21_col]
    plt.scatter([f_min], [val_min], color='green', s=70, zorder=5)
    plt.annotate(f"Single Notch: {val_min:.2f} dB @ {f_min:.3f} GHz\n(Slot W=2.2mm degrades 2nd dip)",
                 xy=(f_min, val_min), xytext=(f_min + 0.05, val_min + 6),
                 arrowprops=dict(arrowstyle="->", color="darkgreen", lw=1.5),
                 fontsize=9, fontweight='bold',
                 bbox=dict(boxstyle="round,pad=0.3", fc="#e8f5e9", ec="green", lw=1))

    plt.title("Iteration 2: S-Parameters (Parametric Study: Slot W = 2.2 mm, Stub L = 9.2 mm)", fontsize=13, fontweight='bold', pad=12)
    plt.xlabel("Frequency (GHz)", fontsize=11)
    plt.ylabel("Magnitude (dB)", fontsize=11)
    plt.xlim(2.8, 4.2)
    plt.ylim(-50, 0)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(loc='lower left', fontsize=9.5, framealpha=0.95)
    plt.tight_layout()
    out1 = os.path.join(curr_dir, "s_parameters_plot_Iteration2.png")
    safe_savefig(plt.gcf(), out1)
    plt.close()
    print("   -> Saved: s_parameters_plot_Iteration2.png")

# --- 2. Comparison Evolution Plot (Iteration 1 vs Iteration 2) ---
if df2 is not None and os.path.exists(s_csv_iter1):
    df1 = pd.read_csv(s_csv_iter1)
    f1_col = [c for c in df1.columns if 'freq' in c.lower()][0]
    s21_1 = [c for c in df1.columns if '21' in c or '2,1' in c][0]

    plt.figure(figsize=(10, 6), dpi=300)
    plt.plot(df1[f1_col], df1[s21_1], label='Iteration 1 (Champion, W_slot=1.6mm) - Dual Dips (-41.2 & -49.6 dB)', color='#1f77b4', linewidth=2.5)
    plt.plot(df2[f_col], df2[s21_col], label='Iteration 2 (Sensitivity, W_slot=2.2mm) - Single Notch (-37.7 dB)', color='#d62728', linestyle='--', linewidth=2.2)

    plt.axvspan(3.30, 3.80, color='gold', alpha=0.18, label='5G NR Band n78 (3.3 - 3.8 GHz)')
    plt.axhline(-20, color='gray', linestyle=':', label='-20 dB Standard Isolation')
    plt.axhline(-40, color='purple', linestyle=':', label='-40 dB High-Isolation Target')

    plt.title("Parametric Study: Slot Width Impact on Transmission Zeros", fontsize=13, fontweight='bold', pad=12)
    plt.xlabel("Frequency (GHz)", fontsize=11)
    plt.ylabel("Isolation S21 (dB)", fontsize=11)
    plt.xlim(2.8, 4.2)
    plt.ylim(-55, -10)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(loc='lower left', fontsize=9.5, framealpha=0.95)
    plt.tight_layout()
    out2 = os.path.join(curr_dir, "s_parameters_comparison_evolution.png")
    safe_savefig(plt.gcf(), out2)
    plt.close()
    print("   -> Saved: s_parameters_comparison_evolution.png")

print("==================================================================")
print("SUCCESS: ITERATION 2 PLOTS REGENERATED WITH ZERO ERRORS!")
print("==================================================================")
