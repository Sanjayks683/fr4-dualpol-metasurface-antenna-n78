# Design Report: Single-Ended Dual-Polarized Metasurface Antenna on FR4 for 5G NR n78

> **Revision, 18 October 2026.** An independent review found that the multi-frequency mesh setting used for the
> previous version of this report had been saved by HFSS as a default 2–20 GHz broadband setting, so those meshes were
> not adapted in n78. Every simulation was repeated with the setting corrected and checked in each saved project. All
> values below come from those runs (`..\results\release_validation.json`, written by `..\release_summary.py`). The
> previous isolation figure of 36.5 dB was an artefact of the faulty setting.

## 1. Summary

A two-port, dual linearly polarized antenna for 5G NR n78 (3.3–3.8 GHz) on standard FR4:
- an aperture-coupled patch under a 3 × 3 metasurface, in a 70 × 70 × 10.9 mm board stack;
- two single-ended 50 Ω coax feeds, with no balun, hybrid or differential feed network;
- one passive compensation conductor (the **mirror cable**) and a **0.45 mm printed patch offset**.

| Quantity (3.3–3.8 GHz, simulated) | Value |
| :--- | :--- |
| Matched band (−10 dB), port 1 / port 2 | 3.16–3.98 GHz (23.0%) / 3.21–4.17 GHz (26.1%) |
| Worst S11 / S22 | −11.17 / −13.83 dB |
| Port isolation | 53.1 dB nominal; 49.7–53.5 dB over all tolerance cases (Section 5) |
| Peak realized gain | 8.13–8.48 dBi (port 1), 7.65–8.76 dBi (port 2) |
| Radiation efficiency | 86.5–90.2% (total efficiency, including mismatch, 79.9–89.0%) |
| Cross-polarization | ≥ 44.9 dB below co-pol at broadside; ≥ 19.5 dB anywhere inside the 3 dB beam |
| Front-to-back ratio | 9.7–13.2 dB (17.6–30.9 dB with the optional reflector, Section 4b) |
| Envelope correlation coefficient | ≤ 1 × 10⁻⁶ |

All values are for the full hardware model (35 µm rough copper, nylon standoffs, semi-rigid coax feed), solved in Ansys HFSS 2025 R2 Student with second-order elements and the mesh adapted at 3.3, 3.55 and 3.8 GHz until ΔS ≤ 0.005 on two consecutive passes. Every run converged, at 36,600–46,200 elements.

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

**Size.** 70 × 70 × 10.9 mm is the board stack. The installed envelope is larger: the coax and the mirror rod extend 10 mm past the board edge, and the coax connectors, screw heads and nuts add height above and below the stack. The optional reflector adds its spacing and plate thickness (Section 4b). See `assembly_drawing.pdf`.

## 3. How it works

1. **Isolation by parity.** Both slots lie on the plane x = 0. Port 1's feed crosses its slot from the side, so the field it excites is odd about x = 0. Port 2's feed runs along the plane, so its field is even. An odd field cannot drive an even one, so a perfectly symmetric antenna would not couple the ports at all.
2. **The asymmetric parts.** Port 1's coax comes in from the −x side only, and its shield carries induced currents that break the symmetry and set the residual coupling.
3. **Mirror cable and patch offset.** A passive copper rod on a matching via-stitched strip on the +x side mirrors the port-1 cable; it carries no signal. The 0.45 mm shift of the printed patch adds a small, controlled asymmetry. In like-for-like simulations the two together lower the worst-case coupling by about 5 dB; neither does so alone (Section 6). The antenna is therefore not exactly mirror-symmetric: the compensation is a tuned combination, not a restored symmetry.
4. **Match and efficiency.** Each port's broadband match combines the patch resonance with a stub-tuned slot resonance. The patch and metasurface face air, and the coax brings the signal to within 5–10 mm of each slot, so little energy is lost in the FR4.

## 4. Simulated results

Figures in `figures/`: `sparams.png`, `gain_efficiency.png`, `patterns.png`.

| Frequency (GHz) | 3.3 | 3.4 | 3.5 | 3.6 | 3.7 | 3.8 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Peak realized gain, port 1 (dBi) | 8.13 | 8.34 | 8.42 | 8.46 | 8.48 | 8.46 |
| Peak realized gain, port 2 (dBi) | 7.65 | 8.07 | 8.37 | 8.59 | 8.72 | 8.76 |
| Radiation efficiency, port 1 (%) | 87.8 | 89.2 | 89.6 | 89.2 | 88.1 | 86.5 |
| Radiation efficiency, port 2 (%) | 87.2 | 88.9 | 89.8 | 90.2 | 90.2 | 89.8 |
| Broadside XPD, port 1 / port 2 (dB) | 52.6 / 44.9 | 50.6 / 45.8 | 49.2 / 46.8 | 48.4 / 47.2 | 48.0 / 46.8 | 48.1 / 45.8 |

