# Batch g4: tolerance study of the released final design (port-1 stub 6.0 mm, candidate_design.py), corrected
# multi-frequency settings as g1-g3. g3 already holds nominal (g3_s60), thin spacer, er 4.2 and thin spacer + er 4.2.
BATCH_NAME = "g4"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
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
    ("g4_round", BASE + 'COAX_SHAPE = "round"\n'),                   # round copper rod/shields, strips, solder fillets
    ("g4_h425", BASE + h1("4.25mm")),                                # spacer +0.25 mm
    ("g4_pa030", BASE + hv(patch_dx="-0.3mm")),                      # printed offset 0.15 mm short
    ("g4_pa060", BASE + hv(patch_dx="-0.6mm")),                      # printed offset 0.15 mm long
    ("g4_h375_pa030", BASE + h1("3.75mm") + hv(patch_dx="-0.3mm")),  # thin spacer + offset short
    ("g4_h375_pa060", BASE + h1("3.75mm") + hv(patch_dx="-0.6mm")),  # thin spacer + offset long
    ("g4_eps46", BASE + eps(4.6)),                                   # FR4 permittivity high
    ("g4_h425_eps46", BASE + h1("4.25mm") + eps(4.6)),               # thick spacer + high er (other stacked direction)
    ("g4_ms05", BASE + hv(ms_dx="0.5mm")),                           # metasurface board 0.5 mm off in x
]
