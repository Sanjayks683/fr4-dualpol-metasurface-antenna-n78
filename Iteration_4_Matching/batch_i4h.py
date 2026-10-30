# Mesh batch: mesh-path study of the Iteration 4 nominal (as batch_g6) (written by pick_offset.py, final patch_dx -0.85 mm)
BATCH_NAME = "i4h"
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

VARIANTS = [
    ('i4h_mesh_ds0025', NOMINAL + 'SETUP_MAX_DELTA_S = 0.0025\nSETUP_MAX_PASSES = 17\n'),
    ('i4h_mesh_3conv', NOMINAL + 'SETUP_MIN_CONVERGED = 3\nSETUP_MAX_PASSES = 17\n'),
    ('i4h_mesh_r30', NOMINAL + 'SETUP_PERCENT_REFINEMENT = 30\nSETUP_MAX_TET_INCREASE = 4500\nSETUP_MAX_PASSES = 12\n'),
]
