# Completion review — 19 October 2026

Reviewed release: commit `8466d23`, with the small reproducibility fixes below applied during this review. The released design is `candidate_design.py`: passive mirror conductor, printed patch offset −0.45 mm, port-1 stub 6.0 mm. The canonical prototype package is `../production/`.

**Verdict: the design, simulation exports and fabrication package are ready for a prototype build. The entire experimental project is not complete; physical validation remains, in addition to documentation. No new blocking geometry, solver-setup or export inconsistency was found in the checked release.** This review reads saved solver projects and exports; it does not run a new electromagnetic solve or constitute board-house DFM approval.

## Checks completed

- Independently checked nominal, both reflector variants and all 19 tolerance/as-built cases: 22 cases in total. Every saved project specifies second-order elements and MultiFrequency adaptation at 3.3, 3.55 and 3.8 GHz. The corresponding solution records contain those same adaptive frequencies. Every case reached two consecutive converged passes, and every released convergence export specifies the 6.0 mm stub.
- Recomputed S-parameters from the raw Touchstone files. All headline values agree with `../results/release_validation.json` within its rounding. The checked networks are finite, reciprocal to numerical precision and passive (largest singular value over the exported sweeps: 0.8241 or less).
- Nominal worst S11/S22 in n78: **−11.713/−13.854 dB**; minimum isolation: **53.963 dB**. All 19 tolerance cases cover n78 on both ports. Worst tolerance S11: **−10.240 dB**. Gain and efficiency recomputed from the nominal field/power exports agree with the released figures: peak realized gain **7.66–8.77 dBi**, radiation efficiency **86.2–90.2%** across both ports and exported frequencies.
- Checked gain/power identities and the 3.5 GHz full-sphere power integral. Radiation-efficiency and gain/mismatch identities agree to numerical precision; sphere-integrated total efficiency differs from the power report by at most 0.85 percentage point on the exported angular grid. The network/discrete-field accepted-power difference is below 0.0034 W for 1 W excitation.
- Recomputed principal-cut local cross-polar discrimination inside the co-polar 3 dB beam at 3.3/3.5/3.8 GHz: minimum **19.42 dB**. The much larger broadside XPD is not a whole-beam figure.
- Existing geometric verifiers pass without rewriting production images or Gerbers: **94/94** baseline, **18/18** final package, **11/11** older A/B control boards. The A/B generator also completes an in-memory geometry dry run.
- All three final Gerber ZIPs pass CRC checks and exactly match the loose files. Final measurement references match `p9_final` byte for byte; all 19 copied tolerance references match their documented raw sources.
- Measurement-function probes reject a single midband point, a sparse two-point sweep, non-50-ohm data, non-finite numbers, repeated frequencies and malformed records. A complete dense synthetic sweep is accepted. These are isolated code probes, not antenna measurements; no synthetic measurements were put in the measurement data directory.
- The local deck's 12 listed slide files are present. The paper remains the earlier-design draft with 12 TODO markers; revising it around this design and measured results is documentation work still to do.

Evidence: `release_checks.json`, `geometry_checks.json`, and the three geometry-check logs in this folder. Re-run with `check_release.py` (Python + NumPy) and `verify_geometry_readonly.py` (the project's scientific Python environment).

## Reproducibility bugs fixed

Changing `candidate_design.py` from a 5.5 to a 6.0 mm stub unintentionally changed three older control tools:

1. `../batch_g3.py` would rerun `g3_cur_h375_eps42` with 6.0 mm, although its saved pre-retune result used 5.5 mm. The control now explicitly pins 5.5 mm. Its other four variants remain at 6.0 mm.
2. `../fabrication/generate_ab_boards.py` inherited 6.0 mm and failed its assertion against the 5.5 mm baseline generator. Its historical control value is now pinned.
3. `../fabrication/verify_ab_boards.py` used 6.0 mm when checking the old boards' stub clearance. It now checks the intended 5.5 mm control value.

The corrections were verified by evaluating the variant overrides, dry-running the A/B generator and rerunning its geometry checks. No released design dimensions, saved simulation results or fabrication assets were changed. The A/B README now explicitly distinguishes the 5.5 mm controls from the 6.0 mm production board.

## Work beyond documentation that remains

1. **Fabricate, assemble and inspect prototypes.** Confirm the board-house stack-up and manufacturability, measure both assembled air gaps, and keep them near the specified ±0.1 mm. The triple-error case at ±0.25 mm has only **0.24 dB** of port-1 matching margin; this is a passing simulated corner, not a generous manufacturing allowance.
2. **Measure the complete two-port network and radiation performance.** The final `production/measurement/data/` directory contains no measured files. Record VNA calibration, leakage floor and cable-route repeats; measure realized gain and co/cross-polar patterns as well as S-parameters. Efficiency needs its own appropriate measurement or calibrated gain/directivity determination if an experimental efficiency claim is made.
3. **Perform the controlled A/B experiment for the added features.** The old four-way ablation uses 5.5 mm stubs; use matched controls rather than mixing them with the 6.0 mm final board. A bare extra ground strip is itself a geometry change: compare with the pure baseline feed board too, rather than assuming the unused strip is electromagnetically invisible. Include reassembly repeats so that feature benefits can be distinguished from assembly and cable effects.
4. **Validate the high-isolation claim at the required accuracy.** Converged global ΔS is not an error bound on a −54 dB S21. The 50.6–56.2 dB range over changed geometries is a sensitivity study, not a numerical confidence interval. The two nominal exports agree within 0.027 dB but use the same refinement recipe and final element count; that is repeatability, not an independent mesh-convergence proof. A fixed-geometry mesh/sweep accuracy study and/or suitably controlled hardware measurement is needed to substantiate a precise high-isolation claim.

The measurement script's default **30 dB isolation** check is a basic functional acceptance threshold; passing it does **not** substantiate the new **50–54 dB** claim. Its optional gain/pattern inputs also mean an S-parameter-only PASS is not a radiation-performance sign-off. A novelty claim needs the feature comparison and its uncertainty assessed separately from these basic acceptance checks.

No further geometry optimization is established as necessary by this audit before building the first prototypes. Whether the simulated isolation improvement survives real cables, soldering and assembly remains an experimental question.
