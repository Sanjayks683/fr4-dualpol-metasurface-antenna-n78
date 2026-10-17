# Independent technical and novelty review of Iteration 3

Review date: 17 October 2026. Reviewed revision: `a04afd8`.

**Assessment:** The new design is a promising simulated isolation improvement. Its saved data supports the reported nominal results, but the evidence does not yet establish a production guarantee of more than 50 dB isolation or patentability. The broad idea of passive dummy coax conductors restoring antenna balance has substantial prior art. The narrower combination with a deliberate patch displacement needs a claim-focused review and stronger validation.

## Scope and evidence

Reviewed `Build_Symmetry.py`, `sym_design_values.py`, the f1–f7/v1 batch definitions, batch/Phase 7 runners, trim/noise analyses, result processing, saved AEDT settings, and the exported network, convergence and radiation data. The audit parsed **57 network files, with 46 distinct file hashes**; repeated reference files are not independent experiments. It independently recomputed passivity, reciprocity, band coverage, mesh comparisons, power/gain identities, broadside polarization and local polarization within the principal-plane beams.

HFSS was opened to **export the already-solved discrete `Sweep_FF` networks** from the two Phase 7 projects. No new electromagnetic solve, model edit or project save was requested. These six-frequency exports add a direct check on the interpolated sweep. The audit code and machine-readable findings are in this folder. Original design and fabrication files were left unchanged.

## Results that the saved data supports

Comparable hardware models, second-order basis functions, 3.3–3.8 GHz:

| Metric | Baseline Phase 7 | New Phase 7 candidate |
| :--- | ---: | ---: |
| Worst S11 | −11.07 dB | **−11.35 dB** |
| Worst S22 | −14.00 dB | **−14.02 dB** |
| Minimum port isolation | 47.29 dB | **52.06 dB** |
| Peak realized gain, port 1 | 8.05–8.29 dBi | **8.15–8.50 dBi** |
| Peak realized gain, port 2 | 7.73–8.73 dBi | 7.68–8.76 dBi |
| Radiation efficiency, both ports | 86.4–90.2% | **86.4–90.3%** |
| Minimum broadside XPD, port 1 / port 2 | 38.6 / 38.9 dB | **48.8 / 45.9 dB** |

Both ports meet −10 dB matching throughout the sampled n78 band. The new contiguous matched bands are 3.160–3.985 GHz and 3.205–4.155 GHz, approximately 23.1% and 25.8% fractional bandwidth. These edges come from a 5 MHz sampled sweep.

This is an improvement in isolation and broadside polarization purity, with nearly unchanged efficiency and a modest port-1 gain increase. It is not a new efficiency breakthrough. The 89–93% efficiency still quoted in the older root documents comes from earlier first-order solutions; it should not be presented as the new design's validated efficiency. The newer 86.4–90.3% is the relevant simulated radiation-efficiency range. Total efficiency, including mismatch, is approximately **80.1–89.1%**.

Minimum isolation across the entire band improves by **4.72 dB** on the 20% refinement path and **8.37 dB** on the 18% path, comparing like settings. At individual frequencies improvement varies; it is not a uniform 5 dB increase everywhere.

### Data-integrity checks

- Every parsed network is finite and has a strictly increasing frequency grid. Maximum singular value of the network matrix across all scanned files is **0.999054**, so no passivity violation was detected at the exported frequencies.
- S12 and S21 are identical in the exported networks. This is consistent with reciprocity but may reflect the solver's reciprocal formulation; it is not independent proof of accuracy.
- Radiation efficiency equals radiated/accepted power and realized gain divided by gain equals accepted/incident power to numerical precision in the antenna-parameter exports.
- Direct numerical integration of the coarse 5° full-sphere gain at 3.5 GHz gives total efficiency 83.75% / 89.49%, versus exported power ratios 83.60% / 88.60%. Agreement is within 0.9 percentage points; angular sampling and normalization still limit this check.
- **Discrete versus interpolated isolation differs by at most 0.0111 dB for the new design**, and 0.0837 dB for the baseline, at the six exported frequencies. Interpolation is not the dominant observed error there. These points use the same saved adaptive mesh, so this does not resolve mesh error or prove every intervening frequency.
- One exploratory mixed-order run, `results/f2/f2_mixed`, did not meet its adaptive target. The final hardware cases did meet their configured global ΔS targets. The failed exploratory run is not evidence against the final candidate, but it must not be counted as a converged validation run.

## Findings requiring attention

### P1 — The >50 dB numerical margin is not yet established against mesh error

Evidence: `Build_Symmetry.py:702`, `:706`, `:707`, `:710`; `results/f7/f7_hw.conv` and `f7_hw_pr18.conv`.

