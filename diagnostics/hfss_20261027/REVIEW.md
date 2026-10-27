# HFSS consistency audit 27 October 2026

This audit inspects the current saved projects, native HFSS geometry and validation, exported solution data, fabrication artwork and assembly specifications. Original projects and archived release results are preserved. Verification solves run only on copies under `_sym_work/a27_main` and `_sym_work/a27_domain`.

## Evidence and method

- `manifest.json` records SHA-256 hashes of the original three project files and their result files before inspection.
- `native_audit_normalized.json` records native HFSS object groups, evaluated object bounds, materials, variables, excitations, validation return values and saved-solution export status. The raw IronPython output is retained separately; its .NET Boolean literals were normalized to valid JSON without changing their meaning.
- `release_checks.json` independently recomputes 22 archived release/tolerance cases and checks measurement-reference copies and production ZIP contents.
- `consistency_checks.json` compares native geometry with parsed copper/drill artwork and records model-to-manufacturing approximations.
- `solve_status.json`, `solve_verification.log` and `solve_comparison.json` record the separate verification solves and their analysis when complete.

## Geometry and setup verified

All three inspected designs pass native HFSS validation. There are two single-mode wave-port excitations, with no unclassified or non-model objects. The current unbacked design has 32 solids and 13 sheets. The reflector variant adds its reflector sheet; the remaining antenna object properties and evaluated bounds agree exactly, apart from the intentionally enlarged downward air region.

| Quantity | Evaluated HFSS value |
|---|---|
| FR4 boards | Three 70 x 70 x 0.8 mm boards; relative permittivity 4.4, loss tangent 0.02 |
| Ground to patch gap | 4.0 mm |
| Patch carrier to metasurface gap | 4.5 mm |
| Patch | 29.25 x 27.0 mm, centre x = -0.45 mm |
| Port 1 / port 2 open stub | 6.0 / 3.75 mm |
| Port 1 / port 2 junction to slot | 9.5 / 5.0 mm |
| Metasurface | Nine cells, each 9.0 x 9.5 mm, 0.5 mm inter-cell gaps |
| Printed copper boundary | Copper, 35 um thickness, 1 um roughness |
| Supports | Nylon PA66, relative permittivity 3.2, loss tangent 0.02 |
| Adaptive setup | 3.3 / 3.55 / 3.8 GHz, Delta S 0.005 at each frequency, two converged passes, second-order elements |
| Network sweep | 2.8 to 4.2 GHz, 5 MHz output steps, interpolating |
| Field sweep | 3.3 to 3.8 GHz, 0.1 GHz steps, discrete with saved fields |

The parsed fabrication files reproduce the patch position and dimensions, all nine metasurface cells, the 6.0 mm port-1 stub, port-2 stub end, port-2 pad width and 3 mm mirror strip width. The mounting drill pattern is four 3.2 mm holes at (+/-31, +/-31) mm. Each production ZIP matches its loose files and passes CRC checks. This is a geometric/data consistency check, not a board-house DFM approval.

## Confirmed inconsistencies

### Mirror conductor specification

Native HFSS evaluates the nominal and round mirror conductors from **x = 10.5 to 46.0 mm**, a length of **35.5 mm** and an **11 mm overhang** beyond the +35 mm board edge. Both saved-model geometry and build-code expressions include the additional 1 mm. The production BOM, assembly drawing and course report instead describe **34.5 mm**, ending at x = 45 mm with a 10 mm overhang.

The length discrepancy is real; it is not a rounding convention. The model's coax wave-port reference plane is at +/-45 mm, while the outer shield backing extends to +/-46 mm. The mirror conductor reproduces that shield envelope. Retaining the validated geometry requires specifying a 35.5 mm mirror rod and showing the 11 mm overhang in the assembly/report. Choosing a 34.5 mm rod instead requires assessing that changed geometry before assigning it the existing results.

### Current main project solution state

At the start of the audit, the current `_sym_work/Sym_p9_final.aedt` has **zero available solved variations** for `Setup1:Sweep1`. HFSS rejects a network export with: "Solution data is not available. It was either not solved or was made invalid by subsequent design changes." Its convergence export contains N/A pass data. It is not a valid saved solved-data source in that state, although geometry validation passes.

The current reflector-15 and round-conductor projects each have a valid solved variation. New exports from their isolated copies match the archived complex S-parameters to within 1e-12. The archived main release exports remain intact and reproduce their release summary. A fresh nominal solve is being performed on a copy to obtain a usable current solved project without replacing the user's original.

## Accuracy limitations and modelling approximations

