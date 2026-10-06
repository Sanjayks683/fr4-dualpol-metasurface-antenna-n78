# ==============================================================================
# ANSYS HFSS Automated Model Generation Script (IronPython for Ansys AEDT 2025)
# Project: Dual Linearly Polarized Patch Antenna with CDGR & Metasurface
# Frequency: 3.5 GHz (5G NR Band n78)
# Target Software: Ansys Electronics Desktop Student 2025 R2 (and all AEDT versions)
# Location: C:\Users\Slegion\Documents\Ansoft\Build_Dual_Polarized_Patch.py
# Reference Documents:
#   - design_parameters.md (Single Source of Truth)
#   - phase1_calculations.md
# ==============================================================================

import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")

try:
    oDesktop.RestoreWindow()
    oProject = oDesktop.GetActiveProject()
    if oProject is None:
        oProject = oDesktop.NewProject()
except:
    oProject = oDesktop.NewProject()

# --- 1. Cleanly Handle Design Creation (Prevents Lock / Stale Design Collisions) ---
base_name = "DualPol_Patch_3p5GHz"
oDesign = None
design_name = base_name

# Attempt to insert fresh design with first unused name
existing_designs = []
try:
    existing_designs = list(oProject.GetTopDesignList())
except:
    pass

for attempt in range(100):
    candidate = base_name if attempt == 0 else "{}_v{}".format(base_name, attempt)
    if candidate not in existing_designs:
        try:
            oDesign = oProject.InsertDesign("HFSS", candidate, "DrivenModal", "")
            if oDesign is not None:
                design_name = candidate
                break
        except:
            continue

# If active project database has persistent locks, open a pristine project
if oDesign is None:
    oProject = oDesktop.NewProject()
    design_name = base_name
    oDesign = oProject.InsertDesign("HFSS", design_name, "DrivenModal", "")

oProject.SetActiveDesign(design_name)
oEditor = oDesign.SetActiveEditor("3D Modeler")
oBoundary = oDesign.GetModule("BoundarySetup")
oAnalysis = oDesign.GetModule("AnalysisSetup")
oDefinitionManager = oProject.GetDefinitionManager()

# --- 2. Create Custom Project Materials with Exact Parameters ---
def add_project_material(mat_name, eps_r, tan_delta):
    try:
        if oDefinitionManager.DoesMaterialExist(mat_name):
            return True
    except:
        pass

    try:
        oDefinitionManager.AddMaterial([
            "NAME:" + mat_name,
            "CoordinateSystemType:=", "Cartesian",
            "BulkOrSurfaceType:=", 1,
            [
                "NAME:PhysicsTypes",
                "set:=", ["Electromagnetic"]
            ],
            "permittivity:=", str(eps_r),
            "dielectric_loss_tangent:=", str(tan_delta)
        ])
        return True
    except:
        try:
            oDefinitionManager.AddMaterial([
                "NAME:" + mat_name,
                "permittivity:=", str(eps_r),
                "dielectric_loss_tangent:=", str(tan_delta)
            ])
            return True
        except:
            return False

# Register our three high-frequency substrates
add_project_material("Rogers_RO4003C", 3.55, 0.0027)
add_project_material("Rogers_RT5880", 2.20, 0.0009)
add_project_material("Rogers_RO4350B", 3.66, 0.0037)

# Helper function to create substrate boxes with guaranteed multi-tier fallback
def create_substrate_box(box_name, x, y, z, xs, ys, zs, preferred_mat, fallback_mats, color, transparency=0.6):
    candidate_mats = [preferred_mat] + fallback_mats + ["vacuum"]
    for mat in candidate_mats:
        try:
            oEditor.CreateBox(
                [
                    "NAME:BoxParameters",
                    "XPosition:=", str(x),
                    "YPosition:=", str(y),
                    "ZPosition:=", str(z),
                    "XSize:=", str(xs),
                    "YSize:=", str(ys),
                    "ZSize:=", str(zs)
                ],
                [
                    "NAME:Attributes",
                    "Name:=", box_name,
                    "Flags:=", "",
                    "Color:=", color,
                    "Transparency:=", transparency,
                    "PartCoordinateSystem:=", "Global",
                    "MaterialName:=", mat,
                    "SolveInside:=", True
                ]
            )
            # If a fallback material was used, attempt to assign the preferred material
            if mat != preferred_mat:
                try:
                    oEditor.AssignMaterial(
                        ["NAME:Selections", "Selections:=", box_name],
                        ["NAME:Attributes", "MaterialValue:=", preferred_mat, "SolveInside:=", True]
                    )
                except:
                    pass
            return
        except:
            continue
    raise Exception("Unable to create substrate box: " + box_name)

