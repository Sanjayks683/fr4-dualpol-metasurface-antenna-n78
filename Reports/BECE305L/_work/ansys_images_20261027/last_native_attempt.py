import pythoncom,win32com.client,json,traceback
from pathlib import Path
out=Path(r'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\_work\ansys_images_20261027')
rot=pythoncom.GetRunningObjectTable();ctx=pythoncom.CreateBindCtx(0)
for m in rot:
 if m.GetDisplayName(ctx,None)=='ElectronicsDesktop.2025.2.4:36132':desk=win32com.client.Dispatch(rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch))
p=desk.SetActiveProject('Rpt27_Final');d=p.SetActiveDesign('DualPol_Patch_3p5GHz_FR4');r=d.GetModule('ReportSetup');f=d.GetModule('FieldsReporter');e=d.SetActiveEditor('3D Modeler');s=d.GetModule('Solutions');log=[]
for port in (1,2):
 for plane in ('E','H'):
  name='Port %d %s plane at 3.5 GHz'%(port,plane);c=r.GetChildObject(name)
  for child,prop in [('CircleAxis','Font/Height'),('PolarGrid','Cic Lab. Font/Height')]:
   try:c.GetChildObject(child).SetPropValue(prop,22);log.append([name,child,'ok'])
   except:log.append([name,child,traceback.format_exc()])
  r.ExportImageToFile(name,str(out/('pattern_P%d_%s.png'%(port,plane))),900,900)
try:
 e.ChangeProperty(['NAME:AllTabs',['NAME:Geometry3DAttributeTab',['NAME:PropServers','Report_Sampling_Plane'],['NAME:ChangedProps',['NAME:Transparent','Value:=',0]]]])
 for port in (1,2):
  s.EditSources([['IncludePortPostProcessing:=',False,'SpecifySystemPower:=',False],['Name:=','Port1:1','Magnitude:=','1W' if port==1 else '0W','Phase:=','0deg'],['Name:=','Port2:1','Magnitude:=','1W' if port==2 else '0W','Phase:=','0deg']])
  name='Report_Ez_Port%d_3p5GHz'%port
  f.SetFieldPlotSettings(name,['NAME:FieldsPlotItemSettings',['NAME:PlotOnSurfaceSettings','Filled:=',False,'IsoValType:=','Fringe','SmoothShade:=',True,'AddGrid:=',False,'MapTransparency:=',False,'Transparency:=',0,'ArrowUniform:=',True,'ArrowSpacing:=',0.1,'GridColor:=',[255,255,255]]])
  f.UpdateQuantityFieldsPlots(name)
  f.ExportFieldPlot(name,'',str(out/('native_field_P%d.aedtplt'%port)))
  e.ExportModelImageToFile(str(out/('field_visible_P%d.png'%port)),1242,950,['NAME:SaveImageParams','ShowAxis:=','True','ShowGrid:=','False','ShowRuler:=','False','Selections:=','Report_Sampling_Plane','FieldPlotSelections:=',name,'FitToSelections:=','Report_Sampling_Plane','AutoFit:=','True','Orientation:=','top','BackgroundType:=','Plain','BackgroundColor:=',[255,255,255]])
except:log.append(['field',traceback.format_exc()])
p.Save();desk.SetActiveProject('Sym_p9_final');(out/'last_native_attempt.json').write_text(json.dumps(log,indent=2))
print('FINISHED',flush=True)
