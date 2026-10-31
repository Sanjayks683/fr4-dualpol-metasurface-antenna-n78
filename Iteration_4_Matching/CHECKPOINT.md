# Iteration 4 — matching improvement (checkpoint 31 Oct 2026, 09:50)

**Goal (from the review, 29 Oct):** both ports reach a ≤ −20 dB reflection dip while all of n78 (3.3–3.8 GHz)
stays matched (≤ −10 dB, also under the tolerance cases) and isolation stays ≥ 50 dB. **Met** (simulated).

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
| Isolation, nominal / mesh paths | 54.0 / 53.2–55.4 dB | **53.2 / 51.4–55.5 dB** |
| Isolation over the tolerance cases | 50.6–56.2 dB | **50.7–61.5 dB** (all 19 cases) |
| Worst S11 / S22 over tolerances | −10.24 / −12.45 dB | **−10.45 / −13.44 dB**, all cover n78 |
| Peak realized gain P1 / P2 | 8.10–8.61 / 7.66–8.77 dBi | 8.01–8.78 / 7.80–8.73 dBi |
| Radiation efficiency P1 / P2 | 86.2–89.6 / 87.3–90.2 % | 83.7–88.9 / 88.0–90.6 % |
| Broadside XPD / beam-local XPD | 48.2 / 19.4 dB | 44.5 / 19.9 dB |
| Front-to-back P1 / P2 | 11.1–13.3 / 9.6–10.6 dB | 11.8–13.8 / 9.3–10.4 dB |

Weakest corners: FR4 εr 4.6 (isolation 50.7 dB at 3.31 GHz) and thick spacer + εr 4.6 (S11 −10.45 dB at 3.8 GHz).
Summary script: `py -3.11 i4_summary.py --ff i4_final_dx085 --tol i4g --mesh i4h` → results/validation_i4_final_dx085.json.

## History (batches)
- i4a: section feed with an 11.25 mm stub: −31 dB dip but U-shaped isolation, capped at 48.9 dB by the stub resonance.
- i4b/i4c: 9.25–9.625 mm stub: flat isolation; 9.5 mm chosen (i4c_s950).
- i4d + resume: offset fine-tune (the −0.55 mm point was lost twice to the laptop sleeping with the lid closed).
- i4e: 11 tolerance cases at −0.67 mm (kept); its offset-long case (−0.82 mm, 56.3 dB) led to re-centring on −0.85 mm.
- i4g/i4h: full validation at −0.85 mm. Isolation differences of ~3 dB between neighbouring offsets are mesh scatter.

## Next steps
1. Done 31 Oct 10:09: i4g_h375_pa_short re-run (S11 -10.58, S22 -14.50, isolation 55.05 dB); validation 19/19 complete.
2. New production package for Iteration 4 in a separate folder (Gerbers, BOM, drawing): the feed board changes
   (port-1 section, stub, junction, mirror strip; port-2 line/stub/pad), the patch board (offset −0.85 mm) and the
   metasurface spacer (4.75 mm). The released package stays as it is.
3. Report / deck: present Iteration 4 as the response to the review (dips below −20 dB on both ports, same robustness).
