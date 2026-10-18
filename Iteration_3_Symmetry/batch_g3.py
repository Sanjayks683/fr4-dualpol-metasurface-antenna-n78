# Batch g3: port-1 retune check. port1_retune_screen.py (launch model inverted on the corrected g1/g2/p8 runs) predicts
# that lengthening port 1's open stub from 5.5 to 6.0 mm raises the worst port-1 match over all tolerance cases from
# -10.09 to -10.72 dB, and the stacked thin-spacer + er 4.2 case from -9.40 (fails n78) to -10.75 dB. Same corrected
# settings as g1/g2. The stacked case is also solved for the current design to test the prediction that it fails.
BATCH_NAME = "g3"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
        'SETUP_MAX_TET_INCREASE = 3200\n' + CAND)
EPS42 = 'SUBSTRATE_MATERIAL = "FR4_eps42"\nSUBSTRATE_EPS_R = 4.2\n'


def dv(**kw):
    return "DESIGN_VARS = [(k, %r.get(k, v)) for k, v in DESIGN_VARS]\n" % dict(kw)


VARIANTS = [
    ("g3_s60", BASE + dv(stub1_l="6mm")),
    ("g3_s60_h375", BASE + dv(stub1_l="6mm", air_h1="3.75mm")),
    ("g3_s60_eps42", BASE + dv(stub1_l="6mm") + EPS42),
    ("g3_s60_h375_eps42", BASE + dv(stub1_l="6mm", air_h1="3.75mm") + EPS42),
    # Keep the pre-retune control at 5.5 mm when candidate_design.py changes.
    ("g3_cur_h375_eps42", BASE + dv(stub1_l="5.5mm", air_h1="3.75mm") + EPS42),
]
