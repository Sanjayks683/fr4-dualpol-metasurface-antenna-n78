# ==============================================================================
# FR4 Design Values, symmetry-restoration experiment (Iteration_3_Symmetry)
# A copy of ..\fr4_design_values.py, which stays the source of truth for the main design and is not touched.
# Loaded with execfile() by Build_Symmetry.py and Phase7_Symmetry.py in this folder. With DUMMY_COAX = False and
# DUMMY_STRIP = "none" these files build exactly the main design.
# Keep this file IronPython 2.7 compatible.
# Derivation of the starting values: calculate_dimensions.py
#
# Stack-up (bottom to top), every board FR4:
#   z = -sub1_h          feed lines (bottom of feed board)
#   z = 0                ground plane with coupling slots (top of feed board)
#   air_h1               air spacer
#   z = air_h1           radiating patch, printed on the UNDERSIDE of the patch board
#   sub2_h               patch board
#   air_gap              air spacer
#   z = ms_z             3x3 metasurface, printed on the UNDERSIDE of the metasurface board
#   sub3_h               metasurface board
# Both radiating layers face air, so the strongest fields stay out of the lossy FR4.
# ==============================================================================

PROJECT_DIR = r"C:\Users\Slegion\Documents\Ansoft\_sym_work"   # experiment projects only (git-ignored)
PROJECT_NAME = "Project_Symmetry"
DESIGN_NAME = "DualPol_Patch_3p5GHz_FR4"
RESULTS_DIR = r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\results\phase7"

SUBSTRATE_MATERIAL = "FR4_epoxy"             # HFSS library: eps_r = 4.4, tan_delta = 0.02
SUBSTRATE_EPS_R = 4.4
SUBSTRATE_TAN_D = 0.02

INCLUDE_METASURFACE = True                   # False builds the ablation model without the 3x3 array
INCLUDE_CDGR = False                         # True adds the cross-shaped defected-ground resonator
SLOT1_H_SHAPED = True                        # End arms on slot 1 add coupling without extra length
INCLUDE_REFLECTOR = False                    # True adds a PEC reflector refl_h below the feed board

# Ordered (name, value) pairs; order matters because later expressions use earlier names
DESIGN_VARS = [
    ("f_center", "3.5GHz"),     # Solution frequency ('f0' is reserved in HFSS)
    ("gnd_size", "70mm"),       # Ground plane / board lateral size (0.82 lambda0)
    ("sub1_h", "0.8mm"),        # Feed board (FR4)
    ("air_h1", "4mm"),          # Ground-to-patch air spacer
    ("sub2_h", "0.8mm"),        # Patch board (FR4), patch on its underside
    ("air_gap", "4.5mm"),       # Patch board to metasurface air spacer
    ("sub3_h", "0.8mm"),        # Metasurface board (FR4), cells on its underside
    ("air_pad", "27mm"),        # Radiation-box clearance (>= lambda/4 at 2.8 GHz)
    ("w_feed", "1.53mm"),       # 50-Ohm microstrip on 0.8 mm FR4
    ("patch_l", "29.25mm"),     # Patch size along x (port 1 / x-polarization)
    ("patch_w", "27mm"),        # Patch size along y (port 2 / y-polarization)
    ("slot1_l", "17.25mm"),     # Port 1 slot, long axis along y, centered on x = 0
    ("slot1_w", "1.5mm"),
    ("slot1_arm", "2mm"),       # Port 1 H-slot end-arm length along x (when SLOT1_H_SHAPED)
    ("stub1_l", "5.5mm"),       # Port 1 open stub beyond the slot center (+x); 4.5 mm with the edge feed (5 mm before its re-tune)
    ("slot2_l", "21.5mm"),      # Port 2 slot, long axis along x, centered on x = 0
    ("slot2_w", "1.5mm"),
    ("slot2_y", "9mm"),         # Port 2 slot center offset along +y
    ("stub2_l", "3.75mm"),      # Port 2 open stub beyond the slot center (-y); 3.5 mm with the edge feed
    ("ms_len1", "9.5mm"),       # Port 1 microstrip from the coax junction to the slot center (FEED_MODEL "coax")
    ("ms_len2", "5mm"),         # Port 2 microstrip from the coax junction to the slot center (FEED_MODEL "coax")
    ("pad_l", "1.5mm"),         # Launch pad at each coax junction (FEED_MODEL "coax"): length along the feed
    ("pad1_w", "1.53mm"),       # Port 1 launch-pad width (w_feed = no pad: the 9.5 mm line alone matches the transition)
    ("pad2_w", "2.5mm"),        # Port 2 launch-pad width; its capacitance offsets the coax transition's inductance
    ("ms_wx", "9mm"),           # Metasurface cell size along x (loads the port-1 / x-pol mode)
    ("ms_wy", "9.5mm"),         # Metasurface cell size along y (loads the port-2 / y-pol mode)
    ("ms_gap", "0.5mm"),        # Metasurface inter-cell gap
    ("cdgr_l", "6.5mm"),        # CDGR cross arm length (used when INCLUDE_CDGR)
    ("cdgr_w", "0.8mm"),        # CDGR cross arm width
    ("refl_h", "15mm"),         # Reflector distance below the feed board (used when INCLUDE_REFLECTOR)
    ("refl_size", "70mm"),      # Reflector lateral size
]

