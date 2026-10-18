# Entire-project status review — 18 October 2026

Reviewed commit `f6854cc` and the existing local slide edits. This supersedes the 17 October review for current completion status; that review remains a historical record.

**Verdict: the project has advanced substantially, but it is not complete.** The fabrication package exists and passes its geometry checks, and the latest exported matching/gain/efficiency results are promising. A newly confirmed solver-setup bug prevents the recent “strict mesh” runs from demonstrating the intended in-band adaptive convergence. The paper still describes Iteration 1, measurements are absent, and patent novelty remains unconfirmed.

## 1. Most important new finding: the intended adaptive frequencies were not applied

**Priority P1 — release-blocking numerical validation issue.**

`Iteration_3_Symmetry/Build_Symmetry.py:754` currently passes:

```python
_setup_freq = ["SolveType:=", "MultiFrequency", "MultipleAdaptiveFreqsSetup:=", _mf]
```

AEDT does not retain the intended 3.3, 3.55 and 3.8 GHz adaptation points from this argument form. Twenty existing saved projects examined in `_sym_work` instead contain:

```text
SolveType='Broadband'
$begin 'MultipleAdaptiveFreqsSetup'
    Low='2GHz'
    High='20GHz'
$end 'MultipleAdaptiveFreqsSetup'
```

Examples include the final nominal design, both final reflector models, the multifrequency comparison/ablation models, and the f14 tolerance models. The final nominal solution metadata additionally records `LastAdaptive` with `Frequencies(11000000000)`.

Evidence locations:

- `_sym_work/Sym_p7_final_strict.aedt:29616` — actual saved setup.
- `_sym_work/Sym_p7_final_strict.aedtresults/DualPol_Patch_3p5GHz_FR4.asol:137` — LastAdaptive block, with the frequency at line 145.
- `_sym_work/Sym_p7_final_refl15.aedt:29802` — same default broadband setup in the reflector case.
- `current_status.json` — complete affected-project list and parsed setup records.

**The S-parameter sweep itself is still 2.8–4.2 GHz and the radiation exports are still in n78.** The defect is the adaptive setup, not the frequency labels on the exported data. The files remain simulations of the antenna, but they are not the documented three-frequency convergence study. In particular, the explanation that the Student licence prevents convergence at the intended operating frequencies must be reconsidered after fixing the setup.

### Reproduction and verified correction

`verify_setup_serialization.py` built three new audit projects without running a solve or editing an existing project. The current argument form reproduced the default 2–20 GHz setup. These corrected argument forms both saved **MultiFrequency** with **AdaptAt 3.3, 3.55, 3.8 GHz**, each with ΔS 0.005:

```python
# Minimal correction, verified in AEDT 2025.2:
_setup_freq = ["SolveType:=", "MultiFrequency",
               ["NAME:MultipleAdaptiveFreqsSetup"] + _mf]

# Also verified:
_setup_freq = ["AdaptMultipleFreqs:=", True,
               ["NAME:MultipleAdaptiveFreqsSetup"] + _mf]
```

