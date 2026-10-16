# Batch f5: trim sensitivity. How does S21 respond to a deliberate x offset of the metasurface board (ms_dx) or the
# patch board (patch_dx)? With the dummy coax (best so far) and without it (main design). Second-order elements,
# design model. Offsets of +-0.5 mm give the slope and the curvature of S21 for a linear/quadratic trim model.
BATCH_NAME = "f5"
BASE = "SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\n"
DC = "DUMMY_COAX = True\n"


def hv(**kw):
    return "HARDWARE_VARS = [(k, %r.get(k, v)) for k, v in HARDWARE_VARS]\n" % dict(kw)


VARIANTS = [
    ("f5_dc_ms_p05", BASE + DC + hv(ms_dx="0.5mm")),
    ("f5_dc_ms_m05", BASE + DC + hv(ms_dx="-0.5mm")),
    ("f5_dc_pa_p05", BASE + DC + hv(patch_dx="0.5mm")),
    ("f5_dc_pa_m05", BASE + DC + hv(patch_dx="-0.5mm")),
    ("f5_ms_p05", BASE + hv(ms_dx="0.5mm")),
    ("f5_ms_m05", BASE + hv(ms_dx="-0.5mm")),
]
