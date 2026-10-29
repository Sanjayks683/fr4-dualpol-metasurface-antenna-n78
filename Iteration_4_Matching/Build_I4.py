# ITERATION 4 COPY (Iteration_4_Matching\Build_I4.py) of Iteration_3_Symmetry\Build_Symmetry.py, identical
# except that P1_SECTION_L_MM > 0 adds a narrow port-1 section at the coax junction (variables sec1_w, sec1_l,
# sec1_x0) for the -20 dB-dip matching study. The Iteration 3 script and the released design are unchanged.
# ==============================================================================
# ANSYS HFSS Automated Model Generation Script (IronPython for Ansys AEDT 2025)
# Project: Dual Linearly Polarized Aperture-Coupled Patch Antenna with Metasurface (FR4 build)
# Frequency: 3.5 GHz (5G NR Band n78, 3.3 - 3.8 GHz)
# Substrate: FR4_epoxy (eps_r 4.4, tan_delta 0.02) on all three boards
# Target Software: Ansys Electronics Desktop Student 2025 R2 (and all AEDT versions)
# Location: C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\Build_Symmetry.py
# Symmetry-restoration experiment: a copy of ..\Build_Dual_Polarized_Patch.py (the main design, not touched) with
# the DUMMY_COAX / DUMMY_STRIP mirror parts added. Values come from sym_design_values.py in this folder.
# Reference Documents:
#   - fr4_design_values.py (variable values, stack-up, project/design names - single source of truth)
#   - calculate_dimensions.py (analytical starting values)
#   - design_parameters.md
# Output: _sym_work\Project_Symmetry.aedt (or the PROJECT_NAME a batch run injects)
#
# Feed topology ("T" arrangement, both slots centered on the x = 0 symmetry plane):
#   Port 1: slot 1 long along y at (0, SLOT1_Y); feed 1 runs along x from the -x edge and crosses it at 90 deg
#           -> excites the x-polarized patch mode (odd about x = 0)
#   Port 2: slot 2 long along x at (0, slot2_y); feed 2 runs along x = 0 from the +y edge and crosses it at 90 deg
#           -> excites the y-polarized patch mode (even about x = 0)
#   Opposite symmetry about x = 0 decouples the two ports; only feed 1 breaks the symmetry.
#
# Feed and hardware switches (fr4_design_values.py; the defaults give the design model):
#   FEED_MODEL = "coax"      semi-rigid coax along the underside of the feed board to a short microstrip with a
#                            launch pad ("edge": microstrip from the board edge, the original feed)
#   PORT_MODEL = "sma"       wave ports at the real connection (the coax, or the edge-launch SMA of the edge feed);
#                            "lumped" puts a lumped port at the microstrip start instead
#   METAL_MODEL = "copper"   finite-conductivity copper (thickness, roughness) instead of perfect conductors
#   INCLUDE_SPACERS = True   corner standoff stacks holding the two air gaps
# ==============================================================================

import os, re
import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

P1_SECTION_L_MM = 0   # Iteration 4 default: no port-1 section (a batch override sets it)
execfile(r"C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry\sym_design_values.py")

try:
    oDesktop.RestoreWindow()
except:
    pass

# --- 1. Open (or create) the dedicated FR4 project ---
project_path = os.path.join(PROJECT_DIR, PROJECT_NAME + ".aedt")
if PROJECT_NAME in list(oDesktop.GetProjectList()):
    oProject = oDesktop.SetActiveProject(PROJECT_NAME)
elif os.path.exists(project_path):
    oProject = oDesktop.OpenProject(project_path)
else:
    oProject = oDesktop.NewProject()
    oProject.SaveAs(project_path, True)

# --- 2. Replace any previous build of the design (an active design cannot be deleted in place) ---
if DESIGN_NAME in list(oProject.GetTopDesignList()):
    tmp_name = DESIGN_NAME + "_rebuild"
    oDesign = oProject.InsertDesign("HFSS", tmp_name, "DrivenModal", "")
    oProject.DeleteDesign(DESIGN_NAME)
    oProject.Save()  # the deleted design keeps its name reserved until the project is saved
    oDesign.RenameDesignInstance(tmp_name, DESIGN_NAME)
else:
    oDesign = oProject.InsertDesign("HFSS", DESIGN_NAME, "DrivenModal", "")

oProject.SetActiveDesign(DESIGN_NAME)
oEditor = oDesign.SetActiveEditor("3D Modeler")
oBoundary = oDesign.GetModule("BoundarySetup")
oAnalysis = oDesign.GetModule("AnalysisSetup")
oDefinitionManager = oProject.GetDefinitionManager()

# --- 3. Substrate Material (FR4) ---
# FR4_epoxy ships with the HFSS system library; define it only if it is missing.
if not oDefinitionManager.DoesMaterialExist(SUBSTRATE_MATERIAL):
    oDefinitionManager.AddMaterial([
        "NAME:" + SUBSTRATE_MATERIAL,
        "permittivity:=", str(SUBSTRATE_EPS_R),
        "dielectric_loss_tangent:=", str(SUBSTRATE_TAN_D)
    ])
# Hardware-model materials
if PORT_MODEL == "sma" and not oDefinitionManager.DoesMaterialExist("SMA_PTFE"):
    oDefinitionManager.AddMaterial(["NAME:SMA_PTFE", "permittivity:=", str(SMA_PTFE_EPS_R),
                                    "dielectric_loss_tangent:=", "0.0002"])
if INCLUDE_SPACERS and SPACER_MATERIAL == "Nylon_PA66" and not oDefinitionManager.DoesMaterialExist("Nylon_PA66"):
    oDefinitionManager.AddMaterial(["NAME:Nylon_PA66", "permittivity:=", str(NYLON_EPS_R),
                                    "dielectric_loss_tangent:=", str(NYLON_TAN_D)])

# Printed metal: perfect conductor (design model) or rough copper of finite thickness (METAL_MODEL = "copper")
def assign_metal(boundary_name, objects, material="copper", roughness=None):
    if METAL_MODEL == "copper":
        oBoundary.AssignFiniteCond([
            "NAME:" + boundary_name,
            "Objects:=", objects,
            "UseMaterial:=", True,
            "Material:=", material,
            "UseThickness:=", True,
            "Thickness:=", COPPER_THICKNESS,
            "Roughness:=", COPPER_ROUGHNESS if roughness is None else roughness,
            "InfGroundPlane:=", False,
            "IsTwoSided:=", False,
            "IsInternal:=", True
        ])
    else:
        oBoundary.AssignPerfectE([
            "NAME:" + boundary_name,
            "Objects:=", objects,
            "InfGroundPlane:=", False
        ])

