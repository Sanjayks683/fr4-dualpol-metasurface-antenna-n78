# Batch g1: release validation with the CORRECTED multi-frequency setup (mesh really adapted at 3.3/3.55/3.8 GHz;
# the f10/f11/f13/f14 "_mf" runs were saved as Broadband 2-20 GHz, see audit_20261018). Same settings as p8_final:
# hardware model, second-order elements, dS 0.005 with two converged passes, 16 passes capped at 3200 tets each.
# Four-way ablation (the final design itself is p8_final) and the three weakest tolerance cases from f14/f13.
BATCH_NAME = "g1"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
CAND += 'DESIGN_VARS = [(k, "5.5mm" if k == "stub1_l" else v) for k, v in DESIGN_VARS]\n'   # solved before the port-1 stub retune
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
        'SETUP_MAX_TET_INCREASE = 3200\n')


def hv(**kw):
    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\n" % dict(kw)


def h1(v):
    return 'DESIGN_VARS = [(k, "%s" if k == "air_h1" else val) for k, val in DESIGN_VARS]\n' % v


VARIANTS = [
    ("g_base", BASE),                                                 # no mirror cable, no offset
    ("g_dummy", BASE + "DUMMY_COAX = True\n"),                        # mirror cable only
    ("g_offset", BASE + hv(patch_dx="-0.45mm")),                      # patch offset only
    ("g_h375_pa030", BASE + CAND + h1("3.75mm") + hv(patch_dx="-0.3mm")),  # thin spacer + offset short (f14: 30.0 dB)
    ("g_pa060", BASE + CAND + hv(patch_dx="-0.6mm")),                 # offset long (f14: 35.7 dB)
    ("g_h375", BASE + CAND + h1("3.75mm")),                           # thin spacer (f13: 45.8 dB, worst S11)
]