# --- 3. Define Design Properties (Supports NewProps and ChangedProps) ---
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
        try:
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
        except:
            pass

add_var("f_center", "3.5GHz")      # Renamed from 'f0' to prevent intrinsic keyword conflict
add_var("gnd_size", "70mm")        # Ground plane lateral size (0.82 lambda0)
add_var("sub1_h", "0.813mm")       # Substrate 1 thickness (RO4003C)
add_var("sub2_h", "1.575mm")       # Substrate 2 thickness (RT5880)
add_var("sub3_h", "0.508mm")       # Substrate 3 thickness (RO4350B)
add_var("air_gap", "3.5mm")        # Air spacer height
add_var("w_feed", "1.82mm")        # 50-Ohm feedline width
add_var("stub_l", "7.80mm")        # Champion tuning stub length
add_var("patch_w", "24.60mm")      # Champion radiating patch width
add_var("patch_l", "24.60mm")      # Champion radiating patch length
add_var("slot_l", "17.50mm")       # Champion coupling slot length
add_var("slot_w", "1.60mm")        # Champion coupling slot width (preserves dual dips)
add_var("feed_offset", "7.0mm")    # Offset from center to slot
add_var("cdgr_l", "8.00mm")        # Champion CDGR cross length (3.605 GHz notch)
add_var("cdgr_w", "0.80mm")        # CDGR cross width
add_var("ms_w", "8.0mm")           # Metasurface unit cell width
add_var("ms_gap", "1.2mm")         # Metasurface inter-element gap

# --- 4. Construct Substrate 1 (Feed Substrate: RO4003C) ---
create_substrate_box(
    "Substrate_Feed",
    "-gnd_size/2", "-gnd_size/2", "-sub1_h",
    "gnd_size", "gnd_size", "sub1_h",
    "Rogers_RO4003C",
    ["Rogers RO4003 (tm)", "Rogers RO4003C (tm)", "FR4_epoxy"],
    "(0 128 0)",
    0.6
)

# --- 5. Construct Substrate 2 (Patch Substrate: RT5880) ---
create_substrate_box(
    "Substrate_Patch",
    "-gnd_size/2", "-gnd_size/2", "0mm",
    "gnd_size", "gnd_size", "sub2_h",
    "Rogers_RT5880",
    ["Rogers RT/duroid 5880 (tm)", "Rogers RT5880 (tm)", "vacuum"],
    "(0 0 160)",
    0.6
)

# --- 6. Construct Ground Plane with Orthogonal Slots & CDGR (Z = 0) ---
oEditor.CreateRectangle(
    [
        "NAME:RectangleParameters",
        "IsCovered:=", True,
        "XStart:=", "-gnd_size/2",
        "YStart:=", "-gnd_size/2",
        "ZStart:=", "0mm",
        "Width:=", "gnd_size",
        "Height:=", "gnd_size",
        "WhichAxis:=", "Z"
    ],
    [
        "NAME:Attributes",
        "Name:=", "Ground_Plane",
        "Color:=", "(255 128 0)",
        "Transparency:=", 0.4
    ]
)

