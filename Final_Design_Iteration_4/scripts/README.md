# Scripts of the final design (reference copies)

These are copies of the scripts that built, solved and checked the Iteration 4 design. They use the paths of the development folders (`Iteration_4_Matching\`, `Iteration_3_Symmetry\`, `_sym_work\`), so run them from there; the copies here show exactly how the results in `..\results` were made. The production package's own scripts (`..\production\*.py`) do run from this folder.

AEDT scripts run in the AEDT IronPython 2.7 interpreter, for example `ansysedtsv.exe -ng -RunScriptAndExit run_batch_i4.py`; the analysis scripts run in Python 3.11 (`py -3.11 <script>`).

| Script | Role | Produced |
| :--- | :--- | :--- |
| `Build_I4.py` | Parametric HFSS model (AEDT): the released design's builder plus the port-1 narrow section | every HFSS project |
| `run_phase7_i4.py`, `phase7_i4_variants.py` | Builds and solves the final design, exports S-parameters and far fields | `../results/phase7/i4_final_dx085` |
| `run_batch_i4.py` | Batch runner: builds and solves each variant of a batch file | the batch results |
| `batch_i4g.py` | 19 tolerance and as-built cases | `../results/i4g` |
| `batch_i4h.py` | Mesh paths on the nominal geometry | `../results/i4h` |
| `batch_i4i.py` | PCB fabrication and launch tolerances, air box 40 mm, finer mesh | `../results/i4i` |
| `batch_i4j.py` | Port-1 stub trims on the thin board, air box 50 mm | `../results/i4j` |
| `i4_summary.py` | Validation summary against the targets | `../results/validation_i4_final_dx085.json` |
| `fab_check_summary.py` | Fabrication, boundary and mesh check summary | `../results/fab_check_i4i.json` |
| `box_echo_fit.py` | Air-box study: one-echo fit over the three box sizes | `../results/box_echo_fit.json` |
| `plot_separate_sparams.py` | Separate S11/S22 and S12 plots | `../figures/` |
| `renorm_ports_50.py`, `add_separate_reports.py`, `open_final_gui.py` | HFSS window helpers: 50 Ω port renormalisation, the two reports, open and Analyze All | the reports in `../hfss/Sym_i4_final_dx085.aedt` |
| `circuit_model/fab_sensitivity_model.py` | HFSS-calibrated circuit model: fabrication sensitivity, stub trim and re-centre tables (predictions written before the HFSS check) | `../results/fab_model_i4i.json` |
| `circuit_model/feasibility_screen.py`, `phaseA_select.py`, `phaseA_candidates.py`, `launch_model.py` | The circuit model's line, stub and coax-launch models and the screening that found the Iteration 4 feed | — |
| `iteration3_base/fr4_design_values.py`, `sym_design_values.py`, `candidate_design.py` | Base values: main design → mirror cable and offset (released design); Iteration 4 overrides them (`batch_*.py`, `NOMINAL`) | — |
| `iteration3_base/Phase7_Symmetry.py` | Far-field and S-parameter export used by `run_phase7_i4.py` | — |