# --- Feed and hardware model (pre-fabrication check: Iteration_1_FR4\prefab_check\, coax feed: ..\coax_feed\) ---
# The defaults give the design model: the antenna fed through its semi-rigid coax (wave ports at the coax ends),
# with perfect zero-thickness conductors and nothing holding the boards apart. The hardware model adds copper
# (METAL_MODEL = "copper") and the standoffs (INCLUDE_SPACERS = True). These switches are applied at build time.
FEED_MODEL = "coax"             # "coax": semi-rigid coax along the underside of the feed board from the board edge to a
                                #   short microstrip (ms_len1 / ms_len2); "edge": microstrip all the way from the board edge
PORT_MODEL = "sma"              # "sma": the real connection (edge feed: edge-launch SMA; coax feed: the semi-rigid coax,
                                #   shield soldered to a via-stitched ground strip); "lumped": port at the microstrip start
METAL_MODEL = "pec"             # "copper": finite-conductivity copper with thickness and surface roughness
COPPER_THICKNESS = "35um"       # 1 oz finished copper
COPPER_ROUGHNESS = "1um"        # rms roughness of standard electrodeposited copper on FR4
INCLUDE_SPACERS = False         # True adds the four corner standoff stacks (spacers, M3 screw, head and nut)
SPACER_MATERIAL = "Nylon_PA66"  # "pec" models metal (brass) standoffs and screws
NYLON_EPS_R = 3.2               # nylon 6/6 near 3.5 GHz (published values 3.0-3.4)
NYLON_TAN_D = 0.02
SMA_PTFE_EPS_R = 2.1

# --- Symmetry restoration (this experiment) ---
# Port 1 is the only part of the antenna that is not mirror-symmetric about x = 0: its microstrip and coax come in
# from the -x side. These switches add passive mirror copies on the +x side, carrying no signal (coax feed only).
DUMMY_COAX = False             # mirror of port 1's coax: solid shield on its own via-stitched strip, coax_ext past the edge
DUMMY_STRIP = "none"           # "gap": floating mirror of port 1's microstrip beyond its stub, dummy_gap from the stub end;
                               # "short": that strip joined to the dummy shield by a mirrored launch pin (needs DUMMY_COAX)
COAX_SHAPE = "square"          # "square": PEC square shields whose top face is the ground strip (main design);
                               # "round": 16-sided shields (copper in the hardware model) on an explicit 3 mm
                               #   copper strip with a solder fillet, for the driven coaxes and the dummy alike
P1_ROUTE = "side"              # "side": port 1's coax comes in along y = SLOT1_Y from the -x edge (main design);
                               # "symmetric": it runs along x = 0 from the -y edge, like port 2's from the +y edge, and
                               #   the microstrip turns around the lower end of slot 1 (p1_drop, p1_side)