# Helper function to create FR4 boards; fails loudly instead of substituting another material
def create_substrate_box(box_name, z, zs, color, transparency=0.6):
    oEditor.CreateBox(
        [
            "NAME:BoxParameters",
            "XPosition:=", "-gnd_size/2",
            "YPosition:=", "-gnd_size/2",
            "ZPosition:=", z,
            "XSize:=", "gnd_size",
            "YSize:=", "gnd_size",
            "ZSize:=", zs
        ],
        [
            "NAME:Attributes",
            "Name:=", box_name,
            "Flags:=", "",
            "Color:=", color,
            "Transparency:=", transparency,
            "PartCoordinateSystem:=", "Global",
            "MaterialName:=", SUBSTRATE_MATERIAL,
            "SolveInside:=", True
        ]
    )
    assigned = oEditor.GetPropertyValue("Geometry3DAttributeTab", box_name, "Material")
    if SUBSTRATE_MATERIAL.lower() not in assigned.lower():
        raise Exception("{} was assigned {} instead of {}".format(box_name, assigned, SUBSTRATE_MATERIAL))

# Helper for zero-thickness metal sheets in the XY plane
def create_sheet(name, x, y, z, w, h, color=None):
    attrs = ["NAME:Attributes", "Name:=", name]
    if color:
        attrs += ["Color:=", color]
    oEditor.CreateRectangle(
        [
            "NAME:RectangleParameters",
            "IsCovered:=", True,
            "XStart:=", x,
            "YStart:=", y,
            "ZStart:=", z,
            "Width:=", w,
            "Height:=", h,
            "WhichAxis:=", "Z"
        ],
        attrs
    )

# --- 4. Define Design Properties (Supports NewProps and ChangedProps) ---
def add_var(name, val):
    try:
        oDesign.ChangeProperty([
            "NAME:AllTabs",
            [
                "NAME:LocalVariableTab",
                ["NAME:PropServers", "LocalVariables"],
                [
                    "NAME:NewProps",
                    [
                        "NAME:" + name,
                        "PropType:=", "VariableProp",
                        "UserDef:=", True,
                        "Value:=", val
                    ]
                ]
            ]
        ])
    except:
        oDesign.ChangeProperty([
            "NAME:AllTabs",
            [
                "NAME:LocalVariableTab",
                ["NAME:PropServers", "LocalVariables"],
                [
                    "NAME:ChangedProps",
                    [
                        "NAME:" + name,
                        "Value:=", val
                    ]
                ]
            ]
        ])

for var_name, var_val in DESIGN_VARS + HARDWARE_VARS:
    add_var(var_name, var_val)

slot1_y = "{:.6g}mm".format(SLOT1_Y_MM)
patch_z = "air_h1"
ms_z = "air_h1 + sub2_h + air_gap"
stack_top = ms_z + " + sub3_h"

# Standoff stack positions (board corners)
CORNERS = []
for _sx in (-1, 1):
    for _sy in (-1, 1):
        CORNERS.append(("{}*(gnd_size/2 - spacer_inset)".format(_sx), "{}*(gnd_size/2 - spacer_inset)".format(_sy)))

# Prisms with few sides keep the initial mesh small (Student mesh limit); num_sides "0" is a true cylinder
def create_cylinder(name, x, y, z, radius, height, axis, material, num_sides="0"):
    oEditor.CreateCylinder(
        [
            "NAME:CylinderParameters",
            "XCenter:=", x,
            "YCenter:=", y,
            "ZCenter:=", z,
            "Radius:=", radius,
            "Height:=", height,
            "WhichAxis:=", axis,
            "NumSides:=", num_sides
        ],
        ["NAME:Attributes", "Name:=", name, "MaterialName:=", material, "SolveInside:=", material != "pec"]
    )

def create_box(name, x, y, z, xs, ys, zs, material):
    oEditor.CreateBox(
        ["NAME:BoxParameters", "XPosition:=", x, "YPosition:=", y, "ZPosition:=", z,
         "XSize:=", xs, "YSize:=", ys, "ZSize:=", zs],
        ["NAME:Attributes", "Name:=", name, "MaterialName:=", material, "SolveInside:=", material != "pec"]
    )

# Round coax shields (COAX_SHAPE "round"): 16-sided metal prisms, copper in the hardware model, not meshed inside,
# joined to an explicit bottom-layer ground strip by a solder fillet. Strips are collected for one metal boundary.
COAX_STRIPS = []

def _shield_metal():
    return "copper" if METAL_MODEL == "copper" else "pec"

def create_round_shield(name, x, y, length, axis, board_from, board_len):
    """Shield of diameter coax_od along axis "X" or "Y", starting at (x, y) on its axis; the fillet and strip run
    over the on-board part, from board_from for board_len (both along the axis)."""
    z_c = "-sub1_h - coax_od/2"
    oEditor.CreateCylinder(
        ["NAME:CylinderParameters", "XCenter:=", x, "YCenter:=", y, "ZCenter:=", z_c, "Radius:=", "coax_od/2",
         "Height:=", length, "WhichAxis:=", axis, "NumSides:=", "16"],
        ["NAME:Attributes", "Name:=", name, "MaterialName:=", _shield_metal(), "SolveInside:=", False])
    if axis == "X":
        fx, fy, fw, fh = board_from, y + " - fil_w/2", board_len, "fil_w"
        sx, sy, sw, sh = board_from, y + " - strip_w/2", board_len, "strip_w"
    else:
        fx, fy, fw, fh = x + " - fil_w/2", board_from, "fil_w", board_len
        sx, sy, sw, sh = x + " - strip_w/2", board_from, "strip_w", board_len
    oEditor.CreateBox(
        ["NAME:BoxParameters", "XPosition:=", fx, "YPosition:=", fy, "ZPosition:=", "-sub1_h - fil_h",
         "XSize:=", fw, "YSize:=", fh, "ZSize:=", "fil_h"],
        ["NAME:Attributes", "Name:=", name + "_Fillet", "MaterialName:=", _shield_metal(), "SolveInside:=", False])
    oEditor.Unite(["NAME:Selections", "Selections:=", name + "," + name + "_Fillet"],
                  ["NAME:UniteParameters", "KeepOriginals:=", False])
    create_sheet(name + "_Strip", sx, sy, "-sub1_h", sw, sh)
    COAX_STRIPS.append(name + "_Strip")

def subtract(blanks, tools, keep_tools=True):
    oEditor.Subtract(
        ["NAME:Selections", "Blank Parts:=", ",".join(blanks), "Tool Parts:=", ",".join(tools)],
        ["NAME:SubtractParameters", "KeepOriginals:=", keep_tools]
    )