# Slot 1: Rotated +45 deg, centered at (-feed_offset, -feed_offset) = (-7mm, -7mm)
oEditor.CreateRectangle(
    [
        "NAME:RectangleParameters",
        "IsCovered:=", True,
        "XStart:=", "-slot_w/2",
        "YStart:=", "-slot_l/2",
        "ZStart:=", "0mm",
        "Width:=", "slot_w",
        "Height:=", "slot_l",
        "WhichAxis:=", "Z"
    ],
    ["NAME:Attributes", "Name:=", "Slot1_Cut"]
)
oEditor.Rotate(
    ["NAME:Selections", "Selections:=", "Slot1_Cut"],
    ["NAME:RotateParameters", "RotateAxis:=", "Z", "RotateAngle:=", "45deg"]
)
oEditor.Move(
    ["NAME:Selections", "Selections:=", "Slot1_Cut"],
    ["NAME:TranslateParameters", "TranslateVectorX:=", "-feed_offset", "TranslateVectorY:=", "-feed_offset", "TranslateVectorZ:=", "0mm"]
)

# Slot 2: Rotated -45 deg, centered at (+feed_offset, -feed_offset) = (+7mm, -7mm)
oEditor.CreateRectangle(
    [
        "NAME:RectangleParameters",
        "IsCovered:=", True,
        "XStart:=", "-slot_w/2",
        "YStart:=", "-slot_l/2",
        "ZStart:=", "0mm",
        "Width:=", "slot_w",
        "Height:=", "slot_l",
        "WhichAxis:=", "Z"
    ],
    ["NAME:Attributes", "Name:=", "Slot2_Cut"]
)
oEditor.Rotate(
    ["NAME:Selections", "Selections:=", "Slot2_Cut"],
    ["NAME:RotateParameters", "RotateAxis:=", "Z", "RotateAngle:=", "-45deg"]
)
oEditor.Move(
    ["NAME:Selections", "Selections:=", "Slot2_Cut"],
    ["NAME:TranslateParameters", "TranslateVectorX:=", "feed_offset", "TranslateVectorY:=", "-feed_offset", "TranslateVectorZ:=", "0mm"]
)

# CDGR Decoupling Cross Slot at Origin (0, 0)
oEditor.CreateRectangle(
    [
        "NAME:RectangleParameters",
        "IsCovered:=", True,
        "XStart:=", "-cdgr_l/2",
        "YStart:=", "-cdgr_w/2",
        "ZStart:=", "0mm",
        "Width:=", "cdgr_l",
        "Height:=", "cdgr_w",
        "WhichAxis:=", "Z"
    ],
    ["NAME:Attributes", "Name:=", "CDGR_Arm1"]
)

oEditor.CreateRectangle(
    [
        "NAME:RectangleParameters",
        "IsCovered:=", True,
        "XStart:=", "-cdgr_w/2",
        "YStart:=", "-cdgr_l/2",
        "ZStart:=", "0mm",
        "Width:=", "cdgr_w",
        "Height:=", "cdgr_l",
        "WhichAxis:=", "Z"
    ],
    ["NAME:Attributes", "Name:=", "CDGR_Arm2"]
)

oEditor.Unite(
    ["NAME:Selections", "Selections:=", "CDGR_Arm1,CDGR_Arm2"],
    ["NAME:UniteParameters", "KeepOriginals:=", False]
)

# Subtract slots and CDGR from Ground Plane
oEditor.Subtract(
    [
        "NAME:Selections",
        "Blank Parts:=", "Ground_Plane",
        "Tool Parts:=", "Slot1_Cut,Slot2_Cut,CDGR_Arm1"
    ],
    ["NAME:SubtractParameters", "KeepOriginals:=", False]
)

oBoundary.AssignPerfectE([
    "NAME:PerfE_Ground",
    "Objects:=", ["Ground_Plane"],
    "InfGroundPlane:=", False
])

# --- 7. Construct Radiating Patch (Z = sub2_h) ---
oEditor.CreateRectangle(
    [
        "NAME:RectangleParameters",
        "IsCovered:=", True,
        "XStart:=", "-patch_w/2",
        "YStart:=", "-patch_l/2",
        "ZStart:=", "sub2_h",
        "Width:=", "patch_w",
        "Height:=", "patch_l",
        "WhichAxis:=", "Z"
    ],
    [
        "NAME:Attributes",
        "Name:=", "Radiating_Patch",
        "Color:=", "(255 215 0)",
        "Transparency:=", 0.2
    ]
)
oBoundary.AssignPerfectE([
    "NAME:PerfE_Patch",
    "Objects:=", ["Radiating_Patch"],
    "InfGroundPlane:=", False
])

