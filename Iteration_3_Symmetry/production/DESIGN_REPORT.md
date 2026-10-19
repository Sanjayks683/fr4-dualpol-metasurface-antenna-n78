# Design Report: Single-Ended Dual-Polarized Metasurface Antenna on FR4 for 5G NR n78

> **Revision, 18 October 2026.** (1) An independent review found that the multi-frequency mesh setting used for the
> first version of this report had been saved by HFSS as a default 2–20 GHz broadband setting, so those meshes were not
> adapted in n78; the earlier isolation figure of 36.5 dB was an artefact of it. Every simulation was repeated with the
> setting corrected and checked in each saved project. (2) The corrected runs showed that port 1 would leave n78
> (−9.43 dB) with a thin spacer and low-permittivity FR4 together, so port 1's open stub was lengthened from 5.5 to
> 6.0 mm (Section 6). All values below are for the released design with the 6.0 mm stub
> (`..\results\release_validation.json`, written by `..\release_summary.py`).

## 1. Summary

A two-port, dual linearly polarized antenna for 5G NR n78 (3.3–3.8 GHz) on standard FR4:
- an aperture-coupled patch under a 3 × 3 metasurface, in a 70 × 70 × 10.9 mm board stack;
- two single-ended 50 Ω coax feeds, with no balun, hybrid or differential feed network;
- one passive compensation conductor (the **mirror cable**) and a **0.45 mm printed patch offset**.

| Quantity (3.3–3.8 GHz, simulated) | Value |
| :--- | :--- |
| Matched band (−10 dB), port 1 / port 2 | 3.21–3.92 GHz (20.1%) / 3.21–4.16 GHz (25.9%) |
| Worst S11 / S22 | −11.71 / −13.85 dB |
| Port isolation | 54.0 dB nominal; 50.6–56.2 dB over all tolerance cases and the as-built conductor model (Section 5) |
| Peak realized gain | 8.10–8.61 dBi (port 1), 7.66–8.77 dBi (port 2) |
| Radiation efficiency | 86.2–90.2% (total efficiency, including mismatch, 80.5–89.0%) |
| Cross-polarization | ≥ 48.2 dB below co-pol at broadside; ≥ 19.4 dB anywhere inside the 3 dB beam |
| Front-to-back ratio | 9.6–13.3 dB (17.8–30.7 dB with the optional reflector, Section 4b) |
| Envelope correlation coefficient | ≤ 5 × 10⁻⁷ |

All values are for the full hardware model (35 µm rough copper, nylon standoffs, semi-rigid coax feed), solved in Ansys HFSS 2025 R2 Student with second-order elements and the mesh adapted at 3.3, 3.55 and 3.8 GHz until ΔS ≤ 0.005 on two consecutive passes. Every release run converged, at 39,100–44,300 elements (the mesh checks of Section 7b go to 46,400).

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
| Open stubs beyond the slots | 6.0 mm (port 1), 3.75 mm (port 2) |
| Port-2 launch pad | 2.5 × 1.5 mm |
| Coax | 0.086 in semi-rigid (2.2 mm OD), shield ends 1 mm before the trace, vias every 4 mm |
| Mirror cable | 2.2 mm copper rod, x = +10.5 to +45 mm at y = −6 mm, on a 3 mm via-stitched strip |
| Patch offset | −0.45 mm in x (printed) |

**Size.** 70 × 70 × 10.9 mm is the board stack. The installed envelope is larger: the coax and the mirror rod extend 10 mm past the board edge, and the coax connectors, screw heads and nuts add height above and below the stack. The optional reflector adds its spacing and plate thickness (Section 4b). See `assembly_drawing.pdf`.

## 3. How it works

