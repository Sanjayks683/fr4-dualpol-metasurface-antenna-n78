# Batch f8b: is an offset-only design (no dummy coax) as good as the candidate if its offset is re-optimised?
# f8 found 45.3-46.5 dB at -0.45 mm but 49.4 dB at -0.50 mm (one mesh); factorial.py's trim model puts the
# offset-only optimum near -0.675 mm (about 50 dB). Hardware model, second-order elements.
BATCH_NAME = "f8b"
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n')
PR18 = "SETUP_PERCENT_REFINEMENT = 18\n"


def hv(**kw):
    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\n" % dict(kw)


VARIANTS = [
    ("f8b_offset_only_m0675", BASE + hv(patch_dx="-0.675mm")),
    ("f8b_offset_only_m0675_pr18", BASE + hv(patch_dx="-0.675mm") + PR18),
    ("f8b_offset_only_m05_pr18", BASE + hv(patch_dx="-0.5mm") + PR18),
]
