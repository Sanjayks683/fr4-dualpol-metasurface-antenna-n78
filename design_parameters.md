# Design Parameters & Specifications: Dual-Polarized Aperture-Coupled Patch Antenna (FR4, Iteration 1)

Section 1 gives the converged HFSS solution of the final design in the **design model** (lumped ports, perfect metal; Max ΔS = 0.0099 at 38,234 tetrahedra, `Iteration_1_FR4\convergence_Iteration1_FR4.conv`). Section 6 gives the **hardware model** (SMA connectors, copper, nylon standoffs), which is the realistic prediction for the prototype; port 1 was re-tuned on it (stub 5.0 → 4.5 mm).
- Dimensions: `fr4_design_values.py`.
- Metrics: `Iteration_1_FR4\metrics_Iteration1_FR4.json`, computed by `generate_all_champion_plots.py` from the HFSS exports.
- Design rationale and validation: `final_design_report.md`.
- The pre-FR4 version of this file is in `_Rogers_Original_Backup\`.

Port 1 radiates x-polarization and port 2 y-polarization. Mounting the antenna rotated 45° gives the ±45° slant polarization of the original specification.

---

## 1. Performance vs. Original Targets (5G NR n78, 3.30–3.80 GHz; design model)

| Parameter | Target | Port 1 | Port 2 | Status |
| :--- | :---: | :---: | :---: | :---: |
| **n78 coverage at S ≤ −10 dB** | 3.30–3.80 GHz | **100%** (3.085–3.940 GHz, 24.3%) | **100%** (3.130–4.110 GHz, 27.1%) | PASS |
| **Worst match inside n78** | ≤ −10 dB | **−11.75 dB** | **−15.54 dB** | PASS |
| **Match at 3.50 GHz** | ≤ −15 dB | −11.78 dB | **−15.58 dB** | Port 2 PASS; port 1 not met (see note 1) |
| **Isolation across n78** | ≥ 30 dB (≥ 40 dB stretch) | **≥ 41.51 dB** (44.75 dB at 3.5 GHz, average 44.7 dB) | | PASS |
| **Envelope correlation (from S-parameters)** | < 0.5 | **≤ 8.3 × 10⁻⁶** | | PASS |
| **Realized gain across n78** | ≥ 8.0 dBi | **8.04–8.20 dBi** (8.17 at 3.5 GHz) | **8.08–8.52 dBi** (8.39 at 3.5 GHz) | PASS |
| **Broadside co-pol realized gain** | > 5.0 dBi | 8.02–8.18 dBi | 7.91–8.37 dBi | PASS |
| **Radiation efficiency (P_rad/P_acc)** | ≥ 88% | 83.5–87.4% | 87.7–89.1% | Port 2 PASS at 3.4–3.8 GHz; port 1 not met (see note 2) |
| **Total efficiency (P_rad/P_inc)** | — | 78.5–82.2% | 85.8–88.4% | — |
| **Broadside XPD (Ludwig-3)** | ≥ 30 dB | **42.8–53.5 dB** | **44.7–86.2 dB** | PASS |
| **Cross-pol within the HPBW** | — | ≥ 26.5 dB below broadside co-pol | ≥ 34.2 dB below | — |
| **HPBW, H-plane** | ≥ 65° | 64–70° | 64–68° | PASS (64° at 3.8 GHz) |
| **HPBW, E-plane** | ≥ 65° | 56–58° | 54–58° | Not met (see note 3) |
| **Front-to-back ratio** | ≥ 15 dB | 10.6–13.3 dB | 9.7–11.2 dB | Not met without a reflector; 19.1–28.9 dB with the 15 mm reflector (note 4) |
| **Characteristic impedance** | 50 Ω | 50.2 Ω microstrip (1.53 mm on 0.8 mm FR4) | | PASS |

**Notes**
1. **Match at 3.50 GHz.** Each port is double-tuned: a patch resonance and a stub-controlled series resonance trace a loop around 50 Ω. Port 1's stub was shortened (5.0 → 4.5 mm) to widen that loop for robustness in the hardware model, which deliberately trades depth at mid-band for margin at the band edges. Both ports meet the −10 dB criterion everywhere in n78.
2. **Efficiency.** FR4's tan δ = 0.02 is roughly 7× that of RO4350B. Facing the patch and metasurface into air keeps most field energy out of the FR4; the first FR4 version, with the patch on 1.6 mm FR4, reached only 44%.
3. **E-plane beamwidth.** It is not caused by the metasurface: with the metasurface cells removed the E-plane HPBW is essentially unchanged (`Iteration_1_FR4ariants
o_metasurface\`), while matching collapses (worst −7.4 dB) and realized gain drops.
4. **Front-to-back ratio.** The ground slots radiate backwards. A 70 × 70 mm metal reflector below the feed board fixes this:
   - **15 mm spacing** (`INCLUDE_REFLECTOR = True`, `refl_h = 15mm`): F/B 19.1–28.9 dB, realized gain 8.11–9.11 dBi, isolation ≥ 40.0 dB, total height 25.9 mm. With connectors, copper and standoffs (hardware model): F/B 16.4–35.4 dB, isolation ≥ 37.8 dB.
   - **10 mm spacing:** F/B 19.4–26.7 dB at 20.9 mm, but isolation drops to 38.4 dB and XPD to ≥ 36.2 dB.

   See `final_design_report.md`, Section 8.

---

## 2. Geometric Parameters (`fr4_design_values.py`)

| HFSS variable | Value | Role |
| :--- | :---: | :--- |
| `gnd_size` | 70.0 mm | Ground plane and board size (0.82 λ0) |
| `sub1_h` | 0.8 mm | Feed board (FR4) |
| `air_h1` | 4.0 mm | Ground-to-patch air spacer |
| `sub2_h` | 0.8 mm | Patch board (FR4), patch printed on its underside |
| `air_gap` | 4.5 mm | Patch-board-to-metasurface air spacer |
| `sub3_h` | 0.8 mm | Metasurface board (FR4), cells printed on its underside |
| `patch_l` × `patch_w` | 29.25 × 27.00 mm | Patch; x sets the port-1 mode, y the port-2 mode |
| `ms_wx` × `ms_wy`, `ms_gap` | 9.0 × 9.5 mm, 0.5 mm | 3×3 metasurface, 28.0 × 29.5 mm overall |
| `w_feed` | 1.53 mm | 50 Ω microstrip on 0.8 mm FR4 |
| `slot1_l` × `slot1_w` | 17.25 × 1.5 mm | Port-1 slot, long along y, centered at (0, `SLOT1_Y_MM` = −6.0 mm) |
| `slot1_arm` | 2.0 mm | Port-1 H-slot end arms (along x) |
| `stub1_l` | 4.5 mm | Port-1 open stub beyond the slot; its capacitance sets the series resonance (3.81 GHz). Shortened from 5.0 mm in the hardware-model re-tune |
| `slot2_l` × `slot2_w` | 21.5 × 1.5 mm | Port-2 slot, long along x, centered at (0, `slot2_y`) |
| `slot2_y` | 9.0 mm | Port-2 slot offset along +y |
| `stub2_l` | 3.5 mm | Port-2 open stub beyond the slot; sets port 2's series resonance (3.82 GHz) |
| `air_pad` | 27 mm | Radiation-box clearance (≥ λ/4 at 2.8 GHz) |
| `refl_h`, `refl_size` | 15 mm, 70 mm | Optional rear reflector (off in the main design) |
| `cdgr_l`, `cdgr_w` | 6.5 mm, 0.8 mm | Optional CDGR (off; isolation comes from symmetry) |

Layout rules (feed-to-slot clearances, board limits) are checked by `py -3.11 calculate_dimensions.py`. The one advisory note: slot 1's lower end extends 1.9 mm past the patch edge.

---

## 3. Simulated S-Parameters and Input Impedance

| Frequency | S11 | S22 | S21 | Z_in port 1 | Z_in port 2 |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 3.00 GHz | −7.00 dB | −5.53 dB | −44.57 dB | 55.5 + 52.3j Ω | 18.5 − 21.1j Ω |
| 3.20 GHz | −13.24 dB | −13.42 dB | −40.47 dB | 50.6 − 22.4j Ω | 36.0 + 12.1j Ω |
| **3.30 GHz** | −12.87 dB | −16.48 dB | −41.51 dB | 33.2 − 8.9j Ω | 57.1 + 14.6j Ω |
| **3.40 GHz** | −11.95 dB | −15.94 dB | −43.22 dB | 30.4 + 5.6j Ω | 68.6 − 3.4j Ω |
| **3.50 GHz** | −11.78 dB | −15.58 dB | −44.75 dB | 36.8 + 18.7j Ω | 58.3 − 16.2j Ω |
| **3.60 GHz** | −12.23 dB | −16.82 dB | −45.67 dB | 54.6 + 25.9j Ω | 47.2 − 13.9j Ω |
| **3.70 GHz** | −12.71 dB | −20.52 dB | −46.00 dB | 78.2 + 9.6j Ω | 43.3 − 5.7j Ω |
| **3.80 GHz** | −12.25 dB | −27.04 dB | −45.79 dB | 68.7 − 22.8j Ω | 46.9 + 2.9j Ω |
| 4.00 GHz | −9.05 dB | −13.78 dB | −44.79 dB | 27.7 − 17.1j Ω | 75.7 − 1.4j Ω |

Design model, referenced to the lumped ports at the board edges. Full data: `Iteration_1_FR4\DualPol_Patch_3p5GHz_Iteration1_FR4.s2p`.

---

## 4. Substrate Stack-up

| Layer | Description | Material | εr | tan δ | Thickness |
| :--- | :--- | :--- | :---: | :---: | :---: |
| 6 | Metasurface board (3×3 cells on its underside) | FR4 (`FR4_epoxy`) | 4.4 | 0.02 | 0.8 mm |
| 5 | Air spacer | Air | 1.0 | 0 | 4.5 mm |
| 4 | Patch board (patch on its underside) | FR4 (`FR4_epoxy`) | 4.4 | 0.02 | 0.8 mm |
| 3 | Air spacer | Air | 1.0 | 0 | 4.0 mm |
| 2 | Ground plane with coupling slots | Copper (zero-thickness PEC in the design model; 35 µm rough copper in the hardware model) | — | — | — |
| 1 | Feed board (microstrip lines on its underside) | FR4 (`FR4_epoxy`) | 4.4 | 0.02 | 0.8 mm |
| (optional) | Rear reflector, 15 mm below the feed board | Metal plate (PEC), 70 × 70 mm | — | — | — |

Total height: 10.9 mm (0.127 λ0); 25.9 mm (0.302 λ0) with the 15 mm reflector.

## 5. Layer Z-Coordinates in the HFSS Model

* **z = −15.8 mm**: optional reflector (when `INCLUDE_REFLECTOR`, `refl_h = 15mm`)
* **z = −0.8 mm**: microstrip feed lines and open stubs
* **z = 0.0 mm**: ground plane with slot 1 (H-shaped) and slot 2
* **z = +4.0 mm**: radiating patch (underside of the patch board, board spans 4.0–4.8 mm)
* **z = +9.3 mm**: 3×3 metasurface (underside of the metasurface board, board spans 9.3–10.1 mm)

## 6. Hardware Model (Pre-Fabrication Check)

The hardware model replaces the three idealizations of the design model with models of the real parts. Switches: `PORT_MODEL = "sma"`, `METAL_MODEL = "copper"`, `INCLUDE_SPACERS = True`; dimensions: `HARDWARE_VARS` in `fr4_design_values.py`. Full results: [Iteration_1_FR4/prefab_check/README.md](Iteration_1_FR4/prefab_check/README.md).

| Part | Value |
| :--- | :--- |
| SMA edge connector | 50 Ω coax, 1.27 mm pin on 2 mm of the trace, 4.25 mm PTFE (εr 2.1), 6.35 mm square body; port 10 mm from the board edge |
| Printed copper | 35 µm, 1 µm rms roughness (ground, feeds, patch, metasurface) |
| Standoffs | 4 corner stacks, 4 mm from both edges: hex 5.2 mm across flats, 4.0 mm and 4.5 mm long, M3 screw through all boards, 5.5 × 2.4 mm head and nut; nylon 6/6 (εr 3.2, tan δ 0.02); 3.2 mm clearance hole in the ground plane |
| Assembly offsets | `patch_dx`, `patch_dy`, `ms_dx`, `ms_dy` (0 in the design) |

| n78 (3.30–3.80 GHz) | Design model | Hardware model |
| :--- | :---: | :---: |
| Worst S11 / S22 | −11.75 / −15.54 dB | −12.69 / −16.42 dB |
| −10 dB band P1 / P2 | 3.085–3.940 / 3.130–4.110 GHz | 3.070–3.920 / 3.125–4.065 GHz |
| n78 coverage P1 / P2 | 100% / 100% | 100% / 100% |
| Min isolation | 41.5 dB | 41.0 dB |
| Realized gain P1 / P2 | 8.04–8.20 / 8.08–8.52 dBi | 8.03–8.43 / 8.03–8.79 dBi |
| Radiation efficiency P1 / P2 | 83.5–87.4 / 87.7–89.1% | 80.7–84.6 / 84.3–86.3% |
| Broadside XPD | ≥ 42.8 dB | ≥ 33.1 dB |
| Cross-pol within the HPBW | ≥ 26.5 dB below broadside co-pol | ≥ 19.7 dB below (port 2, H-plane) |
| Front-to-back ratio | 9.7–13.3 dB | 10.9–13.8 dB |
| Port 1 worst case, spacer ±0.25 mm | −10.37 dB (3.75 mm) | −11.55 dB (3.75 mm) |

The hardware model, not the design model, is the simulated reference to compare a measured prototype against. Port 1's stub was re-tuned on this model (`Iteration_1_FR4\prefab_check\port1_retune\`), so it matches better here than in the idealized design model. Standoffs and screws must be non-metallic: metal ones cut isolation to 38.4 dB and cost up to 0.8 dB of gain.
