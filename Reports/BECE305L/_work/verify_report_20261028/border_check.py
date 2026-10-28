from pathlib import Path
from PIL import Image
import numpy as np
p=Path('Reports/BECE305L/_work/verify_report_20261028/render')
for i in range(1,47):
 a=np.array(Image.open(p/('page-%d.png'%i)).convert('L'))
 v=(a[80:-70,35:70]<80).sum(axis=0).max()
 print(i,int(v),a.shape)