1. **Isolation by parity.** Both slots lie on the plane x = 0. Port 1's feed crosses its slot from the side, so the field it excites is odd about x = 0. Port 2's feed runs along the plane, so its field is even. An odd field cannot drive an even one, so a perfectly symmetric antenna would not couple the ports at all.
2. **The asymmetric parts.** Port 1's coax comes in from the −x side only, and its shield carries induced currents that break the symmetry and set the residual coupling.
3. **Mirror cable and patch offset.** A passive copper rod on a matching via-stitched strip on the +x side mirrors the port-1 cable; it carries no signal. The 0.45 mm shift of the printed patch adds a small, controlled asymmetry. In like-for-like simulations at the released geometry, each alone raises the worst-case isolation by 2–2.5 dB and the two together by 8.2 dB (Section 7). The antenna is therefore not exactly mirror-symmetric: the compensation is a tuned combination, not a restored symmetry. The fields show the parity directly (`..\results\fields_p9\field_parity_final.png`, `..\plot_fields_p9.py`): at 3.5 GHz, 99.72% of port 1's |Ez|² in the air gap under the patch is odd about x = 0 and 99.93% of port 2's is even. The small even part of port 1's field includes the deliberate imbalance from the patch offset.
4. **Match and efficiency.** Each port's broadband match combines the patch resonance with a stub-tuned slot resonance. The patch and metasurface face air, and the coax brings the signal to within 5–10 mm of each slot, so little energy is lost in the FR4.

## 4. Simulated results

Figures in `figures/`: `sparams.png`, `gain_efficiency.png`, `patterns.png`.

| Frequency (GHz) | 3.3 | 3.4 | 3.5 | 3.6 | 3.7 | 3.8 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Peak realized gain, port 1 (dBi) | 8.10 | 8.40 | 8.55 | 8.61 | 8.60 | 8.52 |
| Peak realized gain, port 2 (dBi) | 7.66 | 8.08 | 8.38 | 8.60 | 8.73 | 8.77 |
| Radiation efficiency, port 1 (%) | 87.6 | 89.2 | 89.6 | 89.1 | 87.9 | 86.2 |
| Radiation efficiency, port 2 (%) | 87.3 | 88.9 | 89.9 | 90.2 | 90.1 | 89.7 |
| Broadside XPD, port 1 / port 2 (dB) | 54.8 / 48.5 | 52.0 / 49.3 | 50.2 / 50.3 | 49.3 / 50.4 | 49.0 / 49.5 | 49.3 / 48.2 |

Beamwidth: 52–56° in the E-plane, 68–72° in the H-plane. Front-to-back ratio: 11.1–13.3 dB (port 1), 9.6–10.6 dB (port 2). Gain values are peak realized gain at the sampled frequencies; broadside realized gain is up to 0.15 dB lower.

**Polarization inside the beam.** At broadside the cross-polarization is at least 48.2 dB below co-pol. Within the 3 dB beam of the principal planes, the local co/cross ratio falls to 19.4 dB at the beam edge of port 2's H-plane (25.8 dB for port 1's E-plane). Check this against the angular coverage an application needs.

## 4b. Optional reflector

The antenna radiates partly backward through its slots, which limits the front-to-back ratio to 10–13 dB. A plain aluminium plate, 70 × 70 mm, mounted below the feed board on nylon spacers raises it to 18–31 dB and adds some gain. The boards are unchanged, and the cables stay between the feed board and the plate. Figure: `figures/reflector_option.png`.

| Quantity (3.3–3.8 GHz) | No reflector | Reflector 10 mm below | Reflector 15 mm below |
| :--- | :---: | :---: | :---: |
| Board stack + reflector spacing | 10.9 mm | 20.9 mm | 25.9 mm |
| Front-to-back ratio | 9.6–13.3 dB | 18.3–27.5 dB | 17.8–30.7 dB |
| Peak realized gain, port 1 / port 2 | 8.10–8.61 / 7.66–8.77 dBi | 8.46–8.69 / 8.03–8.83 dBi | 8.44–8.74 / 8.26–9.26 dBi |
| Worst S11 / S22 | −11.71 / −13.85 dB | −10.92 / −14.88 dB | −11.16 / −14.18 dB |
| −10 dB band, port 1 / port 2 | 20.1% / 25.9% | 19.4% / 26.8% | 19.0% / 25.3% |
| Radiation efficiency | 86.2–90.2% | 85.6–90.4% | 85.8–90.4% |
| Broadside cross-polarization | ≥ 48.2 dB | ≥ 39.4 dB | ≥ 42.2 dB |
| Worst cross-polarization inside the 3 dB beam | 19.4 dB | 11.4 dB | 13.5 dB |
| Worst isolation | 54.0 dB | 42.7 dB | 48.1 dB |