The named nested argument structure is consistent with the [Ansys InsertSetup documentation](https://ansyshelp.ansys.com/public/Views/Secured/Electronics/v242/en/Subsystems/HFSS/Subsystems/HFSS%20Scripting/Content/InsertSetup.htm). This review tested the serialization directly in the installed version as well.

A minimal patch is supplied in `multifrequency_fix.patch`. **It has not been applied to the production build script**, and no replacement performance results have been generated. After applying it, add a saved-setup read-back check that stops a batch if its actual adaptive mode/frequencies differ from its requested configuration. Re-run baseline and candidate under identical settings, then the ablations, relevant tolerance cases and reflectors. Preserve the old exports with their actual configuration labelled.

## 2. What is actually complete

| Area | Current status | Evidence / limit |
| :--- | :--- | :--- |
| Parametric FR4 antenna geometry | Implemented | Main design and separate mirror-conductor/offset candidate both exist |
| Candidate definition | Implemented | `candidate_design.py`: dummy enabled, patch copper offset −0.45 mm |
| Coax, copper and nylon model | Implemented with approximations | Round-shield variant exists; final production runs still use the square-shield default |
| Four-way ablation | Runs exist | Baseline / dummy only / offset only / both; latest multifrequency comparisons are affected by the setup bug |
| Combined assembly/material tolerance study | Runs exist | f14 includes two combined thin-spacer/offset cases and εr 4.2/4.6; affected setup needs corrected validation |
| Optional reflectors | Exported | 10 and 15 mm, one current final run each; same setup defect |
| Gerbers, drills, BOM and assembly drawing | Present and geometry-checked | Production-specific checks 17/17 passed, baseline checks passed; does not certify RF performance or replace fabricator DFM |
| Production archives | Consistent | ZIP CRCs pass and all contents exactly match corresponding loose files |
| Measurement reference | Consistent | Network, metrics and both principal-plane CSVs exactly match `p7_final_strict` |
| Measurement procedure/software | Present but needs a fix | Full-band coverage validation can falsely pass incomplete data |
| Physical prototype and measurements | Not evidenced | `production/measurement/data` contains no files |
| Conference manuscript | Incomplete and describes the earlier design | 12 TODO placeholders; figures/scope still use Iteration 1 |
| Manuscript compilation | Not confirmed | Built-in compile attempted in this review; timed out without a successful compilation |
| Review deck | 20 local slides, all source files present | Root README still says 16; latest slide changes are uncommitted; publication/version alignment not verified here |
| Novelty/patent readiness | Unconfirmed | Prior art exists for dummy-coax balancing; no claim chart establishing the narrower distinction was provided |
| Repository release | Not finalized | Existing modified/untracked deck files were preserved, not committed or overwritten |

## 3. Latest results: good engineering indicators, pending corrected convergence checks

The following values were independently recomputed from the saved exports. They are **not measured results** and inherit the adaptive-setup limitation above.

| Metric over 3.3–3.8 GHz | Final, no reflector | Reflector 10 mm | Reflector 15 mm |
| :--- | :---: | :---: | :---: |
| Worst S11 / S22 | −12.25 / −16.83 dB | −10.78 / −14.74 dB | −11.10 / −15.07 dB |
| Minimum isolation in this run | 36.53 dB | 45.87 dB | 50.81 dB |
| Peak realized gain, either port | 7.93–8.63 dBi | 8.18–8.68 dBi | 8.42–9.16 dBi |
| Radiation efficiency | 85.8–89.8% | 85.3–90.1% | 85.3–90.0% |
| Front-to-back ratio, exported cuts | 8.9–13.0 dB | 17.9–27.9 dB | 17.2–29.5 dB |
| Minimum broadside XPD | 36.3 dB | 39.5 dB | 40.4 dB |

Matching covers all 101 sampled n78 points in all three final network files. Radiation efficiency is distinct from total efficiency; mismatch reduces realized radiated power further. The gain values are sampled-frequency peaks, not guaranteed broadside gains over all directions.

The no-reflector matched bands in the latest network are 3.110–4.025 GHz and 3.165–4.075 GHz, about 25.6% and 25.1%. These are credible broadband matching indicators for the saved model. Their final values still require the corrected setup and measurement.

The nominal candidate's recorded minimum isolation varies from **36.5 to 46.3 dB** among the current differently meshed runs. The production report calls 36.5 dB a “safe value.” It is the smallest observed nominal result in that selected set, **not a proven lower bound**. The 15 mm reflector's 50.81 dB is a single-run result, not an established >50 dB specification.

The f14 combined thin-spacer/−0.30 mm offset case reaches **30.03 dB** minimum isolation: only 0.03 dB above the stated 30 dB acceptance level. Consequently “all tested cases passed” is numerically true on that sampled data, but there is no meaningful isolation margin to support an assembly guarantee. Do not assume all εr/offset-induced changes are mesh noise: physical dimensions and materials can change residual coupling too.

### Independent data checks

- Parsed 89 network files in the current Iteration-3 result tree. No non-finite values, non-increasing frequency grids or passivity violation were detected at their exported points. The maximum network singular value is 0.999054 across the scanned set.
- The exploratory `f2_mixed` run did not converge; final Phase-7 files did satisfy their configured global stopping criteria. Satisfaction of the wrong adaptive configuration does not close the in-band validation issue.
- Far-field power/gain identities were independently checked using the existing audit functions. Raw numerical outputs, beam calculations, convergence records and setup snapshots are in `current_status.json`.

## 4. Other flaws and incomplete items

### P1 — Measurement software can falsely claim full-band coverage

At `production/measurement/compare_measured.py:67`–`:73`, “coverage” is the fraction of supplied in-band samples meeting −10 dB. The caller accepts 100% as passing n78 coverage. A function-level probe using **one good data point at 3.5 GHz** reports **100% n78 coverage for both ports**, despite containing neither band edge. This probe used synthetic arrays only; no simulated data were put in the measured-data folder.

Require data to span both 3.3 and 3.8 GHz, verify finite/sorted frequencies and reasonable maximum gaps, and distinguish sampled-point compliance from frequency-band coverage. Validate the imported network type/reference impedance as well. Shim estimation uses 3.0–4.1 GHz curve matching with interpolation; it should also reject inadequate frequency coverage rather than extrapolating constant endpoint values silently. Results of all mandatory acceptance checks should control the process exit status if this script is used for automation.

### P2 — The paper and project entry point do not describe the final production design

The root README still names Iteration 1 as the main design and points ordering to root `Fabrication/`. The new candidate is under `Iteration_3_Symmetry/production/`. The Iteration-3 README still includes a current-looking “fabrication files not done” list despite the newer package. Define one canonical release configuration and ordering path, while labelling older material historical.

`paper/main.tex` still describes a design **without the mirror conductor and deliberate patch offset**, and its figures are sourced from Iteration 1. Corrected isolation caveats were added, but this is not a manuscript of the new candidate. It has 12 TODO uses, while `paper/README.md` says 10. All included figure assets exist; successful compilation was not established because the compilation attempt timed out.

The final design report's “no decoupling structure” wording is inconsistent with adding a passive mirror conductor specifically to reduce coupling. Prefer the precise claim **“two single-ended feeds without an external differential feed network, balun or hybrid; passive compensation conductor included.”** The candidate is not exactly mirror-symmetric because its patch is displaced. Do not reuse old field-parity percentages as validation of its complete mechanism.

### P2 — Beamwide polarization remains a limitation, especially with reflectors

Recomputed local co/cross ratios inside the co-polar 3 dB principal-plane beams have minima of:

| Configuration | Worst local XPD in exported principal-plane beams |
| :--- | ---: |
| No reflector | 17.79 dB |
| 10 mm reflector | 10.42 dB |
| 15 mm reflector | 12.91 dB |

These minima are in port 2's H-plane. They do not contradict the much higher **broadside** XPD. They show a real design trade-off in the saved solutions: rear suppression and peak gain improve with a reflector, while beam-edge polarization purity can deteriorate. Evaluate the actual angular coverage requirement before recommending a configuration.

### P2 — The final physical conductor geometry still needs the same validation settings

The round-copper shield/fillet option was checked in `f10_cand_round` on the earlier 3.5 GHz-only setup. The final candidate still inherits `COAX_SHAPE = "square"`. Thus the manufactured round rod, finite-conductivity shields, solder geometry and explicit 3 mm strips have not all been validated together under a correctly specified in-band multifrequency setup. A single earlier agreement does not settle that question at high isolation.

### P2 — Stated dimensions describe the board stack, not the entire assembly

70 × 70 × 10.9 mm is the board footprint and stack thickness. The modeled coax/rod extends past board edges, and the coax, screw heads and nuts extend below/above the boards. The optional reflector plate also has physical thickness. Distinguish board dimensions from installed envelope/profile in the drawing, paper and literature comparison. The geometry verifier proves artwork relationships, not all mechanical clearances, assembly registration or fabricator capability.

## 5. Novelty assessment

The additional structure is a real design modification. That does not by itself establish patent novelty or a non-obvious inventive step.

- **Known:** passive dummy coax outer conductors used to balance induced currents and decouple orthogonal antennas, described in [US3041606A](https://patents.google.com/patent/US3041606A/en).
- **Additional relevant prior art:** mirrored dummy feed structures in the [US10148014B2 / WO2018057173A1 family](https://patents.google.com/patent/WO2018057173A1/en), and dummy-cable balancing in [Wolosinski et al.'s 2019 author manuscript](https://pureadmin.qub.ac.uk/ws/portalfiles/portal/161046293/High_Performance_Balun_for_a_Dual_Polarized_Dipole_Antenna_FINAL_.pdf).
- **Narrow candidate for investigation:** the specific grounded mirror conductor, displaced patch, via-ground arrangement and single-ended aperture/metasurface stack, or a specific reproducible method of tuning their interaction. Its distinction from known balancing plus ordinary dimensional optimization has not been demonstrated by a claim chart or a stable, corrected numerical ablation.

Do not call the invention “first,” “best,” “decoupling-free,” or definitively patentable from the current data. Likewise, finding known components individually does not automatically prove that every possible combined claim is obvious: the complete claimed invention needs assessment. If filing in India, the [Patent Office Manual's inventive-step discussion](https://ipindia.gov.in/frontend/pdf/patents/Manual_for_Patent_Office_Practice_and_Procedure_.pdf) specifically requires considering the invention as a whole; [the statutory criteria](https://ipindia.gov.in/basics-of-patents) include novelty, inventive step and industrial applicability.

For a paper, this could be a useful practical implementation/design-method contribution once the setup is corrected and the measurements support the conclusions. For a patent, the current status is **unconfirmed, with substantial prior-art risk**. Review any previous public disclosure and prospective claims confidentially with the institutional IP office or a patent professional before public release. No filing or external publication was performed during this audit.

## 6. Work needed before calling the project complete

1. **Correct and verify adaptive setup serialization.** Use the tested named-array form and a saved-configuration read-back guard. This comes before interpreting the current “strict mesh” study or attributing the uncertainty to the licence.
2. **Revalidate the actual release model.** Baseline/candidate on matched settings, complex S21 convergence, four-way ablation, physical round-conductor implementation, relevant combined tolerance cases, and the selected reflector option. Do not rerun the entire exploration history indiscriminately.
3. **Repair measurement input validation.** Reject incomplete band data and invalid imports before reporting a pass or giving shim advice.
4. **Select and document the released configuration.** Make entry-point README, scripts, report, figures, BOM/Gerbers and slides point to the same design and result provenance. Treat the current package as a checked prototype package until RF/DFM/assembly validation is complete.
5. **Fabricate and measure.** Use the existing A/B boards to distinguish baseline, dummy-only, offset-only and combined configurations with stable cable routing and repeat assemblies. Record leakage/noise floor and uncertainty, gain and angular polarization as well as port isolation.
6. **Complete the manuscript and novelty work.** Rewrite around the chosen design, include measured results and current prior art, resolve all placeholders, compile successfully, and obtain a claim-focused patent review if patenting remains the objective.

## Audit artifacts and change scope

- `audit_status.py` / `current_status.json`: repeatable saved-artifact audit.
- `verify_setup_serialization.py` / logs: build-only reproduction and two validated argument forms.
- `multifrequency_fix.patch`: minimal proposed source correction.

Original source, production ZIPs, fabrication data, simulation exports and the user's local slide edits were preserved. Three new audit-only projects were created under `_sym_work`; no new EM solution was run. This is a completion assessment, not a new performance certification.