# --- 5. FR4 Boards ---
create_substrate_box("Substrate_Feed", "-sub1_h", "sub1_h", "(0 128 0)", 0.6)
create_substrate_box("Substrate_Patch", patch_z, "sub2_h", "(0 0 160)", 0.7)
create_substrate_box("Substrate_MS", ms_z, "sub3_h", "(70 130 180)", 0.75)

# --- 6. Ground Plane with Coupling Slots (Z = 0) ---
create_sheet("Ground_Plane", "-gnd_size/2", "-gnd_size/2", "0mm", "gnd_size", "gnd_size", "(255 128 0)")

# Slot 1: long along y, centered at (0, SLOT1_Y); optional H end arms along x (symmetric about x = 0)
create_sheet("Slot1_Cut", "-slot1_w/2", slot1_y + " - slot1_l/2", "0mm", "slot1_w", "slot1_l")
if SLOT1_H_SHAPED:
    for arm, y_end in (("Slot1_ArmTop", slot1_y + " + slot1_l/2"), ("Slot1_ArmBottom", slot1_y + " - slot1_l/2")):
        create_sheet(arm, "-slot1_arm/2", y_end + " - slot1_w/2", "0mm", "slot1_arm", "slot1_w")
    oEditor.Unite(
        ["NAME:Selections", "Selections:=", "Slot1_Cut,Slot1_ArmTop,Slot1_ArmBottom"],
        ["NAME:UniteParameters", "KeepOriginals:=", False]
    )
# Slot 2: long along x, centered at (0, slot2_y)
create_sheet("Slot2_Cut", "-slot2_l/2", "slot2_y - slot2_w/2", "0mm", "slot2_l", "slot2_w")
tool_parts = ["Slot1_Cut", "Slot2_Cut"]

if INCLUDE_CDGR:
    # Cross-shaped defected-ground resonator centered at (cdgr_x, cdgr_y)
    create_sheet("CDGR_Arm1", "cdgr_x - cdgr_l/2", "cdgr_y - cdgr_w/2", "0mm", "cdgr_l", "cdgr_w")
    create_sheet("CDGR_Arm2", "cdgr_x - cdgr_w/2", "cdgr_y - cdgr_l/2", "0mm", "cdgr_w", "cdgr_l")
    oEditor.Unite(
        ["NAME:Selections", "Selections:=", "CDGR_Arm1,CDGR_Arm2"],
        ["NAME:UniteParameters", "KeepOriginals:=", False]
    )
    tool_parts.append("CDGR_Arm1")

if INCLUDE_SPACERS:
    # Clearance holes for the corner screws
    for k, (cx, cy) in enumerate(CORNERS):
        oEditor.CreateCircle(
            ["NAME:CircleParameters", "IsCovered:=", True, "XCenter:=", cx, "YCenter:=", cy, "ZCenter:=", "0mm",
             "Radius:=", "screw_d/2 + 0.1mm", "WhichAxis:=", "Z", "NumSegments:=", "0"],
            ["NAME:Attributes", "Name:=", "Gnd_Hole_{}".format(k + 1)]
        )
        tool_parts.append("Gnd_Hole_{}".format(k + 1))

oEditor.Subtract(
    [
        "NAME:Selections",
        "Blank Parts:=", "Ground_Plane",
        "Tool Parts:=", ",".join(tool_parts)
    ],
    ["NAME:SubtractParameters", "KeepOriginals:=", False]
)
assign_metal("Metal_Ground", ["Ground_Plane"])

# --- 7. Radiating Patch (underside of the patch board, Z = air_h1; patch_dx/dy = assembly offset) ---
create_sheet("Radiating_Patch", "patch_dx - patch_l/2", "patch_dy - patch_w/2", patch_z, "patch_l", "patch_w", "(255 215 0)")
assign_metal("Metal_Patch", ["Radiating_Patch"])

# --- 8. 50-Ohm Feed Lines (Z = -sub1_h) ---
# Feed 1: along y = SLOT1_Y, crossing slot 1 at x = 0 and ending stub1_l beyond it
# Feed 2: along x = 0, crossing slot 2 and ending stub2_l beyond it
# FEED_MODEL "edge": the microstrip starts at the board edge. "coax": it starts ms_len1 / ms_len2 from the slot
# centre, where the semi-rigid coax that runs along the underside of the board joins it.
if FEED_MODEL == "coax" and P1_ROUTE == "symmetric":
    feed1_x0, feed1_len = "-p1_side - w_feed/2", "p1_side + w_feed/2 + stub1_l"
    feed2_y1, feed2_len = "slot2_y + ms_len2", "ms_len2 + stub2_l"
elif FEED_MODEL == "coax":
    feed1_x0, feed1_len = "-ms_len1", "ms_len1 + stub1_l"
    feed2_y1, feed2_len = "slot2_y + ms_len2", "ms_len2 + stub2_l"
else:
    feed1_x0, feed1_len = "-gnd_size/2", "gnd_size/2 + stub1_l"
    feed2_y1, feed2_len = "gnd_size/2", "gnd_size/2 - slot2_y + stub2_l"
if FEED_MODEL == "coax" and P1_ROUTE != "symmetric" and P1_SECTION_L_MM > 0:
    # Iteration 4: port 1 starts with a narrow (high-impedance) section, sec1_w wide and sec1_l long, sec1_x0 from the
    # coax junction (0 with no launch pad; pad_l when a wider pad sits at the junction), then the 50-ohm line runs
    # to the slot and on to the end of the stub.
    create_sheet("FeedLine_Port1", "-ms_len1 + sec1_x0 + sec1_l", slot1_y + " - w_feed/2", "-sub1_h",
                 "ms_len1 - sec1_x0 - sec1_l + stub1_l", "w_feed")
    create_sheet("P1_Section", "-ms_len1 + sec1_x0", slot1_y + " - sec1_w/2", "-sub1_h", "sec1_l", "sec1_w")
    oEditor.Unite(["NAME:Selections", "Selections:=", "FeedLine_Port1,P1_Section"],
                  ["NAME:UniteParameters", "KeepOriginals:=", False])
else:
    create_sheet("FeedLine_Port1", feed1_x0, slot1_y + " - w_feed/2", "-sub1_h", feed1_len, "w_feed")
