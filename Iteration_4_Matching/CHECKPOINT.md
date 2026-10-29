# Iteration 4 — matching improvement (checkpoint 29 Oct 2026, 14:30)

**Goal (from the review, 29 Oct):** both ports reach a ≤ −20 dB reflection dip while all of n78 (3.3–3.8 GHz)
stays matched (≤ −10 dB, also under the tolerance cases) and isolation stays ≥ 50 dB. Chosen target: "−20 dB dips"
(not −20 dB band-wide, which port 1 cannot reach).

The released design (Iteration_3_Symmetry, its production/ package, _sym_work/Sym_p9_final.aedt) is **not touched**.

## Findings so far (circuit model on the released HFSS result; HFSS has NOT confirmed them yet)
Scripts in this folder, outputs in results/. Method: the coax-launch model (Iteration_1_FR4/coax_feed) is inverted
on p9_final to get each port's slot-plane impedance, then feeds are re-terminated and scored; robustness uses the
dZs of the released tolerance runs (g3/g4/g5).

| | Released | Best found (MS gap 4.75 mm) |
|---|---|---|
| Port 2 (S22) | worst −13.85, dip −19.4, tolerances −12.45 | **L2 3.25, stub2 3.375, pad2 2.78 mm**: dip −21.9, worst −16.3, tolerances −13.8 |
| Port 1 (S11), present feed | worst −11.71, dip −13.7, tolerances −10.24 | a −20 dB dip fails tolerances (−9.1 to −9.5 dB): **rejected** |
| Port 1 with a 90 Ω section | — | **section 0.42 mm wide × 7.0 mm at the junction, then 6.0 mm of 50 Ω (ms_len1 13.0), stub1 11.0, no pad**: dip −22.5, worst −12.4, tolerances −10.75 |

- Band-wide −20 dB is not reachable for port 1 (antenna Q 6.2; Bode–Fano limit 21.9 % at −20 dB; practical feeds
  reach about −12 to −14 dB band-wide). Port 2 (Q 3.5) is easy.
- Caveats: the 10–11 mm stubs and the narrow section are outside the launch model's fitted range; port-1 changes
  shift the line/stub asymmetry, so the patch offset (patch_dx, now −0.45 mm) must be re-tuned for isolation.
- Microstrip widths on 0.8 mm FR4: 80 Ω ≈ 0.57 mm, 90 Ω ≈ 0.42 mm (Hammerstad–Jensen, 35 µm copper).

## Next steps (Phase A: ~8 HFSS runs, ~20–25 min each, HFSS must be closed)
1. `Build_I4.py`: copy of Iteration_3_Symmetry/Build_Symmetry.py plus an optional port-1 section
   (variables sec1_w, sec1_l; the section starts at the coax junction x = −ms_len1; launch pad unchanged).
2. `run_batch_i4.py`: copy of Iteration_3_Symmetry/run_batch.py that writes to Iteration_4_Matching/results and
   names projects Sym_i4_* in _sym_work.
3. `batch_i4a.py` (settings exactly as batch_g3 BASE + candidate_design.py):
   - i4_p2_g45: port-2 retune only, gap 4.5 (checks port 2 and that isolation is unchanged)
   - i4_p2_g475: port-2 retune, gap 4.75
   - i4_s90a_dx045 / _dx025 / _dx065: gap 4.75 + port-2 retune + the 90 Ω section feed above, patch_dx −0.45 / −0.25 / −0.65
   - i4_s80_dx045: 80 Ω section 0.57 × 9.0 mm, ms_len1 14.5, stub1 10.0, pad1 2.5
   - i4_s90b_dx045: 90 Ω section 0.42 × 6.0 mm, ms_len1 12.5, stub1 10.75, no pad
   - i4_s90a_s1075_dx045: s90a with stub1 10.75 (dip-depth sensitivity)
4. Re-invert the HFSS results, refine (Phase A2), then Phase B validation of the chosen design (19 tolerance cases,
   far fields, mesh check); only then a new production package, report and deck updates.
