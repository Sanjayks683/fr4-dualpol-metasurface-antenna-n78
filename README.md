# Dual-Polarized Aperture-Coupled Patch Antenna on FR4 — 5G NR n78 (3.3–3.8 GHz)

Two-port, dual linearly polarized (0°/90°; ±45° when mounted rotated by 45°) patch antenna with a 3×3 metasurface, built entirely on FR4 and simulated in Ansys HFSS 2025 R2 (Student). **Iteration 1 is the main design.**

Predicted performance across all of n78 (3.3–3.8 GHz). These figures are for the **hardware model**, which includes the semi-rigid coax feed, 35 µm rough copper and nylon corner standoffs of the real prototype:
- **Match:** S11 ≤ −11.0 dB and S22 ≤ −13.9 dB on every solver setting tried. The most refined solution gives −10.99 / −14.00 dB; the −10 dB bands are about 3.15–3.98 and 3.18–4.17 GHz.
- **Isolation:** **43–48 dB simulated across solver settings; 48.4 dB on the most refined mesh.** Single-ended feeds, no decoupling structure. See *Solver accuracy* below. The prototype measurement decides.
- **Realized gain:** 7.7–8.8 dBi (8.6–9.4 dBi with the optional reflector).
- **Efficiency:** 86–90% radiation efficiency on standard FR4 with second-order elements (89–93% with first-order elements).
- **Polarization:** broadside XPD ≥ 38.5 dB.
- **Size:** 70 × 70 × 10.9 mm.

**Solver accuracy (added 17 October 2026, corrected 18 October 2026).** Most numbers in this project come from HFSS solutions with first-order elements and a mesh adapted at 3.5 GHz. A later check ([Iteration_3_Symmetry/README.md](Iteration_3_Symmetry/README.md), "Review response") checked how much the isolation depends on the mesh:
- The hardware model gives 43–47 dB with meshes adapted at 3.5 GHz and 48.4 dB with second-order elements and the mesh adapted at 3.3, 3.55 and 3.8 GHz (two converged passes). The "about 36 dB" stated here on 17 October came from runs whose multi-frequency setup HFSS had silently saved as 2–20 GHz broadband; a review found this on 18 October and the runs were repeated with the setup verified in each saved project.
- Second-order elements give about 2.5 points less radiation efficiency and 0.1–0.25 dB less gain.
- Match, bandwidth, gain and patterns agree within about 1 dB across settings.

Isolation figures quoted elsewhere in this repository (e.g. "≥ 43.3 dB", "≥ 46.3 dB") are first-order values; the most refined solutions agree with them or are slightly higher.

The design model (perfect metal, unsupported air gaps) gives S11 ≤ −11.76 dB, S22 ≤ −16.2 dB, isolation ≥ 46.3 dB (first order) and 8.1–8.9 dBi. An optional reflector 15 mm below the feed board raises the front-to-back ratio from 8.7–12.4 dB to 16.5–25.7 dB.

**Coax feed:** each port is fed by a 0.086 in semi-rigid coax that lies along the underside of the feed board, so only 9.5 mm (port 1) and 5 mm (port 2) of lossy FR4 microstrip remain. Compared with the original microstrip-from-the-edge feed, this raises radiation efficiency by 6–9 points in like-for-like first-order solutions (80.7–86.3% → 89.0–92.7%). A fitted launch model set the junction positions, stubs and a port-2 launch pad for robustness ([Iteration_1_FR4/coax_feed/README.md](Iteration_1_FR4/coax_feed/README.md)).

**Pre-fabrication check:**
- **Spacer tolerance:** a ±0.25 mm error in the ground-to-patch spacer still leaves port 1 at about −11.1 to −11.3 dB worst case.
- **Board misalignment:** offsets up to 0.5 mm keep full n78 coverage. Their effect on isolation is within the solver uncertainty described above.
- **Hardware:** standoffs and screws must be nylon, not metal.

Details: [Iteration_1_FR4/prefab_check/README.md](Iteration_1_FR4/prefab_check/README.md).

**How it works:** the two slots are centred on one symmetry plane, so port 1 excites a field that is 99.95% odd about that plane and port 2 one that is 99.94% even, and the two cannot couple ([field plots](Iteration_1_FR4/field_plots/README.md)). An equivalent circuit, checked against 12 HFSS runs, shows that each port's match comes from a patch resonance plus a stub-controlled series resonance, and that each dimension tunes only its own port ([circuit model](Iteration_1_FR4/circuit_model/README.md)).

