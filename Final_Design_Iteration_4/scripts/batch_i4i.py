# Fabrication / boundary / mesh checks of the validated Iteration 4 design (patch_dx -0.85 mm), 31 Oct, after the
# external review: feed-board thickness (sub1_h, FR4 0.8 mm +-10 %), an under-etched feed board (traces 0.05 mm wider,
# both slots 0.05 mm narrower), the solder launch (bare centre-conductor length coax_gap 0.5 / 1.5 mm, 1 mm nominal),
# a larger radiation box (air_pad 40 mm, 29 mm clear of the coax ends instead of 16) on the same convergence target as
# i4h_mesh_ds0025, and a finer mesh than any i4h path. Most important first, so an interrupted night still covers them.
# Header (CAND, BASE, helpers, NOMINAL) as batch_i4g.py. Summary: py -3.11 fab_check_summary.py
BATCH_NAME = "i4i"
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

NOMINAL = BASE + dv(**{'ms_len2': '3.25mm', 'stub2_l': '3.25mm', 'pad2_w': '2.53mm', 'air_gap': '4.75mm', 'ms_len1': '12mm', 'stub1_l': '9.5mm', 'pad1_w': '0.57mm'}) + 'DESIGN_VARS = DESIGN_VARS + [("sec1_w", "0.57mm"), ("sec1_l", "5.5mm"), ("sec1_x0", "0mm")]\nP1_SECTION_L_MM = 5.5\n' + dx('-0.85mm')

# under-etched feed board: every copper edge 0.025 mm further out (nominal w_feed 1.53, sec1_w = pad1_w 0.57,
# pad2_w 2.53, slot1_w = slot2_w 1.5 mm)
ETCH_P05 = dv(**{'w_feed': '1.58mm', 'sec1_w': '0.62mm', 'pad1_w': '0.62mm', 'pad2_w': '2.58mm',
                 'slot1_w': '1.45mm', 'slot2_w': '1.45mm'})

VARIANTS = [
    ('i4i_h072', NOMINAL + dv(**{'sub1_h': '0.72mm'})),
    ('i4i_etch_p05', NOMINAL + ETCH_P05),
    ('i4i_h072_etch_p05', NOMINAL + dv(**{'sub1_h': '0.72mm'}) + ETCH_P05),
    ('i4i_h088', NOMINAL + dv(**{'sub1_h': '0.88mm'})),
    ('i4i_cgap05', NOMINAL + hv(**{'coax_gap': '0.5mm'})),
    ('i4i_cgap15', NOMINAL + hv(**{'coax_gap': '1.5mm'})),
    ('i4i_pad40_ds0025', NOMINAL + dv(**{'air_pad': '40mm'}) + 'SETUP_MAX_DELTA_S = 0.0025\nSETUP_MAX_PASSES = 18\n'),
    ('i4i_mesh_ds0015', NOMINAL + 'SETUP_MAX_DELTA_S = 0.0015\nSETUP_MIN_CONVERGED = 3\nSETUP_MAX_PASSES = 22\n'),
]
