# Follow-up to batch_i4i, 31 Oct (user's choice after the i4i results): 1) the planned post-fabrication fix on the thin
# feed board, the port-1 open stub trimmed from 9.5 mm (circuit-model optimum on the 0.25 mm trimming grid; the model
# predictions are in results/fab_model_i4i.json, key batch_i4j, written before solving); HFSS also shows isolation with
# the shorter stub, which the model does not cover. DUMMY_STRIP is "none" in this design, so stub1_l moves nothing
# else. 2) A 50 mm air box on the dS 0.0025 target of i4h_mesh_ds0025 (27 mm, 51.37 dB) and i4i_pad40_ds0025 (40 mm,
# 57.51 dB): whether the 40 mm result has settled. 20 passes allowed (~58k elements at ~3k per pass; the Student
# licence rejected 64,722). Header (CAND, BASE, helpers, NOMINAL, ETCH_P05) as batch_i4i.py.
# Summary: py -3.11 fab_check_summary.py
BATCH_NAME = "i4j"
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

# under-etched feed board, as batch_i4i
ETCH_P05 = dv(**{'w_feed': '1.58mm', 'sec1_w': '0.62mm', 'pad1_w': '0.62mm', 'pad2_w': '2.58mm',
                 'slot1_w': '1.45mm', 'slot2_w': '1.45mm'})

VARIANTS = [
    ('i4j_h072_s800', NOMINAL + dv(**{'sub1_h': '0.72mm'}) + dv(**{'stub1_l': '8mm'})),
    ('i4j_h072_etch_s775', NOMINAL + dv(**{'sub1_h': '0.72mm'}) + ETCH_P05 + dv(**{'stub1_l': '7.75mm'})),
    ('i4j_pad50_ds0025', NOMINAL + dv(**{'air_pad': '50mm'}) + 'SETUP_MAX_DELTA_S = 0.0025\nSETUP_MAX_PASSES = 20\n'),
]
