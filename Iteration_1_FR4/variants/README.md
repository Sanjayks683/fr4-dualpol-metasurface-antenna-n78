# Iteration 1 (FR4) Variants

Each folder holds the full Phase 7 export of the final design (port-1 stub 4.5 mm, design model) with one change. All were solved with the same scripts and convergence target (Max ΔS ≤ 0.01; `reflector_15mm` stopped at 0.011 and `reflector_10mm` at 0.010). Analysis is in `final_design_report.md`, Section 8.

| Folder | Change | Key result |
| :--- | :--- | :--- |
| `no_metasurface` | `INCLUDE_METASURFACE = False` (cells removed, FR4 board kept) | Neither port matched in n78 (worst −7.4 dB); realized gain up to 1.45 dB lower. The metasurface is part of the double-tuned match. |
| `reflector_15mm` | `INCLUDE_REFLECTOR = True`, `refl_h = 15mm` (70 × 70 mm metal plate) | Matching unchanged; isolation ≥ 40.0 dB; F/B 19.1–28.9 dB; realized gain 8.11–9.11 dBi; height 25.9 mm. Recommended for panel mounting. |
| `reflector_12mm` | `refl_h = 12mm` | F/B 18.8–26.8 dB; isolation ≥ 38.2 dB; XPD ≥ 39.1 dB; height 22.9 mm. |
| `reflector_10mm` | `refl_h = 10mm` | F/B 19.4–26.7 dB; isolation ≥ 38.4 dB; XPD ≥ 36.2 dB; height 20.9 mm (lowest-profile reflector option). |
| `reflector_15mm_90` | `refl_h = 15mm`, `refl_size = 90mm` | A larger plate lowers F/B (16.6–24.7 dB); the 70 mm plate is the better choice. |

The hardware model with the 15 mm reflector (connectors, copper, standoffs) is in `..\prefab_check\prefab_reflector_15mm\`: F/B 16.4–35.4 dB, isolation ≥ 37.8 dB.

Regenerate the figures and metrics for a variant with:
```cmd
py -3.11 Iteration_1_FR4\generate_all_champion_plots.py Iteration_1_FR4\variants\<folder>
```
To re-solve a variant, set the switch in `fr4_design_values.py`, point `RESULTS_DIR` at a new folder, then run the build and Phase 7 scripts. Keep the project path short: HFSS field files under long directory names can exceed the Windows 260-character path limit and abort the solve.
