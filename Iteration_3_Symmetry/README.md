# Iteration 3: Symmetry Restoration (experiment)

**Goal:** raise the worst-case port isolation across n78 from about 46 dB toward 50 dB or more, still with single-ended feeds. This would be a result no published single-ended design reports over a wide band.

**This folder is separate from the main design.** The main design, `..\fr4_design_values.py`, `..\Build_Dual_Polarized_Patch.py`, `..\Project_FR4.aedt` and everything in `..\Iteration_1_FR4\`, is not changed by anything here. If the experiment fails, the main design stays ready for fabrication as it is.

## How it works

The isolation comes from parity. Port 1's field is odd about the x = 0 symmetry plane and port 2's is even, so an exact mirror-symmetric antenna could not couple them. The only parts that are not mirror-symmetric are port 1's microstrip and its coax, which come in from the −x side. The experiment adds passive mirror copies of those parts on the +x side. They carry no signal, and their only job is to restore the symmetry.

## Files

| File | What it is |
| :--- | :--- |
| `sym_design_values.py` | Copy of the main values file. It adds the `DUMMY_COAX` / `DUMMY_STRIP` switches, the `dummy_gap` dimension and `SETUP_*` mesh settings. Its defaults build exactly the main design. |
| `Build_Symmetry.py` | Copy of the main build script, plus the dummy parts and the mesh settings. |
| `Phase7_Symmetry.py` | Copy of the main far-field script, reading the values file in this folder. |
| `run_batch.py` | IronPython batch runner. For each variant it builds, solves the S-parameter sweep and exports to `results\<batch>\`. |
| `batch_f1.py` … `batch_f7.py`, `batch_v1.py` | Variant lists (each file says what its batch tests). |
| `run_phase7.py` | Builds and runs the full Phase 7 far-field export for chosen variants, into `results\phase7\`. |
| `summarize.py` | Match, isolation and the complex change in S21 against a reference run. |
| `noise_check.py` | Compares complex S21 between runs, to separate real changes from mesh noise. |
| `trim_model.py` | Per-frequency linear/quadratic model of S21 against the board offsets; finds the best trim. |
| `route_launch_scan.py` | Port-1 launch scan for the symmetric routing, using the main design's fitted launch model (read-only). |
| `sketch_feed.py`, `plot_isolation.py` | `feed_routing.png` and `isolation_comparison.png`. |

The trimmed design is: `DUMMY_COAX = True`, plus `patch_dx = -0.45mm` in `HARDWARE_VARS`, with the rest unchanged from the main design.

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

At 46 dB, |S21| is about 0.005, below the adaptive-mesh target (ΔS ≤ 0.01). In the main design's assembly-tolerance runs (`..\Iteration_1_FR4\prefab_check\assembly_tolerance\`, hardware model), offsets that keep the mirror symmetry changed the complex S21 by 62–89% of its own size. Offsets that break the symmetry changed it by 22–68%. Run-to-run differences of a few dB at this level can therefore be mesh noise rather than physics.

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
| No coax at all (lumped ports): the ceiling | −9.52 / −10.60 dB | **54.1 dB** | 54.1 / 54.2 / 54.9 / 56.3 / 58.4 / 62.1 |

- **The dummy coax gives a repeatable +3 dB** in worst-case isolation (five runs, 48.3–49.9 dB). The dummy strip adds nothing.
- **The cable beyond the board edge is not the problem;** the coax lying under the board is.
- **A passive dummy recovers only about 3 of the 7–8 dB the cables cost.** It mirrors the cable's shape but not the current that the launch drives onto port 1's shield. The cleaner fix is to put port 1's cable on the symmetry line itself (batch f4).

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

**Every case keeps at least 51.7 dB across n78,** about 5–6 dB above the main design, with the same match margins. The ±0.15 mm offset tolerance is wider than M3 screws in 3.2 mm holes need, so the patch offset can be set by where the patch board's holes are drilled; no adjustable trim is required.

### Far field: trimmed design against the main design

Both designs solved with `run_phase7.py` (hardware model, second-order elements) and evaluated with `..\Iteration_1_FR4\generate_all_champion_plots.py`. Full exports, metrics and plots are in `results\phase7\p7_trim1_hw\` and `results\phase7\p7_current_hw\`.

| Metric (3.3–3.8 GHz) | Main design | Trimmed design |
| :--- | :---: | :---: |
| Worst S11 / S22 | −11.07 / −14.00 dB | −11.35 / −14.02 dB |
| Worst isolation | 47.3 dB | **52.1 dB** |
| Realized gain P1 / P2 | 8.05–8.29 / 7.73–8.73 dBi | 8.15–8.50 / 7.68–8.76 dBi |
| Radiation efficiency P1 / P2 | 86.4–89.6 / 87.3–90.2% | 86.4–89.6 / 87.3–90.3% |
| Broadside XPD P1 / P2 | ≥ 38.6 / ≥ 38.9 dB | **≥ 48.8 / ≥ 45.9 dB** |
| F/B P1 / P2 | 10.7–13.6 / 9.6–10.7 dB | 10.9–13.2 / 9.6–10.6 dB |
| HPBW E / H at 3.5 GHz | 54–56° / 70–72° | 54° / 72° |

The trim costs nothing elsewhere. Gain, efficiency, front-to-back ratio and beamwidth are unchanged, and port-1 gain rises 0.1–0.2 dB. **Broadside cross-polarization improves by 7–10 dB.** That is the same parity improvement seen from the radiation side: a purer odd/even split means less coupling between the ports and less cross-polarization.

The second-order solution also gives the main design about 2.5 points less radiation efficiency (86–90%) and 0.1–0.25 dB less gain than its documented first-order values (89–93%, 7.9–8.8 dBi). Expect the prototype to fall between the two.

## Conclusions

1. **The idea works in simulation.** A passive dummy coax, mirroring port 1's coax about the symmetry plane, plus a −0.45 mm x offset of the patch board raise the worst-case isolation across n78 from 46–47 dB to **52–55 dB** in the hardware model. It stays at **≥ 51.7 dB** with the patch offset off by ±0.15 mm or the spacer off by ±0.25 mm. Match, gain, efficiency and front-to-back ratio are unchanged, and broadside XPD improves by 7–10 dB.
2. **What does not work:** a mirrored dummy microstrip (no effect); routing port 1's cable along the symmetry line (−4 dB, because the longer microstrip adds asymmetry); trimming with the metasurface board (its effect is 90° out of phase with the residual coupling).
3. **Mechanism:** the leftover coupling comes mostly from port 1's coax lying under the board, not from the microstrip. Without coaxes the ceiling is about 54 dB. The dummy removes part of the cable's asymmetry. The patch offset adds a small, deliberate asymmetry whose coupling is nearly opposite in phase to what remains.
4. **Simulation accuracy:** isolation above about 45 dB needs second-order elements in the Student edition. First-order results vary ±3 dB from mesh to mesh at that level.
5. **The main design is unchanged** and still ready to build. On the more accurate solver it covers n78 with 46–47 dB isolation; its thin-spacer case keeps only 0.2 dB of port-1 match margin.

## Not done yet

- Fabrication files for this design: the dummy coax's ground strip and vias on the feed board, and the patch board's mounting holes moved by 0.45 mm. The main fabrication package is untouched.
- A measured prototype. Isolation above 50 dB is sensitive to how the cables are routed and to assembly; the result has to be measured.
- A prior-art search on the dummy-coax and offset-trim combination before any patent filing.

## Result folders

Each `results\<batch>\` holds that batch's Touchstone and convergence files, its log and `<batch>_summary.csv`, plus copies of the reference runs it was compared against.
