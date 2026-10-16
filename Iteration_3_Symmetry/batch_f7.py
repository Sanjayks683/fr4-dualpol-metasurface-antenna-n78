# Batch f7: the trimmed design (dummy coax + patch board offset -0.45 mm, batch f6 "trim1") in the hardware model
# (35 um rough copper, nylon standoffs), on two mesh paths, and with assembly errors: the patch offset off by
# +-0.15 mm and the ground-patch spacer off by +-0.25 mm. Second-order elements.
BATCH_NAME = "f7"
BASE = ("SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nDUMMY_COAX = True\n"
        'METAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n')


def hv(**kw):
    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\n" % dict(kw)


def h1(v):
    return 'DESIGN_VARS = [(k, "%s" if k == "air_h1" else val) for k, val in DESIGN_VARS]\n' % v


T = hv(patch_dx="-0.45mm")
VARIANTS = [
    ("f7_hw", BASE + T),
    ("f7_hw_pr18", BASE + T + "SETUP_PERCENT_REFINEMENT = 18\n"),
    ("f7_hw_pa030", BASE + hv(patch_dx="-0.3mm")),
    ("f7_hw_pa060", BASE + hv(patch_dx="-0.6mm")),
    ("f7_hw_h375", BASE + T + h1("3.75mm")),
    ("f7_hw_h425", BASE + T + h1("4.25mm")),
]
