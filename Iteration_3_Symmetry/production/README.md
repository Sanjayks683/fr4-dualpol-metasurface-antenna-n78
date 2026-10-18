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
4. Check the ground–patch gap with calipers: 4.0 ± 0.1 mm (port 1 has little match margin at a thin spacer).

The patch's 0.45 mm offset is in the artwork; it needs no adjustment.

## Simulated performance

Full tables, tolerances, the ablation and the reflector trade-offs are in `DESIGN_REPORT.md`; every value comes from `..esultselease_validation.json`. Hardware model (35 µm rough copper, nylon standoffs, coax feed), HFSS second-order elements, mesh adapted at 3.3, 3.55 and 3.8 GHz until ΔS ≤ 0.005 on two consecutive passes (43,179 tetrahedra, ΔS 0.0024).

> **Revision, 18 October 2026.** The previous values in this file came from runs whose multi-frequency mesh setting HFSS had silently saved as 2–20 GHz broadband (found by an independent review). All runs were repeated with the setting corrected and verified in each saved project; the old isolation of 36.5 dB was an artefact of that error.

| Quantity (3.3–3.8 GHz) | Value |
| :--- | :--- |
| −10 dB band, port 1 / port 2 | 3.16–3.98 GHz (23.0%) / 3.21–4.17 GHz (26.1%) |
| Worst S11 / S22 in n78 | −11.17 / −13.83 dB |
| Port isolation | **53.1 dB** worst in band; 49.7–53.5 dB over all tolerance cases and the as-built conductor model |
| Peak realized gain, port 1 / port 2 | 8.13–8.48 / 7.65–8.76 dBi |
| Radiation efficiency, port 1 / port 2 | 86.5–89.6% / 87.2–90.2% |
| Cross-polarization | ≥ 44.9 dB at broadside; ≥ 19.5 dB inside the 3 dB beam |
| Front-to-back ratio | 10.9–13.2 dB (port 1), 9.7–10.6 dB (port 2) |
| Half-power beamwidth, E / H plane | 52–56° / 68–72° |
| Envelope correlation (from S-parameters) | ≤ 1 × 10⁻⁶ |

The board stack is 70 × 70 × 10.9 mm; the coax, mirror rod, connectors and screws extend beyond it (see the assembly drawing).

**Tolerances.** A ±0.25 mm spacer error, a ±0.15 mm patch-offset error, both together, FR4 εr 4.2–4.6 and a 0.5 mm metasurface shift all keep both ports matched across n78 and isolation at 49.7–53.5 dB. Port 1's margin is only 0.1 dB with a 0.25 mm thin spacer or εr 4.2, hence the ±0.1 mm spacer tolerance in the BOM.

**Optional reflector.** A 70 × 70 mm aluminium plate 15 mm below the feed board raises the front-to-back ratio to 17.6–30.9 dB and the gain to 8.3–9.3 dBi, but lowers isolation to 46.9 dB, port-1 margin to 0.7 dB and beam-edge cross-polarization to 13.8 dB (10 mm spacing: 41.3 dB isolation). Parts: items 12 and 13 of `bill_of_materials.csv`.

## Measurement

1. Measure the leakage floor: terminate both cables in loads, in their measurement positions, and record S21.
2. Measure the full 2-port at 50 Ω from 3.0 to 4.1 GHz (at least 201 points; the script needs both n78 edges and no gap above 20 MHz, and the 3.0–4.1 GHz span for the spacer estimate).
3. Save it as `measurement\datantenna.s2p`.
4. Run:

```cmd
py -3.11 Iteration_3_Symmetry\production\measurement\compare_measured.py
```

It rejects incomplete or malformed data, checks the pass limits (both ports ≤ −10 dB across n78, isolation ≥ 30 dB), plots the measurement against the simulated reference and the tolerance runs, and estimates how far a spacer error has shifted port 1 and how much shim would move it back. Its exit status is 1 if any check fails.
