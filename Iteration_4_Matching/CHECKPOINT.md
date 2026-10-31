# Iteration 4 — matching improvement (checkpoint 31 Oct 2026, 18:10)

**Goal (from the review, 29 Oct):** both ports reach a ≤ −20 dB reflection dip while all of n78 (3.3–3.8 GHz)
stays matched (≤ −10 dB, also under the tolerance cases) and isolation stays ≥ 50 dB. **Met** (simulated).
Fabrication check after the external review of 31 Oct (batch i4i, below): met except a 0.72 mm (−10 %) feed board.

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
| −10 dB bandwidth P1 / P2 | 20.1 / 25.9 % | 19.7 / 27.5 % |
| Isolation, nominal / mesh paths | 54.0 / 53.2–55.4 dB | **53.2 / 51.4–53.2 dB** (3 converged paths; r30, 55.5 dB, stopped unconverged at 12 passes) |
| Isolation over the tolerance cases | 50.6–56.2 dB | **50.7–61.5 dB** (all 19 cases) |
| Worst S11 / S22 over tolerances | −10.24 / −12.45 dB | **−10.45 / −13.44 dB**, all cover n78 |
| Peak realized gain P1 / P2 | 8.10–8.61 / 7.66–8.77 dBi | 8.01–8.78 / 7.80–8.73 dBi |
| Radiation efficiency P1 / P2 | 86.2–89.6 / 87.3–90.2 % | 83.7–88.9 / 88.0–90.6 % |
| Broadside XPD / beam-local XPD | 48.2 / 19.4 dB | 44.5 / 19.9 dB |
| Front-to-back P1 / P2 | 11.1–13.3 / 9.6–10.6 dB | 11.8–13.8 / 9.3–10.4 dB |

Weakest corners: FR4 εr 4.6 (isolation 50.7 dB at 3.31 GHz) and thick spacer + εr 4.6 (S11 −10.45 dB at 3.8 GHz).
Summary script: `py -3.11 i4_summary.py --ff i4_final_dx085 --tol i4g --mesh i4h` → results/validation_i4_final_dx085.json.

## Fabrication, boundary and mesh check (batch i4i, 31 Oct, after the external review)
One change from nominal per case. The circuit-model predictions (fab_sensitivity_model.py → results/fab_model_i4i.json)
were committed before solving (dfd9472). Summary: `py -3.11 fab_check_summary.py` → results/fab_check_i4i.json.

| Case | S11 worst (model) | S11 dip | S22 worst / dip | Isolation | n78 ≤ −10 dB |
|---|---|---|---|---|---|
| Nominal (0.8 mm feed board, 27 mm air box) | −12.04 | −20.83 | −15.99 / −21.42 | 53.15 | yes |
| Feed board 0.72 mm (−10 %) | −9.96 (−9.91) | −35.42 | −16.48 / −19.87 | 55.46 | **no**, 3.300 GHz only |
| Under-etch: traces +0.05 mm, slots −0.05 mm | −11.24 (−11.18) | −23.65 | −16.24 / −21.49 | 56.18 | yes |
| 0.72 mm board + under-etch | −9.31 (−9.26) | −37.24 | −16.02 / −19.87 | 52.93 | **no**, 3.300–3.340 GHz |
| Feed board 0.88 mm (+10 %) | −13.24 (−13.67) | −16.69 | −15.32 / −23.20 | 49.72 | yes |
| Bare centre conductor 0.5 mm (nominal 1 mm) | −12.97 (−12.82) | −17.32 | −13.46 / −21.00 | 60.38 | yes |
| Bare centre conductor 1.5 mm | −10.84 (−10.98) | −32.29 | −14.45 / −28.53 | 50.99 | yes |
| Air box 40 mm, ΔS 0.0025 | −12.28 | −20.07 | −15.63 / −22.15 | **57.51** | yes |
| (27 mm box, same ΔS 0.0025 target: i4h_mesh_ds0025) | −11.98 | −20.80 | −15.91 / −21.16 | 51.37 | yes |
| Finer mesh, ΔS 0.0015 | failed: the next pass needed 64,722 elements, above the Student licence limit | | | | |

- The circuit model predicted the worst S11 within 0.05–0.43 dB in all six cases (≤ 0.15 dB except the 0.88 mm
  board), so the slot-coupling change it leaves out is small. It can be trusted for trimming decisions.
