# Batch f1: feasibility check on the design model (coax feed, perfect conductors, no standoffs).
# Where does the remaining port coupling come from, and does mirroring port 1's parts on the +x side reduce it?
BATCH_NAME = "f1"
VARIANTS = [
    ("f1_ref", ""),                                                  # must reproduce the main design (46.3 dB)
    ("f1_lumped", 'PORT_MODEL = "lumped"'),                           # no coax at all: how much do the coaxes add?
    ("f1_dcoax", "DUMMY_COAX = True"),                               # mirror of port 1's coax shield and vias
    ("f1_dstrip", 'DUMMY_STRIP = "gap"'),                            # mirror of port 1's microstrip, 1 mm gap
    ("f1_dcoax_dstrip", 'DUMMY_COAX = True\nDUMMY_STRIP = "gap"'),   # both
    ("f1_dcoax_short", 'DUMMY_COAX = True\nDUMMY_STRIP = "short"'),  # both, strip joined to the dummy shield
]
