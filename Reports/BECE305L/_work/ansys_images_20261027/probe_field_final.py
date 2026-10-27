import ScriptEnv,os,json,traceback
ScriptEnv.Initialize('Ansoft.ElectronicsDesktop')
p=oDesktop.SetActiveProject('Rpt27_Final');d=p.SetActiveDesign('DualPol_Patch_3p5GHz_FR4');f=d.GetModule('FieldsReporter');e=d.SetActiveEditor('3D Modeler');s=d.GetModule('Solutions')
out=r'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\_work\ansys_images_20261027'
log=[]
try:
 v=[]
 for k in d.GetVariables():v+=[k+':=',d.GetVariableValue(k)]
 f.CalcStack('clear');f.EnterQty('E');f.CalcOp('ScalarZ')
 f.ExportOnGrid(os.path.join(out,'copy_field_probe.fld'),['-10mm','0mm','2mm'],['10mm','0mm','2mm'],['5mm','1mm','1mm'],'Setup1 : Sweep_FF',['Freq:=','3.5GHz','Phase:=','0deg']+v,True,'Cartesian',['0mm','0mm','0mm'],False)
 log.append('grid exported')
except:log.append(traceback.format_exc())
try:
 f.ExportFieldPlot('Report_Ez_Port1_3p5GHz',os.path.join(out,'native_field_probe.aedtplt'),'aedtplt');log.append('plot exported')
except:log.append(traceback.format_exc())
log+=list(oDesktop.GetMessages('Rpt27_Final','DualPol_Patch_3p5GHz_FR4',1))[-25:]
with open(os.path.join(out,'last_field_probe.json'),'w') as g:json.dump(log,g,indent=2)
oDesktop.SetActiveProject('Sym_p9_final')