create_sheet("FeedLine_Port2", "-w_feed/2", "slot2_y - stub2_l", "-sub1_h", "w_feed", feed2_len)
if FEED_MODEL == "coax" and P1_ROUTE == "symmetric":
    # Port 1 starts at its coax junction (0, SLOT1_Y - p1_drop) below the lower end of slot 1, runs west to
    # x = -p1_side, north to y = SLOT1_Y, then east across slot 1 (the line created above, ending stub1_l past it)
    _yl = slot1_y + " - p1_drop"
    create_sheet("P1_SegA", "-p1_side - w_feed/2", _yl + " - w_feed/2", "-sub1_h", "p1_side + w_feed", "w_feed")
    create_sheet("P1_SegB", "-p1_side - w_feed/2", _yl + " - w_feed/2", "-sub1_h", "w_feed", "p1_drop + w_feed")
    oEditor.Unite(["NAME:Selections", "Selections:=", "FeedLine_Port1,P1_SegA,P1_SegB"],
                  ["NAME:UniteParameters", "KeepOriginals:=", False])
if FEED_MODEL == "coax":
    # Launch pads (pad_l long, from the junction toward the slot): their extra capacitance to the ground plane
    # cancels the series inductance of the bent-up coax centre conductor
    if P1_ROUTE == "symmetric":
        # at the junction (0, SLOT1_Y - p1_drop), pad_l long from the line end toward the slot (along -x). It widens
        # the line only toward +y: on the -y side the coax shield end lies in the same plane, p1_coax_gap away.
        create_sheet("LaunchPad_Port1", "w_feed/2 - pad_l", slot1_y + " - p1_drop - w_feed/2", "-sub1_h", "pad_l", "pad1_w")
    else:
        create_sheet("LaunchPad_Port1", feed1_x0, slot1_y + " - pad1_w/2", "-sub1_h", "pad_l", "pad1_w")
    create_sheet("LaunchPad_Port2", "-pad2_w/2", feed2_y1 + " - pad_l", "-sub1_h", "pad2_w", "pad_l")
    for _line, _pad in (("FeedLine_Port1", "LaunchPad_Port1"), ("FeedLine_Port2", "LaunchPad_Port2")):
        oEditor.Unite(["NAME:Selections", "Selections:=", _line + "," + _pad],
                      ["NAME:UniteParameters", "KeepOriginals:=", False])
feed_metal = ["FeedLine_Port1", "FeedLine_Port2"]
if FEED_MODEL == "coax" and DUMMY_STRIP != "none":
    # Mirror of port 1's microstrip on the +x side, from dummy_gap past the stub end to x = +ms_len1, with the mirror
    # of the port-1 launch pad. It carries no signal; it makes the feed-layer copper mirror-symmetric about x = 0.
    create_sheet("Dummy_Strip", "stub1_l + dummy_gap", slot1_y + " - w_feed/2", "-sub1_h",
                 "ms_len1 - stub1_l - dummy_gap", "w_feed")
    create_sheet("Dummy_Pad", "ms_len1 - pad_l", slot1_y + " - pad1_w/2", "-sub1_h", "pad_l", "pad1_w")
    oEditor.Unite(["NAME:Selections", "Selections:=", "Dummy_Strip,Dummy_Pad"],
                  ["NAME:UniteParameters", "KeepOriginals:=", False])
    feed_metal.append("Dummy_Strip")
assign_metal("Metal_Feeds", feed_metal)

# --- 9. 3x3 Metasurface (underside of the metasurface board; ms_dx/dy = assembly offset) ---
if INCLUDE_METASURFACE:
    all_ms = []
    for i in range(-1, 2):
        for j in range(-1, 2):
            ms_name = "MS_Cell_{}_{}".format(i + 1, j + 1)
            create_sheet(ms_name,
                         "ms_dx + {}*(ms_wx + ms_gap) - ms_wx/2".format(i),
                         "ms_dy + {}*(ms_wy + ms_gap) - ms_wy/2".format(j),
                         ms_z, "ms_wx", "ms_wy", "(255 215 0)")
            all_ms.append(ms_name)
    assign_metal("Metal_Metasurface", all_ms)

# --- 10. Optional Reflector (metal plate refl_h below the feed board, blocks the slots' back radiation) ---
stack_bottom = "-sub1_h"
if INCLUDE_REFLECTOR:
    stack_bottom = "-sub1_h - refl_h"
    create_sheet("Reflector", "-refl_size/2", "-refl_size/2", stack_bottom, "refl_size", "refl_size", "(192 192 192)")
    assign_metal("Metal_Reflector", ["Reflector"], material="aluminum", roughness="0um")

# --- 10b. Optional corner standoff stacks: lower spacer, upper spacer, M3 screw through all boards, head, nut ---
if INCLUDE_SPACERS:
    spacer_names = []
    for k, (cx, cy) in enumerate(CORNERS):
        base = "Spacer_{}".format(k + 1)
        # Hex standoffs, head and nut; octagonal screw shank (inside the round ground-plane clearance hole)
        create_cylinder(base, cx, cy, "0mm", "spacer_d/2", "air_h1", "Z", SPACER_MATERIAL, "6")
        create_cylinder(base + "_Upper", cx, cy, patch_z + " + sub2_h", "spacer_d/2", "air_gap", "Z", SPACER_MATERIAL, "6")
        create_cylinder(base + "_Screw", cx, cy, "-sub1_h", "screw_d/2", stack_top + " + sub1_h", "Z", SPACER_MATERIAL, "8")
        create_cylinder(base + "_Head", cx, cy, stack_top, "screw_head_d/2", "screw_head_h", "Z", SPACER_MATERIAL, "6")
        create_cylinder(base + "_Nut", cx, cy, "-sub1_h - screw_head_h", "screw_head_d/2", "screw_head_h", "Z", SPACER_MATERIAL, "6")
        oEditor.Unite(
            ["NAME:Selections", "Selections:=", ",".join([base, base + "_Upper", base + "_Screw", base + "_Head", base + "_Nut"])],
            ["NAME:UniteParameters", "KeepOriginals:=", False]
        )
        spacer_names.append(base)
    # Screw holes through the three boards
    subtract(["Substrate_Feed", "Substrate_Patch", "Substrate_MS"], spacer_names)

# --- 11. Radiation Air Enclosure (air_pad clearance on every side) ---
oEditor.CreateBox(
    [
        "NAME:BoxParameters",
        "XPosition:=", "-gnd_size/2 - air_pad",
        "YPosition:=", "-gnd_size/2 - air_pad",
        "ZPosition:=", stack_bottom + " - air_pad",
        "XSize:=", "gnd_size + 2*air_pad",
        "YSize:=", "gnd_size + 2*air_pad",
        "ZSize:=", "air_h1 + sub2_h + air_gap + sub3_h + 2*air_pad - (" + stack_bottom + ")"
    ],
    [
        "NAME:Attributes",
        "Name:=", "Air_Box",
        "Color:=", "(230 230 250)",
        "Transparency:=", 0.9,
        "MaterialName:=", "vacuum",
        "SolveInside:=", True
    ]
)
oBoundary.AssignRadiation([
    "NAME:Rad_Boundary",
    "Objects:=", ["Air_Box"]
])

