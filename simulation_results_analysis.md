# HFSS Simulation Results & Electromagnetic Analysis — Iteration 1 (FR4)

> **Final design (18 October 2026).** This document describes the base design. The released final design adds a passive mirror cable, a 0.45 mm printed patch offset and a 6.0 mm port-1 stub: S11 / S22 ≤ −11.71 / −13.85 dB, −10 dB bands 20.1% / 25.9%, isolation 54.0 dB (50.6–56.2 dB over manufacturing tolerances), 7.7–8.8 dBi, 86–90% radiation efficiency, all simulated. See [DESIGN_REPORT.md](Iteration_3_Symmetry/production/DESIGN_REPORT.md).

> **Solver accuracy (added 17 October 2026, corrected 18 October 2026).** The values in this document come from HFSS solutions with first-order elements and a mesh adapted at 3.5 GHz. With second-order elements and the mesh adapted across n78 (3.3, 3.55 and 3.8 GHz, two converged passes), the hardware model gives 48.4 dB isolation, against 43–47 dB here, so 43–48 dB across solver settings. (The note of 17 October gave about 36 dB; that came from a solver-setup error found by a review on 18 October.) Second-order elements give about 2.5 points less radiation efficiency (86–90% in the hardware model) and 0.1–0.25 dB less gain. Match, bandwidth and patterns agree within about 1 dB. Details: [Iteration_3_Symmetry/README.md](Iteration_3_Symmetry/README.md), "Release validation". The prototype measurement decides.

**Project**: `Project_FR4.aedt`, design `DualPol_Patch_3p5GHz_FR4` (HFSS 2025 R2 Student, Driven Modal)
**Mesh**: converged, Max ΔS = 0.0096 at 37,348 tetrahedra (adaptive at 3.5 GHz)
**Sweeps**: interpolating 2.8–4.2 GHz (281 points); discrete field sweep 3.3–3.8 GHz (0.1 GHz steps)
**Excitation**: 50 Ω wave ports at the ends of the two semi-rigid coax feeds, 10 mm beyond the board edges; each port excited alone (1 W) for the far fields

Sections 1–5 describe the **design model**: the antenna fed through its coax lines, with perfect conductors and unsupported air gaps. Section 6 describes the **hardware model**, which adds copper loss and the nylon standoffs; it is the realistic prediction for the prototype, and the feed was tuned on it.

Full design rationale, validation and comparison with the original Rogers design: [final_design_report.md](final_design_report.md). Dimensions and the target checklist: [design_parameters.md](design_parameters.md).

---

## 1. Impedance Matching

![S-parameters](Iteration_1_FR4/s_parameters_plot_Iteration1_FR4.png)

Both ports meet S ≤ −10 dB over all of n78:

| | Port 1 (x-pol) | Port 2 (y-pol) |
| :--- | :---: | :---: |
| −10 dB band | 3.145–3.985 GHz (23.6%) | 3.185–4.115 GHz (25.5%) |
| Worst in n78 | −11.76 dB | −16.20 dB |

Each port is **double-tuned**. The equivalent circuit fitted at the slot centre ([Iteration_1_FR4/circuit_model/README.md](Iteration_1_FR4/circuit_model/README.md)) shows two in-band resonances per port:
- **Port 1:** the patch parallel resonance at 3.32 GHz, then a series resonance where the open stub's capacitance cancels the aperture's inductance.
- **Port 2:** the patch parallel resonance at 3.46 GHz, then the stub-controlled series resonance.

Between the two resonances the impedance traces a loop around 50 Ω. In front of the slot sits the feed: a short microstrip (9.5 mm on port 1, 5 mm on port 2) and the coax transition, whose bent-up centre conductor adds about 1 nH in series. The microstrip length, the stubs (5.5 / 3.75 mm) and a 2.5 mm launch pad on port 2 were chosen so that the loops are centred on 50 Ω and stay inside −10 dB for a ±0.25 mm spacer error ([Iteration_1_FR4/coax_feed/README.md](Iteration_1_FR4/coax_feed/README.md)). Port 1 therefore stays between −11.8 and −14.4 dB across n78, a flat response that tolerates spacer errors.

Two earlier metasurface changes tightened both loops around 50 Ω:
- the gaps between cells were narrowed from 1.2 to 0.5 mm, which strengthens the capacitive coupling between cells;
- the cells were made 9.5 mm long in y.

