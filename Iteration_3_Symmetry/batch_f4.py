# Batch f4: symmetric routing (P1_ROUTE = "symmetric"): port 1's coax on the x = 0 symmetry line like port 2's.
# Second-order elements, design model. Route p1_drop 12 mm, p1_side 3 mm (junction-to-slot line L = 18 mm); stub and
# pad from route_launch_scan.py (launch model: L 18 mm best near stub 4.25 mm, pad 2.5 mm). The launch has a 1.5 mm
# bare pin (p1_coax_gap) and the pad widens the line toward +y only; a first try with a centred pad shorted it to
# the shield end (results\f4\_broken_pad_short).
BATCH_NAME = "f4"
BASE = 'SETUP_BASIS_ORDER = 2\nSETUP_MAX_DELTA_S = 0.005\nP1_ROUTE = "symmetric"\n'


def dv(**kw):
    return "DESIGN_VARS = [(k, %r.get(k, v)) for k, v in DESIGN_VARS]\n" % dict((k, v) for k, v in kw.items())


VARIANTS = [
    ("f4_sym_s425_p25", BASE + dv(stub1_l="4.25mm", pad1_w="2.5mm")),
    ("f4_sym_s425_p25_pr18", BASE + dv(stub1_l="4.25mm", pad1_w="2.5mm") + "SETUP_PERCENT_REFINEMENT = 18"),
    ("f4_sym_s400_p25", BASE + dv(stub1_l="4mm", pad1_w="2.5mm")),
    ("f4_sym_s425_p20", BASE + dv(stub1_l="4.25mm", pad1_w="2mm")),
    ("f4_sym_s550_nopad", BASE + dv(stub1_l="5.5mm")),
]
