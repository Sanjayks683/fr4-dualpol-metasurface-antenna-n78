# Direct FR4 Port of the Rogers Geometry (superseded)

These files come from the first FR4 conversion: the original Rogers Iteration 1 geometry (±45° slots crossed by the feeds at 45°, CDGR at the origin, patch directly on 1.6 mm FR4), with dimensions scaled for FR4. Mesh converged (Max ΔS 0.0138, 28,026 tetrahedra).

| Metric (3.5 GHz) | Value |
| :--- | :---: |
| S11 / S22 | −3.08 / −3.09 dB (never below −7 dB in 2.8–4.2 GHz) |
| Isolation | 26.9 dB |
| Peak realized gain | 0.47 dBi |
| Radiation / total efficiency | 44.0% / 22.3% |

Diagnostic runs showed the port and feed were sound (slots shrunk to 0.2 mm gave S11 ≈ −0.7 dB) and that removing the metasurface did not change the −3 dB response, so the mismatch came from the slot-to-feed coupling geometry. This led to the redesign in the parent folder. Kept for comparison only.
