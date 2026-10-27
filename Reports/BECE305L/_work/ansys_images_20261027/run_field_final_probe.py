import pythoncom,win32com.client,time
rot=pythoncom.GetRunningObjectTable();ctx=pythoncom.CreateBindCtx(0)
for m in rot:
 if m.GetDisplayName(ctx,None)=='ElectronicsDesktop.2025.2.4:36132':
  desktop=win32com.client.Dispatch(rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch))
  print('RUN START',flush=True)
  desktop.RunScript(r'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\_work\ansys_images_20261027\probe_field_final.py')
  print('RUN RETURNED',flush=True)


