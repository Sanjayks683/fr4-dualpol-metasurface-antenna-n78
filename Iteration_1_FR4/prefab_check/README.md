# Pre-Fabrication Check (Hardware Model)

The design model in `Iteration_1_FR4\` idealizes three things a real prototype has:
- 50 Ω lumped ports at the board edges instead of SMA connectors;
- zero-thickness perfect conductors instead of copper;
- nothing holding the boards apart across the two air gaps.

This folder solves the same design with each of these replaced by a model of the real part, first one at a time and then all together (the **hardware model**). It also tests the hardware model against assembly errors. All runs use the same build and Phase 7 scripts and target Max ΔS ≤ 0.01.

**Regression check.** After the hardware switches were added to the build script, the main design was rebuilt and re-solved with the default (idealized) switches. It converged to the same mesh (42,063 tetrahedra, ΔS 0.0088), and its S-parameters were bit-for-bit identical to the published ones.

**Port-1 re-tune.** In the first version of this check, port 1 had only 0.45 dB of margin under a ±0.25 mm spacer error. Port 1 was therefore re-tuned on the hardware model (`port1_retune\`): the port-1 stub was shortened from 5.0 to 4.5 mm. Every result below is for the re-tuned design.

## What the hardware model contains

Switches and dimensions are in `fr4_design_values.py` (`PORT_MODEL`, `METAL_MODEL`, `INCLUDE_SPACERS`, `SPACER_MATERIAL`, `HARDWARE_VARS`).

| Part | Model |
| :--- | :--- |
| SMA edge connectors | 50 Ω coax: 1.27 mm pin, 4.25 mm PTFE (εr 2.1), 12-sided, 10 mm long, in a 6.35 mm square metal body. The pin runs 2 mm onto the trace (1.27 × 0.64 mm tab). The body's face at the board edge meets the ground plane. A wave port sits on the far end of the PTFE, backed by the body. |
| Printed copper | Finite-conductivity copper on the ground plane, feed lines, patch and metasurface: 35 µm thick, 1 µm rms roughness. Connector parts stay PEC. With the reflector, the reflector plate is aluminium. |
| Standoffs | Four corner stacks, centered 4 mm from both board edges. Each stack: a hex standoff 4.0 mm long (feed board to patch board), a hex standoff 4.5 mm long (patch board to metasurface board), both 5.2 mm across flats; an M3 screw through all three boards; a 5.5 mm head and nut, 2.4 mm thick. Material is nylon 6/6 (εr 3.2, tan δ 0.02) or metal. The ground plane has a 3.2 mm clearance hole at each screw. |

The Touchstone files are renormalized to 50 Ω. Their reference plane is the end of the 10 mm coax, so |S| is unaffected but the phases and the Smith chart are rotated relative to the design model.

## Results

| Model | Worst S11 / S22 in n78 (coverage) | −10 dB band P1 / P2 (GHz) | Min isolation | Realized gain P1 / P2 (dBi) | Radiation efficiency P1 / P2 | Broadside XPD | F/B | Final mesh (ΔS) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Design model | −11.75 / −15.54 dB (100% / 100%) | 3.085–3.940 / 3.130–4.110 | 41.5 dB | 8.04–8.20 / 8.08–8.52 | 83.5–87.4 / 87.7–89.1% | ≥ 42.8 dB | 9.7–13.3 dB | 38,234 (0.0099) |
| SMA connectors only | −12.44 / −16.21 dB (100% / 100%) | 3.080–3.920 / 3.135–4.070 | 41.0 dB | 8.15–8.53 / 8.17–8.93 | 83.4–87.4 / 87.1–88.6% | ≥ 33.6 dB | 10.8–13.6 dB | 39,138 (0.0088) |
| Copper only | −12.07 / −15.34 dB (100% / 100%) | 3.070–3.970 / 3.115–4.115 | 43.0 dB | 7.91–8.06 / 7.90–8.37 | 80.4–84.2 / 84.6–86.4% | ≥ 42.3 dB | 9.7–13.3 dB | 38,171 (0.0082) |
| Nylon standoffs only | −11.71 / −14.97 dB (100% / 100%) | 3.090–3.960 / 3.130–4.110 | 43.5 dB | 7.91–8.07 / 7.94–8.38 | 83.6–87.1 / 87.4–88.8% | ≥ 42.2 dB | 9.6–13.6 dB | 45,970 (0.0089) |
| **Hardware model (all three)** | **−12.69 / −16.42 dB (100% / 100%)** | **3.070–3.920 / 3.125–4.065** | **41.0 dB** | **8.03–8.43 / 8.03–8.79** | **80.7–84.6 / 84.3–86.3%** | **≥ 33.1 dB** | **10.9–13.8 dB** | 35,106 (0.0099) |
| Hardware model, metal standoffs | −11.99 / −14.98 dB (100% / 100%) | 3.125–3.965 / 3.145–4.085 | 38.4 dB | 7.20–7.80 / 7.24–8.31 | 81.3–84.5 / 83.7–86.3% | ≥ 31.7 dB | 10.6–17.1 dB | 41,880 (0.0071) |
| Hardware model + 15 mm reflector | −12.30 / −17.33 dB (100% / 100%) | 3.075–3.905 / 3.140–4.050 | 37.8 dB | 8.16–8.34 / 8.55–9.09 | 80.0–84.3 / 84.1–86.2% | ≥ 33.7 dB | 16.4–35.4 dB | 35,931 (0.0098) |

F/B is taken from the principal-plane cuts at 3.3, 3.5 and 3.8 GHz. ECC stays below 2 × 10⁻⁵ in every model.

![S-parameters](prefab_comparison.png)
![Gain and efficiency](prefab_gain_efficiency.png)

### Findings

- **The hardware model meets every n78 target the design model meets.** Both ports are matched across all of n78, with worst cases of −12.69 and −16.42 dB. Isolation stays at or above 41.0 dB and realized gain is 8.03–8.79 dBi. The port-1 stub was re-tuned for this model, so it matches slightly better than the idealized design model (−11.75 dB).
- **SMA connectors** improve port 1 slightly (−12.44 against −11.75 dB) and add 0.1–0.4 dB of realized gain. The connector body near feed 1 lowers port 1's broadside XPD from ≥ 42.8 to ≥ 33.6 dB, still above the 30 dB target.
- **Off-axis cross-polarization is where the connectors matter most.** The port-1 connector sits in the x–z plane and scatters port 2's field there. Port 2's worst H-plane cross-pol within the half-power beam rises to 19.7 dB below broadside co-pol, against 26.5 dB worst-case in the design model. With the reflector it rises further, to 15.1 dB below. A measurement cable on that connector behaves the same way: route it straight back, away from the aperture, and cover it with absorber.
- **Copper** costs about 3 points of radiation efficiency (port 1 80–84%, port 2 85–86%) and about 0.15 dB of realized gain. Matching barely changes.
- **Nylon standoffs** barely touch matching, gain or efficiency.
- **Isolation above 40 dB is fragile.** It comes from the cancellation of small residual couplings, so every perturbation moves it a few dB either way across the band. Expect the measured isolation to land in the mid-to-high 30s, consistent with the 4–7 dB simulation-to-measurement loss reported for published prototypes.
- **Use nylon standoffs and screws, not metal.** Metal standoffs act as short monopoles at the corners. They cost up to 0.8 dB of gain, cut isolation to 38.4 dB and widen the H-plane beam at 3.5 GHz to 76–80°.
- **The reflector still works with real hardware.** With the 15 mm reflector, F/B is 16.4–35.4 dB and port 2 gain reaches 9.09 dBi, but isolation drops to 37.8 dB.

## Assembly tolerance on the hardware model

`assembly_tolerance\` holds S-parameter runs of the hardware model with the patch board or metasurface board shifted relative to the feed board, and with the ground-to-patch spacer height changed (`assembly_tolerance_summary.csv`).

| Change | Worst S11 / S22 in n78 | Coverage P1 / P2 | Min isolation |
| :--- | :---: | :---: | :---: |
| As designed | −12.69 / −16.42 dB | 100% / 100% | 41.0 dB |
| Patch board +0.25 mm in x | −12.41 / −16.47 dB | 100% / 100% | 40.3 dB |
| Patch board +0.5 mm in x | −12.58 / −16.45 dB | 100% / 100% | 39.0 dB |
| Metasurface board +0.25 mm in x | −12.80 / −15.96 dB | 100% / 100% | 40.2 dB |
| Metasurface board +0.5 mm in x | −12.60 / −16.30 dB | 100% / 100% | 40.6 dB |
| Both boards +0.25 mm in x | −12.72 / −15.75 dB | 100% / 100% | 41.1 dB |
| Patch +0.25 mm, metasurface −0.25 mm in x | −12.77 / −15.59 dB | 100% / 100% | 40.1 dB |
| Patch board +0.5 mm in y | −12.89 / −15.51 dB | 100% / 100% | 41.5 dB |
| Metasurface board +0.5 mm in y | −12.45 / −16.04 dB | 100% / 100% | 41.5 dB |
| Ground–patch spacer 3.75 mm (−0.25) | −11.55 / −14.88 dB | 100% / 100% | 41.5 dB |
| Ground–patch spacer 3.85 mm (−0.15) | −12.19 / −15.14 dB | 100% / 100% | 40.4 dB |
| Ground–patch spacer 4.15 mm (+0.15) | −12.10 / −17.71 dB | 100% / 100% | 42.2 dB |
| Ground–patch spacer 4.25 mm (+0.25) | −11.75 / −18.96 dB | 100% / 100% | 40.5 dB |

- **Board misalignment is not a risk.** An x offset breaks the x = 0 symmetry that decouples the ports, yet offsets up to 0.5 mm, far more than M3 screws in 3.2 mm holes allow, cost at most 2.0 dB of isolation and 0.3 dB of port-1 match. They mainly move the deep null in S21 near 3.7–3.8 GHz.
- **The ground-to-patch spacer no longer needs special care.** With the re-tuned stub, port 1 keeps 1.55 dB of margin at ±0.25 mm and 2.1 dB at ±0.15 mm. Before the re-tune it kept only 0.45 and 0.78 dB (`port1_retune\`). Standard nylon spacers checked with calipers are adequate. A thicker spacer moves port 1's response down in frequency and a thinner one moves it up, so thin nylon shims (0.1–0.2 mm) remain the simplest way to recentre port 1 on a measured prototype.

![Misalignment](assembly_tolerance/misalignment.png)
![Spacer tolerance](assembly_tolerance/spacer_tolerance.png)

## Reproduction

Set the switches in `fr4_design_values.py` (for example `PORT_MODEL = "sma"`, `METAL_MODEL = "copper"`, `INCLUDE_SPACERS = True`), point `RESULTS_DIR` at a new folder, and run the build and Phase 7 scripts. Keep the project in a short directory (Windows 260-character path limit). Then:
```cmd
py -3.11 Iteration_1_FR4\generate_all_champion_plots.py Iteration_1_FR4\prefab_check\<folder>
py -3.11 Iteration_1_FR4\prefab_check\compare_prefab.py
```
The assembly-tolerance runs change `patch_dx`, `patch_dy`, `ms_dx`, `ms_dy` and `air_h1` on the solved hardware model and solve only the S-parameter sweep. The initial mesh of the hardware model is 6,777 tetrahedra; true-cylinder connectors and standoffs gave 15,757, which leaves too little room under the Student mesh limit.