# --- 12. Ports at the board edges ---
# Integration lines need literal coordinates, so they are evaluated from DESIGN_VARS here;
# re-run this script after changing gnd_size, sub1_h, SLOT1_Y_MM or the SMA dimensions.
dims_mm = dict((k, float(v[:-2])) for k, v in DESIGN_VARS + HARDWARE_VARS if v.endswith("mm"))

def mm(value):
    return "{:.6g}mm".format(value)

half = dims_mm["gnd_size"] / 2
feed_bottom = mm(-dims_mm["sub1_h"])

def create_sma(port_name, along_x):
    # Edge-launch SMA: square PEC body holding a 50-Ohm PTFE coax (12-sided) sma_len long; the center pin
    # continues sma_pin_over onto the underside trace. The body extends 1 mm behind the coax, so the wave
    # port on the far end of the PTFE is backed by metal (internal port). The body also returns the
    # ground: its face at the board edge meets the ground plane.
    # Port 1 points along -x at y = SLOT1_Y; port 2 points along +y at x = 0.
    z_c = "-sub1_h - sma_pin_d/2"           # pin axis: pin rests on the trace (trace faces -z)
    zc = -dims_mm["sub1_h"] - dims_mm["sma_pin_d"] / 2
    if along_x:
        lat = slot1_y
        start = "-gnd_size/2 - sma_len"
        create_box(port_name + "_SMA_Body", start + " - 1mm", lat + " - sma_body/2", z_c + " - sma_body/2",
                   "sma_len + 1mm", "sma_body", "sma_body", "pec")
        create_cylinder(port_name + "_SMA_PTFE", start, lat, z_c, "sma_diel_d/2", "sma_len", "X", "SMA_PTFE", "12")
        create_cylinder(port_name + "_SMA_Pin", start, lat, z_c, "sma_pin_d/2", "sma_len", "X", "pec", "12")
        create_box(port_name + "_SMA_Tab", "-gnd_size/2", lat + " - sma_pin_d/2", z_c,
                   "sma_pin_over", "sma_pin_d", "sma_pin_d/2", "pec")
        port_xy = [mm(-half - dims_mm["sma_len"]), slot1_y]
    else:
        lat = "0mm"
        start = "gnd_size/2"
        create_box(port_name + "_SMA_Body", "-sma_body/2", start, z_c + " - sma_body/2",
                   "sma_body", "sma_len + 1mm", "sma_body", "pec")
        create_cylinder(port_name + "_SMA_PTFE", lat, start, z_c, "sma_diel_d/2", "sma_len", "Y", "SMA_PTFE", "12")
        create_cylinder(port_name + "_SMA_Pin", lat, start, z_c, "sma_pin_d/2", "sma_len", "Y", "pec", "12")
        create_box(port_name + "_SMA_Tab", "-sma_pin_d/2", "gnd_size/2 - sma_pin_over", z_c,
                   "sma_pin_d", "sma_pin_over", "sma_pin_d/2", "pec")
        port_xy = ["0mm", mm(half + dims_mm["sma_len"])]
    subtract([port_name + "_SMA_Body"], [port_name + "_SMA_PTFE"])
    subtract([port_name + "_SMA_PTFE"], [port_name + "_SMA_Pin"])
    oEditor.Unite(["NAME:Selections", "Selections:=", port_name + "_SMA_Pin," + port_name + "_SMA_Tab"],
                  ["NAME:UniteParameters", "KeepOriginals:=", False])
    # Wave port on the far PTFE end face (an annulus); find it by a point midway between pin and outer conductor
    r_mid = (dims_mm["sma_pin_d"] + dims_mm["sma_diel_d"]) / 4
    port_face = oEditor.GetFaceByPosition(["NAME:FaceParameters", "BodyName:=", port_name + "_SMA_PTFE",
                                           "XPosition:=", port_xy[0], "YPosition:=", port_xy[1],
                                           "ZPosition:=", mm(zc + r_mid)])
    # Integration line from the pin to the outer conductor (signal to ground, as for the lumped ports);
    # both ends stay inside the PTFE whichever way the 12-sided polygons are oriented
    line_start = port_xy + [mm(zc + dims_mm["sma_pin_d"] / 2)]
    line_end = port_xy + [mm(zc + 0.96 * dims_mm["sma_diel_d"] / 2)]
    oBoundary.AssignWavePort([
        "NAME:" + port_name,
        "Faces:=", [int(port_face)],
        "NumModes:=", 1,
        "UseLineModeAlignment:=", False,
        "DoDeembed:=", False,
        "RenormalizeAllTerminals:=", True,
        [
            "NAME:Modes",
            [
                "NAME:Mode1",
                "ModeNum:=", 1,
                "UseIntLine:=", True,
                ["NAME:IntLine", "Start:=", line_start, "End:=", line_end],
                "AlignmentGroup:=", 0,
                "CharImp:=", "Zpi"
            ]
        ],
        "ShowReporterFilter:=", False,
        "ReporterFilter:=", [True],
        "UseAnalyticAlignment:=", False
    ])

