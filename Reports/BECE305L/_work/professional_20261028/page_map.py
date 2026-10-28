from pathlib import Path
import json,collections
from pypdf import PdfReader
p=Path('Reports/BECE305L/_work/professional_20261028');pdf=PdfReader(p/'report.pdf')
for i,x in enumerate(pdf.pages,1):
 ls=[l.strip() for l in x.extract_text().splitlines() if l.strip()];print(i,' / '.join(ls[:2])[:100])
j=json.loads((p/'word_finish.json').read_text())
for i,rows in enumerate(j['table_row_pages'],1):print('TABLE',i,dict(collections.Counter(x[0] for x in rows)))
