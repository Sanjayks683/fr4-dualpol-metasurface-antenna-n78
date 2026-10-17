# Batch f11: the candidate against the main design with the stricter mesh of f10: adapted at 3.3, 3.55 and 3.8 GHz,
# two consecutive converged passes (dS <= 0.005), second-order elements, hardware model. f10_cand_mf gave the
# candidate 46.3 dB at 3.8 GHz, far below the 52-55 dB of the 3.5 GHz-only meshes, so the comparison is repeated
# here like for like, on two mesh paths each, plus the dummy alone.
BATCH_NAME = "f11"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 20\n')
PR18 = "SETUP_PERCENT_REFINEMENT = 18\n"
VARIANTS = [
    ("f11_base_mf", BASE),
    ("f11_cand_mf_pr18", BASE + CAND + PR18),
    ("f11_base_mf_pr18", BASE + PR18),
    ("f11_dummy_mf", BASE + "DUMMY_COAX = True\n"),
]
