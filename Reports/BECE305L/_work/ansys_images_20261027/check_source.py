from pathlib import Path
import zipfile,json,numpy as np
from PIL import Image
ROOT=Path(r'C:\Users\Slegion\Documents\Ansoft')
out=ROOT/'Reports/BECE305L/_work/ansys_images_20261027'
with zipfile.ZipFile(ROOT/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Values_Updated.docx') as z:
 for n in z.namelist():
  if n.startswith('word/media/') and n.endswith('.png'):
   (out/('original_'+Path(n).name)).write_bytes(z.read(n))
a=ROOT/'Iteration_3_Symmetry/results/phase7/p9_final/DualPol_Patch_3p5GHz_Iteration1_FR4.s2p'
b=out/'current_final.s2p'
def read(p):
 lines=[line for line in p.read_text().splitlines() if line.strip() and not line.lstrip().startswith(('!','#'))]
 nums=np.array([float(v) for l in lines for v in l.split()]).reshape(-1,9)
 print(p.name,p.read_text().splitlines()[:3],nums.shape)
 return nums
x,y=read(a),read(b)
assert x.shape==y.shape
res={'max_absolute_column_difference':np.max(abs(x-y),axis=0).tolist()}
(out/'network_comparison.json').write_text(json.dumps(res,indent=2))
print(json.dumps(res,indent=2))
