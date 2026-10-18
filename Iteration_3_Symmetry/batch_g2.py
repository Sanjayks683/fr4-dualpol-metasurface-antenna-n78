# Batch g2: the rest of the tolerance study and the as-built round-conductor check, with the CORRECTED
# multi-frequency setup (same settings as g1 and p8_final).
BATCH_NAME = "g2"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
CAND += 'DESIGN_VARS = [(k, "5.5mm" if k == "stub1_l" else v) for k, v in DESIGN_VARS]\n'   # solved before the port-1 stub retune
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
        'SETUP_MAX_TET_INCREASE = 3200\n' + CAND)


def hv(**kw):
    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\n" % dict(kw)


def h1(v):
    return 'DESIGN_VARS = [(k, "%s" if k == "air_h1" else val) for k, val in DESIGN_VARS]\n' % v


def eps(e):
    return 'SUBSTRATE_MATERIAL = "FR4_eps%s"\nSUBSTRATE_EPS_R = %s\n' % (str(e).replace(".", ""), e)


VARIANTS = [
    ("g_round", BASE + 'COAX_SHAPE = "round"\n'),                    # round copper rod/shields, strips, solder fillets
    ("g_h425", BASE + h1("4.25mm")),                                 # spacer +0.25 mm
    ("g_pa030", BASE + hv(patch_dx="-0.3mm")),                       # printed offset 0.15 mm short
    ("g_eps42", BASE + eps(4.2)),                                    # FR4 permittivity low
    ("g_eps46", BASE + eps(4.6)),                                    # FR4 permittivity high
    ("g_h375_pa060", BASE + h1("3.75mm") + hv(patch_dx="-0.6mm")),   # thin spacer + offset long
    ("g_ms05", BASE + hv(ms_dx="0.5mm")),                            # metasurface board 0.5 mm off in x
]
