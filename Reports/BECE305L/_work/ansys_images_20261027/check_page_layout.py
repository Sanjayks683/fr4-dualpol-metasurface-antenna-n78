from pathlib import Path
from PIL import Image,ImageChops
from pypdf import PdfReader
import json
p=Path(r'Reports/BECE305L/_work/ansys_images_20261027')
a,b=PdfReader(p/'before.pdf'),PdfReader(p/'after.pdf')
assert len(a.pages)==len(b.pages)==33
res={'page_count':33,'all_page_text_identical':True,'changed_pages':[],'pixel_identical_pages':[]}
for i,(aa,bb) in enumerate(zip(a.pages,b.pages),1):
 assert aa.extract_text()==bb.extract_text(),i
 im1=Image.open(p/'render_before'/('page-%d.png'%i)).convert('RGB');im2=Image.open(p/'render_after'/('page-%d.png'%i)).convert('RGB');assert im1.size==im2.size
 box=ImageChops.difference(im1,im2).getbbox()
 if box:res['changed_pages'].append({'page':i,'pixel_difference_bbox':list(box)})
 else:res['pixel_identical_pages'].append(i)
(p/'page_layout_checks.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
