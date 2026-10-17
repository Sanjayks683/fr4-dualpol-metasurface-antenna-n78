# Batch f12: one step further up the convergence ladder. The 3-frequency mesh of f11 (dS 0.005, two converged
# passes, 46-52k tetrahedra) gave the main design 36.0-36.3 dB on two mesh paths, against 46-47 dB on the
# 3.5 GHz-only mesh. Tightening to dS 0.003 (mesh near the Student limit of roughly 70k) shows whether ~36 dB holds.
BATCH_NAME = "f12"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.003\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 24\n'
        'SETUP_MAX_TET_INCREASE = 3500\n')
VARIANTS = [
    ("f12_base_fine", BASE),
    ("f12_cand_fine", BASE + CAND),
]
