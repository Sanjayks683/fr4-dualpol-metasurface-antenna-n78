# Design Parameters & Specifications: Dual-Polarized Aperture-Coupled Patch Antenna (FR4, Iteration 1)

Values come from the converged HFSS solution of the final design: Max ΔS = 0.0088 at 42,063 tetrahedra, `Iteration_1_FR4\convergence_Iteration1_FR4.conv`.
- Dimensions: `fr4_design_values.py`.
- Metrics: `Iteration_1_FR4\metrics_Iteration1_FR4.json`, computed by `generate_all_champion_plots.py` from the HFSS exports.
- Design rationale and validation: `final_design_report.md`.
- The pre-FR4 version of this file is in `_Rogers_Original_Backup\`.

Port 1 radiates x-polarization and port 2 y-polarization. Mounting the antenna rotated 45° gives the ±45° slant polarization of the original specification.

---

## 1. Performance vs. Original Targets (5G NR n78, 3.30–3.80 GHz)

| Parameter | Target | Port 1 | Port 2 | Status |
| :--- | :---: | :---: | :---: | :---: |
| **n78 coverage at S ≤ −10 dB** | 3.30–3.80 GHz | **100%** (3.165–3.890 GHz, 20.6%) | **100%** (3.130–4.110 GHz, 27.1%) | PASS |
| **Worst match inside n78** | ≤ −10 dB | **−12.17 dB** | **−15.23 dB** | PASS |
| **Match at 3.50 GHz** | ≤ −15 dB | −14.29 dB | **−15.29 dB** | Port 2 PASS; port 1 0.7 dB short (see note 1) |
| **Isolation across n78** | ≥ 30 dB (≥ 40 dB stretch) | **≥ 42.82 dB** (45.61 dB at 3.5 GHz, average 44.7 dB) | | PASS |
| **Envelope correlation (from S-parameters)** | < 0.5 | **≤ 5.2 × 10⁻⁶** | | PASS |
| **Realized gain across n78** | ≥ 8.0 dBi | 7.97–8.35 dBi (8.32 at 3.5 GHz) | 8.05–8.51 dBi (8.36 at 3.5 GHz) | PASS except 7.97 dBi at 3.3 GHz on port 1 |
| **Broadside co-pol realized gain** | > 5.0 dBi | 7.97–8.34 dBi | 7.87–8.35 dBi | PASS |
| **Radiation efficiency (P_rad/P_acc)** | ≥ 88% | 83.4–87.6% | 87.6–88.9% | Port 2 PASS at 3.4–3.8 GHz; port 1 not met (see note 2) |
| **Total efficiency (P_rad/P_inc)** | — | 78.3–84.3% | 85.5–88.3% | — |
| **Broadside XPD (Ludwig-3)** | ≥ 30 dB | **43.5–56.4 dB** | **44.4–51.4 dB** | PASS |
| **Cross-pol within the HPBW** | — | ≥ 26.9 dB below broadside co-pol | ≥ 33.8 dB below | — |
| **HPBW, H-plane** | ≥ 65° | 64–68° | 64–68° | PASS (64° at 3.8 GHz) |
| **HPBW, E-plane** | ≥ 65° | 54–58° | 54–58° | Not met (see note 3) |
| **Front-to-back ratio** | ≥ 15 dB | 10.8–13.4 dB | 9.8–11.3 dB | Not met without a reflector; 18.8–28.1 dB with the 15 mm reflector (note 4) |
| **Characteristic impedance** | 50 Ω | 50.2 Ω microstrip (1.53 mm on 0.8 mm FR4) | | PASS |

**Notes**
1. **Match at 3.50 GHz.** A −15 dB match across a 14% band needs more than two resonances per port. Both ports meet the standard −10 dB criterion everywhere in n78, with 2.2 dB (port 1) and 5.2 dB (port 2) of margin.
2. **Efficiency.** FR4's tan δ = 0.02 is roughly 7× that of RO4350B. Facing the patch and metasurface into air keeps most field energy out of the FR4; the first FR4 version, with the patch on 1.6 mm FR4, reached only 44%.
3. **E-plane beamwidth.** It is not caused by the metasurface: with the metasurface cells removed the E-plane HPBW is 52–60° (`Iteration_1_FR4\variants\no_metasurface\`), essentially unchanged, while matching collapses (worst −7.4 dB) and realized gain drops.
4. **Front-to-back ratio.** The ground slots radiate backwards. A 70 × 70 mm PEC reflector below the feed board fixes this:
   - **15 mm spacing** (`INCLUDE_REFLECTOR = True`, `refl_h = 15mm`): F/B 18.8–28.1 dB, realized gain 8.1–9.2 dBi, isolation ≥ 40.2 dB, total height 25.9 mm.
   - **10 mm spacing:** F/B 19.4–26.0 dB at 20.9 mm, but isolation drops to 38.5 dB and XPD to ≥ 35.9 dB.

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
| `stub1_l` | 5.0 mm | Port-1 open stub beyond the slot; its capacitance sets the series resonance (3.73 GHz) |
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
| 3.00 GHz | −6.32 dB | −5.58 dB | −43.31 dB | 87.9 + 62.5j Ω | 18.6 − 20.9j Ω |
| 3.20 GHz | −10.77 dB | −13.37 dB | −41.25 dB | 48.5 − 29.7j Ω | 36.2 + 12.6j Ω |
| **3.30 GHz** | −12.19 dB | −16.09 dB | −42.82 dB | 33.4 − 12.4j Ω | 57.7 + 15.2j Ω |
| **3.40 GHz** | −13.19 dB | −15.54 dB | −44.72 dB | 32.2 + 2.8j Ω | 69.8 − 3.1j Ω |
| **3.50 GHz** | −14.29 dB | −15.29 dB | −45.61 dB | 40.4 + 14.8j Ω | 59.3 − 16.6j Ω |
| **3.60 GHz** | −15.20 dB | −16.63 dB | −45.31 dB | 59.2 + 16.9j Ω | 47.8 − 14.4j Ω |
| **3.70 GHz** | −14.49 dB | −20.52 dB | −44.49 dB | 72.4 − 5.8j Ω | 43.7 − 6.3j Ω |
| **3.80 GHz** | −12.17 dB | −28.34 dB | −43.56 dB | 54.0 − 26.1j Ω | 47.2 + 2.4j Ω |
| 4.00 GHz | −7.93 dB | −13.77 dB | −42.20 dB | 22.9 − 12.2j Ω | 75.7 − 1.9j Ω |

Full data: `Iteration_1_FR4\DualPol_Patch_3p5GHz_Iteration1_FR4.s2p`.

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
| Worst S11 / S22 | −12.17 / −15.23 dB | −11.63 / −16.25 dB |
| n78 coverage P1 / P2 | 100% / 100% | 100% / 100% |
| Min isolation | 42.8 dB | 41.3 dB |
| Realized gain P1 / P2 | 7.97–8.35 / 8.05–8.51 dBi | 7.94–8.50 / 8.01–8.74 dBi |
| Radiation efficiency P1 / P2 | 83.4–87.6 / 87.6–88.9% | 80.4–84.9 / 84.3–86.2% |
| Broadside XPD | ≥ 43.5 dB | ≥ 34.1 dB |
| Cross-pol within the HPBW | ≥ 26.9 dB below broadside co-pol | ≥ 19.7 dB below (port 2, H-plane) |
| Front-to-back ratio | 9.8–13.4 dB | 10.9–14.0 dB |

The hardware model, not the design model, is the simulated reference to compare a measured prototype against. Standoffs and screws must be non-metallic: metal ones cut isolation to 38.0 dB and leave port 1 only 0.9 dB inside −10 dB.
