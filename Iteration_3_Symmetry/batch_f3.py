# Batch f3: the f1 questions again, with second-order elements (batch f2: about 1e-3 rms mesh noise in S21, against
# 1-5e-3 with first-order elements). Reference: f2_bo2 / f2_bo2_pr18 (same settings, two mesh paths).
BATCH_NAME = "f3"
BO2 = "SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\n"
DC = "DUMMY_COAX = True\n"
VARIANTS = [
    ("f3_dcoax_pr18", BO2 + DC + "SETUP_PERCENT_REFINEMENT = 18"),        # dummy coax on a second mesh path
    ("f3_lumped", BO2 + 'PORT_MODEL = "lumped"'),                          # no coax at all: the ceiling
    ("f3_dcoax_dstrip", BO2 + DC + 'DUMMY_STRIP = "gap"'),                 # dummy coax + floating dummy strip
    ("f3_dcoax_short", BO2 + DC + 'DUMMY_STRIP = "short"'),                # dummy strip joined to the dummy shield
    ("f3_dstrip", BO2 + 'DUMMY_STRIP = "gap"'),                            # dummy strip only
    ("f3_dcoax_ext1", BO2 + DC + 'HARDWARE_VARS = [(k, "1mm" if k == "coax_ext" else v) for k, v in HARDWARE_VARS]'),
]
