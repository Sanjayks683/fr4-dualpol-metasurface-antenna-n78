# Design Report: Iteration 4 of the FR4 Dual-Polarized n78 Antenna (−20 dB matching)

Iteration 4 is the response to the second review, which asked for reflection dips of −20 dB with the isolation kept at its best. It keeps the released design's structure (aperture-coupled patch, 3 × 3 metasurface, two single-ended coax feeds, passive mirror cable, printed patch offset) and changes only the feed lines, the metasurface spacer and the patch offset. The released design (`..\..\Iteration_3_Symmetry\production`) is unchanged and remains orderable.

All values are **simulated**: the full hardware model (35 µm rough copper, nylon standoffs, semi-rigid coax feed) in Ansys HFSS 2025 R2 Student, second-order elements, mesh adapted at 3.3, 3.55 and 3.8 GHz until ΔS ≤ 0.005 on two consecutive passes. Sources: `..\results\validation_i4_final_dx085.json` (nominal, 19 tolerance cases, mesh paths), `..\results\fab_check_i4i.json` (fabrication check and stub trim), `..\results\box_echo_fit.json` (air-box study). History and run logs: `..\docs\CHECKPOINT.md`.

## 1. Summary

The review target (both ports with a dip of −20 dB or below, all of n78 matched to −10 dB, isolation of at least 50 dB) is met in simulation.

| Quantity (3.3–3.8 GHz, simulated) | Released design | **Iteration 4** |
| :--- | :---: | :---: |
| S11 worst in n78 / dip | −11.71 / −13.7 dB | **−12.04 / −20.83 dB** (dip at 3.70 GHz) |
| S22 worst in n78 / dip | −13.85 / −19.4 dB | **−15.99 / −21.42 dB** (dip at 3.38 GHz) |
| −10 dB band, port 1 / port 2 | 3.21–3.92 GHz (20.1%) / 3.21–4.16 GHz (25.9%) | 3.205–3.905 GHz (19.7%) / 3.185 GHz to beyond the 4.2 GHz sweep (≥ 27.5%) |
| Port isolation, nominal | 54.0 dB | 53.2 dB; **quote ≥ 51 dB** (Section 7) |
| Isolation over the tolerance cases | 50.6–56.2 dB | 50.7–61.5 dB (19 cases) |
| Worst S11 / S22 over the tolerance cases | −10.24 / −12.45 dB | −10.45 / −13.44 dB, all cover n78 |
| Peak realized gain, port 1 / port 2 | 8.10–8.61 / 7.66–8.77 dBi | 8.01–8.78 / 7.80–8.73 dBi |
| Radiation efficiency, port 1 / port 2 | 86.2–89.6 / 87.3–90.2% | 83.7–88.9 / 88.0–90.6% |
| Cross-polarization: broadside / inside the 3 dB beam | ≥ 48.2 / ≥ 19.4 dB | ≥ 44.5 / ≥ 19.9 dB |
| Front-to-back ratio, port 1 / port 2 | 11.1–13.3 / 9.6–10.6 dB | 11.8–13.8 / 9.3–10.4 dB |
| Envelope correlation (from S-parameters) | ≤ 5 × 10⁻⁷ | ≤ 4 × 10⁻⁷ |
| Board stack | 70 × 70 × 10.9 mm | 70 × 70 × 11.15 mm (0.130 λ at 3.5 GHz) |

The −20 dB dips are a property of the nominal design. Across the 19 tolerance cases, n78 stays matched in every case, but the S11 dip is −16.0 to −29.7 dB and the S22 dip −18.7 to −26.1 dB; each port keeps its dip at −20 dB or below in 14 of the 19 cases (Section 5).

## 2. What changed

| Change from the released design | Released | Iteration 4 |
| :--- | :---: | :---: |
| Port 1: coax junction to slot centre (`ms_len1`) | 9.5 mm | **12.0 mm** (the mirror cable moves with it) |
| Port 1: narrow section at the coax junction | none | **0.57 × 5.5 mm** (about 82 Ω), then 6.5 mm of 50 Ω line to the slot |
| Port 1: open stub beyond slot 1 (`stub1_l`) | 6.0 mm | **9.5 mm** |
| Port 2: junction to slot centre / open stub / launch pad width | 5.0 / 3.75 / 2.5 mm | **3.25 / 3.25 / 2.53 mm** |
| Patch–metasurface air gap (`air_gap`) | 4.5 mm | **4.75 mm** |
| Printed patch offset (`patch_dx`) | −0.45 mm | **−0.85 mm** |
| Mirror rod | 34.5 mm, from x = +10.5 mm | 32.0 mm, from x = +13.0 mm |

Everything else is unchanged: slots, patch and cell sizes, board outline, holes, FR4 and copper, ground-to-patch spacer (4.0 mm). The metasurface board is the released board, file for file. The solved project (`..\hfss\Sym_i4_final_dx085.aedt`) holds exactly these changes and no others; `i4_design.py` checks this every time the package is generated.

## 3. How the matching works

