# Batch g5: the tolerances not yet covered for the released final design (port-1 stub 6.0 mm), same corrected
# multi-frequency settings as g3/g4.
#   - patch-to-metasurface air spacer (air_gap 4.5 mm, BOM +-0.25 mm): never varied in either design so far
#   - hand-soldered mirror rod off its nominal place: inner end 1 mm further out / 0.5 mm closer (dummy_dx),
#     0.3 mm sideways on its 3 mm strip (dummy_dy); square model, vias and strip fixed
#   - port 1's worst stacked case (thin ground-patch spacer + FR4 er 4.2) with each air_gap error on top
BATCH_NAME = "g5"
CAND = 'execfile(r"C:\\Users\\Slegion\\Documents\\Ansoft\\Iteration_3_Symmetry\\candidate_design.py")\n'
BASE = ('SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nMETAL_MODEL = "copper"\nINCLUDE_SPACERS = True\n'
        'SETUP_ADAPT_FREQS = ["3.3GHz", "3.55GHz", "3.8GHz"]\nSETUP_MIN_CONVERGED = 2\nSETUP_MAX_PASSES = 16\n'
        'SETUP_MAX_TET_INCREASE = 3200\n' + CAND)
EPS42 = 'SUBSTRATE_MATERIAL = "FR4_eps42"\nSUBSTRATE_EPS_R = 4.2\n'


def dv(**kw):
    return "DESIGN_VARS = [(k, %r.get(k, v)) for k, v in DESIGN_VARS]\n" % dict(kw)


def hv(**kw):
    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\n" % dict(kw)


VARIANTS = [
    ("g5_gap425", BASE + dv(air_gap="4.25mm")),
    ("g5_gap475", BASE + dv(air_gap="4.75mm")),
    ("g5_rod_dx10", BASE + hv(dummy_dx="1mm")),
    ("g5_rod_dxm05", BASE + hv(dummy_dx="-0.5mm")),
    ("g5_rod_dy03", BASE + hv(dummy_dy="0.3mm")),
    ("g5_h375_eps42_gap425", BASE + dv(air_h1="3.75mm", air_gap="4.25mm") + EPS42),
    ("g5_h375_eps42_gap475", BASE + dv(air_h1="3.75mm", air_gap="4.75mm") + EPS42),
]