The solver adapts at **3.5 GHz only**, uses global maximum ΔS = **0.005**, disables entry-specific matrix convergence, and requires just one converged pass. At 52.06 dB isolation, |S21| is approximately **0.00250**. A global ΔS criterion larger than that transmission coefficient does not establish its relative accuracy. ΔS is a stopping criterion, not a bound on the final error.

The two nominal hardware meshes give **52.05 and 54.63 dB minimum isolation**. Their complex S21 difference has RMS **7.27 × 10⁻⁴**, approximately **34.6%** of the first run's RMS S21, and maximum **7.79 × 10⁻⁴**. Their pointwise isolation discrepancy reaches **2.73 dB**. Both meshes satisfy the configured criterion; this shows that the criterion alone is insufficient for a precise high-isolation claim.

For scale, the amplitude margin from 52.06 dB to the 50 dB threshold is only about 6.7 × 10⁻⁴, smaller than the observed maximum mesh-to-mesh change. This is an illustration, not an error bound: the runs support the reported values, but do not certify a robust >50 dB floor.

**Recommended closure:** monitor complex S21/S12 across successive passes; use selected-entry convergence where feasible; repeat with stricter targets and more than one converged pass; adapt at band edges as well as the centre; check larger air regions/PML and port meshing. Aim to demonstrate substantially smaller complex transmission changes, for example below about 10⁻⁴ over the band, and report the actual achieved changes. If Student limits prevent this, retain the limitation or validate with a larger licensed solve/independent solver. Higher-order elements can help but are not an accuracy certificate.

### P1 — Physical implementation of the cancellation structure is not validated

Evidence: `Build_Symmetry.py:474`, `:487`, `:525`, `:604`–`:620`.

The driven coax shields are **square PEC solids with internal dielectric/pin cutouts**. The candidate's dummy is a **solid 2.2 × 2.2 mm PEC rectangular bar**, with square PEC grounding vias. It has no dielectric, centre conductor, launch pin or termination. Printed metal uses finite copper in the hardware case, but the shields, centre conductors, risers, vias and dummy remain PEC.

This is a reasonable simplified electromagnetic experiment, but it is not an exact mirrored commercial coax assembly. A round rod, an open-ended coax offcut, an end-capped coax and a rectangular bar are different structures. At this isolation level, solder shape, grounding contact, via pads, connector bodies and the continuation of the measurement cables may alter the cancellation. An undriven dummy can carry induced RF current; it is not electromagnetically inactive.

**Recommended closure:** choose the actual component and its connection/termination, then simulate its round geometry, finite conductivity, via barrels/pads and plausible solder/contact variations. Validate cable continuation/routing. Measure a paired baseline and candidate using the same fixture and cable arrangement, with a measured leakage/noise floor sufficiently below the claimed isolation.

A further loss-model check is the printed metal's `IsTwoSided=False`, `IsInternal=True`, thickness-enabled finite-conductivity assignment at `Build_Symmetry.py:86`–`:99`. Ansys describes two-sided finite-conductivity/shell boundaries for replacing thin PCB metal layers with sheets. Compare the present treatment against that formulation or explicit conductor volumes before treating the efficiency as settled. The setting alone does not demonstrate that the existing RF result is invalid. [Ansys finite-conductivity guidance](https://ansyshelp.ansys.com/public/views/secured/electronics/v252/en/Subsystems/HFSS/Content/HFSS/AssigningFiniteConductivityBoundaries.htm).

### P1 — The tolerance claim is narrower than the documentation suggests

Evidence: `batch_f7.py:19`–`:25`; `results/f7/f7_summary.csv`.

The new thin-spacer case reaches **−10.30 dB worst S11**, leaving only **0.30 dB** margin to the −10 dB requirement. Its high isolation does not compensate for fragile matching.

The existing tests separately vary patch x displacement by ±0.15 mm and the lower spacer by ±0.25 mm. They do not test combined corners, FR4 permittivity/thickness/loss, upper-gap errors, board rotations, y errors, cable placement or solder variations on the final candidate. Thus **“at least 51.7 dB in the tested individual cases”** is supported; a general assembly guarantee is not.

M3 screws in 3.2 mm holes do not by themselves demonstrate ±0.15 mm relative registration once clearances, drill tolerances and board-to-board movement are combined. Use a defined registration scheme and a tolerance stack, preferably locating pins or an equivalent fixture.

**Recommended closure:** first check simultaneous thin spacer plus offset extremes and plausible material variation. Then expand to a justified tolerance study with matching, gain and polarization reported alongside isolation. Retune for additional matching margin if these cases fail.

### P2 — The code moves the patch conductor, not the patch board

Evidence: `Build_Symmetry.py:108`–`:117`, `:232`–`:234`, `:282`–`:284`, `:358`–`:372`.

