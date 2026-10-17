# Design Report: Single-Ended Dual-Polarized Metasurface Antenna on FR4 for 5G NR n78

## 1. Summary

A two-port, dual linearly polarized antenna for 5G NR n78 (3.3–3.8 GHz) on standard FR4, 70 × 70 × 10.9 mm:
- an aperture-coupled patch under a 3 × 3 metasurface;
- two single-ended 50 Ω feeds, with no balun, hybrid or decoupling structure.

The ports are decoupled by symmetry. A passive **mirror cable** and a **0.45 mm patch offset** compensate for the one asymmetric part of the feed.

| Quantity (3.3–3.8 GHz, simulated) | Value |
| :--- | :--- |
| Matched band (−10 dB), port 1 / port 2 | 3.11–4.03 GHz (25.6%) / 3.17–4.08 GHz (25.1%) |
| Worst S11 / S22 | −12.25 / −16.83 dB |
| Port isolation | ≥ 36.5 dB (36.5–46.3 dB across independent meshes; Section 6) |
| Peak realized gain | 8.34–8.53 dBi (port 1), 7.93–8.63 dBi (port 2) |
| Radiation efficiency | 85.8–89.8% |
| Broadside cross-polarization | ≥ 36.3 dB below co-pol |
| Front-to-back ratio | 8.9–13.0 dB (17.2–29.5 dB with the optional reflector, Section 4b) |
| Envelope correlation coefficient | ≤ 9 × 10⁻⁶ |

All values are for the full hardware model (35 µm rough copper, nylon standoffs, semi-rigid coax feed), solved in Ansys HFSS 2025 R2 with second-order elements and a mesh adapted at 3.3, 3.55 and 3.8 GHz.

## 2. Structure

Three FR4 boards (εr 4.4, tan δ 0.02, 0.8 mm), stacked with nylon M3 hardware (figure: `figures/geometry.png`).

| Layer | Content |
| :--- | :--- |
| Feed board, top | Ground plane with two coupling slots, both centred on the symmetry plane x = 0 |
| Feed board, bottom | Two 50 Ω microstrips fed by semi-rigid coax lying under the board; via-stitched ground strips; the mirror-cable strip |
| Air, 4.0 mm | |
| Patch board, underside | Patch, 29.25 × 27.00 mm, centred 0.45 mm toward −x |
| Air, 4.5 mm | |
| Metasurface board, underside | 3 × 3 cells, 9.0 × 9.5 mm, 0.5 mm gaps |

| Dimension | Value |
| :--- | :--- |
| Slot 1 (port 1) | 17.25 × 1.5 mm, along y at y = −6 mm, 2 mm end arms |
| Slot 2 (port 2) | 21.5 × 1.5 mm, along x at y = +9 mm |
| Microstrip, coax junction to slot centre | 9.5 mm (port 1), 5.0 mm (port 2), width 1.53 mm |
| Open stubs beyond the slots | 5.5 mm (port 1), 3.75 mm (port 2) |
| Port-2 launch pad | 2.5 × 1.5 mm |
| Coax | 0.086 in semi-rigid (2.2 mm OD), shield ends 1 mm before the trace, vias every 4 mm |
| Mirror cable | 2.2 mm copper rod, x = +10.5 to +45 mm at y = −6 mm, on a 3 mm via-stitched strip |
| Patch offset | −0.45 mm in x (printed) |

## 3. How it works

1. **Isolation by parity.** Both slots lie on the plane x = 0. Port 1's feed crosses its slot from the side, so the field it excites is odd about x = 0. Port 2's feed runs along the plane, so its field is even. An odd field cannot drive an even one, so a perfectly symmetric antenna would not couple the ports at all.
2. **The one asymmetric part.** Port 1's coax comes in from the −x side only. Its shield carries induced currents that break the symmetry and set the residual coupling.
3. **Mirror cable.** A passive copper rod on a matching via-stitched strip on the +x side mirrors the port-1 cable, so the cable's geometry becomes symmetric. It carries no signal.
4. **Patch offset.** The 0.45 mm shift of the printed patch adds a small, controlled asymmetry. Its coupling is close to opposite in phase to what the mirror cable leaves.
5. **Match and efficiency.** Each port's broadband match combines the patch resonance with a stub-tuned slot resonance. The patch and metasurface face air, and the coax brings the signal to within 5–10 mm of each slot, so little energy is lost in the FR4.