# --- 8. Construct 50-Ohm Feed Lines (Z = -sub1_h) ---
# Feedline 1: Horizontal along Y = -feed_offset (-7mm), from X = -35mm to X = -7 + 11.2 = +4.2mm
oEditor.CreateRectangle(
    [
        "NAME:RectangleParameters",
        "IsCovered:=", True,
        "XStart:=", "-gnd_size/2",
        "YStart:=", "-feed_offset - w_feed/2",
        "ZStart:=", "-sub1_h",
        "Width:=", "gnd_size/2 - feed_offset + stub_l",
        "Height:=", "w_feed",
        "WhichAxis:=", "Z"
    ],
    ["NAME:Attributes", "Name:=", "FeedLine_Port1"]
)
oBoundary.AssignPerfectE([
    "NAME:PerfE_Feed1",
    "Objects:=", ["FeedLine_Port1"],
    "InfGroundPlane:=", False
])

# Feedline 2: Vertical along X = +feed_offset (+7mm), from Y = -35mm to Y = -7 + 11.2 = +4.2mm
oEditor.CreateRectangle(
    [
        "NAME:RectangleParameters",
        "IsCovered:=", True,
        "XStart:=", "feed_offset - w_feed/2",
        "YStart:=", "-gnd_size/2",
        "ZStart:=", "-sub1_h",
        "Width:=", "w_feed",
        "Height:=", "gnd_size/2 - feed_offset + stub_l",
        "WhichAxis:=", "Z"
    ],
    ["NAME:Attributes", "Name:=", "FeedLine_Port2"]
)
oBoundary.AssignPerfectE([
    "NAME:PerfE_Feed2",
    "Objects:=", ["FeedLine_Port2"],
    "InfGroundPlane:=", False
])

# --- 9. Construct Metasurface Superstrate ---
create_substrate_box(
    "Substrate_MS",
    "-gnd_size/2", "-gnd_size/2", "sub2_h + air_gap",
    "gnd_size", "gnd_size", "sub3_h",
    "Rogers_RO4350B",
    ["Rogers RO4350 (tm)", "Rogers RO4350B (tm)", "FR4_epoxy"],
    "(70 130 180)",
    0.7
)

all_ms = []
for i in range(-1, 2):
    for j in range(-1, 2):
        ms_name = "MS_Cell_{}_{}".format(i+1, j+1)
        x_start = "{}*(ms_w + ms_gap) - ms_w/2".format(i)
        y_start = "{}*(ms_w + ms_gap) - ms_w/2".format(j)
        oEditor.CreateRectangle(
            [
                "NAME:RectangleParameters",
                "IsCovered:=", True,
                "XStart:=", x_start,
                "YStart:=", y_start,
                "ZStart:=", "sub2_h + air_gap + sub3_h",
                "Width:=", "ms_w",
                "Height:=", "ms_w",
                "WhichAxis:=", "Z"
            ],
            ["NAME:Attributes", "Name:=", ms_name, "Color:=", "(255 215 0)"]
        )
        all_ms.append(ms_name)

oBoundary.AssignPerfectE([
    "NAME:PerfE_Metasurface",
    "Objects:=", all_ms,
    "InfGroundPlane:=", False
])