`patch_dx` translates the radiating metal sheet only. The FR4 box and screw positions remain fixed. The README describes translating a whole board and moving its mounting holes, which is not the exact geometry simulated.

Choose the intended implementation explicitly. An **offset printed patch relative to fixed board holes** directly matches the current model. Translating the whole board requires modelling its shifted substrate edges and holes as well. Similar naming applies to metasurface offsets.

### P2 — The mechanism and novelty need an additional ablation

The retained candidate is partly balanced by the dummy and partly deliberately asymmetric because the patch is displaced. Exact mirror symmetry therefore does not describe the complete candidate. A plausible explanation is compensation between residual feed coupling and displacement-induced coupling, supported by complex-S21 trends. It is not yet a complete modal or current-based demonstration.

There is no final, comparable hardware test of **patch offset alone without the dummy**. The needed factorial comparison is: baseline, dummy only, offset only, both. Otherwise the evidence does not establish whether both components are essential or whether their interaction provides an unexpected benefit.

The noise analysis also overstates what it establishes. Changing a symmetry-preserving dimension can change existing residual coupling in this already-asymmetric antenna; such a difference is not purely numerical noise. Averaging two correlated mesh paths does not justify a statistical 1/√2 uncertainty reduction. Removing the coax changes excitation, loading and geometry together; its result is not a universal physical “ceiling.”

**Recommended closure:** perform the four hardware ablations on consistent numerical settings, record complex transmission and near-field/surface-current distributions for each, and test the proposed cancellation across frequency. Earlier Iteration-1 parity percentages cannot be reused as a field validation of this offset candidate.

### P2 — Broadside XPD does not describe the whole useful beam

The broadside results are excellent: at least 48.8 dB / 45.9 dB at the six field frequencies. However, recomputing the **local** co/cross ratio within each co-polar 3 dB principal-plane beam gives port 2 H-plane minima of **20.02, 21.26 and 19.13 dB** at 3.3, 3.5 and 3.8 GHz. Port 1 E-plane reaches **26.17 dB** at 3.8 GHz.

These ratios differ from the existing metric “cross polarization below broadside co-pol,” which uses a fixed broadside reference. Neither metric is wrong if labelled, but they answer different questions. Do not describe this antenna as providing 45–50 dB polarization discrimination throughout the beam. Front-to-back ratio remains approximately 9.6–13.2 dB and is a practical limitation for applications needing strong rear suppression.

### P2 — Reproduction and presentation can select or describe the wrong design

The default `sym_design_values.py` still has dummy disabled, zero patch offset, first-order elements and PEC/no supports. The candidate is created by overrides in `run_phase7.py` and `batch_f7.py`. Running the build script alone produces the baseline. The root fabrication package, paper and review deck describe the earlier design. The new plots also inherit “Iteration 1” labels from the shared plotting script.

For release, create a clearly named candidate configuration and manifest, link results to it, update the drawing/BOM/Gerbers and label every model consistently. Do not order the existing fabrication package expecting Iteration 3. Do not predict the prototype will lie between two numerical solutions; neither solution brackets hardware performance.

## Preliminary patent and research novelty assessment

This was a targeted search of relevant patent publications and primary research, not an exhaustive patentability or freedom-to-operate opinion. An exact complete combination was not established as anticipated by one document in this review. That is not proof that the combination is new or non-obvious. The application's intended claims, filing jurisdiction, priority date and any previous public disclosure are not yet known.

| Candidate concept | Prior art / evidence | Assessment |
| :--- | :--- | :--- |
| Passive dummy coax balances unwanted coupling | **US3041606A (1962)** describes unused coax stubs whose outer conductors balance induced signals | Broad principle already disclosed |
| A mirror replica of a feed improves isolation without an active connection | **WO2018057173A1 / US10148014B2**, also **DE112017004780T5**, describes mirrored dummy feed structures, including coax implementations, in a different monopole/slot architecture | Strongly relevant to the broad mirror-dummy claim; whole-claim distinctions still matter |
| Dummy cables improve dual-polarized isolation and polarization purity | **Wolosinski, Fusco & Rulikowski (2016, 2019)** use symmetric dummy cables with balun-fed crossed dipoles | Established mechanism in a different feed/radiator architecture |
| Offset apertures/feed geometry improves dual-polarized patch isolation | **US10819041B1 (2020)** and **WO2017055835A1 (2017)** disclose offset slot/feed approaches | Broad geometric isolation tuning is established; these are not the exact present patch-shift implementation |
| Via-grounded passive mirror conductor plus a deliberately displaced patch in this single-ended, all-FR4 aperture/metasurface architecture | Present simulation set | A narrower candidate for investigation, with an unresolved inventive-step question and incomplete interaction/robustness evidence |

