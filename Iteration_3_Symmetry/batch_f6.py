# Batch f6: check the trim model (trim_model.py) by solving the trimmed designs, each on two mesh paths.
# Dummy coax + patch board offset -0.45 mm (model: worst isolation 52.9 dB), and dummy coax + patch -0.75 mm +
# metasurface +0.55 mm (model: 56.0 dB, extrapolated beyond the +-0.5 mm runs). Second-order elements, design model.
BATCH_NAME = "f6"
BASE = "SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nDUMMY_COAX = True\n"
PR18 = "SETUP_PERCENT_REFINEMENT = 18\n"


def hv(**kw):
    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\n" % dict(kw)


T1 = hv(patch_dx="-0.45mm")
T2 = hv(patch_dx="-0.75mm", ms_dx="0.55mm")
VARIANTS = [
    ("f6_trim1", BASE + T1),
    ("f6_trim1_pr18", BASE + T1 + PR18),
    ("f6_trim2", BASE + T2),
    ("f6_trim2_pr18", BASE + T2 + PR18),
]
