import sys,os
root=r'S:\ANSYS Inc\ANSYS Student\v252\AnsysEM'
sys.path.insert(0,root)
import clr
clr.AddReferenceToFileAndPath(os.path.join(root,'Ansys.Ansoft.CoreCOMScripting.dll'))
from Ansys.Ansoft.CoreCOMScripting.COM import StandalonePyScriptWrapper
print([str(m) for m in clr.GetClrType(StandalonePyScriptWrapper).GetMethods() if 'Create' in m.Name or 'Connect' in m.Name])