## 4. Simulated results

Figures in `figures/`: `sparams.png`, `gain_efficiency.png`, `patterns.png`.

| Frequency (GHz) | 3.3 | 3.4 | 3.5 | 3.6 | 3.7 | 3.8 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Realized gain, port 1 (dBi) | 8.34 | 8.48 | 8.52 | 8.53 | 8.52 | 8.48 |
| Realized gain, port 2 (dBi) | 7.93 | 8.27 | 8.48 | 8.60 | 8.63 | 8.56 |
| Radiation efficiency, port 1 (%) | 88.5 | 89.4 | 89.3 | 88.5 | 87.2 | 85.8 |
| Radiation efficiency, port 2 (%) | 88.1 | 89.3 | 89.8 | 89.7 | 89.3 | 88.6 |
| Broadside XPD, port 1 / port 2 (dB) | 39.7 / 42.6 | 39.0 / 42.1 | 38.2 / 41.4 | 37.4 / 41.0 | 36.8 / 40.7 | 36.3 / 40.3 |

Beamwidth: 50–56° in the E-plane, 68–72° in the H-plane. Front-to-back ratio: 10.8–13.0 dB (port 1), 8.9–10.5 dB (port 2).

## 4b. Optional reflector

The antenna radiates partly backward through its slots, which limits the front-to-back ratio to 9–13 dB. A plain aluminium plate, 70 × 70 mm, mounted below the feed board on nylon spacers raises it to 17–30 dB and adds some gain. The boards are unchanged, and the cables stay between the feed board and the plate. Figure: `figures/reflector_option.png`. Same model and solver settings as above; the isolation values are single-mesh values with the same uncertainty described above.

| Quantity (3.3–3.8 GHz) | No reflector | Reflector 10 mm below | Reflector 15 mm below |
| :--- | :---: | :---: | :---: |
| Total height | 10.9 mm | 20.9 mm | 25.9 mm |
| Front-to-back ratio | 8.9–13.0 dB | 17.9–27.9 dB | 17.2–29.5 dB |
| Peak realized gain, port 1 / port 2 | 8.34–8.53 / 7.93–8.63 dBi | 8.38–8.64 / 8.18–8.68 dBi | 8.54–8.70 / 8.42–9.16 dBi |
| Worst S11 / S22 | −12.25 / −16.83 dB | −10.78 / −14.74 dB | −11.10 / −15.07 dB |
| −10 dB band, port 1 / port 2 | 25.6% / 25.1% | 23.0% / 26.2% | 23.2% / 24.6% |
| Radiation efficiency | 85.8–89.8% | 85.3–90.1% | 85.3–90.0% |
| Broadside cross-polarization | ≥ 36.3 dB | ≥ 39.5 dB | ≥ 40.4 dB |
| Isolation (one mesh) | 36.5 dB | 45.9 dB | 50.8 dB |

**Use the low-profile antenna** where height matters. **Add the 15 mm reflector** for a base-station panel, where a ground plate is normally present anyway: it gives the highest gain and front-to-back ratio. The 10 mm option is a compromise, but its port-1 match margin is only 0.8 dB. Parts: items 12 and 13 of `bill_of_materials.csv`.

## 5. Tolerances

Hardware model, strict mesh, one case per run. Every case keeps both ports matched across all of n78.

| Case | Worst S11 / S22 in n78 | Worst isolation in n78 |
| :--- | :---: | :---: |
| Nominal | −12.25 / −16.83 dB | 36.5 dB |
| Ground–patch spacer 3.75 mm (−0.25) | −11.26 / −15.34 dB | 45.8 dB |
| Ground–patch spacer 4.25 mm (+0.25) | −11.53 / −14.55 dB | 47.9 dB |
| Patch offset −0.30 mm (0.15 mm short) | −12.10 / −16.69 dB | 40.3 dB |
| Patch offset −0.60 mm (0.15 mm long) | −14.56 / −15.94 dB | 35.7 dB |
| Spacer 3.75 mm + patch offset −0.30 mm | −11.53 / −15.01 dB | 30.0 dB |
| Spacer 3.75 mm + patch offset −0.60 mm | −11.54 / −13.21 dB | 48.3 dB |
| FR4 εr 4.2 | −11.33 / −16.26 dB | 56.7 dB |
| FR4 εr 4.6 | −13.60 / −14.40 dB | 47.2 dB |
| Metasurface board 0.5 mm off in x | −12.06 / −16.53 dB | 40.1 dB |

