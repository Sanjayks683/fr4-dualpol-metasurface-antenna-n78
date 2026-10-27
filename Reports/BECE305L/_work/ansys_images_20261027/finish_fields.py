# -*- coding: utf-8 -*-
import os,json,traceback
src=r'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\Export_Ansys_Report_Images.py'
code=open(src).read().split('\ntry:\n    assert os.path.exists(COPY)')[0]
exec(compile(code,src,'exec'))
status=json.load(open(os.path.join(OUT,'export_status.json')))
P=oDesktop.SetActiveProject('Rpt27_Final');D=P.SetActiveDesign(DESIGN);E=D.SetActiveEditor('3D Modeler');R=D.GetModule('ReportSetup');S=D.GetModule('Solutions');F=D.GetModule('FieldsReporter')
F.DeleteFieldPlot(['Field_Test_0','Field_Test_1'])
for port in (1,2):
 excite(port)
 step('field_parity_P%d'%port,lambda:parity_field(port))
 if status['native_Ansys_exports'].get('field_parity_P%d'%port)=='ok':status['errors'].pop('field_parity_P%d'%port,None)
excite(1)
P.Save();save_status()
oDesktop.SetActiveProject('Sym_p9_final')
