# Batch f8: ablation in the hardware model (35 um copper, nylon standoffs), second-order elements.
# The full 2 x 2 comparison, each on two mesh paths: baseline (batch v1), dummy only, offset only, both (batch f7).
# Plus the patch offset at +-0.5 mm WITHOUT the dummy, so trim_model.py can find the best offset-only design:
# if an offset alone matches the combination, the dummy coax is not needed.
BATCH_NAME = "f8"
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n')
DC = "DUMMY_COAX = True\n"
PR18 = "SETUP_PERCENT_REFINEMENT = 18\n"


def hv(**kw):
    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\n" % dict(kw)


VARIANTS = [
    ("f8_hw_dummy_only", BASE + DC),
    ("f8_hw_dummy_only_pr18", BASE + DC + PR18),
    ("f8_hw_offset_only", BASE + hv(patch_dx="-0.45mm")),
    ("f8_hw_offset_only_pr18", BASE + hv(patch_dx="-0.45mm") + PR18),
    ("f8_hw_nodummy_pa_p05", BASE + hv(patch_dx="0.5mm")),
    ("f8_hw_nodummy_pa_m05", BASE + hv(patch_dx="-0.5mm")),
]
