# Ansys Electronics Desktop (AEDT) Command-Line & Scripting Reference
**Target Version**: Ansys Electronics Desktop Student 2025 R2 (v252)  
**Binary Location**: `S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe`  
**Official Documentation Reference**: [Ansys Maxwell / HFSS Command Line Guide](https://ansyshelp.ansys.com/public/Views/Secured/Electronics/v242/en/Subsystems/Maxwell/Content/RunningMaxwellFromaCommandLine.htm)

---

## 1. Local Environment Configuration

| Property | Value |
| :--- | :--- |
| **Root Environment Variable** | `ANSYSEMSV_ROOT252 = S:\ANSYS Inc\ANSYS Student\v252\AnsysEM` |
| **Interactive GUI Executable** | `S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe` |
| **Non-Graphical Engine** | `S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtng.exe` |
| **HFSS COM Solver** | `S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\HFSSCOMENGINE.exe` |
| **Workspace Folder** | `C:\Users\Slegion\Documents\Ansoft\` |

---

## 2. Command-Line Syntax (per Official Ansys Documentation)

Standard syntax:
```cmd
ansysedtsv.exe <options> <run command(s)> <project file / script file>
```

### Key Run Commands

1. **Run Script in Interactive Desktop (Attached or New GUI)**:
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -RunScript "C:\Users\Slegion\Documents\Ansoft\Build_Dual_Polarized_Patch.py"
   ```

2. **Run Script and Automatically Exit upon Completion**:
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -RunScriptAndExit "C:\Users\Slegion\Documents\Ansoft\Build_Dual_Polarized_Patch.py"
   ```

3. **Run Script with an Explicit Logfile**:
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -LogFile "C:\Users\Slegion\Documents\Ansoft\build.log" -RunScript "C:\Users\Slegion\Documents\Ansoft\Build_Dual_Polarized_Patch.py"
   ```

4. **Run Script Headless (No GUI, Verified on Student 2025 R2)**:
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -ng -RunScriptAndExit "C:\Users\Slegion\Documents\Ansoft\Build_Dual_Polarized_Patch.py"
   ```
   FR4 workflow order: `Build_Dual_Polarized_Patch.py` (creates `Project_FR4.aedt`) then `Phase7_FarField_Validation.py` (solves and exports to `Iteration_1_FR4\`).

5. **Batch Solve All Setups in a Project**:
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -BatchSolve "C:\Users\Slegion\Documents\Ansoft\Project_FR4.aedt"
   ```

6. **Batch Solve Specific Design and Nominal Setup**:
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -BatchSolve DualPol_Patch_3p5GHz_FR4:Nominal:Setup1 "C:\Users\Slegion\Documents\Ansoft\Project_FR4.aedt"
   ```

7. **Validate Only (No Solve)**:
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -validateonly 1 -BatchSolve "C:\Users\Slegion\Documents\Ansoft\Project_FR4.aedt"
   ```

> `Project3.aedt` holds the original Rogers (RO4003C / RT5880 / RO4350B) design and is kept for reference only.

---

## 3. Official AEDT Scripting Object Model

```mermaid
graph TD
    Desktop["oDesktop (Top-Level Session)"] --> Project["oProject (Active / New Project)"]
    Project --> DefMgr["oDefinitionManager (Materials, Datasets)"]
    Project --> Design["oDesign (HFSS DrivenModal)"]
    Design --> Editor["oEditor (3D Modeler)"]
    Design --> Boundary["oBoundary (BoundarySetup: PerfE, Rad, LumpedPort)"]
    Design --> Analysis["oAnalysis (AnalysisSetup: Setup1, Sweep1)"]
    Design --> Report["oReport (ReportSetup: S-parameters, Gain, Far-Field)"]
```

### Script API Rules
1. **ScriptEnv**: Always initialize via `import ScriptEnv; ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")`.
2. **Materials**: Defined via `oDefinitionManager.AddMaterial(["NAME:<Name>", ...])` directly on `oDefinitionManager`.
3. **Reserved Variables**: Never declare properties named `f0`, `c0`, `pi`, `e0`, or `u0` as they are internal intrinsic solver constants. Use `f_center`, `c_light`, etc.
4. **Active Design Deletion**: A design currently marked active in AEDT cannot be deleted in-place. A dummy/temporary design must be made active first before deleting the target design.
5. **Port Faces**: `AssignLumpedPort` requires face IDs obtained via `oEditor.GetFaceIDs("<SheetName>")`.
6. **Port Integration Lines**: `IntLine` Start/End must be literal coordinates (e.g. `"-35mm"`); variable expressions such as `"-gnd_size/2"` make `AssignLumpedPort` fail.
7. **Script Interpreter**: `-RunScript` executes under IronPython 2.7, so scripts must avoid Python 3 syntax such as f-strings. List comprehensions leak their loop variable into the enclosing scope.
8. **Student Mesh Limit**: a mesh above the Student edition limit aborts the whole solve and discards its results (74,320 tetrahedra was rejected; 45,915 solved). Cap growth with `UseMaxTetIncrease` / `MaxTetIncrease` and a bounded `MaximumPasses`.
9. **Path Length**: saved-field files are written several directories deep inside `<project>.aedtresults`. A project in a long directory can exceed the Windows 260-character path limit, which shows up as "Failed to copy local file ... cannot find the path specified".
10. **Exports**: `oDesign.ExportConvergence(setup, variation, path, True)` is a design method; `oModule.EditSources([...])` on the `Solutions` module selects the excited port for far-field reports.
11. **Internal Wave Ports**: a wave port inside the air box must be backed by metal. The SMA model ends the PTFE coax 1 mm short of the end of its PEC body, so the port face (`oEditor.GetFaceByPosition` on the PTFE end) has metal behind it. `ExportNetworkData(..., True, 50, "S")` renormalizes the Touchstone file to 50 Ω whatever the port impedance.
12. **Copper Instead of PEC**: `oBoundary.AssignFiniteCond(["NAME:...", "Objects:=", [...], "UseMaterial:=", True, "Material:=", "copper", "UseThickness:=", True, "Thickness:=", "35um", "Roughness:=", "1um", "InfGroundPlane:=", False, "IsTwoSided:=", False, "IsInternal:=", True])`.
13. **Curved Parts and the Mesh Limit**: true cylinders (`"NumSides:=", "0"`) on small parts inflate the initial mesh. The hardware model's connectors and standoffs started at 15,757 tetrahedra as true cylinders and 6,777 as 12-sided (coax) and 6-sided (hex standoff) prisms. `oDesign.GenerateMesh("Setup1")` plus `oDesign.ExportMeshStats(...)` checks the initial mesh without solving.