- **Matching is robust:** port 1 keeps at least 1.26 dB of margin and port 2 at least 3.2 dB in every case.
- **Isolation stays at or above 30 dB in every case.** It scatters between 30.0 and 56.7 dB without a physical trend (for example, a lower FR4 permittivity gives the highest value), which is the same mesh sensitivity described in Section 6. The combined case of a thin spacer with a short offset is the lowest, at 30.0 dB.
- Runs: `..\results\f14\` and `..\results\f13\f13_cand_h375_mf` (scripts `..\batch_f14.py`, `..\batch_f13.py`).

## 6. Accuracy of the simulated isolation

At 36–50 dB, |S21| is only 0.003–0.016, comparable to the stopping criterion of the adaptive mesh. The Student edition of HFSS limits the mesh to 64,000 elements. Within that limit, independent meshes of the same design give different isolation: 36.5, 38.8 and 46.3 dB on three strict meshes. Match, gain, efficiency and patterns agree within about 1 dB. The isolation is therefore quoted as a range with ≥ 36.5 dB as the safe value, and the prototype measurement sets the final figure.

## 7. Comparison with published designs

Published values are measured, quoted from each paper's abstract; n/s means not stated there.

| Design | Feed and extra hardware | Bandwidth | Isolation | Gain | Profile |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Ta et al., IEEE AWPL 2020 | Differential feed network | 28.4% | > 43 dB | > 8.0 dBi | 0.078 λ |
| Liu et al., IEEE TAP 2020 | Differential feed network | 36% | 53 dB | n/s | 0.05 λ |
| Chen et al., IEEE AWPL 2023 | Balun and decoupling structures | covers n78 | 45 dB | n/s | 0.08 λ |
| Le Thi et al., IJRMCAE 2021 | Crossed-slot ME dipole, HIS reflector | 33% | > 25 dB | 7.9–8.5 dBi | 0.146 λ |
| Guo et al., PIER Lett. 2023 | Single-ended (hybrid coupling) | 12% | > 35 dB | 5.3 dBi | n/s |
| Zhang et al., IEEE AWPL 2026 | Single-ended | 20.4% | > 32 dB | n/s | 0.045 λ |
| **This work (simulated)** | **Single-ended; passive mirror cable** | **25%** | **36.5–46.3 dB** | **7.9–8.6 dBi** | **0.127 λ** |

Profiles are in wavelengths at each design's centre frequency (Le Thi: 12.5 mm at 3.5 GHz); the papers define λ slightly differently, so profiles compare only roughly.

## 8. Novelty and differentiating factors

- **No feed network.** Two plain single-ended feeds with no balun, hybrid or decoupling structure. The designs above 43 dB all need one.
- **Balanced single-ended feed.** A passive mirror cable plus a printed patch offset compensate the single-ended feed's own asymmetry. Balancing cables with dummy lines is known in other antenna types (US 3,041,606, 1962); its combination with a compensating patch offset in a slot-coupled metasurface stack is the specific feature of this design.
- **All-FR4 with about 86–90% efficiency.** Air-facing radiators and coax-fed short microstrips keep the fields out of the lossy laminate.
- **Wider bandwidth than the single-ended designs** (25% against 12–20%).
- **Behind on:** profile (0.127 λ against 0.045–0.08 λ for metasurface-radiator designs), and front-to-back ratio without the optional reflector (9–13 dB; 17–30 dB with it). The isolation advantage over single-ended designs must be confirmed by measurement.

## 9. Production and test

Production files, parts list, assembly drawing and the measurement comparison script are in this folder (`README.md`).
