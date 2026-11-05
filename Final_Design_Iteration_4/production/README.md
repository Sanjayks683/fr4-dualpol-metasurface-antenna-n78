# Production package: FR4 dual-polarized n78 antenna, Iteration 4 (−20 dB matching)

Everything needed to build and test the Iteration 4 design. It is a 70 × 70 × 11.15 mm, three-board, aperture-coupled patch antenna with a 3 × 3 metasurface, fed by two single-ended semi-rigid coax lines, with a passive mirror cable and a printed patch offset. It is the released design with new feed lines, a 4.75 mm metasurface spacer and a −0.85 mm patch offset, made in response to the review's request for −20 dB reflection dips (`DESIGN_REPORT.md`). The released design's package (`..\..\Iteration_3_Symmetry\production`) is unchanged.

All performance values are simulated; no prototype has been measured yet.

## Files

| File | What it is |
| :--- | :--- |
| `FeedBoard_gerbers.zip`, `PatchBoard_gerbers.zip`, `MetasurfaceBoard_gerbers.zip` | Gerber X2 + Excellon, ready to upload (unzipped copies in the folders of the same name) |
| `bill_of_materials.csv` | Parts list: boards, coax, the 32.0 mm copper rod, 4.0 and 4.75 mm spacers |
| `assembly_drawing.png` / `.pdf` | Side section, top view and step-by-step assembly |
| `figures\` | Geometry, separate S11/S22 and S12 plots, tolerances, gain and efficiency, radiation patterns |
| `measurement\` | Comparison script, simulated reference and 25 tolerance runs (see "Measurement") |
| `DESIGN_REPORT.md` | What changed and why, results, tolerances, fabrication check, accuracy of the isolation |
| `i4_design.py`, `make_production_package.py`, `verify_production.py`, `make_assembly_drawing.py`, `make_figures.py` | Scripts that regenerate and check everything above from the solved HFSS project |

## Ordering

Order 5 of each board: FR4, 2 layers, 1 oz copper, no solder mask over copper (the mask layers are fully open), HASL or ENIG finish. Then add the parts in `bill_of_materials.csv`. All hardware must be nylon: metal standoffs or screws degrade gain and the beam.

- **Feed board thickness.** Ask for **0.8 mm ± 0.05 mm**. The standard ±10 % allows 0.72 mm, where port 1 reaches −9.96 dB at 3.3 GHz (simulated), just outside n78. If the fab cannot promise it, measure the delivered boards and see "If port 1 misses n78".
- **Narrow trace.** Port 1 starts with a 0.57 mm wide trace, well inside standard rules, but keep the fab's etch compensation on.
- **Metasurface board.** It is identical to the released one, so released boards can be used.

**Verification.** `verify_production.py` reads every Gerber and drill file back and checks it against the solved HFSS project itself (`..\hfss\Sym_i4_final_dx085.aedt`), not against the generator. Current result: **22/22 pass**:
- **Feed board, bottom copper.** It equals the model's feed copper plus the coax ground strips and via pads at all ~2 million probe points, with the same exact area. The read-back dimensions are the 0.57 × 5.5 mm port-1 section, the 9.5 mm port-1 stub, and the 3.25 mm port-2 stub with its 2.53 mm launch pad.
- **Feed board, vias and top copper.** The 18 plated vias sit at the model's via positions, to 1 µm. The ground plane and slots match the model and are identical to the released feed board.
- **Patch board.** The patch equals the model's (offset −0.85 mm).
- **Metasurface board.** The nine cells equal the model's, and all files are byte-identical to the released board.
- **Bill of materials.** The spacer lengths and the rod length match the solved stack.

The verifier was also tested by planting errors (a 0.03 mm wider section, the old 6.0 mm stub, one via 10 µm off, the released −0.45 mm patch offset); each one fails it.

## Assembly

Follow `assembly_drawing.pdf`:
1. Measure the feed board thickness (0.80 ± 0.05 mm).
2. Solder the two coax cables. Each shield lies on its ground strip and ends 1 mm short of the trace; the centre conductor bends up onto the trace start.
3. Solder the mirror cable: a 2.2 mm copper rod, 32.0 mm long, on the strip marked "MIRROR CABLE", starting 13.0 mm from the board centre and overhanging the edge by 10 mm.
4. Stack the boards with the chamfers aligned, with the copper of the patch and metasurface boards facing down.
5. Check both gaps with calipers: 4.00 ± 0.1 mm (ground–patch) and 4.75 ± 0.1 mm (patch–metasurface). A 4.75 mm spacer can be a 4.5 mm spacer plus a 0.25 mm nylon or PTFE washer.

The patch's 0.85 mm offset is in the artwork and needs no adjustment. The boards are marked "ITERATION 4" in the silkscreen so they cannot be mixed up with released boards.

## Simulated performance

Hardware model (35 µm rough copper, nylon standoffs, coax feed), HFSS second-order elements, mesh adapted at 3.3, 3.55 and 3.8 GHz until ΔS ≤ 0.005 on two consecutive passes (43,780 tetrahedra). Every value comes from `..\results\validation_i4_final_dx085.json`; details in `DESIGN_REPORT.md`.

| Quantity (3.3–3.8 GHz) | Value |
| :--- | :--- |
| Reflection dip, port 1 / port 2 | **−20.83 dB at 3.70 GHz / −21.42 dB at 3.38 GHz** |
| Worst S11 / S22 in n78 | −12.04 / −15.99 dB |
| −10 dB band, port 1 / port 2 | 3.205–3.905 GHz (19.7%) / 3.185 GHz to beyond the 4.2 GHz sweep (≥ 27.5%) |
| Port isolation | **≥ 51 dB** (53.2 dB nominal; 51.4–53.2 dB over mesh paths; air-box study 52–57 dB) |
| Peak realized gain, port 1 / port 2 | 8.01–8.78 / 7.80–8.73 dBi |
| Radiation efficiency, port 1 / port 2 | 83.7–88.9% / 88.0–90.6% |
| Cross-polarization | ≥ 44.5 dB at broadside; ≥ 19.9 dB inside the 3 dB beam |
| Front-to-back ratio | 11.8–13.8 dB (port 1), 9.3–10.4 dB (port 2) |
| Half-power beamwidth, E / H plane | 50–56° / 68–72° |
| Envelope correlation (from S-parameters) | ≤ 4 × 10⁻⁷ |

**Tolerances.** The 19 cases are listed in `DESIGN_REPORT.md`, Section 5: ±0.25 mm on either air spacer, FR4 εr 4.2–4.6, ±0.15 mm patch offset, a 0.5 mm metasurface shift, round conductors, a misplaced mirror rod and stacked combinations. All of them keep both ports matched across n78 (worst S11 −10.45 dB, worst S22 −13.44 dB) and isolation at 50.7–61.5 dB. The −20 dB dips need the nominal assembly: each port keeps its dip at −20 dB or below in 14 of the 19 cases.

## If port 1 misses n78

A thin feed board (or a thin board with under-etched traces) raises S11 at the lower band edge. The fix, confirmed in HFSS (`..\results\i4j`), is a shorter port-1 open stub, the end of the port-1 trace beyond slot 1 at x = +9.5 mm. Copper cannot be put back, so trim in small steps:

1. Measure the board thickness and both spacer gaps first; shim a spacer that is out of tolerance before touching the stub.
2. Run the measurement script. Its port-1 hint says whether a trim can help: only if S11 fails in the lower part of n78. A shorter stub raises the frequency of the S11 dip, so a failure at the upper edge must not be trimmed.
3. Cut the stub end square with a scalpel, 0.25 mm at a time, and re-measure after each cut.

| Board (simulated) | Stub | Worst S11 in n78 | Isolation |
| :--- | :---: | :---: | :---: |
| 0.72 mm | 9.5 mm (as built) | −9.96 dB | 55.46 dB |
| 0.72 mm | 8.0 mm (1.5 mm trimmed) | −11.15 dB | 54.73 dB |
| 0.72 mm + under-etch | 9.5 mm (as built) | −9.31 dB | 52.93 dB |
| 0.72 mm + under-etch | 7.75 mm (1.75 mm trimmed) | −10.74 dB | 52.05 dB |

## Measurement

**Cables matter at this isolation level.** The simulation ends each coax 10 mm past the board edge, but a real cable continues to the VNA. Current on the outside of its shield radiates and couples to the other cable, and at −51 to −54 dB that path can be stronger than the antenna's own coupling. So:
- lead each cable straight away from its board edge (port 1 along −x, port 2 along +y), then away behind the antenna, and never run the two cables side by side near it;
- wrap the first 10–15 cm of each cable in RF absorber (foam sheet or tube); ferrite sleeves help little at 3.5 GHz;
- keep metal (clamps, the VNA, the bench) at least 30 cm away, or put absorber under and around the antenna;
- repeat the S21 measurement with the cables moved: if it changes by more than a few dB, the cables, not the antenna, are setting the result.

Then:
1. **Leakage floor.** Terminate both cables in loads, in their measurement positions, and record S21. It must be ≤ −65 dB; use an IF bandwidth of 1 kHz or less and averaging if needed.
2. **Full 2-port.** Measure at 50 Ω from 3.0 to 4.1 GHz with at least 201 points. The script needs both n78 edges, no gap above 20 MHz, and the 3.0–4.1 GHz span for the spacer hint.
3. **Save** the file as `measurement\data\antenna.s2p`.
4. **Run:**

```cmd
py -3.11 Final_Design_Iteration_4\production\measurement\compare_measured.py
```

**What the script does:**
- It rejects incomplete or malformed data.
- It checks the pass limits: both ports ≤ −10 dB across n78, isolation ≥ 30 dB.
- It plots the measurement against the simulated reference and the spread of the 25 tolerance runs.
- It estimates any spacer error from port 1's frequency shift, and says whether a port-1 stub trim can help.
- Its exit status is 1 if any check fails.
