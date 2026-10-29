# Iteration 4 — matching improvement (checkpoint 29 Oct 2026, 23:20)

**Goal (from the review, 29 Oct):** both ports reach a ≤ −20 dB reflection dip while all of n78 (3.3–3.8 GHz)
stays matched (≤ −10 dB, also under the tolerance cases) and isolation stays ≥ 50 dB.

The released design (Iteration_3_Symmetry, its production/ package, _sym_work/Sym_p9_final.aedt) is **not touched**.
All values are simulated (HFSS hardware model, release settings of batch_g3: copper, nylon hardware, second order,
ΔS 0.005, adapted at 3.3 / 3.55 / 3.8 GHz).

## Current candidate: `i4c_s950` (results/i4c)
| Change vs released | Released | Iteration 4 |
|---|---|---|
| Metasurface air gap (air_gap) | 4.5 mm | **4.75 mm** |
| Port 1: coax junction to slot (ms_len1) | 9.5 mm | **12.0 mm** (mirror cable moves with it) |
| Port 1: narrow section at the junction | — | **0.57 mm wide × 5.5 mm (≈ 82 Ω)**, then 6.5 mm of 50 Ω to the slot |
| Port 1: open stub (stub1_l) / pad | 6.0 mm / none | **9.5 mm** / none |
| Port 2: junction to slot (ms_len2) / stub2_l / pad2_w | 5.0 / 3.75 / 2.5 mm | **3.25 / 3.25 / 2.53 mm** |
| Patch offset (patch_dx) | −0.45 mm | **−0.61 mm** |

| Result | Released | **i4c_s950** |
|---|---|---|
| S11 worst in n78 / dip | −11.71 / −13.7 dB | **−12.01 / −21.07 dB** (3.70 GHz) |
| S22 worst in n78 / dip | −13.85 / −19.4 dB | **−15.97 / −21.63 dB** (3.38 GHz) |
| −10 dB band P1 / P2 | 3.205–3.92 / 3.205–4.16 GHz | 3.21–3.905 (19.5 %) / 3.185–4.20 GHz (27.5 %) |
| Isolation, worst in n78 | 54.0 dB | **51.0 dB** (3.3 GHz; 51.8 / 54.0 / 57.8 / 61.9 / 57.9 dB at 3.4–3.8 GHz) |
| S11 worst over tolerances (circuit-model estimate) | −10.24 dB | −10.58 dB |

Figure: figures/i4_vs_released.png.

## What was learned (batches i4a, i4b, i4c)
- A −20 dB S11 dip is not robust with the old port-1 feed (fails n78 under tolerances); a narrow high-impedance
  section at the coax junction adds the missing tuning element.
- A long port-1 stub (11.25 mm, near λg/4) gives a −31 dB dip but makes the isolation U-shaped: no patch offset
  gets above 48.9 dB (i4a, offset fit). A shorter stub (9.25–9.625 mm) keeps the isolation flat (51–54 dB).
- Port 2 and the metasurface gap change are clean: isolation 54.8 dB with only those (i4_p2_g475).
- The circuit model inverted on each HFSS run (phaseA2_rescreen.py) predicts local feed changes well; the uncalibrated
  model was too optimistic about dip depth for the section feeds.

## Next steps
1. Optional: offset fine-tune for this geometry (patch_dx about −0.55 and −0.67 mm, 2 runs) to lift the low-edge
   isolation toward 52–54 dB (the 9.25 mm stub reached 53–54 dB near −0.55 to −0.61 mm).
2. Phase B validation of the chosen design (~14 h): far fields (gain, efficiency, XPD, patterns, F/B), the 19
   tolerance / as-built cases of the release set, and the mesh-path study.
3. Only after validation: a new production package (Gerbers, BOM, drawing) in a separate folder, then the report and
   deck updates.
