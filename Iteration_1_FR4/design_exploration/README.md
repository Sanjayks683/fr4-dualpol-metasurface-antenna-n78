# Iteration 1 (FR4) Design Exploration

`exploration_runs.csv` lists every HFSS run made while redesigning Iteration 1 on FR4, one row per run. Each batch was solved in one AEDT session on a scratch copy of `Project_FR4.aedt`.

- **Coverage** is the share of 3.30–3.80 GHz points with S ≤ −10 dB.
- **Worst** is the highest |S11| or |S22| inside n78.
- **Isolation** is the minimum −S21 inside n78.
- **`changes_vs_batch_base`** lists the overrides on top of that batch's base values. The base values changed between stages, so read rows within their stage.

| Stage | Batches | Base geometry | What it established |
| :--- | :--- | :--- | :--- |
| A | b1–b3 | T-slot layout, straight slots, slot 1 at y = −9 mm, air-spaced patch | T-slot symmetry gives 36–44 dB isolation from the first run. Port 2 matches n78 once the patch and metasurface are scaled down (b2). Port 1 stays under-coupled (R ≈ 25–35 Ω). |
| B | b4–b11 | Slot 1 moved to y = −6 mm with H-arms, slot 2 at y = +9 mm | H-arms fix port-1 coupling (b4). Resistance-peak tracking at the port plane guided the stub, slot and patch tuning that gave both ports a second in-band resonance (b8–b10). The peak labels used here (port 2 "patch ≈ 3.37 GHz plus slot ≈ 4.05 GHz") were later superseded by the slot-plane equivalent circuit (`..\circuit_model\`): each port has a patch parallel resonance plus a stub-controlled series resonance. A near-straight 17.75–18 mm slot 1 with a 5 mm stub gives both ports 100% n78 coverage (b10), confirmed at full convergence (b11). |
| C | b12–b19 | Square 9 mm metasurface cells, 1.2 mm gaps | b12–b15: finer-mesh checks. b13: ±0.25 mm sensitivity (slot 2 shortened to 21.5 mm from it). b16–b17: port-1 margin study (slot 1 shortened to 17.25 mm, worst S11 −11.08 dB). b18: tolerance study (±0.25 mm and FR4 εr 4.2 / 4.6; the εr runs re-solve on the converged mesh). b19: finer-mesh check (45,915 tets, worst-case values within 0.5 dB). |
| D | r1–r4 | As C, with separate x / y metasurface cell sizes | Narrower cell gaps are the effective lever. A 0.5 mm gap with 9.5 mm port-2 cells (r4) improves the worst match to −12.17 / −15.23 dB and isolation to 42.8 dB. Rectangular cells alone did not add a third resonance (r1), and moving port 1's two resonances closer made it worse (r3). |
| E | r5–r6 | Design before the re-tune (stub 1 = 5.0 mm) | r5: finer-mesh check (46,065 tets, S11 within 0.16 dB). r6: tolerance study (±0.25 mm spacers, ±0.1 mm cell gap, FR4 εr 4.2 / 4.6); every case keeps 100% n78 coverage on both ports. |
| F | t1–t2 | Hardware model (SMA, copper, nylon standoffs) | Port-1 re-tune: 13 runs comparing stub, slot and patch changes at the nominal spacer and at 3.75 / 4.25 mm. Stub 1 = 4.5 mm adopted: port 1 −11.55 dB worst case under ±0.25 mm spacer error (−10.45 dB before). These runs are on the hardware model, unlike every other row. |
| G | r7–r8 | Edge-fed design (stub 1 = 4.5 mm) | r7: the r6 tolerance cases repeated; every case keeps 100% n78 coverage. r8: finer-mesh check (46,238 tets, S11 within 0.22 dB). |
| H | c1–c2 | One-dimension perturbations | Equivalent-circuit validation (`..\circuit_model\`): c1 around the stub-5.0 design, c2 around the edge-fed design (stub 4.5 mm). |
| I | u1–u4 | Coax feed, hardware model | Semi-rigid coax under the feed board to a short microstrip (`..\coax_feed\`). u1: launch pads at 4 / 5 mm junctions; u2–u3: port-1 junction at 10 mm, guided by a fitted launch model; u4: the robust optimum (9.5 mm, stub 1 = 5.5 mm, no port-1 pad) at 3.75 / 4.00 / 4.25 mm spacers. These runs are on the hardware model. |
| J | r9–r10 | Final design (coax feed) | r9: the r7 tolerance cases repeated on the coax-fed design model; every case keeps 100% n78 coverage (tightest: port 1 −10.60 dB at εr 4.2). r10: finer-mesh check (41,070 tets, S11 within 0.06 dB). |

Exploration runs (b1–b10) used Max ΔS ≤ 0.03 with up to 12 adaptive passes to keep each run near one minute. b11 onward used the final convergence settings (ΔS ≤ 0.02 or ≤ 0.01) or tighter; r1–r10, t1–t2, c1–c2 and u1–u4 all target ΔS ≤ 0.01. Values from the looser runs can differ from converged values by a few tenths of a dB. 228 runs in total.

`milestone_*.s2p` hold the S-parameters of intermediate designs: the stage-C design before the metasurface improvement (`milestone_before_metasurface_tuning.s2p`), the design before the hardware re-tune (`milestone_before_hardware_retune.s2p`) and the edge-fed design after it (`milestone_edge_feed.s2p`). The milestones are design-model solves; up to milestone 7 the ports sit at the board edges, while the final design is fed through its coax. `plot_design_evolution.py` overlays them with the Rogers original, the direct FR4 port and the final design (`design_evolution.png`).
