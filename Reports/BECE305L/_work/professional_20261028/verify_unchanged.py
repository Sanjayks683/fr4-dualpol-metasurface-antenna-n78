from pathlib import Path
import zipfile,hashlib,json
from lxml import etree as E
R=Path(r'C:\Users\Slegion\Documents\Ansoft');O=R/'Reports/BECE305L/_work/professional_20261028'
a=R/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Final.docx';b=R/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Professional.docx'
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'};w=ns['w']
def text(e):return ''.join(e.xpath('.//w:t/text()|.//m:t/text()',namespaces=ns))
def extract(p):
 with zipfile.ZipFile(p) as z:
  d=E.fromstring(z.read('word/document.xml'));paras=[]
  for para in d.findall('.//w:p',ns):
   s=para.find('w:pPr/w:pStyle',ns);style=s.get('{%s}val'%w) if s is not None else ''
   t=text(para)
   if t and style not in ['TOC1','TOC2','ListEntry']:paras.append(t)
  tables=[[[text(c) for c in row.findall('w:tc',ns)] for row in t.findall('w:tr',ns)] for t in d.findall('.//w:body/w:tbl',ns)]
  media=sorted(hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/'))
  equations=[text(x) for x in d.findall('.//m:oMath',ns)]
  return {'paragraphs':paras,'tables':tables,'media':media,'equations':equations}
x,y=extract(a),extract(b);checks={k:x[k]==y[k] for k in x}
checks['source_unchanged']=hashlib.sha256(a.read_bytes()).hexdigest()==json.loads((O/'build_log.json').read_text())['source_sha256']
assert all(checks.values()),checks
(O/'content_checks.json').write_text(json.dumps({'checks':checks,'paragraph_count':len(x['paragraphs']),'table_count':len(x['tables']),'equation_count':len(x['equations']),'image_count':len(x['media'])},indent=2));print(checks)
