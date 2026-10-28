"""Reflow the report to use pages efficiently without changing authored text."""
from pathlib import Path
import zipfile,hashlib,json
from lxml import etree as E
R=Path(r'C:\Users\Slegion\Documents\Ansoft')
O=R/'Reports/BECE305L/_work/compact_20261028'
SRC=R/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Professional.docx'
DST=R/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Compact.docx'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M='http://schemas.openxmlformats.org/officeDocument/2006/math'
WP='http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
N={'w':W,'m':M,'wp':WP,'a':A}
def q(n):return '{%s}%s'%(W,n)
def child(e,n):
 a=e.find('w:'+n,N)
 if a is None:
  a=E.Element(q(n))
  if n in ['pPr','rPr','tblPr','trPr','tcPr']:e.insert(0,a)
  else:e.append(a)
 return a
def prop(e,n,**attrs):
 a=child(e,n)
 for k,v in attrs.items():a.set(q(k),str(v))
 return a
def flag(e,n,on):return prop(e,n,val=1 if on else 0)
def text(e):return ''.join(e.xpath('.//w:t/text()|.//m:t/text()',namespaces=N))
def style(p):
 s=p.find('w:pPr/w:pStyle',N)
 return s.get(q('val')) if s is not None else 'Normal'
def authored(d):
 return [text(p) for p in d.findall('.//w:p',N) if text(p) and style(p) not in ['TOC1','TOC2','ListEntry']]
def pts(r,pt):
 rp=child(r,'rPr')
 for name in ['sz','szCs']:prop(rp,name,val=int(pt*2))
def spacing(pp,before=0,after=60,line=360):prop(pp,'spacing',before=before,after=after,line=line,lineRule='auto')
def scale_picture(p,max_height,max_width=5.74,enlarge=False):
 ext=p.find('.//wp:extent',N)
 if ext is None:return None
 x,y=int(ext.get('cx')),int(ext.get('cy'));factor=min(max_height*914400/y,max_width*914400/x)
 if not enlarge:factor=min(1,factor)
 nx,ny=round(x*factor),round(y*factor)
 ext.set('cx',str(nx));ext.set('cy',str(ny))
 for e in p.findall('.//a:xfrm/a:ext',N):e.set('cx',str(nx));e.set('cy',str(ny))
 return {'old_inches':[x/914400,y/914400],'new_inches':[nx/914400,ny/914400]}