The 1962 patent's description already explains unwanted-signal balancing by dummy coax outer conductors. Its dipole/monopole system differs substantially from this design, so it is not an automatic rejection of every narrow claim. It does undermine a claim to inventing the generic dummy-coax principle. [Patent publication](https://patents.google.com/patent/US3041606A/en).

The Intel family describes a complementary mirror feed structure and unused dummy conductors for balancing currents in a monopole/slot system. That is another significant search lead for claim drafting, rather than a basis for assuming this exact metasurface antenna is already claimed. The retrieved family descriptions were reviewed; a complete claim chart and family/legal-status review remain necessary. [WO publication](https://patents.google.com/patent/WO2018057173A1/en), [US grant](https://patents.google.com/patent/US10148014B2/en), [German family description](https://patents.google.com/patent/DE112017004780T5/en).

Wolosinski et al.'s 2019 paper provides a measured dummy-cable decomposition study and documents improved current balance, isolation and polarization purity. Its internal differential/balun operation is a meaningful distinction from this design, but the dummy-cable balancing mechanism itself is established. The related 2016 paper reports simulated isolation above 59 dB over 1.71–2.96 GHz. [2019 author manuscript](https://pureadmin.qub.ac.uk/ws/portalfiles/portal/161046293/High_Performance_Balun_for_a_Dual_Polarized_Dipole_Antenna_FINAL_.pdf), [2016 university publication record](https://pure.qub.ac.uk/en/publications/broadband-dual-polarized-antenna-with-high-port-isolation-and-pol/).

The offset-slot patent concerns an array and different layer/feed geometry; the offset-feed patent concerns edge coupling. They are relevant background, not exact equivalents of a displaced single patch. [US10819041B1](https://patents.google.com/patent/US10819041B1/en), [WO2017055835A1](https://patents.google.com/patent/WO2017055835A1/en).

An additional search lead is **WO2025204428A1**, *Patch antenna and antenna module*, published 2 October 2025. Its retrieved translated description discusses inter-port isolation varying with a small positional displacement. A full geometry/claims comparison is still needed before attributing novelty to positional trimming; this review does not establish that its displacement is the same as the present patch shift. [Publication](https://patents.google.com/patent/WO2025204428A1/en).

**Patent framing:** better performance alone is not a sufficient claim definition. The strongest candidate to discuss with a patent agent is the particular structural relationship and tuning method that compensates residual feed-induced coupling while retaining the simple single-ended architecture. The evidence must distinguish this from applying known mirror balancing plus routine dimensional optimization. Do not assert “first single-ended wideband antenna above 50 dB” from the present search, and do not assign a numerical probability of patent grant.

**Research framing:** the controlled baseline-to-candidate improvement, simple construction and coupling explanation could support a paper if verified. Present simulated results separately from measured prior art, and compare footprint, profile, bandwidth, feed topology and beamwide polarization as well as minimum isolation. Old root-level “likely new” wording is not a patent clearance.

If filing in India, the official requirements include novelty, inventive step and industrial applicability; the inventive step must make the invention non-obvious to the skilled person. A complete specification must describe how to perform the invention and define its claims. These requirements, rather than a particular isolation threshold, govern the filing. [IP India overview](https://ipindia.gov.in/basics-of-patents), [Patents Act section 10](https://ipindia.gov.in/acts/patent-act-1970/section-10).

Discuss filing strategy and any previous disclosures confidentially with a registered patent agent or institutional IP office before public release. No public disclosure or filing was performed during this review. A measured prototype is valuable engineering evidence; it is not being asserted here as a universal legal prerequisite to filing.

## Recommended next work, in order

1. **Preserve filing options:** assemble a confidential invention disclosure around the exact structure, alternatives, effect and inventorship; obtain a claim-focused search against the sources above and a review of any prior disclosures.
2. **Close numerical uncertainty:** selected-entry/complex S21 convergence, multiple consecutive passes, band-edge adaptation, air-region and physical round-conductor checks. Export discrete S parameters and field quantities under matching reference conditions.
3. **Establish the mechanism:** four hardware ablations, current/field evidence, and complex coupling plots. Test offset-only before attributing the full benefit to a two-part invention.
4. **Strengthen matching and tolerance evidence:** combined spacer/offset/material cases; cable/solder and registration variation. Prioritize port 1's 0.30 dB thin-gap margin.
5. **Build the correct prototype:** resolve printed-patch offset versus whole-board translation; specify the exact dummy part; generate the Iteration-3 package; measure baseline and candidate with repeatable cables and adequate system dynamic range.
6. **Update the paper and review materials:** current second-order efficiency/matching figures, correctly qualified isolation and broadside/beamwide XPD, prior art and the final physical embodiment.

The saved results justify further development. Numerical qualification, physical fidelity and the narrow inventive distinction are the main unresolved issues.