- Only the thin feed board fails, and only at the lower band edge. The model's fix is a shorter port-1 open stub:
  0.72 mm board 9.0 mm → −10.24 dB, 8.0–8.25 mm → −10.74 to −10.78 dB; with under-etch 8.0 mm → −10.19 dB,
  7.75 mm → −10.35 dB. The margin stays small (0.2–0.8 dB, weak point at 3.30–3.42 GHz). Not yet confirmed in
  HFSS, and the model does not cover isolation (a too-long stub resonance capped isolation in i4a).
- The −20 dB dips are a nominal property: across these cases the S11 dip is −16.7 to −37.2 dB, the S22 dip −19.9 to
  −28.5 dB. Every case keeps S22 ≤ −13.46 dB.
- Isolation over the fabrication cases (27 mm box) is 49.7–60.4 dB; the 0.88 mm board is the one case below 50 dB
  (49.72 dB at 3.35 GHz, on the coarsest mesh of the batch, 39.7k elements).
- Air box: 27 → 40 mm (coax ends 16 → 29 mm from the boundary; λ/4 at 3.3 GHz is 22.7 mm) moves matching by
  ≤ 0.3 dB but isolation by +6.1 dB. The change in S21 has a nearly constant size (0.00141–0.00145) and a phase
  that turns ~190° across n78, i.e. one delayed path (~1.1 ns), and is three times larger than any mesh-to-mesh
  change (0.0001–0.0005). That fits a reflection from the radiation boundary: the 27 mm box reads isolation low,
  so the quoted isolation values (and the released design's 54 dB, same box) are conservative. Also consistent
  with isolation falling as the 27 mm mesh was refined. One run; box-size convergence (e.g. 50 mm) not checked.
- Mesh: the finest mesh that fits the Student licence is the ΔS 0.0025 target (final ΔS 0.0017, 50–52k elements);
  the ΔS 0.0015 target needed 64,722. Converged isolation in the 27 mm box: 51.4–53.2 dB.
- Quote isolation conservatively as ≥ 51 dB (simulated; 57.5 dB in a 40 mm box).

Fabrication notes for the Iteration 4 package: order the feed board as 0.8 mm ± 0.05 mm (the standard ± 10 %
reaches −9.96 dB at 0.72 mm), or measure the delivered board. If S11 is above −10 dB near 3.3 GHz, shorten the
port-1 open stub in 0.25 mm steps (model: 1.0–1.5 mm shorter for a 0.72 mm board).

## History (batches)
- i4a: section feed with an 11.25 mm stub: −31 dB dip but U-shaped isolation, capped at 48.9 dB by the stub resonance.
- i4b/i4c: 9.25–9.625 mm stub: flat isolation; 9.5 mm chosen (i4c_s950).
- i4d + resume: offset fine-tune (the −0.55 mm point was lost twice to the laptop sleeping with the lid closed).
- i4e: 11 tolerance cases at −0.67 mm (kept); its offset-long case (−0.82 mm, 56.3 dB) led to re-centring on −0.85 mm.
- i4g/i4h: full validation at −0.85 mm. Isolation differences of ~3 dB between neighbouring offsets are mesh scatter.
- i4i: fabrication / boundary / mesh check after the external review (section above); 7 of 8 solved.

## Next steps
1. Done 31 Oct 10:09: i4g_h375_pa_short re-run (S11 -10.58, S22 -14.50, isolation 55.05 dB); validation 19/19 complete.
2. Done 31 Oct 18:03: batch i4i (the ΔS 0.0015 mesh cannot run under the Student licence).
3. Optional, on request: HFSS check of the stub trim on the 0.72 mm board (stub 8.0 mm; 7.75 mm with under-etch),
   which also shows isolation with the shorter stub; a 50 mm air box to see whether the 40 mm result has settled.
4. New production package for Iteration 4 in a separate folder (Gerbers, BOM, drawing): the feed board changes
   (port-1 section, stub, junction, mirror strip; port-2 line/stub/pad), the patch board (offset −0.85 mm) and the
   metasurface spacer (4.75 mm), with the fabrication notes above. The released package stays as it is.
5. Report / deck: present Iteration 4 as the response to the review (dips below −20 dB on both ports, same robustness).
