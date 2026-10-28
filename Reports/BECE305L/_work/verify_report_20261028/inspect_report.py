from pathlib import Path
import json,zipfile,hashlib
from lxml import etree as E
root=Path(r'C:\Users\Slegion\Documents\Ansoft');src=root/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Final.docx';out=root/'Reports/BECE305L/_work/verify_report_20261028'
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','wp':'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'}
text=lambda el:''.join(el.xpath('.//w:t/text()|.//m:t/text()',namespaces=ns))
with zipfile.ZipFile(src) as z:
 doc=E.fromstring(z.read('word/document.xml'));body=doc.find('w:body',ns);blocks=[];tables=[]
 for i,b in enumerate(body):
  if b.tag==E.QName(ns['w'],'p'):
   sty=b.find('w:pPr/w:pStyle',ns);s=sty.get(E.QName(ns['w'],'val')) if sty is not None else ''
   blocks.append('[P%d %s] %s'%(i,s,text(b)))
  elif b.tag==E.QName(ns['w'],'tbl'):
   rows=[[text(c) for c in r.findall('w:tc',ns)] for r in b.findall('w:tr',ns)];tables.append(rows)
   blocks.append('[TABLE %d BLOCK %d]\n%s'%(len(tables),i,'\n'.join(' | '.join(r) for r in rows)))
 (out/'report_text.txt').write_text('\n\n'.join(blocks),encoding='utf-8')
 math=[text(m) for m in doc.findall('.//m:oMath',ns)]
 rels=E.fromstring(z.read('word/_rels/document.xml.rels'));relsmap={e.get('Id'):e.get('Target') for e in rels}
 images=[]
 for d in doc.findall('.//wp:inline',ns)+doc.findall('.//wp:anchor',ns):
  blip=d.find('.//a:blip',ns);extent=d.find('wp:extent',ns);prop=d.find('wp:docPr',ns)
  if blip is not None:images.append({'relationship':relsmap.get(blip.get(E.QName(ns['r'],'embed'))),'extent':dict(extent.attrib) if extent is not None else {},'alt':dict(prop.attrib) if prop is not None else {}})
 info={'source':str(src),'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'tables':tables,'math':math,'images':images,'sections':[E.tostring(s).decode() for s in doc.findall('.//w:sectPr',ns)],'tracked_insertions':len(doc.findall('.//w:ins',ns)),'tracked_deletions':len(doc.findall('.//w:del',ns)),'comments_file':'word/comments.xml' in z.namelist(),'broken_fields':[]}
 for name in z.namelist():
  if name.endswith('.xml'):
   try:E.fromstring(z.read(name))
   except Exception as ex:info.setdefault('xml_errors',[]).append([name,str(ex)])
 (out/'report_structure.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
 print('Source',src.name,'tables',len(tables),'equations',len(math),'images',len(images),'paragraph_blocks',len(blocks),'SHA',info['sha256'])
