import ScriptEnv,os,json,traceback
ScriptEnv.Initialize('Ansoft.ElectronicsDesktop')
P=oDesktop.SetActiveProject('Rpt27_Final');D=P.SetActiveDesign('DualPol_Patch_3p5GHz_FR4');E=D.SetActiveEditor('3D Modeler');F=D.GetModule('FieldsReporter')
ids=list(E.GetFaceIDs('Report_Sampling_Plane'));out={'ids':ids,'trials':[]}
for solution,quantity in [('Setup1 : Sweep_FF','Mag_E'),('Setup1 : Sweep_FF','Report_Real_Ez'),('Setup1 : LastAdaptive','Report_Real_Ez')]:
 name='Field_Test_%d'%len(out['trials'])
 try:
  F.CreateFieldPlot(['NAME:'+name,'SolutionName:=',solution,'QuantityName:=',quantity,'PlotFolder:=',name,'UserSpecifyName:=',1,'UserSpecifyFolder:=',1,'IntrinsicVar:=',"Freq='3.5GHz' Phase='0deg'",'PlotGeomInfo:=',[1,'Surface','FacesList',len(ids)]+[str(i) for i in ids],'FilterBoxes:=',[0],['NAME:PlotOnSurfaceSettings','Filled:=',False,'IsoValType:=','Fringe','SmoothShade:=',True,'AddGrid:=',False,'MapTransparency:=',True,'Transparency:=',0,'ArrowUniform:=',True,'ArrowSpacing:=',0.1,'GridColor:=',[255,255,255]]],'Field')
  out['trials'].append([solution,quantity,'OK'])
 except:out['trials'].append([solution,quantity,traceback.format_exc()])
 with open(r'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\_work\ansys_images_20261027\field_debug.json','w') as f:json.dump(out,f,indent=2)
oDesktop.SetActiveProject('Sym_p9_final')