- **Port 1.** A single-tuned feed cannot hold a −20 dB match across all of n78: with the slot-plane Q of about 6.2, the Bode–Fano limit allows a deep dip or a wide band, not both. The design target is therefore a −20 dB dip with ≤ −10 dB across the band. A short high-impedance section at the coax junction (0.57 mm wide, 5.5 mm long) and a longer line to the slot transform the junction impedance, and the longer open stub (9.5 mm) re-tunes the slot resonance. Together they move the impedance loop over 50 Ω, which gives a dip of −20.8 dB at 3.70 GHz and keeps −12.0 dB at the 3.3 GHz edge.
- **Stub length and isolation.** A longer stub (11.25 mm) gave a −31 dB dip, but its own resonance came into the band and capped isolation at 48.9 dB. Stubs of 9.25–9.625 mm keep isolation flat, and 9.5 mm was chosen (`..\docs\CHECKPOINT.md`, batches i4a–i4c).
- **Port 2.** A shorter line, a shorter stub and a slightly wider launch pad bring the dip to −21.4 dB at 3.38 GHz, with −15.99 dB or better across n78.
- **Isolation.** The feed changes move the balance that the mirror cable and the patch offset set, so the offset was re-centred to −0.85 mm, where the worst-case isolation is 53.2 dB nominal and at least 50.7 dB over all tolerance cases.
- **Search method.** The candidates came from an HFSS-calibrated circuit model (`..\scripts\circuit_model\feasibility_screen.py`, `..\scripts\circuit_model\phaseA_select.py`). Every design value was then confirmed in full HFSS runs.

## 4. Simulated results

Figures in `figures/`: `reflection_S11_S22.png` and `isolation_S12.png` (separate S-parameter plots), `gain_efficiency.png`, `patterns.png`, `tolerance.png`, `geometry.png`.

| Frequency (GHz) | 3.3 | 3.4 | 3.5 | 3.6 | 3.7 | 3.8 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Peak realized gain, port 1 (dBi) | 8.01 | 8.32 | 8.54 | 8.71 | 8.78 | 8.65 |
| Peak realized gain, port 2 (dBi) | 7.80 | 8.15 | 8.37 | 8.54 | 8.67 | 8.73 |
| Radiation efficiency, port 1 (%) | 86.2 | 88.3 | 88.9 | 88.0 | 86.2 | 83.7 |
| Radiation efficiency, port 2 (%) | 88.0 | 89.6 | 90.4 | 90.6 | 90.5 | 90.2 |
| Total efficiency (with mismatch), port 1 / port 2 (%) | 81.1 / 86.3 | 83.8 / 88.8 | 85.2 / 89.0 | 86.1 / 88.6 | 85.5 / 88.5 | 81.6 / 88.4 |
| Broadside XPD, port 1 / port 2 (dB) | 48.9 / 45.0 | 47.0 / 46.0 | 45.9 / 46.9 | 45.4 / 47.4 | 45.1 / 47.0 | 44.5 / 46.4 |

- **Beam.** Beamwidth is 50–56° in the E-plane and 68–72° in the H-plane. Front-to-back ratio is 11.8–13.8 dB (port 1) and 9.3–10.4 dB (port 2).
- **Cross-polarization.** Inside the 3 dB beam, the local cross-polarization stays at least 19.9 dB below co-pol.
- **Efficiency at the band edge.** Port 1's radiation efficiency falls to 83.7% at 3.8 GHz, 2.5 points below the released design. It is the main cost of the deeper port-1 match.

## 5. Tolerances

Nineteen hardware-model runs, one or several errors at a time (`..\scripts\batch_i4g.py`, `..\results\i4g`):
- ±0.25 mm on either air spacer;
- FR4 εr 4.2 and 4.6;
- ±0.15 mm on the printed patch offset;
- a 0.5 mm metasurface shift;
- round (as-built) copper conductors;
- a misplaced mirror rod: 1 mm further out, 0.5 mm closer, or 0.3 mm sideways;
- stacked combinations of a thin spacer, low εr and a changed metasurface gap.

| Over the 19 cases | Value | Weakest case |
| :--- | :--- | :--- |
| Worst S11 in n78 | −10.45 dB | ground spacer 4.25 mm + εr 4.6 (at 3.8 GHz) |
| Worst S22 in n78 | −13.44 dB | spacer 3.75 mm + εr 4.2 + metasurface gap 4.5 mm |
| Isolation | 50.7–61.5 dB | εr 4.6 (50.7 dB at 3.31 GHz) |
| S11 / S22 dip | −16.0 to −29.7 / −18.7 to −26.1 dB | the dips need the nominal spacers and εr |

Every case covers n78 on both ports (`figures/tolerance.png`). The ±0.1 mm spacer tolerance of the released design is kept.

## 6. Fabrication check and the port-1 stub trim

After an external review of the solved project, the PCB and launch tolerances were checked in HFSS (`..\scripts\batch_i4i.py`), one change at a time. A circuit model's predictions were committed before solving (`..\scripts\circuit_model\fab_sensitivity_model.py`), and it matched HFSS within 0.05–0.43 dB.