- The nominal square coax shields, centre pins and vias are PEC; finite conductivity and roughness apply to the printed metal. The round-shield case uses copper shields, explicit ground strips and fillets, while retaining some simplified pin/via geometry. Calling either model an exact manufactured assembly would overstate its scope.
- The HFSS ground sheet spans +/-35 mm. The Gerber ground copper spans +/-34.75 mm, with an orientation chamfer and manufacturing clearances. The substrate is square in nominal HFSS; the fabricated board outline has a 2 mm corner chamfer. Dielectric screw cut-outs and ground-hole clearances also differ from the fabrication drill/copper-clearance dimensions. These are additional manufacturing approximations; the round-shield case does not isolate all of them.
- The optional reflector is an aluminum impedance sheet, with a 35 um effective conductor thickness in the boundary condition. The BOM's 1.5 mm plate is a mechanically thicker realization; its edge geometry is not represented as a 1.5 mm solid.
- The nominal radiation box is 27 mm beyond the board edge but only **16 mm beyond the outer shield/rod ends**. At 3.3 GHz, a quarter wavelength is about 22.7 mm. Ansys recommends roughly a quarter wavelength from radiating sources, while allowing closer boundaries where radiation is weak. Because the outer-conductor currents matter to the isolation mechanism, a larger-air-box sensitivity check is warranted. The observation alone does not prove an error. A second solve changes only air padding from 27 to 39 mm, giving at least 28 mm clearance to the conductor tips.
- The archived nominal isolation is 53.963 dB; a converged finer mesh gives 53.24 dB. The 55.42 dB alternative refinement path did not converge and is a sensitivity result, not an accuracy sign-off. Global Delta S is not an error bound on a coupling magnitude near 0.002.
- No prototype measurements are present in the final measurement-data folder. Real external cables and reassembly variation remain experimental validation tasks.

Ansys radiation-boundary guidance: https://ansyshelp.ansys.com/public/Views/Secured/Electronics/v242/en/Subsystems/HFSS/Content/HFSS/AssigningRadiationBoundaries.htm

## Archived results cross-check

All 22 archived release and tolerance cases agree with the release summary within its stated rounding, and all archived released cases converged. The nominal network gives worst S11/S22 of -11.7127/-13.8541 dB and minimum isolation of 53.9630 dB. All 19 tolerance cases retain n78 matching; the weakest S11 is -10.2398 dB. Nominal peak realized gain is 7.66-8.77 dBi, radiation efficiency 86.2-90.2%, and minimum principal-cut local beam XPD is 19.42 dB. These are simulated values.

The 15 mm reflector is a separate configuration: minimum isolation 48.06 dB, gain 8.26-9.26 dBi and front-to-back ratio 17.8-30.7 dB. Those gain values must not be paired with the unbacked design's 53.96 dB isolation as one antenna configuration.

## Verification solve outcome

The fresh nominal re-solve acquired the Student solver license and reached pass 7 (19,659 elements), but did not converge. HFSS then reported `hf3d exited with code 259` at 17:25:50. The audit AEDT process exited before completing the Phase 7 exports. The cause of that process exit is not established by this audit; it is not evidence by itself of an antenna geometry failure. There is no completed fresh result to compare with the archived release.

A separate interactive Ansys session subsequently opened and began solving the original main project. It was left running. The planned 39 mm air-padding case was not started, to avoid competing for the single Student solver seat. Therefore, this audit does **not** establish radiation-domain independence or claim successful fresh nominal convergence.

Original `.aedt` files still match their pre-audit hashes. The isolated audit copies and their incomplete new solution data remain separate from the production release.

## Verdict and required reconciliation

**The core RF geometry and archived performance data are internally consistent, but the project cannot be signed off as entirely consistent and numerically revalidated in its current saved-data and manufacturing-description state.**

1. Retain the validated 35.5 mm mirror-conductor geometry and reconcile the BOM, assembly drawing and report to that dimension, or revalidate a deliberate change to 34.5 mm. Do not mix their dimensions and results.
2. Finish a full main-project solve and verify the saved sweep, convergence and per-port field exports before calling the current `.aedt` a solved final deliverable. The archived release exports remain the supported source of the existing report results.
3. Complete a radiation-domain sensitivity check before assigning strong precision to the 54 dB isolation. Report any nonconverged case separately.
4. State the PCB edge, hole, coax and reflector-sheet simplifications as model limitations. The existing round-conductor sensitivity run does not model every physical manufacturing detail.
5. Keep the unbacked and reflector performance tables separate. Physical measurements, including cable/reassembly controls, remain necessary to establish experimental performance.

No critical geometry or port-definition error was found by native HFSS validation. This is a bounded audit result, not a guarantee that the manufactured antenna will reproduce the simulated isolation.
