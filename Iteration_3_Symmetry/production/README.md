# Production package: FR4 dual-polarized n78 antenna (final design)

Everything needed to build and test the final design: a 70 × 70 × 10.9 mm, three-board, aperture-coupled patch antenna with a 3 × 3 metasurface, fed by two single-ended semi-rigid coax lines, with a **passive mirror cable** and a **0.45 mm patch offset** that balance the feed asymmetry, and a 6.0 mm port-1 stub.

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

**Verification:** `verify_production.py` reads the Gerber and drill files back and checks each board against the main board set, which passes the full 94-check verifier (`..\..\Fabrication\verify_and_preview.py`). Current result: **18/18 pass**:
- the feed board is the main feed board plus the mirror-cable strip and 6 vias (the exact mirror image of port 1's coax strip) and port 1's open stub lengthened from 5.5 to 6.0 mm;
- the patch is shifted −0.45 mm in x, with outline and holes unchanged;
- the metasurface board is identical.

**Optional control board** (`controls\FeedBoard_Control_gerbers.zip`, from `make_control_board.py`, 7/7 checks in `verify_control_board.py`): the main feed board with the released 6.0 mm stub and no mirror strip. Order it only for the matched hardware test of what the mirror cable and patch offset do (`DESIGN_REPORT.md`, Section 7); it is not part of the antenna.

## Assembly

Follow `assembly_drawing.pdf`:
1. Solder the two coax cables.
2. Solder the mirror cable: a 2.2 mm copper rod, 34.5 mm long, on the strip marked "MIRROR CABLE".
3. Stack the boards with the chamfers aligned.
4. Check both gaps with calipers: 4.0 ± 0.1 mm (ground–patch) and 4.5 ± 0.1 mm (patch–metasurface).

The patch's 0.45 mm offset is in the artwork; it needs no adjustment.

## Simulated performance

Full tables, tolerances, the ablation and the reflector trade-offs are in `DESIGN_REPORT.md`; every value comes from `..\results\release_validation.json`. Hardware model (35 µm rough copper, nylon standoffs, coax feed), HFSS second-order elements, mesh adapted at 3.3, 3.55 and 3.8 GHz until ΔS ≤ 0.005 on two consecutive passes (43,388 tetrahedra, ΔS 0.0021).

> **Revision, 18 October 2026.** The previous values in this file came from runs whose multi-frequency mesh setting HFSS had silently saved as 2–20 GHz broadband (found by an independent review). All runs were repeated with the setting corrected and verified in each saved project; the old isolation of 36.5 dB was an artefact of that error. The corrected runs then led to a 0.5 mm longer port-1 stub, which keeps port 1 inside n78 with a thin spacer and low-permittivity FR4 together (`DESIGN_REPORT.md`, Section 6).

| Quantity (3.3–3.8 GHz) | Value |
| :--- | :--- |
| −10 dB band, port 1 / port 2 | 3.21–3.92 GHz (20.1%) / 3.21–4.16 GHz (25.9%) |
| Worst S11 / S22 in n78 | −11.71 / −13.85 dB |
| Port isolation | **54.0 dB** worst in band (53.2–55.4 dB across mesh settings on this geometry); 50.6–56.2 dB over all tolerance cases and the as-built conductor model |
| Peak realized gain, port 1 / port 2 | 8.10–8.61 / 7.66–8.77 dBi |
| Radiation efficiency, port 1 / port 2 | 86.2–89.6% / 87.3–90.2% |
| Cross-polarization | ≥ 48.2 dB at broadside; ≥ 19.4 dB inside the 3 dB beam |
| Front-to-back ratio | 11.1–13.3 dB (port 1), 9.6–10.6 dB (port 2) |
| Half-power beamwidth, E / H plane | 52–56° / 68–72° |
| Envelope correlation (from S-parameters) | ≤ 5 × 10⁻⁷ |

The board stack is 70 × 70 × 10.9 mm; the coax, mirror rod, connectors and screws extend beyond it (see the assembly drawing).

**Tolerances.** ±0.25 mm errors in either air spacer, a ±0.15 mm patch-offset error, FR4 εr 4.2–4.6, several errors together, a 0.5 mm metasurface shift, the as-built round conductors and a misplaced mirror rod (1 mm along, 0.3 mm sideways) all keep both ports matched across n78 and isolation at 50.6–56.2 dB (19 cases). Port 1 keeps ≥ 0.68 dB of margin with one or two errors and 0.24 dB with three at their limits at once, hence ±0.1 mm on both spacers.

**Optional reflector.** A 70 × 70 mm aluminium plate 15 mm below the feed board raises the front-to-back ratio to 17.8–30.7 dB and the gain to 8.3–9.3 dBi, but lowers isolation to 48.1 dB, port-1 margin to 1.2 dB and beam-edge cross-polarization to 13.5 dB (10 mm spacing: 42.7 dB isolation). Parts: items 12 and 13 of `bill_of_materials.csv`.

## Measurement

**Cables matter at this isolation level.** The simulation ends each coax 10 mm past the board edge; a real cable continues to the VNA, and current on the outside of its shield radiates and couples to the other cable. At −54 dB that path can be stronger than the antenna's own coupling, so:
- lead each cable straight away from its board edge (port 1 along −x, port 2 along +y), then away behind the antenna; never run the two cables side by side near it;
- wrap the first 10–15 cm of each cable in RF absorber (foam sheet or tube); ferrite sleeves help little at 3.5 GHz, most ferrite grades lose their effect above about 1 GHz;
- keep metal (clamps, the VNA, the bench) at least 30 cm away, or put absorber under and around the antenna;
- repeat the S21 measurement with the cables moved or the absorber removed: if it changes by more than a few dB, the cables, not the antenna, are setting the result.

1. Measure the leakage floor: terminate both cables in loads, in their measurement positions, and record S21. It must be at least 10 dB below the expected coupling, so ≤ −65 dB; use an IF bandwidth of 1 kHz or less and averaging if needed.
2. Measure the full 2-port at 50 Ω from 3.0 to 4.1 GHz (at least 201 points; the script needs both n78 edges and no gap above 20 MHz, and the 3.0–4.1 GHz span for the spacer estimate).
3. Save it as `measurement\data\antenna.s2p`.
4. Run:

```cmd
py -3.11 Iteration_3_Symmetry\production\measurement\compare_measured.py
```

It rejects incomplete or malformed data, checks the pass limits (both ports ≤ −10 dB across n78, isolation ≥ 30 dB), plots the measurement against the simulated reference and the tolerance runs, and estimates how far a spacer error has shifted port 1 and how much shim would move it back. Its exit status is 1 if any check fails.
