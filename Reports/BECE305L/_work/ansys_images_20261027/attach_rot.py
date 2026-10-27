import pythoncom,win32com.client,json
r=pythoncom.GetRunningObjectTable();ctx=pythoncom.CreateBindCtx(0)
for moniker in r:
 name=moniker.GetDisplayName(ctx,None)
 if name=='ElectronicsDesktop.2025.2.4:36132':
  raw=r.GetObject(moniker).QueryInterface(pythoncom.IID_IDispatch)
  obj=win32com.client.Dispatch(raw)
  print('BOUND',name,flush=True)
  try:
   print('PROJECTS',list(obj.GetProjectList()),flush=True)
  except Exception as exc:
   print('ROOT',str(exc),flush=True)
   obj=obj.GetAppDesktop();print('PROJECTS',list(obj.GetProjectList()),flush=True)
  print('ACTIVE',obj.GetActiveProject().GetName(),flush=True)
  print('TYPE',raw.GetTypeInfo(0).GetDocumentation(-1),flush=True)
