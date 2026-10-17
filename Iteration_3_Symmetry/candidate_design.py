# ==============================================================================
# Iteration 3 candidate design (IronPython 2.7, executed after sym_design_values.py)
# The main design plus:
#   - DUMMY_COAX: a passive mirror of port 1's coax on the +x side (no signal, via-stitched ground strip)
#   - patch_dx = -0.45 mm: the PRINTED patch copper shifted 0.45 mm toward -x on the patch board; the board's FR4
#     outline and screw holes are not moved (this is exactly what Build_Symmetry.py models)
# Use it as a batch override:  'execfile(r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\candidate_design.py")'
# Hardware model and solver settings are added separately by each batch.
# ==============================================================================
DUMMY_COAX = True
DUMMY_STRIP = "none"
P1_ROUTE = "side"
HARDWARE_VARS = [(k, {"patch_dx": "-0.45mm"}.get(k, v)) for k, v in HARDWARE_VARS]