![Smith chart](Iteration_1_FR4/smith_chart_Iteration1_FR4.png)

## 2. Isolation

Isolation is 46.3–57.2 dB across n78 (average 48.9 dB). It comes from symmetry rather than from a decoupling structure. Both slots lie on the x = 0 plane:
- **Port 1:** its slot's magnetic current is odd about that plane.
- **Port 2:** its slot, feed and port are all even about it.

Odd and even fields cannot couple, and only port 1's feed breaks the symmetry. With the original edge feed that was a 35 mm open microstrip, and isolation was 41.5 dB. With the coax feed only 9.5 mm of it is open microstrip, and isolation rose to 46.3 dB. The exported fields confirm the parities: under the patch, port 1's field is 99.95% odd and port 2's is 99.94% even ([Iteration_1_FR4/field_plots/README.md](Iteration_1_FR4/field_plots/README.md)). The envelope correlation coefficient computed from the S-parameters is at most 1.2 × 10⁻⁶.

## 3. Gain, Efficiency and Polarization Purity

![Gain and efficiency](Iteration_1_FR4/gain_efficiency_vs_frequency_FR4.png)

- **Realized gain:** 8.41–8.66 dBi (port 1) and 8.07–8.87 dBi (port 2) across n78, with the peak at broadside.
- **Radiation efficiency:** 90.3–93.4% (port 1) and 91.8–93.7% (port 2). Total efficiency including mismatch is 84.4–92.9%. These figures are on FR4 (tan δ = 0.02) for two reasons. The patch and metasurface face air (the first FR4 version, with the patch on 1.6 mm FR4, reached 44%). The coax feed leaves only 5–10 mm of microstrip on FR4 (the edge-fed version reached 83.5–89.1%).
- **Broadside cross-polarization discrimination (Ludwig-3):** 36.6–44.7 dB (port 1) and 39.8–51.7 dB (port 2).

## 4. Radiation Patterns

![Patterns](Iteration_1_FR4/radiation_patterns_FR4.png)

- **HPBW:** 50–58° in the E-planes and 68–72° in the H-planes.
- **Front-to-back ratio:** 8.7–12.4 dB, limited by back radiation from the ground slots and by the coax behind the ground plane. A rear reflector fixes this ([final_design_report.md](final_design_report.md), Section 8).
- **Cross-polarization:** within the half-power beam it stays at least 22.3 dB below the broadside co-polarized level.

![3D realized gain](Iteration_1_FR4/radiation_pattern_3d_gain_FR4.png)

## 5. Solution Quality

- **Adaptive mesh:** converged to ΔS 0.0096, against the 0.01 target.
- **Mesh refinement:** a finer solve (41,070 tetrahedra, ΔS 0.0050) changes S11 by at most 0.06 dB and S22 by 0.43 dB inside n78; S21 moves by up to 2.75 dB near its deep null.
- **Power balance:** accepted power from the far-field solution matches 1 − |S_ii|² − |S_ji|² from the network solution within 3 × 10⁻³ W per 1 W.
- **Reciprocity:** S21 = S12 exactly.
- **Manufacturing tolerance:** reported in [final_design_report.md](final_design_report.md), Section 7.

## 6. Hardware Model

Re-solved with 35 µm rough copper and nylon corner standoffs, the antenna:
- covers n78 on both ports (worst −12.13 / −16.87 dB);
- keeps isolation ≥ 43.3 dB (first order; 48.4 dB on the most refined mesh) and broadside XPD ≥ 38.5 dB;
- has realized gain of 7.92–8.78 dBi and radiation efficiency of 89.0–92.7% (first order; 86–90% with second-order elements).

Copper loss accounts for about 1 point of efficiency. Port 1 stays at −11.31 dB or better under a ±0.25 mm spacer error, and isolation stays at 41.8 dB or more under 0.5 mm board misalignment. Against the original edge-fed hardware model, efficiency is 6–9 points higher and isolation 2.3 dB higher; the front-to-back ratio is about 2 dB lower. Details: [Iteration_1_FR4/prefab_check/README.md](Iteration_1_FR4/prefab_check/README.md), [Iteration_1_FR4/coax_feed/README.md](Iteration_1_FR4/coax_feed/README.md).
