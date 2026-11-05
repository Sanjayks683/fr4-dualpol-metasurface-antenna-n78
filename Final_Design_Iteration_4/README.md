# Final design: Iteration 4 of the FR4 dual-polarized n78 antenna

This folder holds every file of the final design: the HFSS project, the simulation results, the figures, the production package (board files, parts list, assembly drawing, measurement kit) and the scripts that built and checked it.

The design is a two-port, dual linearly polarized aperture-coupled patch antenna with a 3 × 3 metasurface, built on 0.8 mm FR4, 70 × 70 × 11.15 mm, for 5G NR n78 (3.3–3.8 GHz). It is fed by two single-ended semi-rigid coax lines, with a passive mirror cable and a −0.85 mm printed patch offset. Iteration 4 answered the second review's request for −20 dB reflection dips with the isolation kept at its best.

**Status:** simulated and ready to manufacture (production package checked 22/22 against the solved HFSS model). It has not been built or measured yet, so every value below is simulated.

## Results (simulated, HFSS hardware model)

| Quantity (3.3–3.8 GHz) | Value |
| :--- | :--- |
| Reflection dip, port 1 / port 2 | **−20.83 dB at 3.70 GHz / −21.42 dB at 3.38 GHz** |
| Worst S11 / S22 across n78 | −12.04 / −15.99 dB |
| −10 dB band, port 1 / port 2 | 3.205–3.905 GHz (19.7%) / 3.185 GHz to beyond the 4.2 GHz sweep (≥ 27.5%) |
| Port isolation | **≥ 51 dB** (53.2 dB nominal; depends on the radiation boundary by a few dB) |
| Over 19 tolerance cases | both ports matched in every case; isolation 50.7–61.5 dB |
| Peak realized gain, port 1 / port 2 | 8.01–8.78 / 7.80–8.73 dBi |
| Radiation efficiency, port 1 / port 2 | 83.7–88.9% / 88.0–90.6% |
| Cross-polarization | ≥ 44.5 dB at broadside; ≥ 19.9 dB inside the 3 dB beam |

Full results, tolerances, the fabrication check and the limitations are in [production/DESIGN_REPORT.md](production/DESIGN_REPORT.md).

## Contents

| Path | What it is |
| :--- | :--- |
| [production/](production/README.md) | **Ready to order:** Gerber zips for the three boards, `bill_of_materials.csv`, `assembly_drawing.pdf`, `DESIGN_REPORT.md`, figures, the measurement kit (`measurement/compare_measured.py`) and the scripts that generate and verify the package |
| `hfss/Sym_i4_final_dx085.aedt` | The solved HFSS project: hardware model, ports renormalised to 50 Ω, reports `Reflection_S11_S22` and `Isolation_S12` |
| `results/phase7/i4_final_dx085/` | Nominal run: Touchstone S-parameters, far-field cuts and 3D patterns, gain and efficiency, metrics, plots |
| `results/i4g/`, `i4h/`, `i4i/`, `i4j/` | 19 tolerance runs, mesh-path runs, PCB fabrication check, stub trims and air-box runs (each `.s2p` with its `.conv` convergence log) |
| `results/*.json` | Summaries: `validation_i4_final_dx085.json` (nominal, tolerances, mesh), `fab_check_i4i.json`, `fab_model_i4i.json` (circuit-model predictions), `box_echo_fit.json` |
| `figures/` | Separate S11/S22 and S12 plots (PNG and PDF), the combined S-parameter plot, and the comparison with the released design |
| `final_dimensions.csv` | Every dimension of the solved project, with the released design's value and what changed |
| [scripts/](scripts/README.md) | The scripts that built, solved and analysed the design (reference copies) |
| `docs/CHECKPOINT.md` | The Iteration 4 development log: targets, every batch, decisions |
| `MANIFEST.csv`, `collect_final_design.py` | Every file with its size, SHA-256 and source; the script that collects this folder and checks the copies |

## Opening the HFSS project

Open `hfss/Sym_i4_final_dx085.aedt` in Ansys Electronics Desktop 2025 R2 or newer (the project was saved by 2025 R2; older versions cannot open it reliably). The solution data (`Sym_i4_final_dx085.aedtresults`, 432 MB) sits next to the project on the original computer, so it opens as solved. GitHub does not hold it (`.gitignore`); on a fresh copy, run **HFSS → Analyze All** (about 35–45 minutes) to regenerate it. All exported results are in `results/` either way.

## Building and testing

Follow [production/README.md](production/README.md). The essentials:
- **Feed board:** order it as 0.8 ± 0.05 mm, or measure the delivered boards.
- **Spacers:** 4.0 mm and 4.75 mm, all nylon hardware.
- **Mirror cable:** a 32.0 mm copper rod.
- **If port 1 misses n78 near 3.3 GHz:** the README's stub-trim procedure restores it.
- **Isolation measurement:** follow the README's cable precautions before quoting an isolation figure.

## Where the files came from

The folder was collected on 5 November 2026 by `collect_final_design.py`:
- The production package was moved here from `Iteration_4_Matching/production` (git keeps its history).
- Everything else is a copy, checked byte for byte against its source, of `Iteration_4_Matching/` (development: every batch, screen and dead end) and `_sym_work/` (HFSS working projects, not in git). Those folders keep working unchanged.
- To refresh the copies after a source changes, re-run `py -3.11 Final_Design_Iteration_4\collect_final_design.py`.

The previous release (Iteration 3: 54 dB isolation, −13.7 / −19.4 dB dips) remains orderable in [Iteration_3_Symmetry/production](../Iteration_3_Symmetry/production/README.md).
