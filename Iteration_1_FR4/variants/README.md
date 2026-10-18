# Iteration 1 (FR4) Variants

> **Solver accuracy (added 17 October 2026, corrected 18 October 2026).** The values in this document come from HFSS solutions with first-order elements and a mesh adapted at 3.5 GHz. With second-order elements and the mesh adapted across n78 (3.3, 3.55 and 3.8 GHz, two converged passes), the hardware model gives 48.4 dB isolation, against 43–47 dB here, so 43–48 dB across solver settings. (The note of 17 October gave about 36 dB; that came from a solver-setup error found by a review on 18 October.) Second-order elements give about 2.5 points less radiation efficiency (86–90% in the hardware model) and 0.1–0.25 dB less gain. Match, bandwidth and patterns agree within about 1 dB. Details: [Iteration_3_Symmetry/README.md](../../Iteration_3_Symmetry/README.md), "Release validation". The prototype measurement decides.

Each folder holds the full Phase 7 export of the final design (coax feed, design model) with one change. All were solved with the same scripts and converged to Max ΔS ≤ 0.0095. Analysis is in `final_design_report.md`, Section 8.

| Folder | Change | Key result |
| :--- | :--- | :--- |
| `no_metasurface` | `INCLUDE_METASURFACE = False` (cells removed, FR4 board kept) | Neither port matched in n78 (worst −7.9 / −7.6 dB); realized gain up to 1.46 dB lower. The metasurface is part of the double-tuned match. |
| `reflector_15mm` | `INCLUDE_REFLECTOR = True`, `refl_h = 15mm` (70 × 70 mm metal plate) | Match −11.32 / −15.79 dB; isolation ≥ 42.2 dB; F/B 16.5–25.7 dB; realized gain 8.69–9.49 dBi; XPD ≥ 32.0 dB; height 25.9 mm. Highest gain. |
| `reflector_12mm` | `refl_h = 12mm` | F/B 16.8–25.7 dB; isolation ≥ 41.2 dB; XPD ≥ 31.2 dB; height 22.9 mm. |
| `reflector_10mm` | `refl_h = 10mm` | F/B 17.5–26.3 dB; isolation ≥ 43.8 dB; gain 8.49–9.17 dBi; XPD ≥ 30.5 dB; height 20.9 mm (lowest-profile reflector option). |
| `reflector_15mm_90` | `refl_h = 15mm`, `refl_size = 90mm` | A larger plate is worse: F/B 15.8–23.8 dB, isolation ≥ 36.1 dB, port 1 −10.65 dB. The 70 mm plate is the better choice. |

The hardware model with the 15 mm reflector (copper, standoffs) is in `..\prefab_check\prefab_reflector_15mm\`: F/B 16.5–27.3 dB, isolation ≥ 44.8 dB, gain up to 9.42 dBi.

The variants of the original edge-fed design are in the git history (commit `375ca0d`).

Regenerate the figures and metrics for a variant with:
```cmd
py -3.11 Iteration_1_FR4\generate_all_champion_plots.py Iteration_1_FR4\variants\<folder>
```
To re-solve a variant, set the switch in `fr4_design_values.py`, point `RESULTS_DIR` at a new folder, then run the build and Phase 7 scripts. Keep the project path short: HFSS field files under long directory names can exceed the Windows 260-character path limit and abort the solve.
