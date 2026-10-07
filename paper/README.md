# Conference-Paper Draft

`main.tex` is a 4–5 page IEEE conference draft (IEEEtran) presenting the antenna, its equivalent-circuit analysis and the hardware-model results. Every number comes from this project's HFSS results.

The places that need the measured prototype or your details are marked **[TODO: ...]** (10 in total):
- author names and affiliation;
- the measured results in the abstract, the measurement subsection and the conclusion;
- measured curves in the S-parameter, pattern and gain figures;
- measured values in the comparison table.

## Compiling

LaTeX is not installed on this machine. Upload `main.tex` and the `figures\` folder to Overleaf (or any TeX installation with IEEEtran) and compile with pdfLaTeX.

Regenerate the figures after any result changes:
```cmd
py -3.11 paper\make_paper_figures.py
```

| Figure | Content | Data source |
| :--- | :--- | :--- |
| `fig1_geometry` | Top view and stack-up (Fig. 1) | `fr4_design_values.py` |
| `fig_parity` | Ez under the patch, odd for port 1 and even for port 2 (Fig. 2) | `Iteration_1_FR4ield_plots\` (written by `plot_fields.py`, not by `make_paper_figures.py`) |
| `fig3_circuit` | Slot-plane impedance and stub prediction (Fig. 3) | `Iteration_1_FR4\circuit_model\` |
| `fig2_sparams` | S-parameters, hardware vs design model (Fig. 4) | `prefab_check\prefab`, `Iteration_1_FR4` |
| `fig4_patterns` | Co/cross patterns at 3.5 GHz (Fig. 5) | `prefab_check\prefab` |
| `fig5_gain_efficiency` | Realized gain and radiation efficiency (Fig. 6) | `prefab_check\prefab`, `Iteration_1_FR4` |

Colours use a palette validated for colour-vision deficiency, and every series also has its own line style, so the figures read in grayscale print.

## Before submitting

1. Add the measured results (see `Iteration_1_FR4\measurement\`); `compare_measured.py` produces the comparison plots.
2. Read the full texts of the closest papers ([novelty_assessment.md](../novelty_assessment.md), Section 4) and confirm their feed types and substrates.
3. Check the target conference's page limit and template version.
