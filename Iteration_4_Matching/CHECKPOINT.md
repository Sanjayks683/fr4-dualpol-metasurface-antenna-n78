# Iteration 4 — matching improvement (checkpoint 5 Nov 2026)

**Goal (from the review, 29 Oct):** both ports reach a ≤ −20 dB reflection dip while all of n78 (3.3–3.8 GHz)
stays matched (≤ −10 dB, also under the tolerance cases) and isolation stays ≥ 50 dB. **Met** (simulated).
Fabrication check after the external review of 31 Oct (batches i4i and i4j, below): met except a 0.72 mm (−10 %) feed
board, which a 1.5–1.75 mm trim of the port-1 stub restores (confirmed in HFSS).

The released design (Iteration_3_Symmetry, its production/ package, _sym_work/Sym_p9_final.aedt) is **not touched**.
All values are simulated (HFSS hardware model, release settings: copper, nylon hardware, second order, ΔS 0.005,
adapted at 3.3 / 3.55 / 3.8 GHz).

## Iteration 4 design (validated: results/phase7/i4_final_dx085, results/i4g, results/i4h)
| Change vs released | Released | Iteration 4 |
|---|---|---|
| Metasurface air gap (air_gap) | 4.5 mm | **4.75 mm** |
| Port 1: coax junction to slot (ms_len1) | 9.5 mm | **12.0 mm** (mirror cable moves with it) |
| Port 1: narrow section at the junction | — | **0.57 mm wide × 5.5 mm (≈ 82 Ω)**, then 6.5 mm of 50 Ω to the slot |
| Port 1: open stub (stub1_l) / pad | 6.0 mm / none | **9.5 mm** / none |
| Port 2: junction to slot (ms_len2) / stub2_l / pad2_w | 5.0 / 3.75 / 2.5 mm | **3.25 / 3.25 / 2.53 mm** |
| Patch offset (patch_dx) | −0.45 mm | **−0.85 mm** |