Beamwidth: 52–56° in the E-plane, 68–72° in the H-plane. Front-to-back ratio: 10.9–13.2 dB (port 1), 9.7–10.6 dB (port 2). Gain values are peak realized gain at the sampled frequencies; broadside realized gain is up to 0.14 dB lower.

**Polarization inside the beam.** At broadside the cross-polarization is at least 44.9 dB below co-pol. Within the 3 dB beam of the principal planes, the local co/cross ratio falls to 19.5 dB at the beam edge of port 2's H-plane (26.0 dB for port 1's E-plane). Check this against the angular coverage an application needs.

## 4b. Optional reflector

The antenna radiates partly backward through its slots, which limits the front-to-back ratio to 10–13 dB. A plain aluminium plate, 70 × 70 mm, mounted below the feed board on nylon spacers raises it to 18–31 dB and adds some gain. The boards are unchanged, and the cables stay between the feed board and the plate. Figure: `figures/reflector_option.png`.

| Quantity (3.3–3.8 GHz) | No reflector | Reflector 10 mm below | Reflector 15 mm below |
| :--- | :---: | :---: | :---: |
| Board stack + reflector spacing | 10.9 mm | 20.9 mm | 25.9 mm |
| Front-to-back ratio | 9.7–13.2 dB | 18.1–27.6 dB | 17.6–30.9 dB |
| Peak realized gain, port 1 / port 2 | 8.13–8.48 / 7.65–8.76 dBi | 8.42–8.61 / 8.04–8.83 dBi | 8.51–8.63 / 8.26–9.28 dBi |
| Worst S11 / S22 | −11.17 / −13.83 dB | −10.44 / −14.94 dB | −10.72 / −14.23 dB |
| −10 dB band, port 1 / port 2 | 23.0% / 26.1% | 21.6% / 26.7% | 21.7% / 25.3% |
| Radiation efficiency | 86.5–90.2% | 86.0–90.6% | 86.0–90.4% |
| Broadside cross-polarization | ≥ 44.9 dB | ≥ 38.6 dB | ≥ 42.8 dB |
| Worst cross-polarization inside the 3 dB beam | 19.5 dB | 11.4 dB | 13.8 dB |
| Worst isolation | 53.1 dB | 41.3 dB | 46.9 dB |

