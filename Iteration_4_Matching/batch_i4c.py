# Batch i4c (written by final_batch.py): final Iteration 4 candidate. Short-stub port-1 feed of i4b with the
# stub lengthened 9.25 -> 9.625 mm (re-screen of i4b_S_dx055: dip -19.9 -> about -21.1 dB) at the fitted offset;
# 9.5 mm as a bracket. Everything else exactly as i4b_S.
BATCH_NAME = "i4c"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
        'SETUP_MAX_TET_INCREASE = 3200\n' + CAND)


def dv(**kw):
    return "DESIGN_VARS = [(k, %r.get(k, v)) for k, v in DESIGN_VARS]\n" % dict(kw)


def dx(v):
    return "HARDWARE_VARS = [(k, {\"patch_dx\": %r}.get(k, v)) for k, v in HARDWARE_VARS]\n" % v


VARIANTS = [
    ('i4c_final_s9625', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.25mm', 'pad2_w': '2.53mm', 'air_gap': '4.75mm', 'ms_len1': '12mm', 'stub1_l': '9.625mm', 'pad1_w': '0.57mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.57mm"), ("sec1_l", "5.5mm"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = 5.5\n' + dx('-0.61mm')),
    ('i4c_s950', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.25mm', 'pad2_w': '2.53mm', 'air_gap': '4.75mm', 'ms_len1': '12mm', 'stub1_l': '9.5mm', 'pad1_w': '0.57mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.57mm"), ("sec1_l", "5.5mm"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = 5.5\n' + dx('-0.61mm')),
]
