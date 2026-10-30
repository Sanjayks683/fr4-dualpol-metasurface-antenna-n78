# Batch i4d (overnight chain, step 1): patch-offset fine-tune of candidate i4c_s950 (solved at -0.61 mm).
BATCH_NAME = "i4d"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
        'SETUP_MAX_TET_INCREASE = 3200\n' + CAND)


def dv(**kw):
    return "DESIGN_VARS = [(k, %r.get(k, v)) for k, v in DESIGN_VARS]\n" % dict(kw)


def dx(v):
    return "HARDWARE_VARS = [(k, {\"patch_dx\": %r}.get(k, v)) for k, v in HARDWARE_VARS]\n" % v


VARIANTS = [
    ('i4d_s950_dx055', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.25mm', 'pad2_w': '2.53mm', 'air_gap': '4.75mm', 'ms_len1': '12mm', 'stub1_l': '9.5mm', 'pad1_w': '0.57mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.57mm"), ("sec1_l", "5.5mm"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = 5.5\n' + dx('-0.55mm')),
    ('i4d_s950_dx067', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.25mm', 'pad2_w': '2.53mm', 'air_gap': '4.75mm', 'ms_len1': '12mm', 'stub1_l': '9.5mm', 'pad1_w': '0.57mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.57mm"), ("sec1_l", "5.5mm"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = 5.5\n' + dx('-0.67mm')),
]
