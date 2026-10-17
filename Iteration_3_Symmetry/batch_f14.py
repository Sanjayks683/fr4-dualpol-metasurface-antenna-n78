# Batch f14: production tolerance study of the final design (candidate_design.py) on the strict mesh: hardware model,
# second-order elements, adapted at 3.3/3.55/3.8 GHz with two converged passes, growth capped to stay under the
# Student limit (as f13). The thin-spacer case alone is f13_cand_h375_mf.
BATCH_NAME = "f14"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
        'SETUP_MAX_TET_INCREASE = 3500\n' + CAND)


def hv(**kw):
    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\n" % dict(kw)


def h1(v):
    return 'DESIGN_VARS = [(k, "%s" if k == "air_h1" else val) for k, val in DESIGN_VARS]\n' % v


def eps(e):
    return 'SUBSTRATE_MATERIAL = "FR4_eps%s"\nSUBSTRATE_EPS_R = %s\n' % (str(e).replace(".", ""), e)


VARIANTS = [
    ("f14_h425", BASE + h1("4.25mm")),                               # spacer +0.25 mm
    ("f14_pa030", BASE + hv(patch_dx="-0.3mm")),                     # printed offset 0.15 mm short
    ("f14_pa060", BASE + hv(patch_dx="-0.6mm")),                     # printed offset 0.15 mm long
    ("f14_eps42", BASE + eps(4.2)),                                  # FR4 permittivity low
    ("f14_eps46", BASE + eps(4.6)),                                  # FR4 permittivity high
    ("f14_h375_pa030", BASE + h1("3.75mm") + hv(patch_dx="-0.3mm")),  # thin spacer + offset short
    ("f14_h375_pa060", BASE + h1("3.75mm") + hv(patch_dx="-0.6mm")),  # thin spacer + offset long
    ("f14_ms05", BASE + hv(ms_dx="0.5mm")),                          # metasurface board 0.5 mm off in x
]
