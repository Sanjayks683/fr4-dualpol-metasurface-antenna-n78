# Design Parameters & Specifications: Dual-Polarized Aperture-Coupled Patch Antenna (FR4, Iteration 1)

> **Final design (18 October 2026).** This document describes the base design. The released final design adds a passive mirror cable, a 0.45 mm printed patch offset and a 6.0 mm port-1 stub: S11 / S22 ≤ −11.71 / −13.85 dB, −10 dB bands 20.1% / 25.9%, isolation 54.0 dB (50.6–55.1 dB over manufacturing tolerances), 7.7–8.8 dBi, 86–90% radiation efficiency, all simulated. See [DESIGN_REPORT.md](Iteration_3_Symmetry/production/DESIGN_REPORT.md).

> **Solver accuracy (added 17 October 2026, corrected 18 October 2026).** The values in this document come from HFSS solutions with first-order elements and a mesh adapted at 3.5 GHz. With second-order elements and the mesh adapted across n78 (3.3, 3.55 and 3.8 GHz, two converged passes), the hardware model gives 48.4 dB isolation, against 43–47 dB here, so 43–48 dB across solver settings. (The note of 17 October gave about 36 dB; that came from a solver-setup error found by a review on 18 October.) Second-order elements give about 2.5 points less radiation efficiency (86–90% in the hardware model) and 0.1–0.25 dB less gain. Match, bandwidth and patterns agree within about 1 dB. Details: [Iteration_3_Symmetry/README.md](Iteration_3_Symmetry/README.md), "Release validation". The prototype measurement decides.

