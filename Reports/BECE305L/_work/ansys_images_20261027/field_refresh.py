# -*- coding: utf-8 -*-
import os,json,traceback
src=r'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\Export_Ansys_Report_Images.py'
exec(compile(open(src).read().split('\ntry:\n    assert os.path.exists(COPY)')[0],src,'exec'))
P=oDesktop.SetActiveProject('Rpt27_Final');D=P.SetActiveDesign(DESIGN);E=D.SetActiveEditor('3D Modeler');S=D.GetModule('Solutions');F=D.GetModule('FieldsReporter')
log=[]
for port in (1,2):
 excite(port);name='Report_Ez_Port%d_3p5GHz'%port
 for tag,fn in [('update',lambda:F.UpdateQuantityFieldsPlots(name)),('export',lambda:F.ExportPlotImageWithViewToFile(os.path.join(OUT,'field_native_P%d.png'%port),name,name,1242,950,'top'))]:
  try:fn();log.append([port,tag,'ok'])
  except:log.append([port,tag,traceback.format_exc()])
 with open(os.path.join(OUT,'field_refresh.json'),'w') as f:json.dump(log,f,indent=2)
excite(1);oDesktop.SetActiveProject('Sym_p9_final')
