# Batch i4e: the 19 tolerance / as-built cases of the release set around the Iteration 4 nominal (written by pick_offset.py, final patch_dx -0.61 mm)
BATCH_NAME = "i4e"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
        'SETUP_MAX_TET_INCREASE = 3200\n' + CAND)


def dv(**kw):
    return "DESIGN_VARS = [(k, %r.get(k, v)) for k, v in DESIGN_VARS]\n" % dict(kw)


def dx(v):
    return "HARDWARE_VARS = [(k, {\"patch_dx\": %r}.get(k, v)) for k, v in HARDWARE_VARS]\n" % v


def hv(**kw):
    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\n" % dict(kw)

NOMINAL = BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.25mm', 'pad2_w': '2.53mm', 'air_gap': '4.75mm', 'ms_len1': '12mm', 'stub1_l': '9.5mm', 'pad1_w': '0.57mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.57mm"), ("sec1_l", "5.5mm"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = 5.5\n' + dx('-0.61mm')

VARIANTS = [
    ('i4e_h375_eps42', NOMINAL + dv(**{'air_h1': '3.75mm'}) + 'SUBSTRATE_MATERIAL = "FR4_eps42"\nSUBSTRATE_EPS_R = 4.2\n'),
    ('i4e_h375_eps42_gapm', NOMINAL + dv(**{'air_h1': '3.75mm', 'air_gap': '4.5mm'}) + 'SUBSTRATE_MATERIAL = "FR4_eps42"\nSUBSTRATE_EPS_R = 4.2\n'),
    ('i4e_h375_eps42_gapp', NOMINAL + dv(**{'air_h1': '3.75mm', 'air_gap': '5mm'}) + 'SUBSTRATE_MATERIAL = "FR4_eps42"\nSUBSTRATE_EPS_R = 4.2\n'),
    ('i4e_round', NOMINAL + 'COAX_SHAPE = "round"\n'),
    ('i4e_h375', NOMINAL + dv(**{'air_h1': '3.75mm'})),
    ('i4e_eps42', NOMINAL + 'SUBSTRATE_MATERIAL = "FR4_eps42"\nSUBSTRATE_EPS_R = 4.2\n'),
    ('i4e_h425', NOMINAL + dv(**{'air_h1': '4.25mm'})),
    ('i4e_eps46', NOMINAL + 'SUBSTRATE_MATERIAL = "FR4_eps46"\nSUBSTRATE_EPS_R = 4.6\n'),
    ('i4e_h425_eps46', NOMINAL + dv(**{'air_h1': '4.25mm'}) + 'SUBSTRATE_MATERIAL = "FR4_eps46"\nSUBSTRATE_EPS_R = 4.6\n'),
    ('i4e_pa_short', NOMINAL + hv(**{'patch_dx': '-0.46mm'})),
    ('i4e_pa_long', NOMINAL + hv(**{'patch_dx': '-0.76mm'})),
    ('i4e_h375_pa_short', NOMINAL + dv(**{'air_h1': '3.75mm'}) + hv(**{'patch_dx': '-0.46mm'})),
    ('i4e_h375_pa_long', NOMINAL + dv(**{'air_h1': '3.75mm'}) + hv(**{'patch_dx': '-0.76mm'})),
    ('i4e_ms05', NOMINAL + hv(**{'ms_dx': '0.5mm'})),
    ('i4e_gap_m025', NOMINAL + dv(**{'air_gap': '4.5mm'})),
    ('i4e_gap_p025', NOMINAL + dv(**{'air_gap': '5mm'})),
    ('i4e_rod_dx10', NOMINAL + hv(**{'dummy_dx': '1mm'})),
    ('i4e_rod_dxm05', NOMINAL + hv(**{'dummy_dx': '-0.5mm'})),
    ('i4e_rod_dy03', NOMINAL + hv(**{'dummy_dy': '0.3mm'})),
]