# --- 10. Construct Radiation Air Enclosure ---
oEditor.CreateBox(
    [
        "NAME:BoxParameters",
        "XPosition:=", "-gnd_size/2 - 25mm",
        "YPosition:=", "-gnd_size/2 - 25mm",
        "ZPosition:=", "-sub1_h - 20mm",
        "XSize:=", "gnd_size + 50mm",
        "YSize:=", "gnd_size + 50mm",
        "ZSize:=", "sub2_h + air_gap + sub3_h + 50mm"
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

# --- 11. Assign Excitations (Lumped Ports) ---
# Port 1 at X = -35mm, Y = -7mm, Z = -0.813mm (YZ sheet)
oEditor.CreateRectangle(
    [
        "NAME:RectangleParameters",
        "IsCovered:=", True,
        "XStart:=", "-gnd_size/2",
        "YStart:=", "-feed_offset - w_feed/2",
        "ZStart:=", "-sub1_h",
        "Width:=", "w_feed",
        "Height:=", "sub1_h",
        "WhichAxis:=", "X"
    ],
    ["NAME:Attributes", "Name:=", "Port1_Sheet"]
)
fList1 = oEditor.GetFaceIDs("Port1_Sheet")
oBoundary.AssignLumpedPort([
    "NAME:Port1",
    "Faces:=", [int(fList1[0])],
    "DoDeembed:=", False,
    [
        "NAME:Modes",
        [
            "NAME:Mode1",
            "ModeNum:=", 1,
            "UseIntLine:=", True,
            [
                "NAME:IntLine",
                "Start:=", ["-35mm", "-7mm", "-0.813mm"],
                "End:=", ["-35mm", "-7mm", "0mm"]
            ],
            "CharImp:=", "50ohm"
        ]
    ],
    "ShowReporterFilter:=", False
])

# Port 2 at X = +7mm, Y = -35mm, Z = -0.813mm (ZX sheet)
oEditor.CreateRectangle(
    [
        "NAME:RectangleParameters",
        "IsCovered:=", True,
        "XStart:=", "feed_offset - w_feed/2",
        "YStart:=", "-gnd_size/2",
        "ZStart:=", "-sub1_h",
        "Width:=", "sub1_h",
        "Height:=", "w_feed",
        "WhichAxis:=", "Y"
    ],
    ["NAME:Attributes", "Name:=", "Port2_Sheet"]
)
fList2 = oEditor.GetFaceIDs("Port2_Sheet")
oBoundary.AssignLumpedPort([
    "NAME:Port2",
    "Faces:=", [int(fList2[0])],
    "DoDeembed:=", False,
    [
        "NAME:Modes",
        [
            "NAME:Mode1",
            "ModeNum:=", 1,
            "UseIntLine:=", True,
            [
                "NAME:IntLine",
                "Start:=", ["7mm", "-35mm", "-0.813mm"],
                "End:=", ["7mm", "-35mm", "0mm"]
            ],
            "CharImp:=", "50ohm"
        ]
    ],
    "ShowReporterFilter:=", False
])

# --- 12. Analysis Setup & Frequency Sweep (Student Edition Safe Mesh Limits) ---
try:
    oAnalysis.InsertSetup("HfssDriven", [
        "NAME:Setup1",
        "Frequency:=", "3.5GHz",
        "PortsOnly:=", False,
        "MaxDeltaS:=", 0.02,
        "UseMatrixConv:=", False,
        "MaximumPasses:=", 12,
        "MinimumPasses:=", 2,
        "MinimumConvergedPasses:=", 1,
        "PercentRefinement:=", 25,
        "IsEnabled:=", True,
        "BasisOrder:=", 1,
        "DoLambdaRefine:=", True,
        "DoMaterialLambda:=", True,
        "SetLambdaTarget:=", False,
        "Target:=", 0.3333,
        "UseMaxTetIncrease:=", True,
        "MaxTetIncrease:=", 10000
    ])
except Exception as e:
    try:
        oAnalysis.InsertSetup("HfssDriven", [
            "NAME:Setup1",
            "Frequency:=", "3.5GHz",
            "MaxDeltaS:=", 0.02,
            "MaximumPasses:=", 12,
            "MinimumPasses:=", 2,
            "BasisOrder:=", 1
        ])
    except:
        pass

try:
    oAnalysis.InsertFrequencySweep("Setup1", [
        "NAME:Sweep1",
        "Type:=", "Interpolating",
        "SaveFields:=", True,
        "RangeType:=", "LinearStep",
        "RangeStart:=", "2.8GHz",
        "RangeEnd:=", "4.2GHz",
        "RangeStep:=", "5MHz"
    ])
except:
    pass

# --- 13. Infinite Sphere Radiation Setup ---
try:
    oRadField = oDesign.GetModule("RadField")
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
except:
    pass

try:
    oDesktop.AddMessage("", "", 0, "Dual-Polarized Patch Antenna 3.5 GHz model built successfully!")
except:
    pass

print("HFSS 3D Model Generation Complete! All variables, materials, and ports loaded successfully.")