# Hardware dimensions, added to the design as variables by the build script (not part of DESIGN_VARS)
HARDWARE_VARS = [
    ("patch_dx", "0mm"),        # Assembly offset of the patch board along x (misalignment study)
    ("patch_dy", "0mm"),
    ("ms_dx", "0mm"),           # Assembly offset of the metasurface board along x
    ("ms_dy", "0mm"),
    ("sma_pin_d", "1.27mm"),    # SMA center pin diameter
    ("sma_diel_d", "4.25mm"),   # PTFE diameter (50 Ohm with the 1.27 mm pin and eps_r 2.1)
    ("sma_body", "6.35mm"),     # Square connector body / flange
    ("sma_pin_over", "2mm"),    # Length of pin soldered onto the trace
    ("sma_len", "10mm"),        # Connector length from the board edge to the wave port
    ("coax_od", "2.2mm"),       # Semi-rigid 0.086 in (RG-405 type) coax: shield outer size
    ("coax_diel_d", "1.68mm"),  # PTFE diameter (49 Ohm with the 0.51 mm centre conductor)
    ("coax_pin_d", "0.51mm"),   # Centre conductor diameter
    ("coax_gap", "1mm"),        # Bare centre conductor between the shield end and the trace start
    ("coax_ext", "10mm"),       # Coax length beyond the board edge to the wave port
    ("via_d", "0.6mm"),         # Ground-strip stitching vias (square in the model)
    ("via_pitch", "4mm"),       # Via spacing along the coax
    ("dummy_gap", "1mm"),       # Gap between port 1's stub end and the dummy strip (DUMMY_STRIP)
    ("dummy_dx", "0mm"),        # DUMMY_COAX placement error (square model): rod's inner end moved this far in +x
    ("dummy_dy", "0mm"),        # DUMMY_COAX placement error (square model): rod moved sideways on its strip (vias fixed)
    ("strip_w", "3mm"),         # COAX_SHAPE "round": bottom-layer ground strip under each coax (as in the Gerbers)
    ("fil_w", "1.2mm"),         # COAX_SHAPE "round": solder fillet width joining shield and strip
    ("fil_h", "0.3mm"),         # COAX_SHAPE "round": solder fillet height below the strip
    ("p1_drop", "12mm"),        # P1_ROUTE "symmetric": coax junction this far below the slot-1 centre (on x = 0)
    ("p1_side", "3mm"),         # P1_ROUTE "symmetric": the microstrip's vertical run at x = -p1_side
    ("p1_coax_gap", "1.5mm"),   # P1_ROUTE "symmetric": shield end to junction; the line leaves the junction sideways,
                                #   so this keeps its edge 0.7 mm clear of the shield end (coax_gap 1 mm would leave 0.2 mm)
    ("spacer_d", "6mm"),        # Hex standoff corner-to-corner size (5.2 mm across flats)
    ("spacer_inset", "4mm"),    # Standoff center distance from the board edges
    ("screw_d", "3mm"),         # M3 screw through all three boards
    ("screw_head_d", "5.5mm"),  # Screw head and nut diameter
    ("screw_head_h", "2.4mm"),  # Screw head and nut height
]

# Port 1 feed runs along y = SLOT1_Y from the -x board edge; port 2 feed runs along x = 0 from the +y edge.
# SLOT1_Y also fixes the port-1 location, so it is a literal (lumped-port integration lines need literals).
SLOT1_Y_MM = -6.0

# Adaptive-mesh settings: the main design's values (batch_f2 tests other settings for isolation accuracy)
SETUP_MAX_DELTA_S = 0.01
SETUP_MAX_PASSES = 18
SETUP_PERCENT_REFINEMENT = 20
SETUP_MAX_TET_INCREASE = 4000
SETUP_BASIS_ORDER = 1           # 1 first-order elements, 2 second-order, -1 mixed order
SETUP_MIN_CONVERGED = 1         # consecutive passes that must meet SETUP_MAX_DELTA_S
SETUP_ADAPT_FREQS = []          # e.g. ["3.3GHz", "3.55GHz", "3.8GHz"]: adapt the mesh at several frequencies

SWEEP_START = "2.8GHz"
SWEEP_STOP = "4.2GHz"
SWEEP_STEP = "5MHz"
FARFIELD_FREQS = ["3.3GHz", "3.4GHz", "3.5GHz", "3.6GHz", "3.7GHz", "3.8GHz"]
