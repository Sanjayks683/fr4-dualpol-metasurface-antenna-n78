# Batch i4a (written by phaseA_select.py): Phase A of Iteration 4, the -20 dB-dip target.
# Settings exactly as the release runs (batch_g3 BASE) plus candidate_design.py; port-2 retune in every run;
# A/B/C = port-1 section feeds picked by phaseA_select.py (see results/phaseA_select.json).
BATCH_NAME = "i4a"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
        'SETUP_MAX_TET_INCREASE = 3200\n' + CAND)


def dv(**kw):
    return "DESIGN_VARS = [(k, %r.get(k, v)) for k, v in DESIGN_VARS]\n" % dict(kw)


def dx(v):
    return "HARDWARE_VARS = [(k, {\"patch_dx\": %r}.get(k, v)) for k, v in HARDWARE_VARS]\n" % v


VARIANTS = [
    ('i4_A_dx045', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.375mm', 'pad2_w': '2.78mm', 'air_gap': '4.75mm', 'ms_len1': '13.5mm', 'stub1_l': '11.25mm', 'pad1_w': '0.57mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.57mm"), ("sec1_l", "8.5mm"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = 8.5\n' + dx('-0.45mm')),
    ('i4_p2_g475', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.375mm', 'pad2_w': '2.78mm', 'air_gap': '4.75mm'}) + '' + dx('-0.45mm')),
    ('i4_A_dx025', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.375mm', 'pad2_w': '2.78mm', 'air_gap': '4.75mm', 'ms_len1': '13.5mm', 'stub1_l': '11.25mm', 'pad1_w': '0.57mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.57mm"), ("sec1_l", "8.5mm"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = 8.5\n' + dx('-0.25mm')),
    ('i4_A_dx065', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.375mm', 'pad2_w': '2.78mm', 'air_gap': '4.75mm', 'ms_len1': '13.5mm', 'stub1_l': '11.25mm', 'pad1_w': '0.57mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.57mm"), ("sec1_l", "8.5mm"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = 8.5\n' + dx('-0.65mm')),
    ('i4_B_dx045', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.375mm', 'pad2_w': '2.78mm', 'air_gap': '4.75mm', 'ms_len1': '16mm', 'stub1_l': '11.25mm', 'pad1_w': '2mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.42mm"), ("sec1_l", "9mm"), ("sec1_x0", "1.5mm")]\nP1_SECTION_L_MM = 9\n' + dx('-0.45mm')),
    ('i4_C_dx045', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.375mm', 'pad2_w': '2.78mm', 'air_gap': '4.75mm', 'ms_len1': '12mm', 'stub1_l': '10.5mm', 'pad1_w': '0.42mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.42mm"), ("sec1_l", "5mm"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = 5\n' + dx('-0.45mm')),
    ('i4_A_dx045_s11', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.375mm', 'pad2_w': '2.78mm', 'air_gap': '4.75mm', 'ms_len1': '13.5mm', 'stub1_l': '11mm', 'pad1_w': '0.57mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.57mm"), ("sec1_l", "8.5mm"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = 8.5\n' + dx('-0.45mm')),
    ('i4_p2_g45', BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.375mm', 'pad2_w': '2.78mm'}) + '' + dx('-0.45mm')),
]
