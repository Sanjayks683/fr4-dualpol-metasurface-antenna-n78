# Pre-Fabrication Check (Hardware Model)

The design model in `Iteration_1_FR4\` idealizes three things a real prototype has:
- 50 Ω lumped ports at the board edges instead of SMA connectors;
- zero-thickness perfect conductors instead of copper;
- nothing holding the boards apart across the two air gaps.

This folder solves the same design with each of these replaced by a model of the real part, first one at a time and then all together (the **hardware model**). It also tests the hardware model against assembly errors. All runs use the same build and Phase 7 scripts and target Max ΔS ≤ 0.01.

**Regression check.** After the hardware switches were added to the build script, the main design was rebuilt and re-solved with the default (idealized) switches. It converged to the same mesh (42,063 tetrahedra, ΔS 0.0088), and its S-parameters are bit-for-bit identical to the published ones.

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
| Design model | −12.17 / −15.23 dB (100% / 100%) | 3.165–3.890 / 3.130–4.110 | 42.8 dB | 7.97–8.35 / 8.05–8.51 | 83.4–87.6 / 87.6–88.9% | ≥ 43.5 dB | 9.8–13.4 dB | 42,063 (0.0088) |
| SMA connectors only | −11.57 / −15.82 dB (100% / 100%) | 3.190–3.855 / 3.135–4.080 | 41.9 dB | 8.05–8.62 / 8.16–8.93 | 83.0–87.5 / 87.1–88.6% | ≥ 33.0 dB | 10.9–13.7 dB | 42,946 (0.0081) |
| Copper only | −12.23 / −15.56 dB (100% / 100%) | 3.150–3.890 / 3.110–4.110 | 42.4 dB | 7.82–8.20 / 7.92–8.38 | 80.0–84.3 / 84.6–86.3% | ≥ 42.3 dB | 9.7–13.6 dB | 38,131 (0.0085) |
| Nylon standoffs only | −11.93 / −14.99 dB (100% / 100%) | 3.175–3.890 / 3.135–4.115 | 39.4 dB | 7.89–8.29 / 7.97–8.40 | 83.9–88.0 / 87.9–89.3% | ≥ 38.5 dB | 9.6–13.8 dB | 42,061 (0.0096) |
| **Hardware model (all three)** | **−11.63 / −16.25 dB (100% / 100%)** | **3.165–3.860 / 3.125–4.065** | **41.3 dB** | **7.94–8.50 / 8.01–8.74** | **80.4–84.9 / 84.3–86.2%** | **≥ 34.1 dB** | **10.9–14.0 dB** | 39,298 (0.0098) |
| Hardware model, metal standoffs | −10.93 / −15.07 dB (100% / 100%) | 3.245–3.895 / 3.145–4.080 | 38.0 dB | 7.17–7.93 / 7.29–8.34 | 81.9–85.5 / 83.9–86.6% | ≥ 32.5 dB | 10.3–16.6 dB | 42,263 (0.0087) |
| Hardware model + 15 mm reflector | −11.95 / −15.88 dB (100% / 100%) | 3.180–3.875 / 3.150–4.080 | 37.4 dB | 8.08–8.53 / 8.52–9.15 | 80.3–84.7 / 83.8–86.3% | ≥ 33.2 dB | 17.0–34.7 dB | 47,402 (0.0057) |

F/B is taken from the principal-plane cuts at 3.3, 3.5 and 3.8 GHz. ECC stays below 2 × 10⁻⁵ in every model.

![S-parameters](prefab_comparison.png)
![Gain and efficiency](prefab_gain_efficiency.png)

### Findings

- **The design survives contact with hardware.** The hardware model keeps both ports matched across all of n78, isolation stays at or above 41.3 dB, and realized gain is 7.94–8.74 dBi. Port 1's margin shrinks from 2.2 to 1.6 dB; port 2's grows to 6.3 dB.
- **SMA connectors** cost port 1 about 0.6 dB of margin and narrow its −10 dB band by 25 MHz at the bottom and 35 MHz at the top. The connector body near feed 1 lowers port 1's broadside XPD from ≥ 43.5 to ≥ 33 dB, still well above the 30 dB target. The connectors also add 0.1–0.4 dB of realized gain.
- **Off-axis cross-polarization is where the connectors matter most.** The port-1 connector sits in the x–z plane and scatters port 2's field there. Port 2's worst H-plane cross-pol within the half-power beam rises to 19.7 dB below broadside co-pol, against 26.9 dB worst-case in the design model. With the reflector it rises further, to 15.3 dB below. A measurement cable on that connector will behave the same way: route it straight back, away from the aperture, and cover it with absorber.
- **Copper** costs about 3 points of radiation efficiency (port 1 80–84%, port 2 85–86%) and about 0.15 dB of realized gain. Matching is unchanged.
- **Nylon standoffs** barely touch matching, gain or efficiency, but lower the isolation at 3.3 GHz to 39.4 dB.
- **Isolation above 40 dB is fragile.** It comes from the cancellation of small residual couplings. Every perturbation moves it a few dB either way across the band; the low band edge stays the weak point at 39–42 dB. Expect the measured isolation to land in the mid-to-high 30s, consistent with the 4–7 dB simulation-to-measurement loss reported for published prototypes.
- **Use nylon standoffs and screws, not metal.** Metal standoffs act as short monopoles at the corners. They cost up to 0.8 dB of gain, cut isolation to 38.0 dB, widen the H-plane beam at 3.5 GHz to 76–80° and leave port 1 only 0.9 dB inside −10 dB.
- **The reflector still works with real hardware.** With the 15 mm reflector, F/B is 17.0–34.7 dB and port 2 gain reaches 9.15 dBi, but isolation drops to 37.4 dB (40.2 dB in the design model).

## Assembly tolerance on the hardware model

`assembly_tolerance\` holds S-parameter runs of the hardware model with the patch board or metasurface board shifted relative to the feed board, and with the ground-to-patch spacer height changed (`assembly_tolerance_summary.csv`).

| Change | Worst S11 / S22 in n78 | Coverage P1 / P2 | Min isolation |
| :--- | :---: | :---: | :---: |
| As designed | −11.63 / −16.25 dB | 100% / 100% | 41.3 dB |
| Patch board +0.25 mm in x | −11.83 / −15.80 dB | 100% / 100% | 40.4 dB |
| Patch board +0.5 mm in x | −11.77 / −15.70 dB | 100% / 100% | 40.0 dB |
| Metasurface board +0.25 mm in x | −11.77 / −16.53 dB | 100% / 100% | 40.5 dB |
| Metasurface board +0.5 mm in x | −11.73 / −16.12 dB | 100% / 100% | 41.8 dB |
| Both boards +0.25 mm in x | −11.57 / −16.84 dB | 100% / 100% | 39.8 dB |
| Patch +0.25 mm, metasurface −0.25 mm in x | −11.73 / −16.08 dB | 100% / 100% | 40.2 dB |
| Patch board +0.5 mm in y | −11.84 / −15.34 dB | 100% / 100% | 41.1 dB |
| Metasurface board +0.5 mm in y | −11.77 / −15.62 dB | 100% / 100% | 41.0 dB |
| Ground–patch spacer 3.75 mm (−0.25) | −10.53 / −14.15 dB | 100% / 100% | 41.7 dB |
| Ground–patch spacer 3.85 mm (−0.15) | −11.25 / −15.30 dB | 100% / 100% | 41.9 dB |
| Ground–patch spacer 4.15 mm (+0.15) | −10.78 / −17.72 dB | 100% / 100% | 41.7 dB |
| Ground–patch spacer 4.25 mm (+0.25) | −10.45 / −18.13 dB | 100% / 100% | 39.4 dB |

- **Board misalignment is not a risk.** An x offset breaks the x = 0 symmetry that decouples the ports, yet offsets up to 0.5 mm, far more than M3 screws in 3.2 mm holes allow, cost at most 1.5 dB of isolation. They only move the deep null in S21 around 3.7 GHz. The isolation floor at the low band edge is set by coupling that misalignment does not change.
- **The ground-to-patch spacer is the one tight tolerance.** Every case still covers n78, but port 1's margin falls to 0.45–0.53 dB at ±0.25 mm and to 0.78 dB at +0.15 mm (it is 1.63 dB as designed). Hold the 4.0 mm standoffs to ±0.1 mm and check them with calipers. A thicker spacer moves port 1's response down in frequency and a thinner one moves it up, so thin nylon shims (0.1–0.2 mm) are also the simplest way to recentre port 1 on a measured prototype.

![Misalignment](assembly_tolerance/misalignment.png)
![Spacer tolerance](assembly_tolerance/spacer_tolerance.png)

## Reproduction

Set the switches in `fr4_design_values.py` (for example `PORT_MODEL = "sma"`, `METAL_MODEL = "copper"`, `INCLUDE_SPACERS = True`), point `RESULTS_DIR` at a new folder, and run the build and Phase 7 scripts. Keep the project in a short directory (Windows 260-character path limit). Then:
```cmd
py -3.11 Iteration_1_FR4\generate_all_champion_plots.py Iteration_1_FR4\prefab_check\<folder>
py -3.11 Iteration_1_FR4\prefab_check\compare_prefab.py
```
The assembly-tolerance runs change `patch_dx`, `patch_dy`, `ms_dx`, `ms_dy` and `air_h1` on the solved hardware model and solve only the S-parameter sweep. The initial mesh of the hardware model is 6,777 tetrahedra; true-cylinder connectors and standoffs gave 15,757, which leaves too little room under the Student mesh limit.
