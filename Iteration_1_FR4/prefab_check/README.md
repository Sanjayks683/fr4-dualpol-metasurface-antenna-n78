# Pre-Fabrication Check (Hardware Model)

> **Solver accuracy (added 17 October 2026, corrected 18 October 2026).** The values in this document come from HFSS solutions with first-order elements and a mesh adapted at 3.5 GHz. With second-order elements and the mesh adapted across n78 (3.3, 3.55 and 3.8 GHz, two converged passes), the hardware model gives 48.4 dB isolation, against 43–47 dB here, so 43–48 dB across solver settings. (The note of 17 October gave about 36 dB; that came from a solver-setup error found by a review on 18 October.) Second-order elements give about 2.5 points less radiation efficiency (86–90% in the hardware model) and 0.1–0.25 dB less gain. Match, bandwidth and patterns agree within about 1 dB. Details: [Iteration_3_Symmetry/README.md](../../Iteration_3_Symmetry/README.md), "Release validation". The prototype measurement decides.

The design model in `Iteration_1_FR4\` already includes the feed as built: a 0.086 in semi-rigid coax per port, lying on the underside of the feed board up to a short microstrip (`..\coax_feed\`). It still idealizes two things a real prototype has:
- zero-thickness perfect conductors instead of copper;
- nothing holding the boards apart across the two air gaps.

This folder solves the same design with each of these replaced by a model of the real part, first one at a time and then together (the **hardware model**). It also tests the hardware model against metal standoffs, a rear reflector and assembly errors. All runs use the same build and Phase 7 scripts and target Max ΔS ≤ 0.01.

**History.** This check was first made on the original edge feed (microstrip from the board edges, edge-launch SMA connectors). That version led to the port-1 stub re-tune (`port1_retune\`, historical) and then to the coax feed. Its complete hardware-model result is kept in `..\coax_feed\edge_feed_hardware_model\` and appears below as the last row.

## What the hardware model contains

Switches and dimensions are in `fr4_design_values.py` (`FEED_MODEL`, `PORT_MODEL`, `METAL_MODEL`, `INCLUDE_SPACERS`, `SPACER_MATERIAL`, `HARDWARE_VARS`).

| Part | Model |
| :--- | :--- |
| Coax feed (also in the design model) | Square 2.2 mm metal shield standing for the round shield soldered to its ground strip, 1.68 mm PTFE (εr 2.1), 0.51 mm centre conductor, from 10 mm beyond the board edge to 1 mm short of the trace. The bare centre conductor bends up onto the trace start. Square 0.6 mm vias every 4 mm tie the strip to the ground plane. A wave port sits on the far end of the PTFE, backed by the shield. |
| Printed copper | Finite-conductivity copper on the ground plane, feed lines, patch and metasurface: 35 µm thick, 1 µm rms roughness. Coax and vias stay PEC. With the reflector, the reflector plate is aluminium. |
| Standoffs | Four corner stacks, centered 4 mm from both board edges. Each stack: a hex standoff 4.0 mm long (feed board to patch board), a hex standoff 4.5 mm long (patch board to metasurface board), both 5.2 mm across flats; an M3 screw through all three boards; a 5.5 mm head and nut, 2.4 mm thick. Material is nylon 6/6 (εr 3.2, tan δ 0.02) or metal. The ground plane has a 3.2 mm clearance hole at each screw. |

The Touchstone files are renormalized to 50 Ω. Their reference plane is the end of the coax, 10 mm beyond each board edge.

## Results

| Model | Worst S11 / S22 in n78 (coverage) | −10 dB band P1 / P2 (GHz) | Min isolation | Realized gain P1 / P2 (dBi) | Radiation efficiency P1 / P2 | Broadside XPD | F/B | Final mesh (ΔS) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Design model (coax feed, perfect metal, no supports) | −11.76 / −16.20 dB (100% / 100%) | 3.145–3.985 / 3.185–4.115 | 46.3 dB | 8.41–8.66 / 8.07–8.87 | 90.3–93.4 / 91.8–93.7% | ≥ 36.6 dB | 8.7–12.4 dB | 37,348 (0.0096) |
| Copper only | −11.79 / −17.04 dB (100% / 100%) | 3.135–3.975 / 3.175–4.110 | 47.5 dB | 8.41–8.66 / 8.12–8.92 | 89.1–92.3 / 90.6–93.2% | ≥ 35.8 dB | 8.7–12.5 dB | 33,484 (0.0096) |
| Nylon standoffs only | −11.74 / −15.91 dB (100% / 100%) | 3.150–3.975 / 3.190–4.115 | 42.9 dB | 8.37–8.64 / 7.98–8.84 | 90.4–93.4 / 91.9–93.8% | ≥ 37.3 dB | 8.8–12.6 dB | 38,811 (0.0072) |
| **Hardware model (copper + standoffs)** | **−12.13 / −16.87 dB (100% / 100%)** | **3.135–3.985 / 3.175–4.110** | **43.3 dB** | **8.29–8.60 / 7.92–8.78** | **89.0–92.2 / 90.2–92.7%** | **≥ 38.5 dB** | **8.7–12.4 dB** | 35,148 (0.0091) |
| Hardware model, metal standoffs | −11.52 / −14.52 dB (100% / 100%) | 3.210–4.030 / 3.200–4.115 | 41.4 dB | 7.23–7.98 / 7.13–8.40 | 89.2–91.9 / 89.9–93.1% | ≥ 32.5 dB | 7.7–13.2 dB | 38,702 (0.0058) |
| Hardware model + 15 mm reflector | −11.57 / −16.21 dB (100% / 100%) | 3.140–3.965 / 3.180–4.090 | 44.8 dB | 8.57–8.72 / 8.64–9.42 | 88.3–91.7 / 90.0–92.6% | ≥ 30.7 dB | 16.5–27.3 dB | 39,767 (0.0082) |
| Edge-fed hardware model (before the coax feed) | −12.69 / −16.42 dB (100% / 100%) | 3.070–3.920 / 3.125–4.065 | 41.0 dB | 8.03–8.43 / 8.03–8.79 | 80.7–84.6 / 84.3–86.3% | ≥ 33.1 dB | 10.9–13.8 dB | 35,106 (0.0099) |

F/B is taken from the principal-plane cuts at 3.3, 3.5 and 3.8 GHz. ECC stays below 4 × 10⁻⁶ in every model.

![S-parameters](prefab_comparison.png)
![Gain and efficiency](prefab_gain_efficiency.png)

### Findings

- **The hardware model meets every n78 target the design model meets.** Both ports are matched across all of n78, with worst cases of −12.13 and −16.87 dB. Isolation stays at or above 43.3 dB in these first-order solutions, realized gain is 7.92–8.78 dBi and radiation efficiency 89.0–92.7%.
- **Copper** costs only about 1 point of radiation efficiency, against about 3 points with the edge feed: most of the copper loss was in the long feed lines.
- **Nylon standoffs** barely touch matching, gain or efficiency.
- **Isolation above 40 dB is fragile.** It comes from the cancellation of small residual couplings, so every perturbation moves it a few dB either way across the band. Expect the measured isolation to land in the mid-to-high 30s, consistent with the 4–7 dB simulation-to-measurement loss reported for published prototypes.
- **Use nylon standoffs and screws, not metal.** Metal standoffs act as short monopoles at the corners. They cost up to 1.1 dB of gain, take 0.6 dB of port-1 match margin and widen the H-plane beam at 3.5 GHz to 76–82°.
- **The reflector still works with real hardware.** With the 15 mm reflector, F/B is 16.5–27.3 dB and port 2 gain reaches 9.42 dBi, with isolation ≥ 44.8 dB. Broadside XPD drops to 30.7 dB and the worst cross-pol within the half-power beam to 16.1 dB below broadside co-pol.
- **Compared with the edge feed:** 6–9 points more radiation efficiency, 2.3 dB more isolation and 5 dB more broadside XPD. The cost is about 2 dB of front-to-back ratio on port 2, and 0.2–0.6 dB less port-1 match margin (`..\coax_feed\`).

## Assembly tolerance on the hardware model

`assembly_tolerance\` holds S-parameter runs of the hardware model with the patch board or metasurface board shifted relative to the feed board, and with the ground-to-patch spacer height changed (`assembly_tolerance_summary.csv`).

| Change | Worst S11 / S22 in n78 | Coverage P1 / P2 | Min isolation |
| :--- | :---: | :---: | :---: |
| As designed | −12.13 / −16.87 dB | 100% / 100% | 43.3 dB |
| Patch board +0.25 mm in x | −12.07 / −16.66 dB | 100% / 100% | 44.3 dB |
| Patch board +0.5 mm in x | −11.99 / −16.45 dB | 100% / 100% | 41.8 dB |
| Metasurface board +0.25 mm in x | −11.87 / −16.19 dB | 100% / 100% | 47.9 dB |
| Metasurface board +0.5 mm in x | −12.03 / −17.22 dB | 100% / 100% | 46.0 dB |
| Both boards +0.25 mm in x | −12.41 / −16.86 dB | 100% / 100% | 47.3 dB |
| Patch +0.25 mm, metasurface −0.25 mm in x | −11.95 / −17.35 dB | 100% / 100% | 43.2 dB |
| Patch board +0.5 mm in y | −12.20 / −16.82 dB | 100% / 100% | 46.9 dB |
| Metasurface board +0.5 mm in y | −11.91 / −16.29 dB | 100% / 100% | 47.0 dB |
| Ground–patch spacer 3.75 mm (−0.25) | −11.35 / −15.03 dB | 100% / 100% | 47.3 dB |
| Ground–patch spacer 3.85 mm (−0.15) | −11.87 / −16.01 dB | 100% / 100% | 51.6 dB |
| Ground–patch spacer 4.15 mm (+0.15) | −11.66 / −17.15 dB | 100% / 100% | 48.1 dB |
| Ground–patch spacer 4.25 mm (+0.25) | −11.31 / −16.82 dB | 100% / 100% | 49.9 dB |

- **Board misalignment is not a risk.** An x offset breaks the x = 0 symmetry that decouples the ports, yet offsets up to 0.5 mm, far more than M3 screws in 3.2 mm holes allow, cost at most 1.5 dB of isolation and 0.3 dB of port-1 match. Every case stays at 41.8 dB or better.
- **The ground-to-patch spacer needs no special care.** Port 1 keeps 1.3 dB of margin at ±0.25 mm and 1.7 dB at ±0.15 mm. The feed was tuned for exactly this case (`..\coax_feed\`). A thicker spacer moves port 1's response down in frequency and a thinner one moves it up, so thin nylon shims (0.1–0.2 mm) remain the simplest way to recentre port 1 on a measured prototype.

![Misalignment](assembly_tolerance/misalignment.png)
![Spacer tolerance](assembly_tolerance/spacer_tolerance.png)

## Reproduction

Set the switches in `fr4_design_values.py` (for example `METAL_MODEL = "copper"`, `INCLUDE_SPACERS = True`), point `RESULTS_DIR` at a new folder, and run the build and Phase 7 scripts. Keep the project in a short directory (Windows 260-character path limit). Then:
```cmd
py -3.11 Iteration_1_FR4\generate_all_champion_plots.py Iteration_1_FR4\prefab_check\<folder>
py -3.11 Iteration_1_FR4\prefab_check\compare_prefab.py
```
The assembly-tolerance runs change `patch_dx`, `patch_dy`, `ms_dx`, `ms_dy` and `air_h1` on the solved hardware model and solve only the S-parameter sweep. Connectors, standoffs and the coax are modelled as low-sided prisms to keep the initial mesh small under the Student mesh limit.