Section 1 gives the converged HFSS solution of the final design in the **design model**: fed through its semi-rigid coax lines, with perfect metal and unsupported air gaps (Max ΔS = 0.0096 at 37,348 tetrahedra, `Iteration_1_FR4\convergence_Iteration1_FR4.conv`). Section 6 gives the **hardware model** (adds 35 µm copper and nylon standoffs), which is the realistic prediction for the prototype and the model the feed was tuned on.
- Dimensions: `fr4_design_values.py`.
- Metrics: `Iteration_1_FR4\metrics_Iteration1_FR4.json`, computed by `generate_all_champion_plots.py` from the HFSS exports.
- Design rationale and validation: `final_design_report.md`.
- The pre-FR4 version of this file is in `_Rogers_Original_Backup\`.

Port 1 radiates x-polarization and port 2 y-polarization. Mounting the antenna rotated 45° gives the ±45° slant polarization of the original specification.

---

## 1. Performance vs. Original Targets (5G NR n78, 3.30–3.80 GHz; design model)

| Parameter | Target | Port 1 | Port 2 | Status |
| :--- | :---: | :---: | :---: | :---: |
| **n78 coverage at S ≤ −10 dB** | 3.30–3.80 GHz | **100%** (3.145–3.985 GHz, 23.6%) | **100%** (3.185–4.115 GHz, 25.5%) | PASS |
| **Worst match inside n78** | ≤ −10 dB | **−11.76 dB** | **−16.20 dB** | PASS |
| **Match at 3.50 GHz** | ≤ −15 dB | −12.64 dB | **−21.01 dB** | Port 2 PASS; port 1 not met (see note 1) |
| **Isolation across n78** | ≥ 30 dB (≥ 40 dB stretch) | **≥ 46.29 dB** (46.85 dB at 3.5 GHz, average 48.9 dB) | | PASS |
| **Envelope correlation (from S-parameters)** | < 0.5 | **≤ 1.2 × 10⁻⁶** | | PASS |
| **Realized gain across n78** | ≥ 8.0 dBi | **8.41–8.66 dBi** (8.64 at 3.5 GHz) | **8.07–8.87 dBi** (8.67 at 3.5 GHz) | PASS |
| **Broadside co-pol realized gain** | > 5.0 dBi | 8.41–8.65 dBi | 7.95–8.77 dBi | PASS |
| **Radiation efficiency (P_rad/P_acc)** | ≥ 88% | **90.3–93.4%** | **91.8–93.7%** | PASS (see note 2) |
| **Total efficiency (P_rad/P_inc)** | — | 84.4–89.2% | 89.4–92.9% | — |
| **Broadside XPD (Ludwig-3)** | ≥ 30 dB | **36.6–44.7 dB** | **39.8–51.7 dB** | PASS |
| **Cross-pol within the HPBW** | — | ≥ 26.3 dB below broadside co-pol | ≥ 22.3 dB below | — |
| **HPBW, H-plane** | ≥ 65° | 68–70° | 68–72° | PASS |
| **HPBW, E-plane** | ≥ 65° | 52–58° | 50–56° | Not met (see note 3) |
| **Front-to-back ratio** | ≥ 15 dB | 10.5–12.4 dB | 8.7–9.7 dB | Not met without a reflector; 16.5–25.7 dB with the 15 mm reflector (note 4) |
| **Characteristic impedance** | 50 Ω | 50.2 Ω microstrip (1.53 mm on 0.8 mm FR4) | | PASS |

**Notes**
1. **Match at 3.50 GHz.** Each port is double-tuned: a patch resonance and a stub-controlled series resonance trace a loop around 50 Ω. Port 1's loop is deliberately wide and flat (−11.8 to −14.4 dB across n78), because the feed was tuned for the worst case over a ±0.25 mm spacer error rather than for depth at mid-band (`Iteration_1_FR4\coax_feed\`). Both ports meet the −10 dB criterion everywhere in n78.
2. **Efficiency.** FR4's tan δ = 0.02 is roughly 7× that of RO4350B. Two choices keep the loss down. Facing the patch and metasurface into air keeps most field energy out of the FR4 (the first FR4 version, with the patch on 1.6 mm FR4, reached only 44%). The coax feed leaves only 9.5 / 5 mm of FR4 microstrip, against 35 / 26 mm with the original edge feed (83.5–89.1% in that design model).
3. **E-plane beamwidth.** It is not caused by the metasurface: with the metasurface cells removed the E-plane HPBW is essentially unchanged (`Iteration_1_FR4\variants\no_metasurface\`), while matching collapses (worst −7.6 dB) and realized gain drops.
4. **Front-to-back ratio.** The ground slots radiate backwards. A 70 × 70 mm metal reflector below the feed board fixes this:
   - **15 mm spacing** (`INCLUDE_REFLECTOR = True`, `refl_h = 15mm`): F/B 16.5–25.7 dB, realized gain 8.69–9.49 dBi, isolation ≥ 42.2 dB, total height 25.9 mm. Hardware model: F/B 16.5–27.3 dB, isolation ≥ 44.8 dB.
   - **10 mm spacing:** F/B 17.5–26.3 dB at 20.9 mm, isolation ≥ 43.8 dB, XPD ≥ 30.5 dB.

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
| `stub1_l` | 5.5 mm | Port-1 open stub beyond the slot; its capacitance sets the series resonance. 4.5 mm with the original edge feed (5.0 mm before that feed's re-tune) |
| `slot2_l` × `slot2_w` | 21.5 × 1.5 mm | Port-2 slot, long along x, centered at (0, `slot2_y`) |
| `slot2_y` | 9.0 mm | Port-2 slot offset along +y |
| `stub2_l` | 3.75 mm | Port-2 open stub beyond the slot; sets port 2's series resonance. 3.5 mm with the edge feed |
| `ms_len1`, `ms_len2` | 9.5 mm, 5.0 mm | Microstrip from each coax junction to its slot centre; the rest of each feed is semi-rigid coax under the feed board |
| `pad2_w` × `pad_l` | 2.5 × 1.5 mm | Port-2 launch pad at the coax junction; offsets the ≈1 nH of the bent-up centre conductor (port 1 needs none: `pad1_w` = `w_feed`) |
| `coax_od`, `coax_diel_d`, `coax_pin_d` | 2.2, 1.68, 0.51 mm | 0.086 in semi-rigid coax (PTFE); the shield ends `coax_gap` = 1 mm before the trace |
| `air_pad` | 27 mm | Radiation-box clearance (≥ λ/4 at 2.8 GHz) |
| `refl_h`, `refl_size` | 15 mm, 70 mm | Optional rear reflector (off in the main design) |
| `cdgr_l`, `cdgr_w` | 6.5 mm, 0.8 mm | Optional CDGR (off; isolation comes from symmetry) |

Layout rules (feed-to-slot clearances, board limits) are checked by `py -3.11 calculate_dimensions.py`. The one advisory note: slot 1's lower end extends 1.9 mm past the patch edge.

---

## 3. Simulated S-Parameters and Input Impedance

| Frequency | S11 | S22 | S21 |
| :---: | :---: | :---: | :---: |
| 3.00 GHz | −5.56 dB | −4.48 dB | −51.65 dB |
| 3.20 GHz | −12.22 dB | −10.69 dB | −66.52 dB |
| **3.30 GHz** | −14.33 dB | −16.20 dB | −57.20 dB |
| **3.40 GHz** | −13.65 dB | −21.74 dB | −49.81 dB |
| **3.50 GHz** | −12.64 dB | −21.01 dB | −46.85 dB |
| **3.60 GHz** | −12.16 dB | −19.60 dB | −46.36 dB |
| **3.70 GHz** | −12.02 dB | −19.22 dB | −47.85 dB |
| **3.80 GHz** | −11.76 dB | −18.22 dB | −51.97 dB |
| 4.00 GHz | −9.82 dB | −12.78 dB | −52.19 dB |

Design model, referenced to the coax wave ports 10 mm beyond the board edges (50 Ω). The reference plane rotates the phase, so input impedances at the ports are not tabulated; `Iteration_1_FR4\coax_feed\launch_model.py` refers them to the coax junction. Full data: `Iteration_1_FR4\DualPol_Patch_3p5GHz_Iteration1_FR4.s2p`.

---

## 4. Substrate Stack-up

| Layer | Description | Material | εr | tan δ | Thickness |
| :--- | :--- | :--- | :---: | :---: | :---: |
| 6 | Metasurface board (3×3 cells on its underside) | FR4 (`FR4_epoxy`) | 4.4 | 0.02 | 0.8 mm |
| 5 | Air spacer | Air | 1.0 | 0 | 4.5 mm |
| 4 | Patch board (patch on its underside) | FR4 (`FR4_epoxy`) | 4.4 | 0.02 | 0.8 mm |
| 3 | Air spacer | Air | 1.0 | 0 | 4.0 mm |
| 2 | Ground plane with coupling slots | Copper (zero-thickness PEC in the design model; 35 µm rough copper in the hardware model) | — | — | — |
| 1 | Feed board (short microstrip lines on its underside; semi-rigid coax soldered along it) | FR4 (`FR4_epoxy`) | 4.4 | 0.02 | 0.8 mm |
| (optional) | Rear reflector, 15 mm below the feed board | Metal plate (PEC), 70 × 70 mm | — | — | — |

Total height: 10.9 mm (0.127 λ0); 25.9 mm (0.302 λ0) with the 15 mm reflector.

## 5. Layer Z-Coordinates in the HFSS Model

* **z = −15.8 mm**: optional reflector (when `INCLUDE_REFLECTOR`, `refl_h = 15mm`)
* **z = −3.0 to −0.8 mm**: semi-rigid coax (2.2 mm) lying on the underside of the feed board
* **z = −0.8 mm**: microstrip feed lines, port-2 launch pad, open stubs and the coax ground strips
* **z = 0.0 mm**: ground plane with slot 1 (H-shaped) and slot 2
* **z = +4.0 mm**: radiating patch (underside of the patch board, board spans 4.0–4.8 mm)
* **z = +9.3 mm**: 3×3 metasurface (underside of the metasurface board, board spans 9.3–10.1 mm)

## 6. Hardware Model (Pre-Fabrication Check)

The hardware model adds the two remaining idealizations of the design model as models of the real parts. Switches: `METAL_MODEL = "copper"`, `INCLUDE_SPACERS = True` (the coax feed, `FEED_MODEL = "coax"` with `PORT_MODEL = "sma"`, is already in the design model); dimensions: `HARDWARE_VARS` in `fr4_design_values.py`. Full results: [Iteration_1_FR4/prefab_check/README.md](Iteration_1_FR4/prefab_check/README.md).

| Part | Value |
| :--- | :--- |
| Coax feed | 0.086 in semi-rigid coax (2.2 mm shield, 1.68 mm PTFE, 0.51 mm centre conductor), shield on a via-stitched ground strip, centre conductor bent up onto the trace; wave port 10 mm beyond the board edge |
| Printed copper | 35 µm, 1 µm rms roughness (ground, feeds, patch, metasurface) |
| Standoffs | 4 corner stacks, 4 mm from both edges: hex 5.2 mm across flats, 4.0 mm and 4.5 mm long, M3 screw through all boards, 5.5 × 2.4 mm head and nut; nylon 6/6 (εr 3.2, tan δ 0.02); 3.2 mm clearance hole in the ground plane |
| Assembly offsets | `patch_dx`, `patch_dy`, `ms_dx`, `ms_dy` (0 in the design) |

| n78 (3.30–3.80 GHz) | Design model | Hardware model | Edge-fed hardware model (before) |
| :--- | :---: | :---: | :---: |
| Worst S11 / S22 | −11.76 / −16.20 dB | −12.13 / −16.87 dB | −12.69 / −16.42 dB |
| −10 dB band P1 / P2 | 3.145–3.985 / 3.185–4.115 GHz | 3.135–3.985 / 3.175–4.110 GHz | 3.070–3.920 / 3.125–4.065 GHz |
| n78 coverage P1 / P2 | 100% / 100% | 100% / 100% | 100% / 100% |
| Min isolation | 46.3 dB | 43.3 dB | 41.0 dB |
| Realized gain P1 / P2 | 8.41–8.66 / 8.07–8.87 dBi | 8.29–8.60 / 7.92–8.78 dBi | 8.03–8.43 / 8.03–8.79 dBi |
| Radiation efficiency P1 / P2 | 90.3–93.4 / 91.8–93.7% | 89.0–92.2 / 90.2–92.7% | 80.7–84.6 / 84.3–86.3% |
| Broadside XPD | ≥ 36.6 dB | ≥ 38.5 dB | ≥ 33.1 dB |
| Cross-pol within the HPBW | ≥ 22.3 dB below broadside co-pol | ≥ 21.6 dB below | ≥ 19.7 dB below |
| Front-to-back ratio | 8.7–12.4 dB | 8.7–12.4 dB | 10.9–13.8 dB |
| Port 1 worst case, spacer ±0.25 mm | −11.00 dB (3.75 mm) | −11.31 dB (4.25 mm) | −11.55 dB (3.75 mm) |

The hardware model, not the design model, is the simulated reference to compare a measured prototype against. Standoffs and screws must be non-metallic: metal ones cost up to 1.1 dB of gain and port-1 match margin.
