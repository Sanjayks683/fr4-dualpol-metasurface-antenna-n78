# Iteration 3: Symmetry Restoration (experiment)

**Goal:** raise the worst-case port isolation across n78 from about 46 dB toward 50 dB or more, still with single-ended feeds. This would be a result no published single-ended design reports over a wide band.

**This folder is separate from the main design.** The main design, `..\fr4_design_values.py`, `..\Build_Dual_Polarized_Patch.py`, `..\Project_FR4.aedt` and everything in `..\Iteration_1_FR4\`, is not changed by anything here. If the experiment fails, the main design stays ready for fabrication as it is.

## Release validation (18 October 2026): current status

**This design (mirror cable + 0.45 mm patch offset + 6.0 mm port-1 stub) is the chosen final design.** Its production package is in `production\` (Gerbers 18/18 on top of the main 94/94, BOM, assembly drawing, `DESIGN_REPORT.md`, measurement script).

A second review (`audit_20261018\STATUS_REVIEW.md`) found that the multi-frequency mesh setting used by every "strict mesh" run (`*_mf`, f14, `p7_final*`) was passed to HFSS in a form it accepts silently but saves as its default **2–20 GHz broadband** setting, so those meshes were never adapted in n78. `Build_Symmetry.py` now uses the named-array form and reads the setup back from the saved project, stopping if it differs from the request. Everything the release depends on was solved again (`run_phase7.py` p8_*, `batch_g1.py`, `batch_g2.py`, run by `run_release_validation.ps1`; all 16 runs converged, 36.6k–46.2k elements, setup verified in each). `release_summary.py` collects them in `results\release_validation.json`.

| Run (hardware model, 2nd order, adapted at 3.3/3.55/3.8 GHz) | Worst S11 / S22 | Worst isolation in n78 |
| :--- | :---: | :---: |
| **Released final design, 6.0 mm port-1 stub (p9_final)** | **−11.71 / −13.85 dB** | **54.0 dB** |
| Released design, 19 tolerance cases incl. stacked errors, patch–metasurface spacer, mirror-rod placement and as-built round conductors (g3, g4, g5) | worst −10.24 / −12.45 dB | 50.6–56.2 dB |
| Released design, reflector 15 mm / 10 mm (p9_final_refl15/10) | −11.16 / −14.18, −10.92 / −14.88 dB | 48.1 / 42.7 dB |
| Before the stub retune, 5.5 mm stub (p8_final) | −11.17 / −13.83 dB | 53.1 dB |
| Original design, no mirror cable or offset (g_base, 5.5 mm stub) | −10.99 / −14.00 dB | 48.4 dB |
| Mirror cable only / offset only (5.5 mm stub) | −11.16 / −13.81, −10.96 / −13.90 dB | 47.8 / 46.7 dB |
| 5.5 mm stub, 9 tolerance cases + as-built round conductors (g1, g2) | worst −10.09 / −12.88 dB | 49.7–53.5 dB |
| 5.5 mm stub, thin spacer + εr 4.2 (g3_cur_h375_eps42) | −9.43 / −12.50 dB (fails n78) | 54.8 dB |

What changed:
- **The 36 dB "strict mesh" isolation (both designs) was an artefact of the setup error.** With meshes adapted in n78, the original design gives 48.4 dB and the final design 53.1 dB (54.0 dB after the port-1 stub retune), in line with the earlier 3.5 GHz-only second-order meshes (46–47 and 51–55 dB). The main-design documents were corrected again (43–48 dB across solver settings).
- **Isolation is now consistent across runs:** the 20 released-design runs span only 50.6–56.2 dB (49.7–53.5 dB with the 5.5 mm stub).
- **The improvement comes from the combination only:** +4.7 dB over the original design; each feature alone is within the run-to-run scatter. The A/B boards in `fabrication\` test this on hardware.
- **Port 1's match margin was thin at the tolerance extremes:** 0.09–0.15 dB with a 0.25 mm thin spacer or FR4 εr 4.2 (it was 1.26 dB on the faulty meshes), and both together gave −9.43 dB (`g3_cur_h375_eps42`), outside n78. **Fixed by lengthening port 1's open stub from 5.5 to 6.0 mm** (`candidate_design.py`), chosen with `port1_retune_screen.py` (the coax-launch circuit model inverted on all corrected runs; HFSS agreed within 0.25 dB). With it (`p9_final`, `batch_g3.py`, `batch_g4.py`, `run_stub6_validation.ps1`): nominal −11.71 / −13.85 dB, worst over 12 tolerance cases −10.68 dB (stacked thin spacer + εr 4.2 included), isolation 54.0 dB nominal and 50.6–56.2 dB over all cases. Cost: port 1's −10 dB band narrows from 23.0% to 20.1% (3.21–3.92 GHz, still 95–120 MHz outside n78). Runs before g3 used 5.5 mm and pin it explicitly.
- **The reflector costs isolation and beam-edge cross-polarization** (released design: isolation 48.1 / 42.7 dB and local XPD inside the 3 dB beam 13.5 / 11.4 dB with the 15 / 10 mm plate, against 54.0 and 19.4 dB without).
- `production\measurement\compare_measured.py` now rejects measured files that miss a band edge, have gaps, are not 2-port 50 Ω S-parameters or contain bad values, and returns a failing exit status when a check fails.
- **The last untested tolerances** (`batch_g5.py`; `dummy_dx` / `dummy_dy` added to `sym_design_values.py` for a misplaced rod, 0 by default): the patch–metasurface spacer ±0.25 mm (54.8 / 55.1 dB), the hand-soldered mirror rod 1 mm further out, 0.5 mm closer or 0.3 mm sideways (53.4–56.2 dB: not critical), and port 1's worst stacked case with each spacer error on top. All pass; the tightest, thin ground–patch spacer + εr 4.2 + thin patch–metasurface spacer, leaves port 1 0.24 dB, so both spacers are now specified to ±0.1 mm. The measurement steps now also cover cable shield currents, which at −54 dB can couple more than the antenna.
- **Paper checks (19 Oct, `batch_g6.py`, `export_discrete_p9.py`, `export_fields_p9.py` / `plot_fields_p9.py`):** (1) the nominal geometry solved along different mesh paths gives 53.2–55.4 dB (one more refinement pass 53.2 dB; a 30%-per-pass path 55.4 dB, stopped at its pass limit), and the interpolating sweep matches directly solved frequencies within 0.03 dB, so the isolation is about 54 ± 1 dB numerically; the 50.6–56.2 dB tolerance spread is a sensitivity study, not an error bound. (2) Ablation at the released 6.0 mm stub: neither feature 45.8 dB, mirror cable only 48.3, offset only 47.7, both 54.0 dB (+8.2 dB; the 5.5 mm ablation gave +4.7). (3) Fields at 3.5 GHz: 99.72% of port 1's |Ez|² under the patch is odd about x = 0, 99.93% of port 2's is even (`results\fields_p9\`). (4) `production\make_control_board.py` adds the one extra board needed for a matched hardware ablation at 6.0 mm (`controls\FeedBoard_Control`, 7/7 checks).

Still open: a measured prototype (the decisive test), the paper rewritten around this design, and a professional prior-art opinion before any patent filing (dummy-cable balancing is known: US 3,041,606; US 10,148,014 B2).

Sections below "Review response" describe work done before this correction. Their strict-mesh numbers (f10–f14, `p7_final*`) were solved with the faulty broadband setting and are kept only as a record.

## How it works

The isolation comes from parity. Port 1's field is odd about the x = 0 symmetry plane and port 2's is even, so an exact mirror-symmetric antenna could not couple them. The only parts that are not mirror-symmetric are port 1's microstrip and its coax, which come in from the −x side. The experiment adds passive mirror copies of those parts on the +x side. They carry no signal, and their job is to restore the symmetry. The design that worked best also moves the printed patch 0.45 mm off the symmetry line on purpose. It is therefore not exactly mirror-symmetric: the dummy removes part of the asymmetry, and the patch offset adds a small one that partly cancels what remains.

## Files

| File | What it is |
| :--- | :--- |
| `sym_design_values.py` | Copy of the main values file. It adds the `DUMMY_COAX` / `DUMMY_STRIP` switches, the `dummy_gap` dimension and `SETUP_*` mesh settings. Its defaults build exactly the main design. |
| `Build_Symmetry.py` | Copy of the main build script, plus the dummy parts and the mesh settings. |
| `Phase7_Symmetry.py` | Copy of the main far-field script, reading the values file in this folder. |
| `run_batch.py` | IronPython batch runner. For each variant it builds, solves the S-parameter sweep and exports to `results\<batch>\`. |
| `batch_f1.py` … `batch_f13.py`, `batch_v1.py` | Variant lists (each file says what its batch tests). `batch_f8b.py`, `batch_f9.py` and `batch_f12.py` were stopped or never run and have no results. |
| `candidate_design.py` | The candidate (dummy coax + printed patch offset −0.45 mm), applied after the values file. |
| `run_phase7.py` | Builds and runs the full Phase 7 far-field export for chosen variants, into `results\phase7\`. |
| `summarize.py` | Match, isolation and the complex change in S21 against a reference run. |
| `noise_check.py` | Compares complex S21 between runs, to separate real changes from mesh noise. |
| `trim_model.py` | Per-frequency linear/quadratic model of S21 against the board offsets; finds the best trim. |
| `route_launch_scan.py` | Port-1 launch scan for the symmetric routing, using the main design's fitted launch model (read-only). |
| `sketch_feed.py`, `plot_isolation.py` | `feed_routing.png` and `isolation_comparison.png` (3.5 GHz-only meshes; see the review response). |
| `factorial.py`, `paired.py`, `beam_xpd.py` | 2 × 2 ablation, like-for-like main/candidate pairs, in-beam cross-polarization. |
| `audit_20261017/` | Independent review of commit a04afd8 and its audit scripts and data. |

The trimmed design is: `DUMMY_COAX = True`, plus `patch_dx = -0.45mm` in `HARDWARE_VARS`, with the rest unchanged from the main design. `patch_dx` moves only the printed patch copper; the patch board's FR4 and its screw holes stay where they are. In fabrication this means shifting the patch 0.45 mm in the patch board's artwork, not moving the board or redrilling holes. `candidate_design.py` names this configuration.

HFSS projects go to `..\_sym_work\`, which git ignores. Run a batch from a command prompt:

```bat
set SYM_BATCH=batch_f1
"S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -ng -RunScriptAndExit C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\run_batch.py
py -3.11 summarize.py f1
```

## Results so far

All runs use the design model: coax feed, perfect conductors, no standoffs, with the main design's mesh settings unless stated.

### f1: where does the leftover coupling come from?

| Run | Worst S11 / S22 in n78 | Worst isolation in n78 | Isolation at 3.3 / 3.4 / 3.5 / 3.6 / 3.7 / 3.8 GHz |
| :--- | :---: | :---: | :--- |
| `f1_ref`: copy of the main design | −11.76 / −16.20 dB | 46.3 dB | 57.2 / 49.8 / 46.8 / 46.4 / 47.8 / 51.9 |
| `f1_lumped`: no coax, ports at the microstrip start | −10.17 / −11.58 dB | **55.7 dB** | 55.7 / 56.0 / 57.1 / 58.8 / 61.0 / 62.5 |
| `f1_dcoax`: + mirror dummy coax | −12.00 / −16.65 dB | **51.0 dB** | 51.0 / 52.6 / 56.8 / 62.7 / 57.7 / 52.6 |
| `f1_dstrip`: + mirror dummy strip (1 mm gap) | −11.73 / −16.49 dB | 45.3 dB | 51.8 / 47.1 / 45.5 / 45.6 / 47.4 / 51.5 |
| `f1_dcoax_dstrip`: both | −11.86 / −15.77 dB | 46.1 dB | 46.6 / 46.1 / 46.7 / 47.8 / 49.1 / 50.5 |
| `f1_dcoax_short`: both, strip joined to the dummy shield | −12.00 / −16.68 dB | 46.4 dB | 46.7 / 46.6 / 48.3 / 50.4 / 51.4 / 50.6 |

- **The copy is exact:** `f1_ref` reproduces the main design's mesh (37,348 tetrahedra) and S-parameters; the S21 difference is at the −91 dB level.
- **The coax cables look like the main coupling path.** Without them, isolation is about 9 dB higher and rises smoothly across the band.
- **The dummy coax alone raised the worst case by 4.7 dB**, and mid-band by 10–16 dB. Adding the dummy strip removed the gain, which is not what symmetry alone predicts. That is why the next step checks the simulation's accuracy.

### Accuracy at this isolation level

At 46 dB, |S21| is about 0.005, below the adaptive-mesh target (ΔS ≤ 0.01). In the main design's assembly-tolerance runs (`..\Iteration_1_FR4\prefab_check\assembly_tolerance\`, hardware model), offsets that keep the mirror symmetry changed the complex S21 by 62–89% of its own size. Offsets that break the symmetry changed it by 22–68%. That comparison cannot separate noise from physics: a change that keeps the symmetry can still alter the coupling this already asymmetric antenna has. Batch f2 measures the mesh noise properly, by solving the same geometry on different mesh paths.

### f2: mesh noise, and a more accurate solver

Batch f2 solved the same geometries again, changing only how the mesh is refined. Same geometry, two mesh paths:

| Elements | Geometry | Worst isolation from each mesh | rms change in S21 over n78 |
| :--- | :--- | :--- | :---: |
| First order (main design's setting) | current design | 46.3, 49.0, 45.6 dB (47.4 with ΔS 0.005) | 0.8–2.3 × 10⁻³ (21–60% of S21) |
| First order | + dummy coax | 51.0, 44.3, 48.8 dB | 2.6–5.3 × 10⁻³ (145–295%) |
| **Second order, ΔS ≤ 0.005** | current design | 46.8, 45.9 dB | **0.9 × 10⁻³ (24%)** |

- **First-order elements cannot resolve isolation above about 45 dB in the Student edition.** The f1 result for the dummy coax (51.0 dB) was a favourable mesh, not a real gain.
- **Second-order elements are repeatable.** The noise is about 1 × 10⁻³ (−60 dB), and the matches agree to 0.2 dB between meshes. All later batches use them (about 5–6 minutes per run, 28–33k tetrahedra).
- **Second order also moves the current design's match:** port 1 −10 dB band 3.165–3.955 GHz (first order: 3.145–3.985), worst in n78 −10.89 dB (first order −11.76); port 2 3.21–4.16 GHz, worst −13.9 dB (−16.2). Both ports still cover all of n78. Batch v1 re-checks the main design's hardware model and spacer cases this way.

**Dummy coax, second order** (`f2_dcoax_bo2`): worst isolation **49.2 dB**, against 45.9–46.8 dB for the current design. Isolation at 3.3 / 3.4 / 3.5 / 3.6 / 3.7 / 3.8 GHz is 49.3 / 49.6 / 50.9 / 52.7 / 54.7 / 57.1 dB. The change in S21 (2.9 × 10⁻³ rms) is three times the mesh noise, so it is real. It reduces the coupling mid- and upper-band; the worst frequency is now 3.3 GHz.

### f3: the f1 questions with second-order elements

| Run | Worst S11 / S22 | Worst isolation | 3.3 / 3.4 / 3.5 / 3.6 / 3.7 / 3.8 GHz |
| :--- | :---: | :---: | :--- |
| Current design (`f2_bo2`, `f2_bo2_pr18`) | −10.89 / −13.9 to −14.1 dB | 45.9–46.8 dB | 51–53 / 48–50 / 46–48 / 46–47 / 47.5–47.7 / 51 |
| + dummy coax (`f2_dcoax_bo2`, `f3_dcoax_pr18`) | −10.95 to −11.03 / −13.7 dB | **49.2–49.9 dB** | 49–50 / 50 / 50–51 / 50–53 / 50–55 / 51–57 |
| + dummy coax + dummy strip | −11.01 / −13.68 dB | 48.3 dB | 48.3 / 48.8 / 50.3 / 52.5 / 55.2 / 57.7 |
| + dummy coax, strip joined to it | −11.05 / −13.70 dB | 49.0 dB | 49.0 / 49.6 / 51.2 / 53.3 / 55.3 / 57.0 |
| + dummy coax, cables end 1 mm past the board | −10.64 / −13.06 dB | 48.5 dB | 52.1 / 50.1 / 49.1 / 48.6 / 48.5 / 49.1 |
| Dummy strip only | −10.86 / −13.98 dB | 46.4 dB | 52.7 / 49.5 / 47.3 / 46.4 / 47.4 / 50.5 |
| No coax at all (lumped ports at the microstrip start) | −9.52 / −10.60 dB | **54.1 dB** | 54.1 / 54.2 / 54.9 / 56.3 / 58.4 / 62.1 |

- **The dummy coax gives a repeatable +3 dB** in worst-case isolation (five runs, 48.3–49.9 dB). The dummy strip adds nothing.
- **The cable beyond the board edge is not the problem;** the coax lying under the board is.
- **A passive dummy recovers about 3 dB.** Removing the coaxes altogether gives about 54 dB, but that run also changes the excitation, the loading and the match, so it is a comparison point, not a strict upper limit. A likely reason the dummy falls short is that it mirrors the cable's shape but not the current that the launch drives onto port 1's shield. Batch f4 tests putting port 1's cable on the symmetry line instead.

### v1: the main design re-checked with second-order elements

The main design's hardware model (copper, nylon standoffs), solved again more accurately. Nothing in the main design was changed.

| Case | Worst S11 / S22 in n78 | Coverage | Worst isolation |
| :--- | :---: | :---: | :---: |
| Nominal (two meshes) | −11.01 to −11.07 / −13.87 to −14.00 dB | 100% / 100% | 46.3–47.3 dB |
| Spacer 3.75 mm (−0.25) | **−10.18** / −13.22 dB | 100% / 100% | 46.0 dB |
| Spacer 4.25 mm (+0.25) | −11.01 / −14.91 dB | 100% / 100% | 45.7 dB |

The main design still covers n78 in every case. The first-order results (−12.13 / −16.87 dB, ≥ 43.3 dB) were optimistic on the match and pessimistic on isolation. **The thin-spacer case keeps only 0.2 dB of margin on port 1,** so the prototype should use spacers at nominal height or slightly thick.

### f4: port 1's cable on the symmetry line (rejected)

`P1_ROUTE = "symmetric"` runs port 1's coax up the x = 0 line from the −y edge, like port 2's from the +y edge. Port 1's microstrip then has to turn around the lower end of slot 1: west 3 mm, north 12 mm, east across the slot, 18 mm in all against 9.5 mm (`feed_routing.png`, drawn by `sketch_feed.py`). The launch needs a 1.5 mm bare pin (`p1_coax_gap`), and its pad may widen the line only away from the shield end. The first try, with a centred pad, shorted the feed to the shield; it is kept in `results\f4\_broken_pad_short\` and is not used.

| Run | Worst S11 / S22 | Worst isolation | 3.3 / 3.4 / 3.5 / 3.6 / 3.7 / 3.8 GHz |
| :--- | :---: | :---: | :--- |
| `f4_sym_s425_p25` (stub 4.25 mm, pad 2.5 mm) | −7.15 / −14.11 dB | **42.8 dB** | 42.9 / 42.8 / 42.9 / 43.2 / 43.7 / 44.0 |

Isolation is 4 dB worse than the current design. The longer microstrip, running alongside slot 1 on one side only, adds more asymmetry than moving the cable removes. Port 1 would also need re-matching. The batch was stopped after this run.

### f5: trim sensitivity

`trim_model.py` fits, per frequency, how the complex S21 responds to a deliberate x offset of the metasurface board (`ms_dx`) or the patch board (`patch_dx`), using ±0.5 mm runs. It then searches for the offsets that maximise the worst-case isolation.

| Knob (with the dummy coax) | Slope of S21 (rms over n78) | Best trim | Predicted worst isolation |
| :--- | :---: | :---: | :---: |
| none | — | — | 49.7 dB |
| metasurface board `ms_dx` | 1.6 × 10⁻³ per mm | +0.075 mm | 49.8 dB |
| patch board `patch_dx` | 2.8 × 10⁻³ per mm | **−0.45 mm** | **52.9 dB** |
| both | — | patch −0.75, metasurface +0.55 mm | 56.0 dB (extrapolated past ±0.5 mm) |

The metasurface offset cannot cancel the leftover coupling. Its effect on S21 is about 90° out of phase with the residual at every frequency, so a real offset only reaches the small in-phase part. The patch offset's phase is close to opposite the residual across the band. Without the dummy coax, the metasurface trim also does nothing (46.4 dB).

### f6: the trimmed designs solved directly (two meshes each)

| Design | Worst S11 / S22 | Worst isolation | 3.3 / 3.4 / 3.5 / 3.6 / 3.7 / 3.8 GHz |
| :--- | :---: | :---: | :--- |
| **Dummy coax + patch board −0.45 mm** (`f6_trim1`, `_pr18`) | −11.02 to −11.03 / −13.75 to −13.77 dB | **51.1–51.3 dB** | 57–60 / 53–55 / 52–54 / 52 / 51.5 / 51.1–51.3 |
| Dummy coax + patch −0.75 + metasurface +0.55 mm (`f6_trim2`, `_pr18`) | −10.96 to −10.98 / −13.74 to −13.80 dB | 50.0–51.8 dB | 57–63 / 53–56 / 52–53 / 52 / 51–52 / 50–52 |

**Dummy coax with the patch board offset by −0.45 mm keeps at least 51.1 dB across n78 on both meshes,** 4.5–5 dB better than the current design, with the same match. The two-knob trim is no better and needs larger offsets, so trim 1 is the candidate.

![Isolation comparison](isolation_comparison.png)

### f7: the trimmed design in the hardware model, with assembly errors

The hardware model adds 35 µm rough copper and the nylon standoffs, as for the main design. The comparison is the main design solved the same way (batch v1).

| Case | Worst S11 / S22 in n78 | Coverage | Worst isolation |
| :--- | :---: | :---: | :---: |
| Main design, nominal (two meshes) | −11.01 to −11.07 / −13.87 to −14.00 dB | 100% / 100% | 46.3–47.3 dB |
| **Trimmed design, nominal** (two meshes) | −11.27 to −11.35 / −13.82 to −14.02 dB | 100% / 100% | **52.1–54.6 dB** |
| Patch offset −0.30 mm (+0.15 error) | −11.28 / −13.86 dB | 100% / 100% | 54.0 dB |
| Patch offset −0.60 mm (−0.15 error) | −11.20 / −13.72 dB | 100% / 100% | 51.7 dB |
| Spacer 3.75 mm (−0.25) | −10.30 / −12.96 dB | 100% / 100% | 53.8 dB |
| Spacer 4.25 mm (+0.25) | −11.22 / −14.88 dB | 100% / 100% | 52.5 dB |

**Each tested case keeps at least 51.7 dB across n78,** about 5–6 dB above the main design, with similar match margins. Each error was varied on its own; combined errors, FR4 permittivity, board rotation and y offsets were not tested here (batch f9). The thin-spacer case keeps only 0.3 dB of port-1 match margin, as weak as the main design's. The patch offset is set by the PCB artwork, but the patch board must still be registered to the feed board within about ±0.15 mm. M3 screws in 3.2 mm holes alone do not guarantee that; locating pins or a tolerance stack-up would be needed.

### Far field: trimmed design against the main design

Both designs solved with `run_phase7.py` (hardware model, second-order elements) and evaluated with `..\Iteration_1_FR4\generate_all_champion_plots.py`. Full exports, metrics and plots are in `results\phase7\p7_trim1_hw\` and `results\phase7\p7_current_hw\`.

| Metric (3.3–3.8 GHz) | Main design | Trimmed design |
| :--- | :---: | :---: |
| Worst S11 / S22 | −11.07 / −14.00 dB | −11.35 / −14.02 dB |
| Worst isolation | 47.3 dB | **52.1 dB** |
| Realized gain P1 / P2 | 8.05–8.29 / 7.73–8.73 dBi | 8.15–8.50 / 7.68–8.76 dBi |
| Radiation efficiency P1 / P2 | 86.4–89.6 / 87.3–90.2% | 86.4–89.6 / 87.3–90.3% |
| Broadside XPD P1 / P2 | ≥ 38.6 / ≥ 38.9 dB | **≥ 48.8 / ≥ 45.9 dB** |
| Worst co/cross ratio inside the 3 dB beam (principal planes) | 18.9 dB (P2 H-plane) | 19.1 dB (P2 H-plane) |
| F/B P1 / P2 | 10.7–13.6 / 9.6–10.7 dB | 10.9–13.2 / 9.6–10.6 dB |
| HPBW E / H at 3.5 GHz | 54–56° / 70–72° | 54° / 72° |

The trim costs nothing elsewhere. Gain, efficiency, front-to-back ratio and beamwidth are unchanged, and port-1 gain rises 0.1–0.2 dB. **Broadside cross-polarization improves by 7–10 dB**, and so does the in-beam ratio in three of the four principal planes (P1 H-plane 47–50 dB against 25–36 dB). Port 2's H-plane does not improve: its co/cross ratio inside the beam stays near 19–21 dB in both designs (`beam_xpd.py`). Describe the improvement as broadside polarization purity, not as 45–50 dB across the whole beam.

The second-order solution also gives the main design about 2.5 points less radiation efficiency (86–90%) and 0.1–0.25 dB less gain than its documented first-order values (89–93%, 7.9–8.8 dBi). Neither solution brackets the hardware; quote the second-order values as the current best estimate. Total efficiency including mismatch is about 80–89%.

## Conclusions at commit a04afd8 (superseded by the review response below)

1. **The idea works in simulation.** A passive dummy coax, mirroring port 1's coax about the symmetry plane, plus a −0.45 mm x offset of the patch board raise the worst-case isolation across n78 from 46–47 dB to **52–55 dB** in the hardware model. It stays at **≥ 51.7 dB** with the patch offset off by ±0.15 mm or the spacer off by ±0.25 mm. Match, gain, efficiency and front-to-back ratio are unchanged, and broadside XPD improves by 7–10 dB.
2. **What does not work:** a mirrored dummy microstrip (no effect); routing port 1's cable along the symmetry line (−4 dB, because the longer microstrip adds asymmetry); trimming with the metasurface board (its effect is 90° out of phase with the residual coupling).
3. **Mechanism:** the leftover coupling comes mostly from port 1's coax lying under the board, not from the microstrip. Without coaxes the ceiling is about 54 dB. The dummy removes part of the cable's asymmetry. The patch offset adds a small, deliberate asymmetry whose coupling is nearly opposite in phase to what remains.
4. **Simulation accuracy:** isolation above about 45 dB needs second-order elements in the Student edition. First-order results vary ±3 dB from mesh to mesh at that level.
5. **The main design is unchanged** and still ready to build. On the more accurate solver it covers n78 with 46–47 dB isolation; its thin-spacer case keeps only 0.2 dB of port-1 match margin.

## Not done yet (at commit a04afd8)

- Fabrication files for this design: the dummy coax's ground strip and vias on the feed board, and the patch board's mounting holes moved by 0.45 mm. The main fabrication package is untouched.
- A measured prototype. Isolation above 50 dB is sensitive to how the cables are routed and to assembly; the result has to be measured.
- A prior-art search on the dummy-coax and offset-trim combination before any patent filing.

## Result folders

Each `results\<batch>\` holds that batch's Touchstone and convergence files, its log and `<batch>_summary.csv`, plus copies of the reference runs it was compared against.

## Review response and stricter checks (17 October 2026; strict-mesh results superseded, see Release validation)

An independent review of commit a04afd8 is in `audit_20261017/REVIEW.md`, with its audit code and data. Its findings, and what was done about each:

| Review finding | What was done | Outcome |
| :--- | :--- | :--- |
| The > 50 dB result is not established against mesh error | Solved again with the mesh adapted at 3.3, 3.55 and 3.8 GHz and two consecutive converged passes (batches f10, f11, f13). A finer step (f12) was stopped because such meshes exceed the Student limit: `f11_dummy_mf` was rejected at 64,130 tetrahedra. | **Isolation depends strongly on how the mesh is adapted (below). The > 50 dB figures are withdrawn.** |
| The dummy is a square PEC bar, not a real part | `COAX_SHAPE = "round"`: 16-sided copper shields for the driven coaxes and the dummy, on an explicit 3 mm copper strip with a solder fillet (`f10_cand_round`) | 52.9 dB against 52.1–54.6 dB for the square model on the same mesh setting. The simplification did not change the result at that setting. |
| No offset-only case, so the mechanism is unproven | 2 × 2 ablation on both mesh settings (`factorial.py`, batches f8 and f13) | Not resolved: the two mesh settings disagree (below). |
| The patch offset was described as a board move | Wording corrected; `candidate_design.py` defines the candidate | The model shifts only the printed patch copper. |
| XPD was quoted at broadside only | `beam_xpd.py` | Confirmed: inside the beam, port 2's H-plane co/cross ratio is 19–21 dB in both designs. |
| The noise analysis was overstated; "ceiling"; "prototype between two solutions" | Wording corrected above | — |
| Tolerances were varied one at a time; port 1 has a thin-spacer margin of 0.3 dB | `batch_f9.py` (combined errors on the 3.5 GHz mesh) was stopped, because that mesh setting is now in doubt. The thin-spacer match was re-checked on the strict mesh (f13). | See below. |

### Isolation depends on how the mesh is adapted

Like-for-like pairs: same settings and same mesh path for the main design and the candidate, hardware model unless stated (`paired.py`).

| Setting | Mesh | Worst isolation, main / candidate | Band average (rms S21), main / candidate |
| :--- | :--- | :---: | :---: |
| Design model, 2nd order, adapted at 3.5 GHz | 1 | 46.8 / 51.3 dB (+4.6) | 48.4 / 52.4 dB (+4.0) |
| Design model, 2nd order, adapted at 3.5 GHz | 2 | 45.9 / 51.1 dB (+5.1) | 47.5 / 53.0 dB (+5.6) |
| Hardware model, 2nd order, adapted at 3.5 GHz | 1 | 47.3 / 52.1 dB (+4.7) | 49.4 / 53.5 dB (+4.2) |
| Hardware model, 2nd order, adapted at 3.5 GHz | 2 | 46.3 / 54.6 dB (+8.4) | 48.1 / 55.4 dB (+7.3) |
| **Hardware model, 2nd order, adapted at 3 frequencies, 2 converged passes** | 1 | **36.3 / 46.3 dB (+10.1)** | 37.1 / 48.3 dB (+11.2) |
| **Hardware model, 2nd order, adapted at 3 frequencies, 2 converged passes** | 2 | **36.0 / 38.8 dB (+2.8)** | 36.6 / 39.2 dB (+2.6) |

Ablation on the strict mesh (`factorial.py mf`), hardware model:

| Case | Worst isolation | Worst S11 / S22 |
| :--- | :---: | :---: |
| Main design (two meshes) | 36.0–36.3 dB | −11.50 to −11.82 / −16.80 to −17.19 dB |
| Dummy coax only | 39.8 dB | −11.75 / −16.37 dB |
| Patch offset −0.45 mm only | 41.2 dB | −11.71 / −17.55 dB |
| Both (candidate, two meshes) | 38.8–46.3 dB | −12.04 to −12.18 / −17.18 to −17.34 dB |

What this shows:
- **The two mesh settings give systematically different isolation.** For the main design, meshes adapted at 3.5 GHz only (35–41k tetrahedra) give 46–47 dB; the strict meshes (46–54k) give 36 dB, repeatable to 0.3 dB on two mesh paths. The strict meshes are larger and adapted where the worst isolation occurs. They need two converged passes, and at 36 dB |S21| ≈ 0.015 is several times their convergence step. They are therefore the more trustworthy of the two, but still not a converged answer: the next step up exceeds the Student limit.
- **On the strict mesh, the candidate is not repeatable:** 46.3 and 38.8 dB on two mesh paths.
- **Every like-for-like comparison favours the candidate,** by 2.6 to 11 dB. On the strict mesh, each modification alone also beats the main design (dummy +3.5 dB, offset +5 dB). Which combination is best cannot be resolved with this solver: on the 3.5 GHz meshes only the combination helped; on the strict mesh each part helps alone.

### What this means for the main design (not changed here)

The main design's documented isolation (≥ 43.3 dB, first-order elements, adapted at 3.5 GHz) and the paper's "at least 43 dB" are not supported by the strictest solution this licence allows, which gives about 36 dB in the hardware model. Until the design is measured, or solved on a licence without the mesh limit, its simulated isolation should be treated as somewhere between about 36 and 47 dB depending on solver settings. On the strict mesh its match is −11.5 to −11.8 / −16.8 to −17.2 dB, better than on the 3.5 GHz-only second-order mesh. The main-design files and documents were not edited.

### Thin spacer on the strict mesh

| Case (spacer 3.75 mm, hardware model) | Worst S11 / S22 | Worst isolation |
| :--- | :---: | :---: |
| Main design | −11.09 / −16.04 dB | 43.1 dB |
| Candidate | −11.26 / −15.34 dB | 45.8 dB |

On the strict mesh both designs keep about 1.1–1.3 dB of port-1 match margin with a 0.25 mm thin spacer. The 0.2–0.3 dB margins found on the 3.5 GHz-only second-order meshes (batches v1, f7) were a band-edge mesh effect. The main design's isolation moves from 36 dB at the nominal spacer to 43 dB at the thin one, another sign of how sensitive isolation is at this level.

### Conclusions of 17 October (superseded by Release validation)

1. **The modifications improve isolation in every comparison made,** by about 3 to 11 dB, but **the absolute isolation of either design cannot be pinned down** with the Student licence: about 36–55 dB depending on the mesh. No "> 50 dB" claim is supported.
2. **The mechanism is not resolved.** It is unknown whether the dummy, the offset or the combination matters most. The offset alone costs nothing in hardware (a shift in the patch artwork); the dummy adds a part.
3. **The decisive next step is outside this licence:** solve both designs without the mesh limit (a full or academic HFSS licence) until S21 stops changing, or build and measure the main design and the candidate on the same fixture.
4. **Prior art:** US3041606A (Collins Radio, 1962) already uses passive dummy coax lines mirroring real ones to balance induced currents and decouple two orthogonally polarized antennas. The dummy-coax principle is not new. Any patent claim would have to rest on the specific combination, and an examiner would likely treat it as known balancing plus routine tuning.
5. **Matching is not the problem:** on the strict mesh both designs cover n78 with about 1.1–1.8 dB of port-1 margin, including the thin-spacer case.

## Not done yet (17 October; superseded by Release validation)

- A solution of both designs without the Student mesh limit, refined until the complex S21 stops changing (the review suggests below about 1 × 10⁻⁴ across the band).
- A measured comparison of the main design and the candidate on the same fixture and cables. Building the candidate's feed board with the dummy coax removable, and the patch offset in the artwork, would allow dummy on/off and offset on/off to be measured.
- Fabrication files for the candidate (the main fabrication package is untouched).
- Combined tolerance cases and FR4 permittivity on the strict mesh (`batch_f9.py` was written for the 3.5 GHz mesh and stopped).
