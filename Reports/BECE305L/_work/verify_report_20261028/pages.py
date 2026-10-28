from pypdf import PdfReader
from pathlib import Path
p=PdfReader(r'Reports/BECE305L/_work/verify_report_20261028/report.pdf')
for i,page in enumerate(p.pages,1):
 t=page.extract_text();lines=[x.strip() for x in t.splitlines() if x.strip()]
 print(i,' / '.join(lines[:2])[:120],'FOOT',lines[-1][:60])
Path('Reports/BECE305L/_work/verify_report_20261028/pdf_text.txt').write_text('\n\n'.join('PAGE %d\n%s'%(i+1,x.extract_text()) for i,x in enumerate(p.pages)),encoding='utf-8')
