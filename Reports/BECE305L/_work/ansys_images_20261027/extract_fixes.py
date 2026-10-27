from pypdf import PdfReader
from pathlib import Path
p=PdfReader(r'S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\Help\HFSS\HFSSScriptingGuide.pdf')
out=[]
for i in list(range(908,920))+list(range(1130,1160)):
 t=p.pages[i].extract_text()
 if ('DeleteTraces(' in t) or ('CreateFieldPlot(' in t) or ('SurfaceFaces' in t):out.append('PAGE %d\n%s'%(i+1,t))
Path(r'Reports\BECE305L\_work\ansys_images_20261027\api_fixes.txt').write_text('\n'.join(out),encoding='utf-8')
print('\n'.join(out))