with zipfile.ZipFile(SRC) as z:
 d=E.fromstring(z.read('word/document.xml'));s=E.fromstring(z.read('word/styles.xml'))
 before=authored(d);body=d.find('w:body',N);pictures=[]
 sm={x.get(q('styleId')):x for x in s.findall('w:style',N)}
 # Front-matter lists fit on two well-filled pages: contents, then figures/tables.
 for sn in ['TOC1','TOC2','ListEntry']:
  ppr=child(sm[sn],'pPr');spacing(ppr,after=40 if sn=='ListEntry' else 20,line=252 if sn=='ListEntry' else 240)
  flag(ppr,'pageBreakBefore',False);flag(ppr,'keepNext',False);flag(ppr,'keepLines',True)
  for tag in ['sz','szCs']:prop(child(sm[sn],'rPr'),tag,val=22)
 for sn in ['ChapterLabel','Heading1','Heading2','Heading3','Reference','Caption','TableCaption','FigureBlock']:
  pp=child(sm[sn],'pPr');flag(pp,'pageBreakBefore',False)
  if sn=='ChapterLabel':spacing(pp,before=320,after=60,line=264)
  if sn=='Heading1':spacing(pp,before=0,after=120,line=264)
  if sn=='Heading2':spacing(pp,before=160,after=80,line=264)
  if sn=='Heading3':spacing(pp,before=120,after=60,line=264)
  if sn=='Reference':spacing(pp,before=0,after=80,line=288)
  if sn=='Caption':spacing(pp,before=40,after=100,line=240)
  if sn=='TableCaption':spacing(pp,before=100,after=60,line=240)
  if sn=='FigureBlock':spacing(pp,before=60,after=0,line=240)
 # Body type remains Times New Roman 12 pt with 1.5 line spacing.
 spacing(child(sm['Normal'],'pPr'),after=60,line=360)
 main=False;chapter='';previous=None;front=''
 for p in body.findall('w:p',N):
  st=style(p);t=text(p).strip();pp=child(p,'pPr')
  if st=='FrontHeading':front=t
  if st=='ChapterLabel':main=True;chapter=t
  if st in ['TOC1','TOC2','ListEntry']:
   spacing(pp,after=40 if st=='ListEntry' else 20,line=252 if st=='ListEntry' else 240);flag(pp,'pageBreakBefore',False);flag(pp,'keepNext',False)
   for r in p.findall('.//w:r',N):pts(r,11)
  if st=='FrontHeading' and t=='LIST OF TABLES':
   flag(pp,'pageBreakBefore',False);spacing(pp,before=200,after=120,line=264)
  elif st=='FrontHeading' and t in ['TABLE OF CONTENTS','LIST OF FIGURES']:
   spacing(pp,before=0,after=140,line=264)
  if not main:
   if st=='Normal' and t:
    if front=='ABSTRACT':spacing(pp,after=140,line=480)
    if front=='DECLARATION':
     spacing(pp,after=200,line=480)
     if t.startswith('Place:'):spacing(pp,before=240,after=320,line=420)
     if t.startswith('Signature:'):spacing(pp,before=480,after=320 if 'RAMNATH' in t else 0,line=420)
    if front=='CERTIFICATE':
     spacing(pp,before=0,after=480,line=480)
     if t.startswith('K S ') or t.startswith('SIDHANT '):spacing(pp,before=360,after=360,line=480)
     if t.startswith('The report covers'):spacing(pp,before=480,after=480,line=480)
     if t.startswith('Signature of'):spacing(pp,before=1440,after=0,line=480)
   continue
  flag(pp,'pageBreakBefore',False);flag(pp,'widowControl',True)
  if st=='ChapterLabel':
   spacing(pp,before=320 if t!='CHAPTER 1' else 0,after=60,line=264)
   flag(pp,'keepNext',True);flag(pp,'keepLines',True)
  elif st=='Heading1':
   spacing(pp,before=320 if t=='REFERENCES' else 0,after=120,line=264)
   flag(pp,'keepNext',True);flag(pp,'keepLines',True)
  elif st=='Heading2':spacing(pp,before=160,after=80,line=264)
  elif st=='Heading3':spacing(pp,before=120,after=60,line=264)
  elif st=='Normal':
   spacing(pp,after=60,line=360)
   # Remove local character condensation from the earlier pagination pass.
   for r in p.findall('w:r',N):
    rp=r.find('w:rPr',N)
    if rp is not None:
     e=rp.find('w:spacing',N)
     if e is not None:rp.remove(e)
  elif st=='Reference':spacing(pp,after=80,line=288)
  elif st=='Caption':spacing(pp,before=40,after=100,line=240);flag(pp,'keepNext',False)
  elif st=='TableCaption':spacing(pp,before=100,after=60,line=240);flag(pp,'keepNext',True)
  elif st=='FigureBlock':
   spacing(pp,before=60,after=0,line=240);flag(pp,'keepNext',True)
   # Preserve full native images, using their physical display size to fit the page.
   nxt=p.getnext();cap=text(nxt).strip() if nxt is not None else ''
   h=3.7
   if cap.startswith('Figure 3.1 '):h=3.65
   if cap.startswith('Figure 3.2 '):h=2.35
   if cap.startswith('Figure 3.4 '):h=3.65
   if cap.startswith('Figure 3.7 ') or cap.startswith('Figure 3.8 '):h=5.1
   if cap.startswith('Figure 3.9 '):h=3.6
   if cap.startswith('Figure 3.10 '):h=3.5
   if cap.startswith('Figure 3.11 '):h=3.35
   if cap.startswith('Figure 4.1 ') or cap.startswith('Figure 4.3 '):h=4.15
   if cap.startswith('Figure 4.4 '):h=4.6
   r=scale_picture(p,h,enlarge=cap.startswith('Figure 3.7 ') or cap.startswith('Figure 3.8 '))
   if r:pictures.append({'caption':cap,**r})
  previous=p
 # Short tables may flow across a page when necessary, with repeated headers.
 for n,t in enumerate(body.findall('w:tbl',N),1):
  rows=t.findall('w:tr',N)
  for ri,row in enumerate(rows):
   flag(child(row,'trPr'),'cantSplit',True)
   if ri==0:flag(child(row,'trPr'),'tblHeader',True)
   for cell in row.findall('w:tc',N):
    for p in cell.findall('w:p',N):
     pp=child(p,'pPr');flag(pp,'keepNext',ri<2);flag(pp,'keepLines',True)
 # Repeated headers plus at least two rows provide continuity without a large keep chain.
 assert authored(d)==before,'Authored text changed.'
 assert len(d.findall('.//m:oMath',N))==53
 updates={'word/document.xml':E.tostring(d,xml_declaration=True,encoding='UTF-8',standalone=True),
          'word/styles.xml':E.tostring(s,xml_declaration=True,encoding='UTF-8',standalone=True)}
 with zipfile.ZipFile(DST,'w') as out:
  for info in z.infolist():out.writestr(info,updates.get(info.filename,z.read(info.filename)))
 (O/'build_log.json').write_text(json.dumps({'source':str(SRC),'output':str(DST),
   'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'authored_text_unchanged':True,
   'native_math_count':53,'figure_sizes':pictures},indent=2))
 print(DST)
