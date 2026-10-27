import pythoncom,win32com.client,json
rot=pythoncom.GetRunningObjectTable();ctx=pythoncom.CreateBindCtx(0)
for m in rot:
 if m.GetDisplayName(ctx,None)=='ElectronicsDesktop.2025.2.4:36132': desktop=win32com.client.Dispatch(rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch))
prev=desktop.GetActiveProject().GetName()
p=desktop.SetActiveProject('Rpt27_Final');d=p.SetActiveDesign('DualPol_Patch_3p5GHz_FR4');r=d.GetModule('ReportSetup')
print('MESSAGES',list(desktop.GetMessages('Rpt27_Final','DualPol_Patch_3p5GHz_FR4',1))[-15:],flush=True)
c=r.GetChildObject('Report_Input_Matching')
print('CHILDREN',list(c.GetChildNames()),flush=True)
for name in ['AxisX','AxisY1','Legend','Header']:
 try:
  obj=c.GetChildObject(name);props=list(obj.GetPropNames());print(name,props,flush=True)
  for prop in props:
   try:print(prop,str(obj.GetPropValue(prop)),flush=True)
   except:pass
 except Exception as e:print(str(e),flush=True)
desktop.SetActiveProject(prev)