**Trade-offs.** The reflector improves the front-to-back ratio and gain but costs isolation (the plate reflects part of each port's back radiation into the other), port-1 match margin (0.4–0.7 dB left) and polarization purity at the beam edge. **Use the low-profile antenna** where height or isolation matters most. **Add the 15 mm reflector** for a base-station panel where a ground plate is present anyway and back radiation matters more; it beats the 10 mm option on gain, isolation, port-1 match and polarization purity, while the 10 mm option has the slightly higher minimum front-to-back ratio and the wider port-2 band. Parts: items 12 and 13 of `bill_of_materials.csv`.

## 5. Tolerances and as-built check

Hardware model, same solver settings, one case per run (`..\results\g1\`, `..\results\g2\`; scripts `..\batch_g1.py`, `..\batch_g2.py`).

| Case | Worst S11 / S22 in n78 | Worst isolation in n78 |
| :--- | :---: | :---: |
| Nominal | −11.17 / −13.83 dB | 53.1 dB |
| As built: round copper rod and shields, explicit ground strips, solder fillets | −11.04 / −13.80 dB | 51.8 dB |
| Ground–patch spacer 3.75 mm (−0.25) | −10.09 / −12.92 dB | 51.8 dB |
| Ground–patch spacer 4.25 mm (+0.25) | −11.16 / −14.93 dB | 51.9 dB |
| Patch offset −0.30 mm (0.15 mm short) | −11.19 / −13.79 dB | 52.9 dB |
| Patch offset −0.60 mm (0.15 mm long) | −11.18 / −13.84 dB | 52.5 dB |
| Spacer 3.75 mm + patch offset −0.30 mm | −10.14 / −12.99 dB | 51.5 dB |
| Spacer 3.75 mm + patch offset −0.60 mm | −10.15 / −12.88 dB | 49.7 dB |
| FR4 εr 4.2 | −10.14 / −13.36 dB | 53.3 dB |
| FR4 εr 4.6 | −12.04 / −14.09 dB | 53.5 dB |
| Metasurface board 0.5 mm off in x | −11.24 / −14.01 dB | 52.9 dB |

- **Isolation is robust:** 49.7–53.5 dB in every case, including the as-built conductor geometry.
- **Both ports stay matched across n78 in every case, but port 1's margin is thin at the extremes:** 0.09–0.15 dB with a 0.25 mm thin spacer or FR4 εr 4.2. There the mid-band level near 3.6 GHz rises to about −10.1 dB; the −10 dB band itself still spans 3.19–4.06 GHz. Port 2 keeps at least 2.9 dB.
- **What to do about it:** order the standoffs machined to ±0.1 mm (item in `bill_of_materials.csv`), check the assembled ground–patch gap, and use `measurement/compare_measured.py`, which estimates the spacer correction from a measured S11. A thicker spacer improves port 1 (−11.16 dB at 4.25 mm).

## 6. Effect of the mirror cable and offset (ablation)

Same model and solver settings, each feature switched on and off (`..\results\g1\`):

| Mirror cable | Patch offset | Worst S11 / S22 | Worst isolation |
| :---: | :---: | :---: | :---: |
| no | no | −10.99 / −14.00 dB | 48.4 dB |
| yes | no | −11.16 / −13.81 dB | 47.8 dB |
| no | yes | −10.96 / −13.90 dB | 46.7 dB |
| **yes** | **yes** | **−11.17 / −13.83 dB** | **53.1 dB** |

Only the combination improves isolation, by about 5 dB; each feature alone changes it by less than the 4 dB spread of the tolerance cases. The gain is real in these runs but modest, of the same order as the run-to-run scatter, and the A/B test boards (`..\fabrication\`) are there to confirm it on hardware.

**Accuracy.** At 50 dB, |S21| is about 0.003, comparable to the ΔS stopping criterion (0.0018–0.0047 at convergence). The eleven runs of Section 5 are independent meshes of slightly different geometries; their 49.7–53.5 dB spread is the best available estimate of the simulation uncertainty at this level. Match, gain, efficiency and patterns are much less sensitive. The prototype measurement sets the final figure.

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
| **This work (simulated)** | **Single-ended; passive mirror cable** | **23% / 26%** | **53 dB (≥ 49.7 over tolerances)** | **7.7–8.8 dBi** | **0.127 λ** |

Profiles are board-stack heights in wavelengths at each design's centre frequency (Le Thi: 12.5 mm at 3.5 GHz); the papers define λ and height slightly differently, so profiles compare only roughly. Simulated values typically lose several dB of isolation on a prototype (4–7 dB in published comparisons).

## 8. Differentiating factors

- **Feed.** Two plain single-ended coax feeds with no balun, hybrid or differential network; one passive compensation conductor. The published designs above 43 dB use a differential feed network or a balun with decoupling structures.
- **Isolation with single-ended feeds.** In simulation, 50–53 dB, in the range the differential designs report as measured (43–53 dB) and above the single-ended designs (> 32 and > 35 dB). This needs the prototype measurement before it is claimed.
- **All-FR4 with 86–90% radiation efficiency.** Air-facing radiators and coax-fed short microstrips keep the fields out of the lossy laminate.
- **Bandwidth.** 23% / 26% per port, wider than the single-ended designs (12–20%) and narrower than the differential ones (28–36%).
- **Behind on:** profile (0.127 λ against 0.045–0.08 λ for the metasurface-radiator designs), front-to-back ratio without the optional reflector (10–13 dB), and port-1 match margin at the tolerance extremes (Section 5).
- **Prior art.** Balancing or decoupling with passive dummy cables and mirrored dummy feeds is known (US 3,041,606, 1962; US 10,148,014 B2; dummy-cable balancing in dipole baluns, 2019). Novelty, if any, is limited to the specific combination with a compensating patch offset in a single-ended slot-coupled metasurface stack and has not been assessed by a patent professional.

## 9. Production and test

Production files, parts list, assembly drawing and the measurement comparison script are in this folder (`README.md`). The measurement script checks that a measured file is a 2-port, 50 Ω S-parameter set spanning both n78 edges without gaps before it reports any result, and returns a failing exit status if any acceptance check fails.
