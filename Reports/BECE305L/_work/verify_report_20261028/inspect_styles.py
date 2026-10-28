from pathlib import Path
from lxml import etree as E
import zipfile,json
p=Path('Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Final.docx');ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with zipfile.ZipFile(p) as z:
 s=E.fromstring(z.read('word/styles.xml'));d=E.fromstring(z.read('word/document.xml'))
 for x in s.findall('w:style',ns):
  if x.get('{%s}styleId'%ns['w']) in ['Normal','Heading1','Heading2','ChapterLabel','Caption','TableCaption','FrontHeading','TOC1','TOC2','ListEntry','Title']:
   print(E.tostring(x).decode())
 for i,t in enumerate(d.findall('.//w:body/w:tbl',ns),1):
  print('TABLE',i,'GRID',t.xpath('w:tblGrid/w:gridCol/@w:w',namespaces=ns),'ROWS',len(t.findall('w:tr',ns)))