def create_coax_feed(port_name, along_x):
    # Semi-rigid coax lying flat on the underside of the feed board, from coax_ext beyond the board edge to
    # coax_gap short of the microstrip start. The square PEC shield stands for the round shield soldered to a
    # bottom-layer ground strip; its top face is that strip. Vias every via_pitch tie the strip to the ground
    # plane, so the coax return current reaches the microstrip ground at the junction and the FR4 between
    # shield and ground plane cannot resonate. The bare centre conductor bends up onto the trace start.
    # Port 1 runs along x at y = SLOT1_Y; port 2 along y at x = 0.
    z_c = "-sub1_h - coax_od/2"
    zc = -dims_mm["sub1_h"] - dims_mm["coax_od"] / 2
    if along_x:
        junction = -dims_mm["ms_len1"]
        far = "-gnd_size/2 - coax_ext"
        shield_end = "-ms_len1 - coax_gap"
        if COAX_SHAPE == "round":
            create_round_shield(port_name + "_Coax_Shield", far + " - 1mm", slot1_y,
                                "gnd_size/2 + coax_ext + 1mm - ms_len1 - coax_gap", "X",
                                "-gnd_size/2", "gnd_size/2 - ms_len1 - coax_gap")
        else:
            create_box(port_name + "_Coax_Shield", far + " - 1mm", slot1_y + " - coax_od/2", z_c + " - coax_od/2",
                       "gnd_size/2 + coax_ext + 1mm - ms_len1 - coax_gap", "coax_od", "coax_od", "pec")
        create_cylinder(port_name + "_Coax_PTFE", far, slot1_y, z_c, "coax_diel_d/2",
                        "gnd_size/2 + coax_ext - ms_len1 - coax_gap", "X", "SMA_PTFE", "12")
        create_cylinder(port_name + "_Coax_Pin", far, slot1_y, z_c, "coax_pin_d/2",
                        "gnd_size/2 + coax_ext - ms_len1 + coax_pin_d", "X", "pec", "12")
        create_box(port_name + "_Coax_Riser", "-ms_len1", slot1_y + " - coax_pin_d/2", z_c,
                   "coax_pin_d", "coax_pin_d", "coax_od/2", "pec")
        via_pos = []
        x = junction - dims_mm["coax_gap"] - dims_mm["via_d"]
        while x > -half + 1.0:
            via_pos.append((mm(x - dims_mm["via_d"] / 2), mm(SLOT1_Y_MM - dims_mm["via_d"] / 2)))
            x -= dims_mm["via_pitch"]
        port_xy = [mm(-half - dims_mm["coax_ext"]), slot1_y]
    else:
        junction = dims_mm["slot2_y"] + dims_mm["ms_len2"]
        far = "gnd_size/2 + coax_ext"
        if COAX_SHAPE == "round":
            create_round_shield(port_name + "_Coax_Shield", "0mm", "slot2_y + ms_len2 + coax_gap",
                                "gnd_size/2 + coax_ext + 1mm - slot2_y - ms_len2 - coax_gap", "Y",
                                "slot2_y + ms_len2 + coax_gap", "gnd_size/2 - slot2_y - ms_len2 - coax_gap")
        else:
            create_box(port_name + "_Coax_Shield", "-coax_od/2", "slot2_y + ms_len2 + coax_gap", z_c + " - coax_od/2",
                       "coax_od", "gnd_size/2 + coax_ext + 1mm - slot2_y - ms_len2 - coax_gap", "coax_od", "pec")
        create_cylinder(port_name + "_Coax_PTFE", "0mm", "slot2_y + ms_len2 + coax_gap", z_c, "coax_diel_d/2",
                        "gnd_size/2 + coax_ext - slot2_y - ms_len2 - coax_gap", "Y", "SMA_PTFE", "12")
        create_cylinder(port_name + "_Coax_Pin", "0mm", "slot2_y + ms_len2 - coax_pin_d", z_c, "coax_pin_d/2",
                        "gnd_size/2 + coax_ext - slot2_y - ms_len2 + coax_pin_d", "Y", "pec", "12")
        create_box(port_name + "_Coax_Riser", "-coax_pin_d/2", "slot2_y + ms_len2 - coax_pin_d", z_c,
                   "coax_pin_d", "coax_pin_d", "coax_od/2", "pec")
        via_pos = []
        y = junction + dims_mm["coax_gap"] + dims_mm["via_d"]
        while y < half - 1.0:
            via_pos.append((mm(-dims_mm["via_d"] / 2), mm(y - dims_mm["via_d"] / 2)))
            y += dims_mm["via_pitch"]
        port_xy = ["0mm", mm(half + dims_mm["coax_ext"])]
    subtract([port_name + "_Coax_Shield"], [port_name + "_Coax_PTFE"])
    subtract([port_name + "_Coax_PTFE"], [port_name + "_Coax_Pin"])
    oEditor.Unite(["NAME:Selections", "Selections:=", port_name + "_Coax_Pin," + port_name + "_Coax_Riser"],
                  ["NAME:UniteParameters", "KeepOriginals:=", False])
    vias = []
    for k, (vx, vy) in enumerate(via_pos):
        name = "{}_Via_{}".format(port_name, k + 1)
        create_box(name, vx, vy, "-sub1_h", "via_d", "via_d", "sub1_h", "pec")
        vias.append(name)
    subtract(["Substrate_Feed"], vias)
    # Wave port on the far PTFE end face, as for the edge SMA
    r_mid = (dims_mm["coax_pin_d"] + dims_mm["coax_diel_d"]) / 4
    port_face = oEditor.GetFaceByPosition(["NAME:FaceParameters", "BodyName:=", port_name + "_Coax_PTFE",
                                           "XPosition:=", port_xy[0], "YPosition:=", port_xy[1],
                                           "ZPosition:=", mm(zc + r_mid)])
    line_start = port_xy + [mm(zc + dims_mm["coax_pin_d"] / 2)]
    line_end = port_xy + [mm(zc + 0.96 * dims_mm["coax_diel_d"] / 2)]
    oBoundary.AssignWavePort([
        "NAME:" + port_name,
        "Faces:=", [int(port_face)],
        "NumModes:=", 1,
        "UseLineModeAlignment:=", False,
        "DoDeembed:=", False,
        "RenormalizeAllTerminals:=", True,
        [
            "NAME:Modes",
            [
                "NAME:Mode1",
                "ModeNum:=", 1,
                "UseIntLine:=", True,
                ["NAME:IntLine", "Start:=", line_start, "End:=", line_end],
                "AlignmentGroup:=", 0,
                "CharImp:=", "Zpi"
            ]
        ],
        "ShowReporterFilter:=", False,
        "ReporterFilter:=", [True],
        "UseAnalyticAlignment:=", False
    ])