| Result (simulated) | Released | **Iteration 4** |
|---|---|---|
| S11 worst in n78 / dip | −11.71 / −13.7 dB | **−12.04 / −20.83 dB** |
| S22 worst in n78 / dip | −13.85 / −19.4 dB | **−15.99 / −21.42 dB** |
| −10 dB bandwidth P1 / P2 | 20.1 / 25.9 % | 19.7 / ≥ 27.5 % (port 2's upper −10 dB edge lies beyond the 4.2 GHz sweep) |
| Isolation, nominal / mesh paths | 54.0 / 53.2–55.4 dB | **53.2 / 51.4–53.2 dB** (27 mm air box, 3 converged paths; r30, 55.5 dB, stopped unconverged at 12 passes; air-box check below) |
| Isolation over the tolerance cases | 50.6–56.2 dB | **50.7–61.5 dB** (all 19 cases) |
| Worst S11 / S22 over tolerances | −10.24 / −12.45 dB | **−10.45 / −13.44 dB**, all cover n78 |
| Peak realized gain P1 / P2 | 8.10–8.61 / 7.66–8.77 dBi | 8.01–8.78 / 7.80–8.73 dBi |
| Radiation efficiency P1 / P2 | 86.2–89.6 / 87.3–90.2 % | 83.7–88.9 / 88.0–90.6 % |
| Broadside XPD / beam-local XPD | 48.2 / 19.4 dB | 44.5 / 19.9 dB |
| Front-to-back P1 / P2 | 11.1–13.3 / 9.6–10.6 dB | 11.8–13.8 / 9.3–10.4 dB |

Weakest corners: FR4 εr 4.6 (isolation 50.7 dB at 3.31 GHz) and thick spacer + εr 4.6 (S11 −10.45 dB at 3.8 GHz).
Summary script: `py -3.11 i4_summary.py --ff i4_final_dx085 --tol i4g --mesh i4h` → results/validation_i4_final_dx085.json.

## Fabrication, boundary and mesh check (batches i4i and i4j, 31 Oct, after the external review)
i4i: one change from nominal per case. i4j: the stub trim on the thin feed board, and a 50 mm air box. The
circuit-model predictions (fab_sensitivity_model.py → results/fab_model_i4i.json) were committed before solving
(i4i: dfd9472, i4j: 84f357d). Summary: `py -3.11 fab_check_summary.py` → results/fab_check_i4i.json; air box:
`py -3.11 box_echo_fit.py` → results/box_echo_fit.json.

| Case | S11 worst (model) | S11 dip | S22 worst / dip | Isolation | n78 ≤ −10 dB |
|---|---|---|---|---|---|
| Nominal (0.8 mm feed board, 27 mm air box) | −12.04 | −20.83 | −15.99 / −21.42 | 53.15 | yes |
| Feed board 0.72 mm (−10 %) | −9.96 (−9.91) | −35.42 | −16.48 / −19.87 | 55.46 | **no**, 3.300 GHz only |
| → same board, port-1 stub trimmed 9.5 → 8.0 mm (i4j) | **−11.15** (−10.78) | −22.57 | −16.46 / −19.90 | 54.73 | yes |
| Under-etch: traces +0.05 mm, slots −0.05 mm | −11.24 (−11.18) | −23.65 | −16.24 / −21.49 | 56.18 | yes |
| 0.72 mm board + under-etch | −9.31 (−9.26) | −37.24 | −16.02 / −19.87 | 52.93 | **no**, 3.300–3.340 GHz |
| → same board, port-1 stub trimmed 9.5 → 7.75 mm (i4j) | **−10.74** (−10.35) | −24.13 | −16.00 / −19.81 | 52.05 | yes |
| Feed board 0.88 mm (+10 %) | −13.24 (−13.67) | −16.69 | −15.32 / −23.20 | 49.72 | yes |
| Bare centre conductor 0.5 mm (nominal 1 mm) | −12.97 (−12.82) | −17.32 | −13.46 / −21.00 | 60.38 | yes |
| Bare centre conductor 1.5 mm | −10.84 (−10.98) | −32.29 | −14.45 / −28.53 | 50.99 | yes |
| Air box 27 mm, ΔS 0.0025 (i4h_mesh_ds0025) | −11.98 | −20.80 | −15.91 / −21.16 | 51.37 | yes |
| Air box 40 mm, ΔS 0.0025 | −12.28 | −20.07 | −15.63 / −22.15 | 57.51 | yes |
| Air box 50 mm, ΔS 0.0025 (i4j) | −12.78 | −21.48 | −16.58 / −24.38 | 56.09 | yes |
| Finer mesh, ΔS 0.0015 | failed: the next pass needed 64,722 elements, above the Student licence limit | | | | |

- The circuit model predicted the worst S11 within 0.05–0.43 dB in all six i4i cases (≤ 0.15 dB except the 0.88 mm
  board), so the slot-coupling change it leaves out is small. For the two trims it was pessimistic by 0.37–0.39 dB:
  a trim does slightly more than the model says, the safe direction for a trimming rule.
- Only the thin feed board fails, and only at the lower band edge (3.30–3.34 GHz). HFSS confirms the fix (i4j):
  the port-1 open stub trimmed from 9.5 to 8.0 mm brings the 0.72 mm board to −11.15 dB, and 7.75 mm brings
  0.72 mm + under-etch to −10.74 dB. S11 then sits flat at −11.2 / −10.8 dB over 3.30–3.40 GHz and the dip moves
  from ~3.66 to 3.76 GHz (−22.6 / −24.1 dB); S22 does not change and isolation drops by < 1 dB (54.73 / 52.05 dB).
  The margin after the trim is 0.7–1.2 dB. (The isolation cap in i4a came from a longer, near-resonant stub; a
  shorter one moves away from it.)
- Re-centring the nominal stub instead of trimming does not help (model, stub_recentre in fab_model_i4i.json): no
  length from 8.5 to 9.5 mm passes the 0.72 mm + under-etch corner (−9.41 to −9.87 dB), and below ~9.25 mm the
  nominal S11 dip misses −20 dB (9.0 mm: −19.45 dB). The 9.5 mm stub stays; trim on demand.
- The −20 dB dips are a nominal property: across these cases the S11 dip is −16.7 to −37.2 dB, the S22 dip −19.8 to
  −28.5 dB. Every case keeps S22 ≤ −13.46 dB.
- Isolation over the fabrication cases (27 mm box) is 49.7–60.4 dB; the 0.88 mm board is the one case below 50 dB
  (49.72 dB at 3.35 GHz, on the coarsest mesh of the batch, 39.7k elements).
- Air box (ΔS 0.0025; coax ends 16 / 29 / 39 mm from the boundary, λ/4 at 3.3 GHz is 22.7 mm): isolation 51.37 →
  57.51 → 56.09 dB for 27 → 40 → 50 mm. Not settled at 40 mm: from 40 to 50 mm S21 still changes by 0.0010
  (27 → 40: 0.0014; mesh-to-mesh in the 27 mm box: 0.0001–0.0005), again with a nearly constant size and a steadily
  turning phase, i.e. a radiation-boundary echo that is weaker but not gone. The 40 mm curve has a cancellation null
  (73.7 dB at 3.70 GHz); the 50 mm curve is flat (56.1–60.7 dB). A one-echo model (a box-independent S21 plus an
  echo that falls with distance and turns with the round trip; box_echo_fit.py) reproduces all three boxes within
  the mesh-to-mesh change for every echo decay and path factor tried, and puts the reflection-free isolation minimum
  at 52.2–56.7 dB (best fit 54.3 dB); three boxes cannot narrow it further. So the 27 mm box reads isolation low,
  and 57.5 dB at 40 mm was an optimistic reading.
- Matching moves less with the box: S11 worst −11.98 / −12.28 / −12.78 dB and S22 worst −15.91 / −15.63 /
  −16.58 dB (27 / 40 / 50 mm). The S11 dip is −20.80 / −20.07 / −21.48 dB: the −20 dB dip holds in every box,
  only just at 40 mm.
- Mesh: the finest mesh that fits the Student licence is the ΔS 0.0025 target (final ΔS 0.0017, 50–52k elements);
  the ΔS 0.0015 target needed 64,722. Converged isolation in the 27 mm box: 51.4–53.2 dB.
- Quote isolation as ≥ 51 dB (simulated), the lowest value in any box; a central figure is ≈ 54 dB (52–57 dB with
  the radiation-boundary uncertainty). Do not quote 57.5 dB.

Fabrication notes for the Iteration 4 package: order the feed board as 0.8 mm ± 0.05 mm (the standard ± 10 %
reaches −9.96 dB at 0.72 mm), or measure the delivered board. If S11 is above −10 dB near 3.3 GHz, shorten the
port-1 open stub from its open end in 0.25 mm steps, measuring after each (copper cannot be put back). HFSS: 1.5 mm
shorter (8.0 mm) for a 0.72 mm board, 1.75 mm (7.75 mm) with under-etch; isolation stays ≥ 52 dB.

## History (batches)
- i4a: section feed with an 11.25 mm stub: −31 dB dip but U-shaped isolation, capped at 48.9 dB by the stub resonance.
- i4b/i4c: 9.25–9.625 mm stub: flat isolation; 9.5 mm chosen (i4c_s950).
- i4d + resume: offset fine-tune (the −0.55 mm point was lost twice to the laptop sleeping with the lid closed).
- i4e: 11 tolerance cases at −0.67 mm (kept); its offset-long case (−0.82 mm, 56.3 dB) led to re-centring on −0.85 mm.
- i4g/i4h: full validation at −0.85 mm. Isolation differences of ~3 dB between neighbouring offsets are mesh scatter.
- i4i: fabrication / boundary / mesh check after the external review (section above); 7 of 8 solved.
- i4j: stub trim on the 0.72 mm board (confirmed in HFSS, < 1 dB isolation cost) and a 50 mm air box (isolation not
  settled at 40 mm; reflection-free estimate 52–57 dB); 3 of 3 solved and converged.

## Next steps
1. Done 31 Oct 10:09: i4g_h375_pa_short re-run (S11 -10.58, S22 -14.50, isolation 55.05 dB); validation 19/19 complete.
2. Done 31 Oct 18:03: batch i4i (the ΔS 0.0015 mesh cannot run under the Student licence).
3. Done 31 Oct 20:11: batch i4j (stub trim confirmed; isolation ≥ 51 dB in every air box, reflection-free 52–57 dB).
4. Optional, on request: settle the radiation boundary with a PML boundary instead of more box sizes, if it fits under
   the Student licence element cap (~62k); otherwise leave the exact isolation figure to the measurement. HFSS is not
   installed at present (the Student install was lost on 4 Nov); reinstall Ansys Electronics Desktop Student 2025 R2
   before any further run. Nothing else needs HFSS.
5. Done 5 Nov: production package, now in `../Final_Design_Iteration_4/production/` (README.md, DESIGN_REPORT.md): Gerbers for the three boards (the
   metasurface board is the released one, byte for byte), BOM (feed board 0.8 ± 0.05 mm, 4.75 mm spacers, 32.0 mm
   mirror rod, trim kit), assembly drawing, figures, measurement kit with a stub-trim hint. `verify_production.py`
   checks every Gerber and drill file against the solved project's own geometry records: 22/22 (and fails on planted
   errors). The released package stays as it is.
6. Report / deck: present Iteration 4 as the response to the review (dips below −20 dB on both ports, same robustness).
   Final-design folder (5 Nov): `../Final_Design_Iteration_4/` holds every file of the final design (HFSS project,
   results, figures, scripts, production package; collected by its `collect_final_design.py`, MANIFEST.csv).
7. Order the boards and parts, assemble, measure (production/README.md); the measurement replaces every simulated
   isolation figure.
