import pythoncom,win32com.client
rot=pythoncom.GetRunningObjectTable();ctx=pythoncom.CreateBindCtx(0)
for m in rot:
 if m.GetDisplayName(ctx,None)=='ElectronicsDesktop.2025.2.4:36132':
  raw=rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch)
  info=raw.GetTypeInfo(0); print('ATTR',info.GetTypeAttr(),flush=True)
  for name in ['RunScript','RunScriptAndWait','RunScriptWithArguments','RestoreWindow']:
   try:print(name,raw.GetIDsOfNames(name),flush=True)
   except Exception as e:print(name,str(e),flush=True)
