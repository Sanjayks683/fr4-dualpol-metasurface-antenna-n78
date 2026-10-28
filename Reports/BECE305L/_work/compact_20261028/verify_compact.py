from pathlib import Path
import json,zipfile,hashlib,re,unicodedata
from lxml import etree as E
import pdfplumber
from PIL import Image
import numpy as np
R=Path(r'C:\Users\Slegion\Documents\Ansoft');O=R/'Reports/BECE305L/_work/compact_20261028'
S=R/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Professional.docx'
D=R/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Compact.docx'
N={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'};w=N['w']
def text(e):return ''.join(e.xpath('.//w:t/text()|.//m:t/text()',namespaces=N))
def style(p):
 s=p.find('w:pPr/w:pStyle',N);return s.get('{%s}val'%w) if s is not None else 'Normal'
def read(p):
 with zipfile.ZipFile(p) as z:
  d=E.fromstring(z.read('word/document.xml'))
  contents=[p for p in d.findall('.//w:body/w:p',N) if style(p) in ['TOC1','TOC2','ListEntry']]
  result={'paragraphs':[text(p) for p in d.findall('.//w:p',N) if text(p) and style(p) not in ['TOC1','TOC2','ListEntry']],
   'tables':[[[text(c) for c in row.findall('w:tc',N)] for row in t.findall('w:tr',N)] for t in d.findall('.//w:body/w:tbl',N)],
   'media':sorted(hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/')),
   'math':[text(e) for e in d.findall('.//m:oMath',N)],
   'navigation_labels':[''.join(p.xpath('.//w:t/text()',namespaces=N)[:-1]).strip() for p in contents],
   'borders':[E.tostring(e.find('w:pgBorders',N)) for e in d.findall('.//w:sectPr',N)]}
  return result,d,contents
a,_,_=read(S);b,d,contents=read(D);checks={k:a[k]==b[k] for k in a}
checks['source_unchanged']=hashlib.sha256(S.read_bytes()).hexdigest()==json.loads((O/'build_log.json').read_text())['source_sha256']
pdf=pdfplumber.open(O/'report.pdf');texts=[p.extract_text() or '' for p in pdf.pages]
normal=lambda x:re.sub('[^a-z0-9]','',unicodedata.normalize('NFKC',x).lower())
norm=[normal(x) for x in texts]
main=next(i for i,t in enumerate(texts) if re.search(r'CHAPTER\s+1\s+INTRODUCTION',t))
roman={'i':1,'ii':2,'iii':3,'iv':4,'v':5,'vi':6,'vii':7,'viii':8,'ix':9,'x':10}
refs=[]
for p in contents:
 ts=p.xpath('.//w:t/text()',namespaces=N)
 if not ts:continue
 value=ts[-1].strip();label=''.join(ts[:-1]).strip()
 if not value.isdigit() and value not in roman:continue
 key=normal(label)
 if value in roman:
  expected=roman[value];found=[i+1 for i,t in enumerate(norm[:main]) if i<4 or i>4 if key in t]
 else:
  expected=int(value);found=[i+1-main for i,t in enumerate(norm) if i>=main and key in t]
 refs.append({'entry':label,'page':value,'found':found,'pass':expected in found})
checks['page_references']=all(x['pass'] for x in refs)
checks['repeating_table_headers']=sum(t.find('w:tr/w:trPr/w:tblHeader',N) is not None for t in d.findall('.//w:body/w:tbl',N))==20
checks['no_word_errors']=not bool(re.search(r'Error!|Reference source not found|Bookmark not defined',''.join(d.xpath('.//w:t/text()',namespaces=N))))
checks['no_tracked_edits']=not bool(d.xpath('.//w:ins|.//w:del|.//w:commentRangeStart',namespaces=N))
layout=[]
for i,p in enumerate(pdf.pages):
 used=[x for x in p.chars+p.images if x['top']<780 and x['bottom']>65]
 # Exclude only the footer number; all in-body text and native figures count.
 last=max((x['bottom'] for x in used if x['top']<775),default=72)
 first=min((x['top'] for x in used),default=72)
 entry={'page':i+1,'body_bottom_pt':round(last,1),'bottom_gap_pt':round(max(0,770-last),1),'first_lines':texts[i].splitlines()[:2]}
 im=O/'render'/f'page-{i+1}.png'
 if im.is_file():
  ar=np.array(Image.open(im).convert('L'));h,wi=ar.shape
  borders=[int((ar[80:-70,l:r]<80).sum(axis=0).max()) for l,r in [(30,75),(wi-75,wi-30)]]
  entry['border_pass']=min(borders)>h*.8
 layout.append(entry)
checks['rendered_page_borders']=all(x.get('border_pass',False) for x in layout)
info={'page_count':len(pdf.pages),'front_matter_pages':main,'checks':checks,'navigation':refs,'layout':layout,'large_gaps':[x for x in layout if x['bottom_gap_pt']>150]}
(O/'verification.json').write_text(json.dumps(info,indent=2))
print('PAGES',len(pdf.pages),'FRONT',main,'CHECKS',checks)
print('FAILED_REFS',[x for x in refs if not x['pass']])
print('LARGE_GAPS',[(x['page'],x['bottom_gap_pt'],x['first_lines']) for x in info['large_gaps']])
assert all(checks.values()),checks