def create_coax_feed_p1_symmetric(port_name):
    # Port 1's coax on the symmetry plane: along x = 0 from coax_ext beyond the -y board edge to coax_gap short of
    # the junction at (0, SLOT1_Y - p1_drop), mirroring port 2's coax about y; same shield, strip, vias and port.
    z_c = "-sub1_h - coax_od/2"
    zc = -dims_mm["sub1_h"] - dims_mm["coax_od"] / 2
    jy = SLOT1_Y_MM - dims_mm["p1_drop"]
    yl = slot1_y + " - p1_drop"
    far = "-gnd_size/2 - coax_ext"
    create_box(port_name + "_Coax_Shield", "-coax_od/2", far + " - 1mm", z_c + " - coax_od/2",
               "coax_od", yl + " - p1_coax_gap - (" + far + " - 1mm)", "coax_od", "pec")
    create_cylinder(port_name + "_Coax_PTFE", "0mm", far, z_c, "coax_diel_d/2",
                    yl + " - p1_coax_gap - (" + far + ")", "Y", "SMA_PTFE", "12")
    create_cylinder(port_name + "_Coax_Pin", "0mm", far, z_c, "coax_pin_d/2",
                    yl + " + coax_pin_d/2 - (" + far + ")", "Y", "pec", "12")
    create_box(port_name + "_Coax_Riser", "-coax_pin_d/2", yl + " - coax_pin_d/2", z_c,
               "coax_pin_d", "coax_pin_d", "coax_od/2", "pec")
    via_pos = []
    y = jy - dims_mm["p1_coax_gap"] - dims_mm["via_d"]
    while y > -half + 1.0:
        via_pos.append((mm(-dims_mm["via_d"] / 2), mm(y - dims_mm["via_d"] / 2)))
        y -= dims_mm["via_pitch"]
    port_xy = ["0mm", mm(-half - dims_mm["coax_ext"])]
    subtract([port_name + "_Coax_Shield"], [port_name + "_Coax_PTFE"])
    subtract([port_name + "_Coax_PTFE"], [port_name + "_Coax_Pin"])
    oEditor.Unite(["NAME:Selections", "Selections:=", port_name + "_Coax_Pin," + port_name + "_Coax_Riser"],
                  ["NAME:UniteParameters", "KeepOriginals:=", False])
    vias = []
    for k, (vx, vy) in enumerate(via_pos):
        name = "{}_Via_{}".format(port_name, k + 1)
        create_box(name, vx, vy, "-sub1_h", "via_d", "via_d", "sub1_h", "pec")
        vias.append(name)
    subtract(["Substrate_Feed"], vias)
    r_mid = (dims_mm["coax_pin_d"] + dims_mm["coax_diel_d"]) / 4
    port_face = oEditor.GetFaceByPosition(["NAME:FaceParameters", "BodyName:=", port_name + "_Coax_PTFE",
                                           "XPosition:=", port_xy[0], "YPosition:=", port_xy[1],
                                           "ZPosition:=", mm(zc + r_mid)])
    line_start = port_xy + [mm(zc + dims_mm["coax_pin_d"] / 2)]
    line_end = port_xy + [mm(zc + 0.96 * dims_mm["coax_diel_d"] / 2)]
    oBoundary.AssignWavePort([
        "NAME:" + port_name, "Faces:=", [int(port_face)], "NumModes:=", 1,
        "UseLineModeAlignment:=", False, "DoDeembed:=", False, "RenormalizeAllTerminals:=", True,
        ["NAME:Modes", ["NAME:Mode1", "ModeNum:=", 1, "UseIntLine:=", True,
                       ["NAME:IntLine", "Start:=", line_start, "End:=", line_end],
                       "AlignmentGroup:=", 0, "CharImp:=", "Zpi"]],
        "ShowReporterFilter:=", False, "ReporterFilter:=", [True], "UseAnalyticAlignment:=", False])

def create_dummy_coax():
    # Mirror image of port 1's coax about x = 0: a solid shield (a coax offcut sealed at both ends, or a copper rod)
    # on its own via-stitched ground strip, from coax_gap beyond x = +ms_len1 to coax_ext past the +x board edge.
    # No centre conductor and no port. DUMMY_STRIP "short" adds the mirrored bare pin and riser, which join the
    # dummy strip's outer end to the shield.
    z_c = "-sub1_h - coax_od/2"
    if COAX_SHAPE == "round":
        create_round_shield("Dummy_Coax_Shield", "ms_len1 + coax_gap", slot1_y,
                            "gnd_size/2 + coax_ext + 1mm - ms_len1 - coax_gap", "X",
                            "ms_len1 + coax_gap", "gnd_size/2 - ms_len1 - coax_gap")
    else:
        # dummy_dx / dummy_dy (0 by default) model a hand-soldered rod placed off its nominal position: the inner end
        # moves by dummy_dx (far end fixed past the board edge), the whole rod by dummy_dy across its strip.
        create_box("Dummy_Coax_Shield", "ms_len1 + coax_gap + dummy_dx", slot1_y + " - coax_od/2 + dummy_dy",
                   z_c + " - coax_od/2", "gnd_size/2 + coax_ext + 1mm - ms_len1 - coax_gap - dummy_dx",
                   "coax_od", "coax_od", "pec")
    vias = []
    x = dims_mm["ms_len1"] + dims_mm["coax_gap"] + dims_mm["via_d"]
    while x < half - 1.0:
        name = "Dummy_Via_{}".format(len(vias) + 1)
        create_box(name, mm(x - dims_mm["via_d"] / 2), mm(SLOT1_Y_MM - dims_mm["via_d"] / 2), "-sub1_h",
                   "via_d", "via_d", "sub1_h", "pec")
        vias.append(name)
        x += dims_mm["via_pitch"]
    subtract(["Substrate_Feed"], vias)
    if DUMMY_STRIP == "short":
        create_box("Dummy_Pin", "ms_len1 - coax_pin_d", slot1_y + " - coax_pin_d/2", z_c + " - coax_pin_d/2",
                   "coax_pin_d + coax_gap", "coax_pin_d", "coax_pin_d", "pec")
        create_box("Dummy_Riser", "ms_len1 - coax_pin_d", slot1_y + " - coax_pin_d/2", z_c,
                   "coax_pin_d", "coax_pin_d", "coax_od/2", "pec")
        oEditor.Unite(["NAME:Selections", "Selections:=", "Dummy_Pin,Dummy_Riser"],
                      ["NAME:UniteParameters", "KeepOriginals:=", False])

def assign_port(port_name, sheet_name, start, end):
    faces = oEditor.GetFaceIDs(sheet_name)
    oBoundary.AssignLumpedPort([
        "NAME:" + port_name,
        "Faces:=", [int(faces[0])],
        "DoDeembed:=", False,
        [
            "NAME:Modes",
            [
                "NAME:Mode1",
                "ModeNum:=", 1,
                "UseIntLine:=", True,
                ["NAME:IntLine", "Start:=", start, "End:=", end],
                "CharImp:=", "50ohm"
            ]
        ],
        "ShowReporterFilter:=", False
    ])

if PORT_MODEL == "sma" and FEED_MODEL == "coax":
    if P1_ROUTE == "symmetric":
        create_coax_feed_p1_symmetric("Port1")
    else:
        create_coax_feed("Port1", True)
    create_coax_feed("Port2", False)
    if DUMMY_COAX:
        create_dummy_coax()
    if COAX_STRIPS:
        assign_metal("Metal_Coax_Strips", COAX_STRIPS)
elif PORT_MODEL == "sma":
    create_sma("Port1", True)
    create_sma("Port2", False)
