# Field Plots: Isolation by Parity

These plots show directly why the two ports do not couple. The vertical electric field Ez in the air gap under the patch (z = 2 mm) is shown at 3.5 GHz with each port excited alone. It comes from the solved HFSS design model of the final design (coax feed).

![Parity](field_parity.png)

| Excited port | Share of \|Ez\|² that is odd about x = 0 | Share that is even |
| :--- | :---: | :---: |
| Port 1 | **99.95%** | 0.05% |
| Port 2 | 0.06% | **99.94%** |

- **Port 1** excites the x-directed patch mode: Ez changes sign across the symmetry plane.
- **Port 2** excites the y-directed patch mode: Ez is mirror-symmetric about the same plane.

A field that is odd about a plane cannot couple to one that is even about it, so the residual coupling can only come from the parts of the structure that break the symmetry. The 0.05–0.06% of wrong-parity field comes from the parts that are not symmetric: feed 1 and its coax, which run in from the −x edge. The original edge feed gave practically the same shares (99.94% and 99.95%).

The shares are computed by splitting the complex field E into its mirror-odd part (E(x) − E(−x))/2 and mirror-even part (E(x) + E(−x))/2 over a 0.5 mm grid covering ±20 mm.

## Reproduce

```cmd
"S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -ng -RunScriptAndExit "C:\Users\Slegion\Documents\Ansoft\Iteration_1_FR4\field_plots\export_fields.py"
py -3.11 Iteration_1_FR4\field_plots\plot_fields.py
```

`export_fields.py` uses the HFSS fields calculator (`ExportOnGrid`, complex Ez) on the solved `Project_FR4`. `plot_fields.py` writes `field_parity.png/.pdf`, copies it into `paper\figures\`, and saves the shares in `parity_metrics.json`.
