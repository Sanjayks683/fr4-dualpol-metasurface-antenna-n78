# Batch g6: paper checks on the released design (port-1 stub 6.0 mm), corrected multi-frequency settings.
#   1. Numerical accuracy of the isolation on the FIXED nominal geometry: the same model solved along different mesh
#      paths (tighter dS, three converged passes, coarser-step refinement). The g3/g4/g5 spread changes the geometry,
#      so it is a sensitivity study, not a numerical error estimate (audit_20261019).
#   2. Four-way ablation at the released 6.0 mm stub (g1 used 5.5 mm): neither feature / mirror cable only / patch
#      offset only; "both" is g3_s60 (= p9_final).
# Every mesh stays under the Student limit (64,130 was rejected): at most ~58.5k (17 passes x 3200) or ~56.8k
# (12 passes x 4500 from the ~7.3k initial mesh).
BATCH_NAME = "g6"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
SET = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
       'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
       'SETUP_MAX_TET_INCREASE = 3200\n')
S60 = 'DESIGN_VARS = [(k, "6mm" if k == "stub1_l" else v) for k, v in DESIGN_VARS]\n'

VARIANTS = [
    # mesh-path study, nominal released geometry
    ("g6_mesh_ds0025", SET + CAND + 'SETUP_MAX_DELTA_S = 0.0025\nSETUP_MAX_PASSES = 17\n'),
    ("g6_mesh_3conv", SET + CAND + 'SETUP_MIN_CONVERGED = 3\nSETUP_MAX_PASSES = 17\n'),
    ("g6_mesh_r30", SET + CAND + 'SETUP_PERCENT_REFINEMENT = 30\nSETUP_MAX_TET_INCREASE = 4500\nSETUP_MAX_PASSES = 12\n'),
    # ablation at the released stub (no candidate_design.py: no mirror cable, no offset unless added)
    ("g6_abl_neither", SET + S60),
    ("g6_abl_dummy", SET + "DUMMY_COAX = True\n" + S60),
    ("g6_abl_offset", SET + 'HARDWARE_VARS = [(k, {"patch_dx": "-0.45mm"}.get(k, v)) for k, v in HARDWARE_VARS]\n' + S60),
]