| Case | S11 worst (model) | S22 worst | Isolation | n78 matched |
| :--- | :---: | :---: | :---: | :---: |
| Feed board 0.72 mm (−10 %) | −9.96 (−9.91) dB | −16.48 dB | 55.46 dB | no, at 3.300 GHz only |
| Same board, port-1 stub trimmed to 8.0 mm | **−11.15** (−10.78) dB | −16.46 dB | 54.73 dB | yes |
| Under-etch (traces +0.05 mm, slots −0.05 mm) | −11.24 (−11.18) dB | −16.24 dB | 56.18 dB | yes |
| 0.72 mm board + under-etch | −9.31 (−9.26) dB | −16.02 dB | 52.93 dB | no, 3.300–3.340 GHz |
| Same board, stub trimmed to 7.75 mm | **−10.74** (−10.35) dB | −16.00 dB | 52.05 dB | yes |
| Feed board 0.88 mm (+10 %) | −13.24 (−13.67) dB | −15.32 dB | 49.72 dB | yes |
| Bare coax centre conductor 0.5 / 1.5 mm | −12.97 / −10.84 dB | −13.46 / −14.45 dB | 60.38 / 50.99 dB | yes |

- **What fails.** Only a feed board at the thin end of the standard ±10 % thickness tolerance fails, and only at the lower band edge.
- **Two remedies.**
  - Order the feed board as 0.8 ± 0.05 mm, or measure the delivered boards.
  - If a built antenna misses n78 at 3.3 GHz, shorten the port-1 open stub. HFSS confirms the fix: 1.5 mm for a 0.72 mm board, 1.75 mm with under-etch. Isolation then stays at 52 dB or more, and S22 does not change.
- **Why not change the nominal stub instead.** A shorter nominal stub does not help. No length from 8.5 to 9.5 mm passes the thin, under-etched corner, and below about 9.25 mm the nominal dip misses −20 dB.
- **The one case below 50 dB.** The 0.88 mm board's 49.72 dB was solved on the coarsest mesh of the batch, in the 27 mm air box, which reads isolation low (Section 7).

## 7. Numerical accuracy of the isolation

At 51–54 dB, |S21| is 0.002–0.003, the same order as the ΔS stopping criterion, so convergence alone does not bound S21. Two separate effects were checked.

- **Mesh** (27 mm air box). The converged mesh paths give 51.4–53.2 dB. The finest mesh the Student licence accepts is the ΔS 0.0025 target (about 50,000 elements); the ΔS 0.0015 target needed 64,722 elements and was rejected. A path stopped unconverged at 12 passes read 55.5 dB and is not used. Matching changes by less than 0.1 dB between meshes.
- **Air box** (ΔS 0.0025). The radiation boundary reflects a weak echo. It changes S21 by 0.0014 from a 27 to a 40 mm box and by 0.0010 from 40 to 50 mm, 2–13 times the mesh-to-mesh change (0.0001–0.0005), with a steadily turning phase.
  - Isolation reads 51.37 dB in a 27 mm box, 57.51 dB at 40 mm and 56.09 dB at 50 mm, so it has not settled at 40 mm.
  - A one-echo model fitted to the three boxes (`..\scripts\box_echo_fit.py`) puts the reflection-free isolation at 52.2–56.7 dB, best fit 54.3 dB. Three boxes cannot narrow it further.
  - The worst-case S11 and S22 move by at most about 1 dB between boxes; the S11 dip is −20.07 to −21.48 dB in every box.

**Quote the isolation as ≥ 51 dB (simulated)**, the lowest value in any box, with about 54 dB as a central estimate; never 57.5 dB. Measured isolation also includes the test cables and connectors (Section 8), and published comparisons lose several dB from simulation to prototype. The measurement is the reference for any isolation claim.

## 8. Production and test

- **Production files.** Gerbers, drill files, parts list, assembly drawing and the measurement comparison script are in this folder (`README.md`).
- **Verification.** `verify_production.py` (22/22 checks) reads every Gerber and drill file back and compares it with the solved HFSS project's own geometry records: the five feed sheets, slots, holes, the 18 vias, the patch and the nine cells. The metasurface board is checked byte for byte against the released one.
- **Measurement kit.** `measurement\compare_measured.py` uses this design's simulated reference and its 25 tolerance runs. It adds a port-1 stub-trim hint that recommends trimming only when port 1 misses the lower part of n78 (a shorter stub raises the dip frequency).
- **Measuring the isolation.** At −51 to −54 dB, current on the outside of the test cables can couple more strongly than the antenna itself. The cable routing, RF absorber, leakage floor (≤ −65 dB) and move-the-cables check in `README.md` are required before an isolation figure is quoted.

## 9. Limitations

- All results are simulated; no prototype has been measured.
- The −20 dB dips need the nominal assembly (Section 5). The guaranteed property is n78 coverage at ≤ −10 dB.
- Port 1's efficiency at 3.8 GHz (83.7%) and the broadside cross-polarization (≥ 44.5 dB) are slightly worse than in the released design.
- The isolation figure depends on the radiation boundary by a few dB (Section 7), and the Student licence's mesh limit prevents a finer check.
