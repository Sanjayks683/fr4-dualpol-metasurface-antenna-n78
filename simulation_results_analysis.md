# HFSS Simulation Results & Electromagnetic Analysis — Iteration 1 (FR4)

**Project**: `Project_FR4.aedt`, design `DualPol_Patch_3p5GHz_FR4` (HFSS 2025 R2 Student, Driven Modal)
**Mesh**: converged, Max ΔS = 0.0088 at 42,063 tetrahedra (adaptive at 3.5 GHz)
**Sweeps**: interpolating 2.8–4.2 GHz (281 points); discrete field sweep 3.3–3.8 GHz (0.1 GHz steps)
**Excitation**: two 50 Ω lumped ports at the board edges; each port excited alone (1 W) for the far fields

Full design rationale, validation and comparison with the original Rogers design: [final_design_report.md](final_design_report.md). Dimensions and the target checklist: [design_parameters.md](design_parameters.md).

---

## 1. Impedance Matching

![S-parameters](Iteration_1_FR4/s_parameters_plot_Iteration1_FR4.png)

Both ports meet S ≤ −10 dB over all of n78:

| | Port 1 (x-pol) | Port 2 (y-pol) |
| :--- | :---: | :---: |
| −10 dB band | 3.165–3.890 GHz (20.6%) | 3.130–4.110 GHz (27.1%) |
| Worst in n78 | −12.17 dB | −15.23 dB |

Each port is **double-tuned**. The equivalent circuit fitted at the slot centre ([Iteration_1_FR4/circuit_model/README.md](Iteration_1_FR4/circuit_model/README.md)) shows two in-band resonances per port:
- **Port 1:** the patch parallel resonance at 3.32 GHz, then a series resonance at 3.73 GHz, where the 5 mm open stub's capacitance cancels the aperture's inductance.
- **Port 2:** the patch parallel resonance at 3.46 GHz, then the stub-controlled series resonance at 3.82 GHz.

Between the two resonances the impedance traces a small loop that stays inside the −10 dB circle. (Earlier versions located these resonances from resistance peaks at the board edge, which depend on the feed-line length; the circuit model replaces that reading.) Two metasurface changes together tightened both loops around 50 Ω, improving the worst in-band match by 1.1 dB (port 1) and 2.6 dB (port 2) over the earlier version:
- the gaps between cells were narrowed from 1.2 to 0.5 mm, which strengthens the capacitive coupling between cells;
- the cells were made 9.5 mm long in y.

![Smith chart](Iteration_1_FR4/smith_chart_Iteration1_FR4.png)

## 2. Isolation

Isolation is 42.8–45.6 dB across n78 (average 44.7 dB). It comes from symmetry rather than from a decoupling structure. Both slots lie on the x = 0 plane:
- **Port 1:** its slot's magnetic current is odd about that plane.
- **Port 2:** its slot, feed and port are all even about it.

Odd and even fields cannot couple, and only port 1's feed line breaks the symmetry. The envelope correlation coefficient computed from the S-parameters is at most 5.2 × 10⁻⁶.

## 3. Gain, Efficiency and Polarization Purity

![Gain and efficiency](Iteration_1_FR4/gain_efficiency_vs_frequency_FR4.png)

- **Realized gain:** 7.97–8.35 dBi (port 1) and 8.05–8.51 dBi (port 2) across n78, with the peak at broadside.
- **Radiation efficiency:** 83.4–87.6% (port 1) and 87.6–88.9% (port 2). Total efficiency including mismatch is 78.3–88.3%. These figures are on FR4 (tan δ = 0.02) because the patch and metasurface face air; the first FR4 version, with the patch on 1.6 mm FR4, reached 44%.
- **Broadside cross-polarization discrimination (Ludwig-3):** 43.5–56.4 dB (port 1) and 44.4–51.4 dB (port 2).

## 4. Radiation Patterns

![Patterns](Iteration_1_FR4/radiation_patterns_FR4.png)

- **HPBW:** 54–58° in the E-planes and 64–68° in the H-planes.
- **Front-to-back ratio:** 9.8–13.4 dB, limited by back radiation from the ground slots. A rear reflector fixes this ([final_design_report.md](final_design_report.md), Section 8).
- **Cross-polarization:** within the half-power beam it stays at least 26.9 dB below the broadside co-polarized level.

![3D realized gain](Iteration_1_FR4/radiation_pattern_3d_gain_FR4.png)

## 5. Solution Quality

- **Adaptive mesh:** converged to ΔS 0.0088, against the 0.01 target.
- **Mesh refinement:** one further pass (46,065 tetrahedra, ΔS 0.0057) changes S11 by at most 0.16 dB, S22 by 0.40 dB and S21 by 0.55 dB inside n78.
- **Power balance:** accepted power from the far-field solution matches 1 − |S_ii|² − |S_ji|² from the network solution within 6.2 × 10⁻⁷ W per 1 W.
- **Reciprocity:** S21 = S12 exactly.
- **Manufacturing tolerance:** reported in [final_design_report.md](final_design_report.md), Section 7.

## 6. Hardware Model

The results above use the design model: lumped ports, perfect conductors, unsupported air gaps. Re-solved with SMA edge connectors, 35 µm rough copper and nylon corner standoffs, the antenna:
- still covers n78 on both ports (worst −11.63 / −16.25 dB);
- keeps isolation ≥ 41.3 dB and broadside XPD ≥ 34.1 dB;
- has realized gain of 7.94–8.74 dBi and radiation efficiency of 80.4–86.2%.

Copper loss accounts for about 3 points of efficiency. Details and the assembly-tolerance study: [Iteration_1_FR4/prefab_check/README.md](Iteration_1_FR4/prefab_check/README.md).
