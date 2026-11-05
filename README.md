# Dual-Polarized Aperture-Coupled Patch Antenna on FR4 — 5G NR n78 (3.3–3.8 GHz)

Two-port, dual linearly polarized (0°/90°; ±45° when mounted rotated by 45°) patch antenna with a 3×3 metasurface, built entirely on FR4 and simulated in Ansys HFSS 2025 R2 (Student).

## Final design: Iteration 4 (−20 dB matching, response to Review 2)

**Every file of the final design is in [Final_Design_Iteration_4/](Final_Design_Iteration_4/README.md):** the solved HFSS project, all results and figures, the production package and the scripts that built and checked it.

The second review asked for −20 dB reflection with the isolation kept at its best. Iteration 4 keeps the previous release's structure and changes three things:
- **Feed lines:** a 0.57 × 5.5 mm section at the port-1 coax junction, a 9.5 mm port-1 stub, and a shorter port-2 line and stub.
- **Metasurface spacer:** 4.75 mm.
- **Patch offset:** −0.85 mm.

Simulated, hardware model:
- **Match:** dips of −20.83 dB (S11, 3.70 GHz) and −21.42 dB (S22, 3.38 GHz); S11 ≤ −12.04 dB and S22 ≤ −15.99 dB across n78; both ports matched in all 19 tolerance cases.
- **Isolation:** 53.2 dB nominal, 50.7–61.5 dB over the tolerance cases. It depends on the radiation boundary by a few dB, so quote ≥ 51 dB.
- **Gain and efficiency:** 7.8–8.8 dBi; 83.7–90.6% radiation efficiency on standard FR4.
- **Fabrication:** feed board 0.8 ± 0.05 mm. If a thinner board leaves port 1 short at 3.3 GHz, a 1.5–1.75 mm trim of the port-1 stub restores it (confirmed in HFSS).

**Production package:** Gerbers checked against the solved HFSS project (22/22), parts list, assembly drawing and measurement kit, in [Final_Design_Iteration_4/production/](Final_Design_Iteration_4/production/README.md). Results and limitations are in its [DESIGN_REPORT.md](Final_Design_Iteration_4/production/DESIGN_REPORT.md); the development history is in [Iteration_4_Matching/CHECKPOINT.md](Iteration_4_Matching/CHECKPOINT.md). All values are simulated; building and measuring the prototype is the next step.

## Previous release: Iteration 3

The base design below plus a passive mirror cable, a 0.45 mm printed patch offset and a 6.0 mm port-1 stub. Its production package (Gerbers, parts list, assembly drawing, design report, measurement script) is in [Iteration_3_Symmetry/production/](Iteration_3_Symmetry/production/README.md) and remains orderable; full results are in [DESIGN_REPORT.md](Iteration_3_Symmetry/production/DESIGN_REPORT.md).

Simulated across n78 (hardware model: coax feed, 35 µm rough copper, nylon standoffs; second-order elements, mesh adapted at 3.3/3.55/3.8 GHz, every run converged):
- **Match:** S11 ≤ −11.71 dB, S22 ≤ −13.85 dB; −10 dB bands 3.21–3.92 GHz (20.1%) and 3.21–4.16 GHz (25.9%).
- **Isolation:** **54.0 dB** (53.2–55.4 dB across mesh settings on the same geometry); 50.6–56.2 dB over 19 manufacturing-tolerance cases (including the as-built conductor model and a misplaced hand-soldered mirror rod), with both ports matched across n78 in every case. The mirror cable and patch offset together add 8.2 dB over the same antenna without them.
- **Realized gain:** 7.7–8.8 dBi (8.3–9.3 dBi with the optional 15 mm reflector).
- **Efficiency:** 86–90% radiation efficiency on standard FR4.
- **Polarization:** broadside XPD ≥ 48.2 dB; ≥ 19.4 dB anywhere inside the 3 dB beam.
- **Size:** 70 × 70 × 10.9 mm board stack.

Presentation of this release: https://claude.ai/artifact/E1JrFgN6djZTesQEZdHJys (the Review-2 link, https://claude.ai/artifact/4Pkjhz3ED3js8txXuzyBeZ, shows the same deck; source in `review_2_deck/`).

## Base design (Iteration 1)

