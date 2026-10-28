import json
from pathlib import Path
j=json.loads(Path('Reports/BECE305L/_work/verify_report_20261028/report_structure.json').read_text())
for i,im in enumerate(j['images']):print(i,im['alt'].get('descr',im['alt'].get('name')),round(int(im['extent']['cx'])/914400,2),round(int(im['extent']['cy'])/914400,2))
