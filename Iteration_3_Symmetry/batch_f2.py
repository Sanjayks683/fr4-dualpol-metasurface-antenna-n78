# Batch f2: how accurately can the Student edition resolve isolation near 45-60 dB?
# Runs that differ from f1_ref / f1_dcoax only in mesh settings show the mesh noise in S21; the higher-order runs
# show whether a more accurate solution stays put. Defaults (sym_design_values.py, SETUP_* names): dS 0.01,
# 18 passes, 20% refinement, at most 4000 new tets per pass, first-order elements.
BATCH_NAME = "f2"
DC = "DUMMY_COAX = True\n"
BO2 = "SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005"
VARIANTS = [
    ("f2_pr18", "SETUP_PERCENT_REFINEMENT = 18"),                   # same geometry as f1_ref, other mesh path
    ("f2_tet3500", "SETUP_MAX_TET_INCREASE = 3500"),                # same geometry as f1_ref, other mesh path
    ("f2_dcoax_pr18", DC + "SETUP_PERCENT_REFINEMENT = 18"),        # same geometry as f1_dcoax, other mesh path
    ("f2_dcoax_tet3500", DC + "SETUP_MAX_TET_INCREASE = 3500"),     # same geometry as f1_dcoax, other mesh path
    ("f2_ds005", "SETUP_MAX_DELTA_S = 0.005\nSETUP_MAX_PASSES = 19"),  # finer first-order mesh (as r10)
    ("f2_bo2", BO2),                                                # second-order elements
    ("f2_bo2_pr18", BO2 + "\nSETUP_PERCENT_REFINEMENT = 18"),       # second order, other mesh path
    ("f2_dcoax_bo2", DC + BO2),                                     # dummy coax, second order
    ("f2_mixed", "SETUP_BASIS_ORDER = -1\nSETUP_MAX_DELTA_S = 0.005"),  # mixed-order elements
]