The design everything above builds on, and the fallback: its own fabrication package in `Fabrication/` stays ready to order. Predicted performance across all of n78 (3.3–3.8 GHz). These figures are for the **hardware model**, which includes the semi-rigid coax feed, 35 µm rough copper and nylon corner standoffs of the real prototype:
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
| Base design and full-wave validation | Done (228 HFSS exploration and validation runs) | `final_design_report.md` |
| Coax feed and pre-fabrication hardware model | Done | `Iteration_1_FR4/coax_feed/`, `Iteration_1_FR4/prefab_check/` |
| Iteration 3 (mirror cable, patch offset, 6.0 mm port-1 stub): release validation with the corrected solver setup | Done (54.0 dB; 50.6–56.2 dB over tolerances, against 48.4 dB for the base design on the same settings) | [Iteration_3_Symmetry/README.md](Iteration_3_Symmetry/README.md) |
| Iteration 3 production package (previous release) | Ready to order (18/18 checks on top of the base package's 94/94) | [Iteration_3_Symmetry/production/](Iteration_3_Symmetry/production/README.md) |
| **Final design, Iteration 4** (−20 dB dips): validation, fabrication, mesh and air-box checks | **Done** (19/19 tolerance cases matched; isolation ≥ 51 dB) | [Iteration_4_Matching/CHECKPOINT.md](Iteration_4_Matching/CHECKPOINT.md) |
| **Final-design production package** (Gerbers, drill, assembly drawing, parts list, design report, measurement kit) | **Ready to order** (22/22 checks against the solved HFSS project) | [Final_Design_Iteration_4/production/](Final_Design_Iteration_4/production/README.md) |
| Base-design fabrication files (fallback) | Ready to order (94/94 checks) | [Fabrication/README.md](Fabrication/README.md) |
| A/B test boards (mirror-cable and offset comparison on hardware) | Ready | [Iteration_3_Symmetry/fabrication/](Iteration_3_Symmetry/fabrication/README.md) |
| Measurement comparison script (input validation, pass/fail exit status, stub-trim hint) | Ready | `Final_Design_Iteration_4/production/measurement/compare_measured.py` |
| Presentation | Done for Iteration 3; not yet updated for Iteration 4 | https://claude.ai/artifact/E1JrFgN6djZTesQEZdHJys |
| Conference paper | Not yet rewritten for the final design; needs measured data | [paper/README.md](paper/README.md) |
| Order boards and parts; book lab time | **To do (you)** | `Final_Design_Iteration_4/production/bill_of_materials.csv` |
| Assemble, measure, run `compare_measured.py` | To do | `Final_Design_Iteration_4/production/measurement/` |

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
| `Final_Design_Iteration_4/` | **Final design (Iteration 4):** HFSS project, results, figures, scripts, `final_dimensions.csv`, and `production/` (Gerbers, parts list, assembly drawing, `DESIGN_REPORT.md`, measurement kit) |
| `Iteration_4_Matching/` | Iteration 4 development: circuit-model screens, every batch run (`results/`), fabrication and air-box checks, `CHECKPOINT.md` |
| `Iteration_3_Symmetry/production/` | Previous release (Iteration 3): Gerbers, parts list, assembly drawing, `DESIGN_REPORT.md`, figures, measurement script |
| `Iteration_3_Symmetry/` | Iteration 3 development: build/solve scripts, release validation runs (`results/`, `release_summary.py`), A/B test boards |
| `Iteration_1_FR4/` | Base design: results, figures, metrics |
| `Iteration_1_FR4/design_exploration/` | Log of all exploration runs, milestone data, design-evolution figure |
| `Iteration_1_FR4/variants/` | Base design with the metasurface removed / with a rear reflector |
| `Iteration_1_FR4/coax_feed/` | Coax feed: tuning runs, launch model, edge-feed vs coax-feed comparison |
| `Iteration_1_FR4/prefab_check/` | Hardware model (copper, standoffs), each effect alone, metal standoffs, reflector, assembly tolerance |
| `Iteration_1_FR4/circuit_model/` | Equivalent-circuit model, its validation runs and sensitivities |
| `Iteration_1_FR4/field_plots/` | Field export and the parity (symmetry) figure |
| `Iteration_1_FR4/measurement/` | Measurement plan; `compare_measured.py` (put measured files in `data\`) |
| `Fabrication/` | Base design: Gerber/drill files per board (zipped for upload), verification, assembly drawing, parts list |
| `paper/` | Conference-paper draft (`main.tex`, still describes the base design) and its figures |
| `review_2_deck/` | Presentation of Iteration 3 (12 slides), published at https://claude.ai/artifact/E1JrFgN6djZTesQEZdHJys and at the Review-2 link https://claude.ai/artifact/4Pkjhz3ED3js8txXuzyBeZ; this folder keeps the slide source of the Review-2 link (images are stored with the published deck) |
| `Iteration_1_FR4/direct_port_baseline/` | First FR4 attempt (original geometry ported directly; not matched) |
| `ansys_cli_and_scripting_reference.md` | AEDT command line and scripting notes |

## Legacy Rogers Design (superseded)

`Project3.aedt`, `Iteration_1_Dual_Dip_Flagship/`, `Iteration_2_Parametric_Sensitivity/`, `Optimize_Dual_Polarized_Patch.py` and the `review_1_*` files describe the original RO4003C / RT5880 / RO4350B design. That design was never impedance-matched (S11 ≈ −3 dB across 2.8–4.2 GHz) and neither of its HFSS solves converged; see the report for the analysis. The pre-FR4 scripts and docs are kept in `_Rogers_Original_Backup/`.