- Results and dimensions: [design_parameters.md](design_parameters.md)
- Full write-up (design method, validation, comparison with the original Rogers design): [final_design_report.md](final_design_report.md)
- Figures and raw exports: [Iteration_1_FR4/](Iteration_1_FR4/)
- Comparison with published work, and verification of the Review 1 citations: [literature_comparison.md](literature_comparison.md)
- Literature review with 22 verified references (replaces the Review 1 section): [literature_review.md](literature_review.md)
- What is and isn't new, from a 410-paper prior-art search: [novelty_assessment.md](novelty_assessment.md)

## Status and Next Steps

| Step | Status | Where |
| :--- | :--- | :--- |
| Design and full-wave validation | Done (228 HFSS exploration and validation runs) | `final_design_report.md` |
| Coax feed and pre-fabrication hardware model | Done | `Iteration_1_FR4/coax_feed/`, `Iteration_1_FR4/prefab_check/` |
| Fabrication files (Gerbers, drill, assembly drawing, parts list) | **Ready to order** (verified, 94/94 checks) | [Fabrication/README.md](Fabrication/README.md) |
| Measurement plan and comparison script | Ready | [Iteration_1_FR4/measurement/README.md](Iteration_1_FR4/measurement/README.md) |
| Iteration 3: mirror cable and patch offset for higher isolation (chosen final design, production package in [Iteration_3_Symmetry/production/](Iteration_3_Symmetry/production/README.md)); A/B test boards | Simulated: 53.1 dB nominal, 49.7–53.5 dB over tolerances, against 48.4 dB for the main design on the same settings; boards ready | [Iteration_3_Symmetry/README.md](Iteration_3_Symmetry/README.md), [Iteration_3_Symmetry/fabrication/](Iteration_3_Symmetry/fabrication/README.md) |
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

Re-run step 2 after changing `SLOT1_Y_MM`, `gnd_size`, `sub1_h`, `ms_len1`, `ms_len2`, `HARDWARE_VARS` or any of the switches (`INCLUDE_*`, `SLOT1_H_SHAPED`, `FEED_MODEL`, `PORT_MODEL`, `METAL_MODEL`, `SPACER_MATERIAL`). Port positions, the coax stitching vias and geometry options are fixed at build time; the other `DESIGN_VARS` are applied by step 3. The default switches build the design model (coax feed, perfect metal, no supports); `METAL_MODEL = "copper"` and `INCLUDE_SPACERS = True` build the hardware model. `FEED_MODEL = "edge"` with `PORT_MODEL = "lumped"` and stubs of 4.5 / 3.5 mm rebuilds the original edge-fed design.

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
| `Iteration_1_FR4/coax_feed/` | Coax feed: tuning runs, launch model, edge-feed vs coax-feed comparison |
| `Iteration_1_FR4/prefab_check/` | Hardware model (copper, standoffs), each effect alone, metal standoffs, reflector, assembly tolerance |
| `Iteration_1_FR4/circuit_model/` | Equivalent-circuit model, its validation runs and sensitivities |
| `Iteration_1_FR4/field_plots/` | Field export and the parity (symmetry) figure |
| `Iteration_1_FR4/measurement/` | Measurement plan; `compare_measured.py` (put measured files in `data\`) |
| `Fabrication/` | Gerber/drill files per board (zipped for upload), verification, assembly drawing, parts list |
| `paper/` | Conference-paper draft (`main.tex`) and its figures |
| `review_2_deck/` | Slides for the next project review (16 slides), published at https://claude.ai/artifact/4Pkjhz3ED3js8txXuzyBeZ; this folder keeps the slide source (images are stored with the published deck) |
| `Iteration_1_FR4/direct_port_baseline/` | First FR4 attempt (original geometry ported directly; not matched) |
| `ansys_cli_and_scripting_reference.md` | AEDT command line and scripting notes |

## Legacy Rogers Design (superseded)

`Project3.aedt`, `Iteration_1_Dual_Dip_Flagship/`, `Iteration_2_Parametric_Sensitivity/`, `Optimize_Dual_Polarized_Patch.py` and the `review_1_*` files describe the original RO4003C / RT5880 / RO4350B design. That design was never impedance-matched (S11 ≈ −3 dB across 2.8–4.2 GHz) and neither of its HFSS solves converged; see the report for the analysis. The pre-FR4 scripts and docs are kept in `_Rogers_Original_Backup/`.