**Trade-offs.** The reflector improves the front-to-back ratio and gain but costs isolation (the plate reflects part of each port's back radiation into the other), port-1 match margin (0.9–1.2 dB left) and polarization purity at the beam edge. **Use the low-profile antenna** where height or isolation matters most. **Add the 15 mm reflector** for a base-station panel where a ground plate is present anyway and back radiation matters more; it beats the 10 mm option on gain, isolation, port-1 match and polarization purity, while the 10 mm option has the slightly higher minimum front-to-back ratio and the wider port-2 band. Parts: items 12 and 13 of `bill_of_materials.csv`.

## 5. Tolerances and as-built check

Hardware model, same solver settings, one case per run (`..\results\g3\`, `..\results\g4\`, `..\results\g5\`; scripts `..\batch_g3.py`, `..\batch_g4.py`, `..\batch_g5.py`).

| Case | Worst S11 / S22 in n78 | Worst isolation in n78 |
| :--- | :---: | :---: |
| Nominal | −11.71 / −13.85 dB | 54.0 dB |
| As built: round copper rod and shields, explicit ground strips, solder fillets | −11.72 / −13.84 dB | 50.6 dB |
| Ground–patch spacer 3.75 mm (−0.25) | −10.69 / −12.87 dB | 53.7 dB |
| Ground–patch spacer 4.25 mm (+0.25) | −11.06 / −14.94 dB | 54.1 dB |
| Patch offset −0.30 mm (0.15 mm short) | −11.74 / −13.90 dB | 54.5 dB |
| Patch offset −0.60 mm (0.15 mm long) | −11.68 / −13.83 dB | 54.4 dB |
| Spacer 3.75 mm + patch offset −0.30 mm | −10.74 / −12.88 dB | 53.3 dB |
| Spacer 3.75 mm + patch offset −0.60 mm | −10.80 / −12.89 dB | 52.8 dB |
| FR4 εr 4.2 | −10.85 / −13.37 dB | 55.1 dB |
| FR4 εr 4.6 | −11.77 / −14.18 dB | 53.9 dB |
| Spacer 3.75 mm + FR4 εr 4.2 | −10.68 / −12.53 dB | 54.3 dB |
| Spacer 4.25 mm + FR4 εr 4.6 | −11.10 / −15.40 dB | 53.9 dB |
| Metasurface board 0.5 mm off in x | −11.64 / −13.82 dB | 52.2 dB |
| Patch–metasurface spacer 4.25 mm (−0.25) | −11.24 / −13.72 dB | 54.8 dB |
| Patch–metasurface spacer 4.75 mm (+0.25) | −12.17 / −13.94 dB | 55.1 dB |
| Mirror rod's inner end 1 mm further out | −11.71 / −13.89 dB | 56.2 dB |
| Mirror rod's inner end 0.5 mm closer | −11.74 / −13.95 dB | 54.4 dB |
| Mirror rod 0.3 mm sideways on its strip | −11.74 / −13.89 dB | 53.4 dB |
| Spacer 3.75 mm + FR4 εr 4.2 + patch–metasurface spacer 4.25 mm | −10.24 / −12.45 dB | 54.6 dB |
| Spacer 3.75 mm + FR4 εr 4.2 + patch–metasurface spacer 4.75 mm | −10.99 / −12.58 dB | 52.2 dB |

- **Both ports stay matched across n78 in every case.** Port 1 keeps at least 0.68 dB of margin with any one or two errors, and 0.24 dB with three at their limits together (thin ground–patch spacer, FR4 εr 4.2 and thin patch–metasurface spacer); port 2 keeps at least 2.4 dB.
- **Isolation is robust:** 50.6–56.2 dB in every case. The as-built conductor geometry gives the lowest value; the hand-soldered mirror rod's position (1 mm along, 0.3 mm sideways) is not critical (53.4–56.2 dB).
- **Assembly:** both spacers are specified to ± 0.1 mm (4.0 mm ground–patch, 4.5 mm patch–metasurface; `bill_of_materials.csv`), which keeps the triple-error corner well away from the limit, and `measurement/compare_measured.py` estimates a spacer correction from a measured S11.

## 6. Port-1 stub retune

With the original 5.5 mm stub, port 1 had only 0.09–0.15 dB of margin with a thin spacer or FR4 εr 4.2, and the two together gave −9.43 dB (48.5% of n78 covered). FR4's permittivity at 3.5 GHz is often 4.2–4.3, below its 1 MHz rating of 4.4, so that corner is likely, not extreme. The coax-launch circuit model (`..\port1_retune_screen.py`, launch model from `..\..\Iteration_1_FR4\coax_feed\`) was inverted on all corrected tolerance runs and used to rank stub, pad and junction changes; HFSS confirmed its predictions within 0.25 dB.

| Port 1 | 5.5 mm stub | **6.0 mm stub (released)** |
| :--- | :---: | :---: |
| Nominal worst S11 in n78 | −11.17 dB | **−11.71 dB** |
| Worst over all tolerance cases | −10.09 dB | **−10.68 dB** |
| Thin spacer + εr 4.2 | −9.43 dB (fails) | **−10.68 dB** |
| −10 dB band | 3.16–3.98 GHz (23.0%) | 3.21–3.92 GHz (20.1%) |
| Isolation, nominal | 53.1 dB | 54.0 dB |

The cost is out-of-band bandwidth: the band edges move about 50 MHz inward but stay 90–120 MHz outside n78. Only the printed stub changes (0.5 mm longer); port 2, the coax, the mirror cable and all other artwork are unchanged.

## 7. Effect of the mirror cable and offset (ablation)

Same model and solver settings at the released 6.0 mm stub, each feature switched on and off (`..\results\g6\`, `..\results\phase7\p9_final\`):

| Mirror cable | Patch offset | Worst S11 / S22 | Worst isolation |
| :---: | :---: | :---: | :---: |
| no | no | −11.60 / −14.03 dB | 45.8 dB |
| yes | no | −11.77 / −13.97 dB | 48.3 dB |
| no | yes | −11.54 / −13.97 dB | 47.7 dB |
| **yes** | **yes** | **−11.71 / −13.85 dB** | **54.0 dB** |

Each feature alone raises the worst-case isolation by 2–2.5 dB; together they raise it by 8.2 dB, more than the sum, as expected from two corrections that cancel the same residual coupling together. The improvement is well above the fixed-geometry mesh variation (about ±1 dB, Section 7b), and matching is nearly unaffected (within 0.25 dB). An earlier ablation with the 5.5 mm stub (`..\results\g1\`) gave a smaller result (48.4 → 53.1 dB with both, each alone within the scatter): the size of the benefit depends on the rest of the feed.

**Hardware check.** A matched four-way experiment at the released geometry needs one extra board, `controls\FeedBoard_Control`: the main feed board with the 6.0 mm stub and no mirror strip (`make_control_board.py`; 7/7 checks in `verify_control_board.py`).

| Configuration | Feed board | Patch board |
| :--- | :--- | :--- |
| Neither | `controls\FeedBoard_Control` | main `..\..\Fabrication\PatchBoard` |
| Mirror cable only | production FeedBoard with the copper rod | main PatchBoard |
| Patch offset only | `controls\FeedBoard_Control` | production PatchBoard |
| Both (released) | production FeedBoard with the copper rod | production PatchBoard |

Assemble each configuration at least twice and keep the cables fixed (Section 10), so that a few-dB feature effect can be told apart from assembly and cable scatter. The A/B boards in `..\fabrication\` reproduce the older 5.5 mm ablation.

## 7b. Numerical accuracy of the isolation

At 54 dB, |S21| is about 0.002, the same order as the ΔS stopping criterion (0.0021–0.0042 at convergence), so a converged solution is not by itself an error bound on S21. The nominal geometry was therefore solved along different mesh paths (`..\results\g6\`, `..\batch_g6.py`):

| Nominal geometry, solved with | Elements | Worst isolation |
| :--- | :---: | :---: |
| The release setting (ΔS ≤ 0.005, two converged passes) | 43,388 | 54.0 dB |
| The same setting, a separate run | 43,388 | 54.0 dB |
| One more refinement pass (ΔS ≤ 0.0025, or three converged passes: identical runs) | 46,367 | 53.2 dB |
| A different refinement path (30% per pass; stopped at 12 passes, ΔS 0.0056) | 45,427 | 55.4 dB |
| Directly solved frequencies 3.3–3.8 GHz against the interpolating sweep | — | within 0.03 dB |

- **On a fixed geometry the isolation varies by 53.2–55.4 dB with the mesh**, about ±1 dB around 54 dB; matching changes by less than 0.1 dB.
- **The 50.6–56.2 dB spread of Section 5 is a sensitivity study across changed geometries**, not a numerical error bound; it contains this mesh variation.
- The Student licence caps the mesh near 60,000 elements, so S21 cannot be refined further here. The measured isolation, taken with the cable precautions of Section 10, is the reference for any isolation claim.

## 8. Comparison with published designs

Published values are measured, quoted from each paper's abstract; n/s means not stated there.

| Design | Feed and extra hardware | Bandwidth | Isolation | Gain | Profile |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Ta et al., IEEE AWPL 2020 | Differential feed network | 28.4% | > 43 dB | > 8.0 dBi | 0.078 λ |
| Liu et al., IEEE TAP 2020 | Differential feed network | 36% | 53 dB | n/s | 0.05 λ |
| Chen et al., IEEE AWPL 2023 | Balun and decoupling structures | covers n78 | 45 dB | n/s | 0.08 λ |
| Le Thi et al., IJRMCAE 2021 | Crossed-slot ME dipole, HIS reflector | 33% | > 25 dB | 7.9–8.5 dBi | 0.146 λ |
| Guo et al., PIER Lett. 2023 | Single-ended (hybrid coupling) | 12% | > 35 dB | 5.3 dBi | n/s |
| Zhang et al., IEEE AWPL 2026 | Single-ended | 20.4% | > 32 dB | n/s | 0.045 λ |
| **This work (simulated)** | **Single-ended; passive mirror cable** | **20% / 26%** | **54 dB (≥ 50.6 over tolerances)** | **7.7–8.8 dBi** | **0.127 λ** |

Profiles are board-stack heights in wavelengths at each design's centre frequency (Le Thi: 12.5 mm at 3.5 GHz); the papers define λ and height slightly differently, so profiles compare only roughly. Simulated values typically lose several dB of isolation on a prototype (4–7 dB in published comparisons).

## 9. Differentiating factors

- **Feed.** Two plain single-ended coax feeds with no balun, hybrid or differential network; one passive compensation conductor. The published designs above 43 dB use a differential feed network or a balun with decoupling structures.
- **Isolation with single-ended feeds.** In simulation, 51–56 dB, in the range the differential designs report as measured (43–53 dB) and above the single-ended designs (> 32 and > 35 dB). This needs the prototype measurement before it is claimed.
- **All-FR4 with 86–90% radiation efficiency.** Air-facing radiators and coax-fed short microstrips keep the fields out of the lossy laminate.
- **Bandwidth.** 20% / 26% per port: comparable to the best single-ended design (20.4%), well above the other (12%), and narrower than the differential ones (28–36%).
- **Behind on:** profile (0.127 λ against 0.045–0.08 λ for the metasurface-radiator designs) and front-to-back ratio without the optional reflector (10–13 dB).
- **Prior art.** Balancing or decoupling with passive dummy cables and mirrored dummy feeds is known (US 3,041,606, 1962; US 10,148,014 B2; dummy-cable balancing in dipole baluns, 2019). Novelty, if any, is limited to the specific combination with a compensating patch offset in a single-ended slot-coupled metasurface stack and has not been assessed by a patent professional.

## 10. Production and test

Production files, parts list, assembly drawing and the measurement comparison script are in this folder (`README.md`). The feed board differs from the main design's only by the mirror strip with its 6 vias and the 0.5 mm longer port-1 stub (`verify_production.py`: 18/18 checks). The measurement script checks that a measured file is a 2-port, 50 Ω S-parameter set spanning both n78 edges without gaps before it reports any result, and returns a failing exit status if any acceptance check fails.

**Measuring the isolation.** The model ends each coax 10 mm past the board edge, but real test cables continue to the VNA, and current on the outside of their shields radiates and couples. At −54 dB (|S21| ≈ 0.002) that path can exceed the antenna's own coupling, so the measurement steps in `README.md` require routing the cables away on separate sides, RF absorber on the first 10–15 cm of each cable, a leakage floor of −65 dB or better, and a repeat with the cables moved: a result that changes by more than a few dB is set by the cables, not the antenna.
