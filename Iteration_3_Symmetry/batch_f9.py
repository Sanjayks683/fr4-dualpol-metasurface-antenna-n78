# Batch f9: combined assembly errors and FR4 permittivity on the candidate (candidate_design.py), hardware model,
# second-order elements. Thin/thick spacer together with the printed-patch offset 0.15 mm off in either direction,
# and FR4 permittivity 4.2 / 4.6 on all three boards. The main design at permittivity 4.2 is added for comparison
# (its first-order tolerance study found this its tightest case, -10.6 dB).
BATCH_NAME = "f9"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n')


def hv(**kw):
    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\n" % dict(kw)


def h1(v):
    return 'DESIGN_VARS = [(k, "%s" if k == "air_h1" else val) for k, val in DESIGN_VARS]\n' % v


def eps(e):
    return 'SUBSTRATE_MATERIAL = "FR4_eps%s"\nSUBSTRATE_EPS_R = %s\n' % (str(e).replace(".", ""), e)


VARIANTS = [
    ("f9_h375_pa030", BASE + CAND + h1("3.75mm") + hv(patch_dx="-0.3mm")),
    ("f9_h375_pa060", BASE + CAND + h1("3.75mm") + hv(patch_dx="-0.6mm")),
    ("f9_h425_pa030", BASE + CAND + h1("4.25mm") + hv(patch_dx="-0.3mm")),
    ("f9_h425_pa060", BASE + CAND + h1("4.25mm") + hv(patch_dx="-0.6mm")),
    ("f9_eps42", BASE + CAND + eps(4.2)),
    ("f9_eps46", BASE + CAND + eps(4.6)),
    ("f9_main_eps42", BASE + eps(4.2)),
]
