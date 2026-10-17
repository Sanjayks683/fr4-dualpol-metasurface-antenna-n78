# Batch f10: first runs of the two new options, on the candidate (candidate_design.py), hardware model,
# second-order elements: round copper coax shields with explicit ground strips and solder fillets
# (COAX_SHAPE "round"), and mesh adaptation at three frequencies with two converged passes.
BATCH_NAME = "f10"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n')
MF = 'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 20\n'
VARIANTS = [
    ("f10_cand_round", BASE + CAND + 'COAX_SHAPE = "round"\n'),
    ("f10_cand_mf", BASE + CAND + MF),
]
