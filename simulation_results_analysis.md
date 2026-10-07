# HFSS Simulation Results & Electromagnetic Analysis — Iteration 1 (FR4)

**Project**: `Project_FR4.aedt`, design `DualPol_Patch_3p5GHz_FR4` (HFSS 2025 R2 Student, Driven Modal)
**Mesh**: converged, Max ΔS = 0.0099 at 38,234 tetrahedra (adaptive at 3.5 GHz)
**Sweeps**: interpolating 2.8–4.2 GHz (281 points); discrete field sweep 3.3–3.8 GHz (0.1 GHz steps)
**Excitation**: two 50 Ω lumped ports at the board edges; each port excited alone (1 W) for the far fields

Sections 1–5 describe the **design model**: lumped ports, perfect conductors, unsupported air gaps. Section 6 describes the **hardware model**, which adds connectors, copper loss and standoffs; it is the realistic prediction for the prototype, and port 1 was re-tuned on it.

Full design rationale, validation and comparison with the original Rogers design: [final_design_report.md](final_design_report.md). Dimensions and the target checklist: [design_parameters.md](design_parameters.md).

---

## 1. Impedance Matching

![S-parameters](Iteration_1_FR4/s_parameters_plot_Iteration1_FR4.png)

Both ports meet S ≤ −10 dB over all of n78:

| | Port 1 (x-pol) | Port 2 (y-pol) |
| :--- | :---: | :---: |
| −10 dB band | 3.085–3.940 GHz (24.3%) | 3.130–4.110 GHz (27.1%) |
| Worst in n78 | −11.75 dB | −15.54 dB |

Each port is **double-tuned**. The equivalent circuit fitted at the slot centre ([Iteration_1_FR4/circuit_model/README.md](Iteration_1_FR4/circuit_model/README.md)) shows two in-band resonances per port:
- **Port 1:** the patch parallel resonance at 3.32 GHz, then a series resonance at 3.81 GHz, where the 4.5 mm open stub's capacitance cancels the aperture's inductance.
- **Port 2:** the patch parallel resonance at 3.46 GHz, then the stub-controlled series resonance at 3.82 GHz.

Between the two resonances the impedance traces a loop that stays inside the −10 dB circle. Port 1's stub was shortened from 5.0 to 4.5 mm in the hardware-model re-tune. That moved its series resonance up from 3.73 GHz and widened the loop, so port 1 now stays between −11.75 and −12.87 dB across n78, a flat response that tolerates spacer errors. (Earlier versions located these resonances from resistance peaks at the board edge, which depend on the feed-line length; the circuit model replaces that reading.)

Two earlier metasurface changes tightened both loops around 50 Ω:
- the gaps between cells were narrowed from 1.2 to 0.5 mm, which strengthens the capacitive coupling between cells;
- the cells were made 9.5 mm long in y.

![Smith chart](Iteration_1_FR4/smith_chart_Iteration1_FR4.png)

## 2. Isolation

Isolation is 41.5–46.0 dB across n78 (average 44.7 dB). It comes from symmetry rather than from a decoupling structure. Both slots lie on the x = 0 plane:
- **Port 1:** its slot's magnetic current is odd about that plane.
- **Port 2:** its slot, feed and port are all even about it.

Odd and even fields cannot couple, and only port 1's feed line breaks the symmetry. The exported fields confirm the parities: under the patch, port 1's field is 99.94% odd and port 2's is 99.95% even ([Iteration_1_FR4/field_plots/README.md](Iteration_1_FR4/field_plots/README.md)). The envelope correlation coefficient computed from the S-parameters is at most 8.3 × 10⁻⁶.

## 3. Gain, Efficiency and Polarization Purity

![Gain and efficiency](Iteration_1_FR4/gain_efficiency_vs_frequency_FR4.png)

- **Realized gain:** 8.04–8.20 dBi (port 1) and 8.08–8.52 dBi (port 2) across n78, with the peak at broadside.
- **Radiation efficiency:** 83.5–87.4% (port 1) and 87.7–89.1% (port 2). Total efficiency including mismatch is 78.5–88.4%. These figures are on FR4 (tan δ = 0.02) because the patch and metasurface face air; the first FR4 version, with the patch on 1.6 mm FR4, reached 44%.
- **Broadside cross-polarization discrimination (Ludwig-3):** 42.8–53.5 dB (port 1) and 44.7–86.2 dB (port 2).

## 4. Radiation Patterns

![Patterns](Iteration_1_FR4/radiation_patterns_FR4.png)

- **HPBW:** 54–58° in the E-planes and 64–70° in the H-planes.
- **Front-to-back ratio:** 9.7–13.3 dB, limited by back radiation from the ground slots. A rear reflector fixes this ([final_design_report.md](final_design_report.md), Section 8).
- **Cross-polarization:** within the half-power beam it stays at least 26.5 dB below the broadside co-polarized level.

![3D realized gain](Iteration_1_FR4/radiation_pattern_3d_gain_FR4.png)

## 5. Solution Quality

- **Adaptive mesh:** converged to ΔS 0.0099, against the 0.01 target.
- **Mesh refinement:** two further passes (46,238 tetrahedra, ΔS 0.0051) change S11 by at most 0.22 dB, S22 by 0.63 dB and S21 by 1.28 dB inside n78.
- **Power balance:** accepted power from the far-field solution matches 1 − |S_ii|² − |S_ji|² from the network solution within 7.8 × 10⁻⁷ W per 1 W.
- **Reciprocity:** S21 = S12 exactly.
- **Manufacturing tolerance:** reported in [final_design_report.md](final_design_report.md), Section 7.

## 6. Hardware Model

Re-solved with SMA edge connectors, 35 µm rough copper and nylon corner standoffs, the antenna:
- covers n78 on both ports (worst −12.69 / −16.42 dB);
- keeps isolation ≥ 41.0 dB and broadside XPD ≥ 33.1 dB;
- has realized gain of 8.03–8.79 dBi and radiation efficiency of 80.7–86.3%.

Copper loss accounts for about 3 points of efficiency. Port 1 stays at −11.55 dB or better under a ±0.25 mm spacer error, and isolation stays at 39 dB or more under 0.5 mm board misalignment. Details: [Iteration_1_FR4/prefab_check/README.md](Iteration_1_FR4/prefab_check/README.md).