else:
    # Lumped ports at the start of each microstrip (the board edge, or the coax junction inside the feed board)
    if FEED_MODEL == "coax":
        p1_x, p2_y = -dims_mm["ms_len1"], dims_mm["slot2_y"] + dims_mm["ms_len2"]
    else:
        p1_x, p2_y = -half, half
    # Port 1: YZ sheet centered on y = SLOT1_Y
    oEditor.CreateRectangle(
        [
            "NAME:RectangleParameters",
            "IsCovered:=", True,
            "XStart:=", feed1_x0,
            "YStart:=", slot1_y + " - w_feed/2",
            "ZStart:=", "-sub1_h",
            "Width:=", "w_feed",
            "Height:=", "sub1_h",
            "WhichAxis:=", "X"
        ],
        ["NAME:Attributes", "Name:=", "Port1_Sheet"]
    )
    assign_port("Port1", "Port1_Sheet", [mm(p1_x), slot1_y, feed_bottom], [mm(p1_x), slot1_y, "0mm"])

    # Port 2: ZX sheet centered on x = 0
    oEditor.CreateRectangle(
        [
            "NAME:RectangleParameters",
            "IsCovered:=", True,
            "XStart:=", "-w_feed/2",
            "YStart:=", feed2_y1,
            "ZStart:=", "-sub1_h",
            "Width:=", "sub1_h",
            "Height:=", "w_feed",
            "WhichAxis:=", "Y"
        ],
        ["NAME:Attributes", "Name:=", "Port2_Sheet"]
    )
    assign_port("Port2", "Port2_Sheet", ["0mm", mm(p2_y), feed_bottom], ["0mm", mm(p2_y), "0mm"])

# --- 13. Analysis Setup & Frequency Sweeps (Student Edition Mesh Limit) ---
# The Student edition aborts the whole solve (and discards results) once a mesh exceeds its limit
# (74,320 tetrahedra was rejected). 20% growth capped at 4000 tets/pass over 18 passes keeps the
# final mesh near 42k at most. Delta S plateaus near 0.007-0.008 for this model, so 0.01 is the
# tightest reliable target. Check the exported .conv file to confirm it was reached.
_setup_freq = ["Frequency:=", "3.5GHz"]
if SETUP_ADAPT_FREQS:
    _mf = []
    for _f in SETUP_ADAPT_FREQS:
        _mf += [_f + ":=", [SETUP_MAX_DELTA_S]]
    # The named nested array is required: the flat "MultipleAdaptiveFreqsSetup:=", _mf form is accepted silently
    # but saved as the default Broadband 2-20 GHz setup (audit_20261018). The read-back check below enforces this.
    _setup_freq = ["SolveType:=", "MultiFrequency", ["NAME:MultipleAdaptiveFreqsSetup"] + _mf]
oAnalysis.InsertSetup("HfssDriven", [
    "NAME:Setup1"] + _setup_freq + [
    "PortsOnly:=", False,
    "MaxDeltaS:=", SETUP_MAX_DELTA_S,
    "UseMatrixConv:=", False,
    "MaximumPasses:=", SETUP_MAX_PASSES,
    "MinimumPasses:=", 3,
    "MinimumConvergedPasses:=", SETUP_MIN_CONVERGED,
    "PercentRefinement:=", SETUP_PERCENT_REFINEMENT,
    "IsEnabled:=", True,
    "BasisOrder:=", SETUP_BASIS_ORDER,
    "DoLambdaRefine:=", True,
    "DoMaterialLambda:=", True,
    "SetLambdaTarget:=", False,
    "Target:=", 0.3333,
    "UseMaxTetIncrease:=", True,
    "MaxTetIncrease:=", SETUP_MAX_TET_INCREASE
])

# Broadband S-parameters
oAnalysis.InsertFrequencySweep("Setup1", [
    "NAME:Sweep1",
    "Type:=", "Interpolating",
    "SaveFields:=", False,
    "RangeType:=", "LinearStep",
    "RangeStart:=", SWEEP_START,
    "RangeEnd:=", SWEEP_STOP,
    "RangeStep:=", SWEEP_STEP
])

# Fields at the in-band frequencies used for gain / efficiency / pattern vs frequency
oAnalysis.InsertFrequencySweep("Setup1", [
    "NAME:Sweep_FF",
    "Type:=", "Discrete",
    "SaveFields:=", True,
    "RangeType:=", "LinearStep",
    "RangeStart:=", FARFIELD_FREQS[0],
    "RangeEnd:=", FARFIELD_FREQS[-1],
    "RangeStep:=", "0.1GHz"
])

# --- 14. Far-Field Spheres ---
oRadField = oDesign.GetModule("RadField")
# Principal-plane cuts (phi = 0 is the x-z plane, phi = 90 the y-z plane)
oRadField.InsertInfiniteSphereSetup([
    "NAME:Infinite_Sphere",
    "UseCustomRadiationSurface:=", False,
    "CSDefinition:=", "Theta-Phi",
    "Polarization:=", "Linear",
    "ThetaStart:=", "-180deg",
    "ThetaStop:=", "180deg",
    "ThetaStep:=", "2deg",
    "PhiStart:=", "0deg",
    "PhiStop:=", "90deg",
    "PhiStep:=", "90deg",
    "UseLocalCS:=", False
])
# Full sphere for the 3D realized-gain plot
oRadField.InsertInfiniteSphereSetup([
    "NAME:Sphere_3D",
    "UseCustomRadiationSurface:=", False,
    "CSDefinition:=", "Theta-Phi",
    "Polarization:=", "Linear",
    "ThetaStart:=", "0deg",
    "ThetaStop:=", "180deg",
    "ThetaStep:=", "5deg",
    "PhiStart:=", "0deg",
    "PhiStop:=", "360deg",
    "PhiStep:=", "5deg",
    "UseLocalCS:=", False
])

oProject.Save()

# Read the adaptive setup back from the saved project and stop if AEDT stored something other than what was asked.
_txt = open(project_path).read()
_i = _txt.find("SetupType='HfssDriven'")
_blk = _txt[_i:_txt.find("$end 'Setup1'", _i)] if _i >= 0 else ""
_solve = re.search(r"SolveType='(\w+)'", _blk)
_solve = _solve.group(1) if _solve else None
if SETUP_ADAPT_FREQS:
    _want = ("MultiFrequency", [f.replace(" ", "").lower() for f in SETUP_ADAPT_FREQS])
    _got = (_solve, [f.lower() for f in re.findall(r"\$begin 'AdaptAt'\s*Frequency='([^']+)'", _blk)])
else:
    _want = ("Single", ["3.5ghz"])
    _f1 = re.search(r"\n\s*Frequency='([^']+)'", _blk)
    _got = (_solve, [_f1.group(1).lower()] if _f1 else [])
if _got != _want:
    raise Exception("Saved adaptive setup %r differs from the requested %r in %s" % (_got, _want, project_path))
print("Adaptive setup verified in saved project: %s at %s" % _got)

try:
    oDesktop.AddMessage("", "", 0, "Dual-Polarized Patch Antenna 3.5 GHz FR4 model built and saved to " + project_path)
except:
    pass

print("HFSS FR4 model generation complete: " + DESIGN_NAME + " in " + project_path)
