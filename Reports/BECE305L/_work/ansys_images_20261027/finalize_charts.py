import pythoncom,win32com.client,json,traceback
from pathlib import Path
OUT=Path(r'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\_work\ansys_images_20261027')
rot=pythoncom.GetRunningObjectTable();ctx=pythoncom.CreateBindCtx(0)
for m in rot:
 if m.GetDisplayName(ctx,None)=='ElectronicsDesktop.2025.2.4:36132':desk=win32com.client.Dispatch(rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch))
p=desk.SetActiveProject('Rpt27_Final');d=p.SetActiveDesign('DualPol_Patch_3p5GHz_FR4');r=d.GetModule('ReportSetup')
log=[]
def font(label,size):
 return ['NAME:'+label,'Height:=',size,'Width:=',0,'Escapement:=',0,'Orientation:=',0,'Weight:=',400,'Italic:=',0,'Underline:=',0,'StrikeOut:=',0,'CharSet:=',0,'OutPrecision:=',7,'ClipPrecision:=',48,'Quality:=',6,'PitchAndFamily:=',0,'FaceName:=','Arial','R:=',0,'G:=',0,'B:=',0]
def change(name,tab,child,props):
 try:r.ChangeProperty(['NAME:AllTabs',['NAME:'+tab,['NAME:PropServers',name+':'+child],['NAME:ChangedProps']+props]])
 except Exception as e:log.append([name,tab,child,str(e)])
plots=[
 ('Report_Input_Matching','Input matching','matching.png',1242,550,'S parameters (dB)', ['S11','S22']),
 ('Report_Interport_Coupling','Interport coupling','coupling.png',1242,550,'Coupling (dB)', ['S21','S12']),
 ('Report_VSWR','Voltage standing wave ratio','vswr.png',1242,720,'VSWR', ['Port 1','Port 2']),
 ('Report_Gain_Both_Ports','Peak realized gain','gain_both_ports.png',1242,550,'Peak realized gain (dBi)', ['Port 1','Port 2']),
 ('Report_Efficiency_Both_Ports','Radiation efficiency','efficiency_both_ports.png',1242,550,'Radiation efficiency (%)', ['Port 1','Port 2']),
 ('Report_Feature_Comparison','Mirror rod and patch offset comparison','feature_comparison.png',1242,765,'Interport isolation (dB)', ['Neither','Mirror only','Offset only','Both'])]
for port in (1,2):
 for plane in ('E','H'):plots.append(('Report_P%d_%s_Plane_3p5GHz'%(port,plane),'Port %d %s plane at 3.5 GHz'%(port,plane),'pattern_P%d_%s.png'%(port,plane),900,900,None,['Co-polar','Cross-polar']))
colors=[(0,84,166),(196,44,39),(23,128,76),(123,57,156)]
for old,title,filename,w,h,ylabel,labels in plots:
 try:
  c=r.GetChildObject(old);children=list(c.GetChildNames())
  change(old,'Legend','Legend',[font('Font',20),['NAME:Show Solution Name','Value:=',False],['NAME:Show Variation Key','Value:=',False]])
  change(old,'Header','Header',[font('Title Font',22),['NAME:Show Design Name','Value:=',False]])
  if ylabel:
   for axis in ['AxisX','AxisY1']:change(old,'Axis',axis,[font('Text Font',22)])
   change(old,'Axis','AxisY1',[['NAME:Specify Name','Value:=',True],['NAME:Name','Value:=',ylabel]])
  else:
   change(old,'CircleAxis','CircleAxis',[font('Font',24)])
   change(old,'PolarGrid','PolarGrid',[font('Cic Lab. Font',24)])
  traces=[]
  for child in children:
   cc=c.GetChildObject(child)
   if any(t in list(cc.GetPropNames()) for t in ['Y Component','Mag Component']):traces.append((child,cc))
  for i,(trace,cc) in enumerate(traces):
   for curve in list(cc.GetChildNames()):
    rgb=colors[i%len(colors)]
    change(old,'Attributes',trace+':'+curve,[['NAME:Color','R:=',rgb[0],'G:=',rgb[1],'B:=',rgb[2]],['NAME:Line Width','Value:=','3'],['NAME:Line Style','Value:=','Solid' if i%2==0 else 'Dash']])
   if i<len(labels):
    cc.SetPropValue('Specify Name',True);cc.SetPropValue('Name',labels[i])
  r.RenameReport(old,title)
  r.ExportImageToFile(title,str(OUT/filename),w,h)
  print('EXPORTED',filename,flush=True)
 except:log.append([old,traceback.format_exc()])
p.Save()
desk.SetActiveProject('Sym_p9_final').SetActiveDesign('DualPol_Patch_3p5GHz_FR4')
(OUT/'chart_styling.json').write_text(json.dumps(log,indent=2))
print('STYLE ERRORS',len(log),flush=True)
