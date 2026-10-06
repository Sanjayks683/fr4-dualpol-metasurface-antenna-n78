# Dual-Polarized Aperture-Coupled Patch Antenna on FR4 — 5G NR n78 (3.3–3.8 GHz)

Two-port, dual linearly polarized (0°/90°; ±45° when mounted rotated by 45°) patch antenna with a 3×3 metasurface, built entirely on FR4 and simulated in Ansys HFSS 2025 R2 (Student). **Iteration 1 is the main design.**

Converged results (Max ΔS 0.0088) across all of n78 (3.3–3.8 GHz):
- **Match:** S11 ≤ −12.2 dB and S22 ≤ −15.2 dB.
- **Isolation:** ≥ 42.8 dB.
- **Realized gain:** 7.97–8.51 dBi.
- **Efficiency:** 83.4–88.9% radiation efficiency on FR4.
- **Polarization:** broadside XPD ≥ 43.5 dB.
- **Size:** 70 × 70 × 10.9 mm.

An optional rear reflector, 15 mm below the feed board, raises the front-to-back ratio from 9.8–13.4 dB to 18.8–28.1 dB and the realized gain to 8.09–9.19 dBi.

**Pre-fabrication check:** the design was re-solved with SMA connectors, 35 µm rough copper and nylon corner standoffs (the hardware model). It still covers n78 on both ports, with worst-case match −11.63 / −16.25 dB, isolation ≥ 41.3 dB, gain 7.94–8.74 dBi and efficiency 80–86%. Board misalignment up to 0.5 mm is harmless. The ground-to-patch spacer must be held to ±0.1 mm, and standoffs must be nylon, not metal. Details: [Iteration_1_FR4/prefab_check/README.md](Iteration_1_FR4/prefab_check/README.md).

**How it works:** an equivalent circuit, checked against 12 HFSS runs, shows that each port's match comes from a patch resonance plus a stub-controlled series resonance. Each dimension tunes only its own port: [Iteration_1_FR4/circuit_model/README.md](Iteration_1_FR4/circuit_model/README.md).

- Results and dimensions: [design_parameters.md](design_parameters.md)
- Full write-up (design method, validation, comparison with the original Rogers design): [final_design_report.md](final_design_report.md)
- Figures and raw exports: [Iteration_1_FR4/](Iteration_1_FR4/)
- Comparison with published work, and verification of the Review 1 citations: [literature_comparison.md](literature_comparison.md)
- Literature review with 22 verified references (replaces the Review 1 section): [literature_review.md](literature_review.md)
- What is and isn't new, from a 410-paper prior-art search: [novelty_assessment.md](novelty_assessment.md)

## Status and Next Steps

| Step | Status | Where |
| :--- | :--- | :--- |
| Design and full-wave validation | Done | `final_design_report.md` |
| Pre-fabrication hardware model | Done | `Iteration_1_FR4/prefab_check/` |
| Fabrication files (Gerbers, drill, assembly drawing, parts list) | **Ready to order** (verified, 78/78 checks) | [Fabrication/README.md](Fabrication/README.md) |
| Measurement plan and comparison script | Ready | [Iteration_1_FR4/measurement/README.md](Iteration_1_FR4/measurement/README.md) |
| Conference-paper draft | Drafted; needs measured data | [paper/README.md](paper/README.md) |
| Order boards and parts; book lab time | **To do (you)** | `Fabrication/bill_of_materials.csv` |
| Assemble, measure, run `compare_measured.py` | To do | `Iteration_1_FR4/measurement/` |

## Workflow

Every dimension lives in one file, [fr4_design_values.py](fr4_design_values.py). The AEDT scripts read it with `execfile`, and the calculator reads it too.

1. `py -3.11 calculate_dimensions.py` prints the analytical starting values and checks the layout (feed/slot clearances, symmetry) of the values in `fr4_design_values.py`.
2. Build the model (creates `Project_FR4.aedt`, replacing any previous build of the design):
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -ng -RunScriptAndExit "C:\Users\Slegion\Documents\Ansoft\Build_Dual_Polarized_Patch.py"
   ```
3. Solve and export everything to `Iteration_1_FR4\` (about 2–3 minutes):
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -ng -RunScriptAndExit "C:\Users\Slegion\Documents\Ansoft\Phase7_FarField_Validation.py"
   ```
4. `py -3.11 Iteration_1_FR4\generate_all_champion_plots.py` regenerates the figures and `metrics_Iteration1_FR4.json/.txt`.

Re-run step 2 after changing `SLOT1_Y_MM`, `gnd_size`, `sub1_h`, `HARDWARE_VARS` or any of the switches (`INCLUDE_*`, `SLOT1_H_SHAPED`, `PORT_MODEL`, `METAL_MODEL`, `SPACER_MATERIAL`). Port positions and geometry options are fixed at build time; the other `DESIGN_VARS` are applied by step 3. The default switches build the idealized design model; `PORT_MODEL = "sma"`, `METAL_MODEL = "copper"` and `INCLUDE_SPACERS = True` build the hardware model.

The Student edition aborts a solve whose mesh exceeds its limit (74,320 tetrahedra was rejected). Setup1 caps mesh growth to stay below it; see the comment in the build script.

## Folder Map

| Path | Contents |
| :--- | :--- |
| `fr4_design_values.py` | Dimensions, stack-up, switches, project names |
| `Build_Dual_Polarized_Patch.py` | Parametric HFSS model (IronPython 2.7) |
| `Phase7_FarField_Validation.py` | Solve + exports: S-parameters, convergence, far fields per port |
| `calculate_dimensions.py` | Analytical estimates and layout checks |
| `Iteration_1_FR4/` | Final results, figures, metrics |
| `Iteration_1_FR4/design_exploration/` | Log of all exploration runs, milestone data, design-evolution figure |
| `Iteration_1_FR4/variants/` | Final design with the metasurface removed / with a rear reflector |
| `Iteration_1_FR4/prefab_check/` | Hardware model (SMA connectors, copper, standoffs), each effect alone, assembly tolerance |
| `Iteration_1_FR4/circuit_model/` | Equivalent-circuit model, its validation runs and sensitivities |
| `Iteration_1_FR4/measurement/` | Measurement plan; `compare_measured.py` (put measured files in `data\`) |
| `Fabrication/` | Gerber/drill files per board (zipped for upload), verification, assembly drawing, parts list |
| `paper/` | Conference-paper draft (`main.tex`) and its figures |
| `Iteration_1_FR4/direct_port_baseline/` | First FR4 attempt (original geometry ported directly; not matched) |
| `ansys_cli_and_scripting_reference.md` | AEDT command line and scripting notes |

## Legacy Rogers Design (superseded)

`Project3.aedt`, `Iteration_1_Dual_Dip_Flagship/`, `Iteration_2_Parametric_Sensitivity/`, `Optimize_Dual_Polarized_Patch.py` and the `review_1_*` files describe the original RO4003C / RT5880 / RO4350B design. That design was never impedance-matched (S11 ≈ −3 dB across 2.8–4.2 GHz) and neither of its HFSS solves converged; see the report for the analysis. The pre-FR4 scripts and docs are kept in `_Rogers_Original_Backup/`.
