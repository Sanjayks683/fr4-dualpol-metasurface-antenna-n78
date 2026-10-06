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

4. **Batch Solve All Setups in a Project**:
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -BatchSolve "C:\Users\Slegion\Documents\Ansoft\Project3.aedt"
   ```

5. **Batch Solve Specific Design and Nominal Setup**:
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -BatchSolve DualPol_Patch_3p5GHz:Nominal:Setup1 "C:\Users\Slegion\Documents\Ansoft\Project3.aedt"
   ```

6. **Validate Only (No Solve)**:
   ```cmd
   "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe" -validateonly 1 -BatchSolve "C:\Users\Slegion\Documents\Ansoft\Project3.aedt"
   ```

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
