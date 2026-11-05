# ==============================================================================
# Iteration 3 candidate design (IronPython 2.7, executed after sym_design_values.py)
# The main design plus:
#   - DUMMY_COAX: a passive mirror of port 1's coax on the +x side (no signal, via-stitched ground strip)
#   - patch_dx = -0.45 mm: the PRINTED patch copper shifted 0.45 mm toward -x on the patch board; the board's FR4
#     outline and screw holes are not moved (this is exactly what Build_Symmetry.py models)
#   - stub1_l = 6.0 mm (main design 5.5 mm), from 18 Oct 2026: port 1's open stub lengthened 0.5 mm to restore its
#     match margin under a thin spacer combined with low FR4 permittivity (port1_retune_screen.py, batch_g3: the
#     stacked case goes from -9.43 dB, failing n78, to -10.68 dB). Runs before batch_g3 (p8_*, g1, g2) used 5.5 mm and
#     pin it explicitly so they stay reproducible.
# Use it as a batch override:  'execfile(r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\candidate_design.py")'
# Hardware model and solver settings are added separately by each batch.
# ==============================================================================
DUMMY_COAX = True
DUMMY_STRIP = "none"
P1_ROUTE = "side"
HARDWARE_VARS = [(k, {"patch_dx": "-0.45mm"}.get(k, v)) for k, v in HARDWARE_VARS]
DESIGN_VARS = [(k, {"stub1_l": "6mm"}.get(k, v)) for k, v in DESIGN_VARS]
