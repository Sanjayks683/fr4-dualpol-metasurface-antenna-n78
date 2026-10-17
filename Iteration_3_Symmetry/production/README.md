# Production package: FR4 dual-polarized n78 antenna (final design)

Everything needed to build and test the final design: a 70 × 70 × 10.9 mm, three-board, aperture-coupled patch antenna with a 3 × 3 metasurface, fed by two single-ended semi-rigid coax lines, with a **passive mirror cable** and a **0.45 mm patch offset** that balance the feed asymmetry.

## Files

| File | What it is |
| :--- | :--- |
| `FeedBoard_gerbers.zip`, `PatchBoard_gerbers.zip`, `MetasurfaceBoard_gerbers.zip` | Gerber X2 + Excellon, ready to upload (the unzipped files are in the folders of the same name) |
| `bill_of_materials.csv` | Parts list, including the copper rod for the mirror cable |
| `assembly_drawing.png` / `.pdf` | Side section, top view and step-by-step assembly |
| `figures\` | Geometry, S-parameters, gain and efficiency, and radiation patterns of the final design |
| `measurement\` | Comparison script, simulated reference and tolerance runs (see "Measurement") |
| `make_production_package.py`, `verify_production.py`, `make_assembly_drawing.py`, `make_figures.py` | Scripts that regenerate everything above from the design values |

## Ordering

Order 5 of each board: FR4, 0.8 mm, 2 layers, 1 oz copper, no solder mask over copper (the mask layers are fully open), HASL or ENIG finish. Then add the parts in `bill_of_materials.csv`. Hardware must be nylon; metal standoffs or screws degrade gain and the beam.

**Verification:** `verify_production.py` reads the Gerber and drill files back and checks each board against the main board set, which passes the full 94-check verifier (`..\..\Fabrication\verify_and_preview.py`). Current result: **17/17 pass**:
- the feed board is the main feed board plus the mirror-cable strip and 6 vias, the exact mirror image of port 1's coax strip;
- the patch is shifted −0.45 mm in x, with outline and holes unchanged;
- the metasurface board is identical.

## Assembly

Follow `assembly_drawing.pdf`:
1. Solder the two coax cables.
2. Solder the mirror cable: a 2.2 mm copper rod, 34.5 mm long, on the strip marked "MIRROR CABLE".
3. Stack the boards with the chamfers aligned.
4. Check the spacers with calipers.

The patch's 0.45 mm offset is in the artwork; it needs no adjustment.

## Simulated performance

All values are for the hardware model: 35 µm rough copper, nylon standoffs and the coax feed. They were solved in HFSS with second-order elements and a mesh adapted at 3.3, 3.55 and 3.8 GHz with two converged passes (47,645 tetrahedra, ΔS 0.0027).

| Quantity (3.3–3.8 GHz) | Value |
| :--- | :--- |
| −10 dB band, port 1 / port 2 | 3.11–4.03 GHz (25.6%) / 3.17–4.08 GHz (25.1%) |
| Worst S11 / S22 in n78 | −12.25 / −16.83 dB |
| Port isolation | **36.5 dB worst**; 36.5–46.3 dB on three independent meshes (see the note below) |
| Peak realized gain, port 1 / port 2 | 8.34–8.53 / 7.93–8.63 dBi |
| Radiation efficiency, port 1 / port 2 | 85.8–89.4% / 88.1–89.8% |
| Broadside cross-polarization | 36.3–39.7 dB (port 1), 40.3–42.6 dB (port 2) below co-pol |
| Front-to-back ratio | 10.8–13.0 dB (port 1), 8.9–10.5 dB (port 2) |
| Half-power beamwidth, E / H plane | 50–56° / 68–72° |
| Envelope correlation (from S-parameters) | ≤ 9 × 10⁻⁶ |

**Isolation accuracy.** At 36–50 dB, |S21| is 0.003–0.016, comparable to the mesh stopping criterion. Within the Student licence's 64,000-element limit, the same design gives different isolation on different meshes. Three strict meshes gave 36.5, 38.8 and 46.3 dB. Match, gain, efficiency and patterns agree within about 1 dB. The isolation is therefore quoted as a range, and the measurement sets the value.

## Optional reflector

The antenna radiates partly backward through its slots, which limits the front-to-back ratio to 9–13 dB. A plain aluminium plate, 70 × 70 mm, mounted below the feed board on nylon spacers raises it to 17–30 dB and adds some gain. The boards are unchanged, and the cables stay between the feed board and the plate. Figure: `figures/reflector_option.png`. Same model and solver settings as above; the isolation values are single-mesh values with the same uncertainty described in the note above.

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

## Tolerances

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
- **Isolation stays at or above 30 dB in every case.** It scatters between 30.0 and 56.7 dB without a physical trend (for example, a lower FR4 permittivity gives the highest value), which is the same mesh sensitivity described in the note above. The combined case of a thin spacer with a short offset is the lowest, at 30.0 dB.
- Runs: `..\results\f14\` and `..\results\f13\f13_cand_h375_mf` (scripts `..\batch_f14.py`, `..\batch_f13.py`).

## Measurement

1. Measure the leakage floor: terminate both cables in loads, in their measurement positions, and record S21.
2. Measure the full 2-port.
3. Save it as `measurement\data\antenna.s2p`.
4. Run:

```cmd
py -3.11 Iteration_3_Symmetry\production\measurement\compare_measured.py
```

It checks the pass limits (both ports ≤ −10 dB across n78, isolation ≥ 30 dB) and plots the measurement against the simulated reference. It also estimates how far a spacer error has shifted port 1, and how much shim would move it back.
