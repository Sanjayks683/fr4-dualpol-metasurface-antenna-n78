from pathlib import Path
import json,zipfile,re
from lxml import etree as E
from pypdf import PdfReader
from PIL import Image
import numpy as np

R=Path(r'C:\Users\Slegion\Documents\Ansoft')
O=R/'Reports/BECE305L/_work/professional_20261028'
S=R/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Final.docx'
D=R/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Professional.docx'
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
def labels(path):
 with zipfile.ZipFile(path) as z:
  d=E.fromstring(z.read('word/document.xml'))
  result=[]
  for p in d.findall('w:body/w:p',ns):
   st=p.find('w:pPr/w:pStyle',ns)
   if st is not None and st.get('{%s}val'%ns['w']) in ['TOC1','TOC2','ListEntry']:
    ts=p.xpath('.//w:t/text()',namespaces=ns)
    result.append(''.join(ts[:-1]).strip())
  sections=[E.tostring(x.find('w:pgBorders',ns)) for x in d.findall('.//w:sectPr',ns)]
  return result,sections,d
a,ab,_=labels(S);b,bb,doc=labels(D)
pdf=PdfReader(O/'report.pdf');render=O/'render_final';borders=[];short=[]
for i,page in enumerate(pdf.pages,1):
 im=np.array(Image.open(render/f'page-{i}.png').convert('L'))
 height=im.shape[0]
 sides=[]
 for x0,x1 in [(30,75),(im.shape[1]-75,im.shape[1]-30)]:
  sides.append(int((im[80:-70,x0:x1]<80).sum(axis=0).max()))
 borders.append({'page':i,'both_vertical_borders':min(sides)>height*0.8})
 text=page.extract_text()
 if len(text.split())<40:short.append(i)
checks={'page_count':len(pdf.pages),'contents_labels_unchanged':a==b,'page_borders_unchanged':ab==bb,
        'borders_on_every_rendered_page':all(x['both_vertical_borders'] for x in borders),
        'no_tracked_changes_or_comments':not bool(doc.xpath('.//w:ins|.//w:del|.//w:commentRangeStart',namespaces=ns)),
        'no_word_errors':not bool(re.search(r'Error!|Reference source not found|Bookmark not defined',''.join(doc.xpath('.//w:t/text()',namespaces=ns)))),
        'pages_with_fewer_than_40_words':short}
assert all(checks[k] for k in ['contents_labels_unchanged','page_borders_unchanged','borders_on_every_rendered_page','no_tracked_changes_or_comments','no_word_errors']),checks
(O/'final_layout_checks.json').write_text(json.dumps({'checks':checks,'border_checks':borders},indent=2))
print(json.dumps(checks))
