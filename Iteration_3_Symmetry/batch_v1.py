# Batch v1: re-check of the MAIN design's fabrication case with second-order elements (nothing is changed in the
# main design; this only solves its hardware model again, more accurately). Second-order elements moved the design
# model's worst port-1 match from -11.76 to -10.89 dB (batch f2), so the hardware model and the +-0.25 mm spacer
# cases, which carried the tightest margins, are solved again here.
BATCH_NAME = "v1"
BO2 = "SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\n"
HW = 'METAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'


def _h1(v):
    return 'DESIGN_VARS = [(k, "%s" if k == "air_h1" else val) for k, val in DESIGN_VARS]' % v


VARIANTS = [
    ("v1_hw", BO2 + HW),
    ("v1_hw_pr18", BO2 + HW + "SETUP_PERCENT_REFINEMENT = 18"),
    ("v1_hw_h375", BO2 + HW + _h1("3.75mm")),
    ("v1_hw_h425", BO2 + HW + _h1("4.25mm")),
]
