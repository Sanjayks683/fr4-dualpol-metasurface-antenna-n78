import pythoncom,win32com.client
rot=pythoncom.GetRunningObjectTable();ctx=pythoncom.CreateBindCtx(0)
for m in rot:
 if m.GetDisplayName(ctx,None)=='ElectronicsDesktop.2025.2.4:36132':d=win32com.client.Dispatch(rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch))
print('\n'.join(list(d.GetMessages('','',1))[-12:]),flush=True)
