from pathlib import Path
import zipfile,json,re,unicodedata
from lxml import etree as E
from pypdf import PdfReader
R=Path(r'C:\Users\Slegion\Documents\Ansoft');O=R/'Reports/BECE305L/_work/professional_20261028';ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with zipfile.ZipFile(R/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Professional.docx') as z:d=E.fromstring(z.read('word/document.xml'))
norm=lambda x:re.sub('[^a-z0-9]','',unicodedata.normalize('NFKC',x).lower())
pdf=PdfReader(O/'report.pdf');pages=[norm(p.extract_text()) for p in pdf.pages];romans={'ii':2,'iii':3,'iv':4,'v':5,'vi':6,'vii':7,'viii':8}
entries=[]
for p in d.findall('.//w:body/w:p',ns):
 st=p.find('w:pPr/w:pStyle',ns);style=st.get('{%s}val'%ns['w']) if st is not None else ''
 if style not in ['ListEntry','TOC1','TOC2']:continue
 ts=p.xpath('.//w:t/text()',namespaces=ns)
 if not ts:continue
 last=ts[-1].strip()
 if not last.isdigit() and last not in romans:continue
 cap=''.join(ts[:-1]).strip();expected=romans[last] if last in romans else int(last);key=norm(cap)
 if last in romans:found=[i+1 for i,t in enumerate(pages[:8]) if i not in [4,5] and key in t]
 else:found=[i+1-8 for i,t in enumerate(pages) if i>=8 and key in t]
 entries.append({'entry':cap,'reported_page':last,'found_pages':found,'pass':expected in found})
info={'entries':entries,'page_count':len(pdf.pages),'repeating_table_headers':sum(t.find('w:tr/w:trPr/w:tblHeader',ns) is not None for t in d.findall('.//w:body/w:tbl',ns)),'word_error_fields':bool(re.search(r'Error!|Reference source not found|Bookmark not defined',''.join(d.xpath('.//w:t/text()',namespaces=ns))))}
(O/'navigation_checks.json').write_text(json.dumps(info,indent=2));print('PAGE REFERENCES:',sum(x['pass'] for x in entries),'/',len(entries));print('FAILURES',json.dumps([x for x in entries if not x['pass']]));print('HEADERS',info['repeating_table_headers'],'WORD ERRORS',info['word_error_fields'])
