import pythoncom,win32com.client
rot=pythoncom.GetRunningObjectTable();ctx=pythoncom.CreateBindCtx(0)
for m in rot:
 if m.GetDisplayName(ctx,None)=='ElectronicsDesktop.2025.2.4:36132':desk=win32com.client.Dispatch(rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch))
p=desk.SetActiveProject('Rpt27_Final');d=p.SetActiveDesign('DualPol_Patch_3p5GHz_FR4');r=d.GetModule('ReportSetup')
for name in ['Report_P1_E_Plane_3p5GHz','Report_Input_Matching']:
 c=r.GetChildObject(name);print(name,list(c.GetChildNames()))
 for child in c.GetChildNames():
  if child not in ['Header','Legend','Grid','General','AxisX','AxisY1','CartesianDisplayTypeProperty']:
   cc=c.GetChildObject(child);print(child,list(cc.GetPropNames()));print('sub',list(cc.GetChildNames()))
desk.SetActiveProject('Sym_p9_final')
