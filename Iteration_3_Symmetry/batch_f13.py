# Batch f13: the strict 3-frequency mesh (as f11) for the two missing ablation cases and for the thin-spacer match
# margin of both designs. f11_dummy_mf failed: its mesh grew to 64,130 tetrahedra, above the Student limit (which lies
# between 52k and 64k). Growth is capped here (3500 per pass, 16 passes, so at most about 60k); a run that stops before
# two converged passes is reported as such from its .conv file.
BATCH_NAME = "f13"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
        'SETUP_MAX_TET_INCREASE = 3500\n')
H375 = 'DESIGN_VARS = [(k, "3.75mm" if k == "air_h1" else val) for k, val in DESIGN_VARS]\n'
VARIANTS = [
    ("f13_dummy_mf", BASE + "DUMMY_COAX = True\n"),
    ("f13_offset_mf", BASE + 'HARDWARE_VARS = [(k, {"patch_dx": "-0.45mm"}.get(k, v)) for k, v in HARDWARE_VARS]\n'),
    ("f13_base_h375_mf", BASE + H375),
    ("f13_cand_h375_mf", BASE + CAND + H375),
]
