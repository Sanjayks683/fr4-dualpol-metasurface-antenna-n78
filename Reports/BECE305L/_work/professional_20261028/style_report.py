"""Formatting-only OOXML pass. Does not change a single authored word or picture."""
from pathlib import Path
from copy import deepcopy
import zipfile,json,hashlib
from lxml import etree as E
ROOT=Path(r'C:\Users\Slegion\Documents\Ansoft');OUT=ROOT/'Reports/BECE305L/_work/professional_20261028'
SRC=ROOT/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Final.docx'
DST=ROOT/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Professional.docx'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';M='http://schemas.openxmlformats.org/officeDocument/2006/math';NS={'w':W,'m':M}
def q(n):return '{%s}%s'%(W,n)
def child(el,name):
 a=el.find('w:'+name,NS)
 if a is None:
  a=E.Element(q(name))
  if name in ['pPr','rPr','tblPr','trPr','tcPr']:el.insert(0,a)
  else:el.append(a)
 return a
def setp(el,name,attrs=None):
 a=child(el,name)
 for k,v in (attrs or {}).items():a.set(q(k),str(v))
 return a
def toggle(el,name,on=True):
 a=child(el,name);a.set(q('val'),'1' if on else '0')
def size(rp,pt,bold=None):
 setp(rp,'rFonts',{'ascii':'Times New Roman','hAnsi':'Times New Roman','cs':'Times New Roman'})
 for tag in ['sz','szCs']:setp(rp,tag,{'val':int(pt*2)})
 setp(rp,'color',{'val':'000000'})
 if bold is not None:
  toggle(rp,'b',bold);toggle(rp,'bCs',bold)
def txt(el):return ''.join(el.xpath('.//w:t/text()|.//m:t/text()',namespaces=NS))
def sty(p):
 e=p.find('w:pPr/w:pStyle',NS);return e.get(q('val')) if e is not None else ''
def signature(doc):
 return [txt(p) for p in doc.findall('.//w:p',NS) if txt(p) and sty(p) not in ['TOC1','TOC2','ListEntry']]
with zipfile.ZipFile(SRC) as zin:
 doc=E.fromstring(zin.read('word/document.xml'));styles=E.fromstring(zin.read('word/styles.xml'));body=doc.find('w:body',NS);before=signature(doc)
 sm={s.get(q('styleId')):s for s in styles.findall('w:style',NS)}
 # Retain the template's Times New Roman body, 12 pt, 1.5 spacing and existing borders/margins.
 configs={
 'Normal':(12,False,0,120,360,'both'),
 'Heading1':(16,True,0,240,264,'center'),
 'Heading2':(14,True,240,100,264,'left'),
 'Heading3':(12,True,160,80,264,'left'),
 'ChapterLabel':(14,True,0,100,264,'center'),
 'FrontHeading':(14,True,0,240,264,'center'),
 'Caption':(11,False,80,160,252,'center'),
 'TableCaption':(11,True,160,80,252,'left'),
 'ListEntry':(11,False,0,70,252,'left'),
 'TOC1':(11.5,False,0,100,276,'left'),
 'TOC2':(11.5,False,0,70,276,'left'),
 'Reference':(11,False,0,100,276,'both'),
 'FigureBlock':(12,False,100,0,240,'center'),
 'Equation':(12,False,100,100,276,'center')}
 for name,(pt,bold,bef,aft,line,jc) in configs.items():
  if name not in sm:continue
  s=sm[name];pp=child(s,'pPr');rp=child(s,'rPr');size(rp,pt,bold)
  setp(pp,'spacing',{'before':bef,'after':aft,'line':line,'lineRule':'auto'});setp(pp,'jc',{'val':jc});toggle(pp,'widowControl')
  if name in ['Heading1','Heading2','Heading3','ChapterLabel','FrontHeading','TableCaption','FigureBlock']:toggle(pp,'keepNext')
  if name!='Normal':toggle(pp,'keepLines')
  if name in ['TOC1','TOC2','ListEntry']:toggle(pp,'keepNext',False)
 # Only paragraph formatting changes below. Existing cover-page layout remains untouched.
 cover=True
 for p in list(body.findall('w:p',NS)):
  text=txt(p).strip();style=sty(p);pp=child(p,'pPr')
  if text=='DECLARATION':cover=False
  if cover:continue
  toggle(pp,'widowControl');setp(pp,'contextualSpacing',{'val':'0'})
  if style in configs:
   pt,bold,bef,aft,line,jc=configs[style]
   setp(pp,'spacing',{'before':bef,'after':aft,'line':line,'lineRule':'auto'});setp(pp,'jc',{'val':jc})
   for r in p.findall('w:r',NS):
    if r.find('w:drawing',NS) is None and r.find('w:pict',NS) is None:
     rp=child(r,'rPr')
     # Keep equation runs and their native OMML font formatting.
     if style!='Equation':size(rp,pt,bold if style not in ['Normal','Reference'] else None)
  elif style=='':
   setp(pp,'spacing',{'before':0,'after':120,'line':360,'lineRule':'auto'})
  if style=='ChapterLabel':
   toggle(pp,'pageBreakBefore');toggle(pp,'keepNext');toggle(pp,'keepLines')
  if style=='Heading1' and text=='REFERENCES':toggle(pp,'pageBreakBefore')
  if style=='FrontHeading' and text:toggle(pp,'pageBreakBefore');toggle(pp,'keepNext')
  if style=='FigureBlock' or p.find('.//w:drawing',NS) is not None:
   setp(pp,'jc',{'val':'center'});toggle(pp,'keepNext');toggle(pp,'keepLines')
  if style=='Caption':toggle(pp,'keepNext',text.startswith('Figure 3.11'));toggle(pp,'keepLines')
  if style in ['Heading1','Heading2','Heading3','TableCaption']:
   toggle(pp,'keepNext');toggle(pp,'keepLines')
  if style=='TOC1':
   if text.startswith('Chapter '):
    for r in p.findall('.//w:r',NS):size(child(r,'rPr'),11.5,True)
   if text.startswith('Chapter 4'):toggle(pp,'pageBreakBefore')
  # Balance short end sections instead of leaving a few lines on an otherwise empty page.
  if style=='Heading2' and (text.startswith('5.2 ') or text.startswith('7.2 ')):
   toggle(pp,'pageBreakBefore')
  if style=='Reference' and text.startswith('[9]'):toggle(pp,'pageBreakBefore')
  # Remove empty layout spacers; section breaks, bookmarks and fields remain intact.
  if not text and not p.xpath('.//w:drawing|.//w:pict|.//w:sectPr|.//w:bookmarkStart|.//w:fldChar|.//w:instrText',namespaces=NS):
   body.remove(p)
 # Preserve 12 pt / 1.5-line prose, using modest paragraph spacing to fit the
 # introduction on two complete pages rather than spilling two lines onto a third.
 chapter=''
 for p in body.findall('w:p',NS):
  text=txt(p).strip();style=sty(p)
  if style=='ChapterLabel':chapter=text
  if chapter=='CHAPTER 1':
   pp=child(p,'pPr')
   if style in ['','Normal']:
    setp(pp,'spacing',{'before':0,'after':40,'line':360,'lineRule':'auto'})
    for r in p.findall('w:r',NS):setp(child(r,'rPr'),'spacing',{'val':-2})
   if style=='Heading1':setp(pp,'spacing',{'before':0,'after':160,'line':264,'lineRule':'auto'})
   if style=='Heading2':setp(pp,'spacing',{'before':80,'after':80,'line':264,'lineRule':'auto'})
 # Consistent fixed-width tables; fit every table inside the original 8309-twip text area.
 tables=body.findall('w:tbl',NS);table_log=[]
 for n,t in enumerate(tables,1):
  rows=t.findall('w:tr',NS);cols=len(rows[0].findall('w:tc',NS));pr=child(t,'tblPr');setp(pr,'jc',{'val':'center'});setp(pr,'tblW',{'w':8309,'type':'dxa'});setp(pr,'tblLayout',{'type':'fixed'})
  setp(pr,'tblInd',{'w':0,'type':'dxa'})
  if 4<=n<=12:widths=[700,1800,2300,1300,2209];pt=10.5;pad=60
  else:
   widths={1:[1660,2250,2500,1899],2:[2800,5509],3:[3150,5159],13:[2100,1970,1970,2269],14:[1700,1650,1650,1650,1659],15:[900,900,3500,3009],16:[2500,1300,2100,2409],17:[3950,1370,1370,1619],18:[2500,1936,1936,1937],19:[2200,2780,3329],20:[1920,3600,2789]}[n];pt=11;pad=65
  assert len(widths)==cols and sum(widths)==8309
  grid=t.find('w:tblGrid',NS)
  if grid is None:grid=E.Element(q('tblGrid'));t.insert(1,grid)
  grid.clear()
  for w in widths:E.SubElement(grid,q('gridCol'),{q('w'):str(w)})
  borders=child(pr,'tblBorders')
  for edge in ['top','left','bottom','right','insideH','insideV']:setp(borders,edge,{'val':'single','sz':4,'color':'C8CDD2','space':0})
  margins=child(pr,'tblCellMar')
  for side in ['top','bottom']:setp(margins,side,{'w':pad,'type':'dxa'})
  for side in ['left','right']:setp(margins,side,{'w':85,'type':'dxa'})
  keep_whole=len(rows)<=8 and n not in [4,5,6]
  for ri,row in enumerate(rows):
   rpr=child(row,'trPr');toggle(rpr,'cantSplit')
   if ri==0:toggle(rpr,'tblHeader')
   for ci,cell in enumerate(row.findall('w:tc',NS)):
    cp=child(cell,'tcPr');setp(cp,'tcW',{'w':widths[ci],'type':'dxa'});setp(cp,'vAlign',{'val':'center'})
    setp(cp,'shd',{'val':'clear','fill':'E9ECEF' if ri==0 else ('FAFBFC' if ri%2==0 and len(rows)>8 else 'FFFFFF')})
    # Use the same fixed padding in all cells, overriding previous direct margins.
    cm=child(cp,'tcMar')
    for side in ['top','bottom']:setp(cm,side,{'w':pad,'type':'dxa'})
    for side in ['left','right']:setp(cm,side,{'w':85,'type':'dxa'})
    for p in cell.findall('w:p',NS):
     pp=child(p,'pPr');setp(pp,'spacing',{'before':0,'after':0,'line':252,'lineRule':'auto'});toggle(pp,'widowControl');toggle(pp,'keepLines')
     # A table caption must be followed by its header and at least two data rows.
     toggle(pp,'keepNext',ri<len(rows)-1 if keep_whole else ri<2)
     align='left'
     if (4<=n<=12 and ci==0) or (n in [13,14,15,17,18] and ci>0):align='center'
     if n==16 and ci in [1,2]:align='center'
     setp(pp,'jc',{'val':align})
     for r in p.findall('.//w:r',NS):size(child(r,'rPr'),pt,ri==0)
  table_log.append({'table':n,'widths':widths,'font_pt':pt,'rows':len(rows),'keep_whole':keep_whole})
  following=t.getnext()
  if following is not None and following.tag==q('p') and sty(following) not in ['Heading1','Heading2','ChapterLabel','TableCaption']:
   setp(child(following,'pPr'),'spacing',{'before':160})
 assert before==signature(doc),'Authored wording changed.'
 assert len(doc.findall('.//m:oMath',NS))==53
 replacements={'word/document.xml':E.tostring(doc,xml_declaration=True,encoding='UTF-8',standalone=True),'word/styles.xml':E.tostring(styles,xml_declaration=True,encoding='UTF-8',standalone=True)}
 # Avoid image recompression on the finishing Word save.
 if 'word/settings.xml' in zin.namelist():
  settings=E.fromstring(zin.read('word/settings.xml'));toggle(settings,'doNotAutoCompressPictures');replacements['word/settings.xml']=E.tostring(settings,xml_declaration=True,encoding='UTF-8',standalone=True)
 with zipfile.ZipFile(DST,'w') as zout:
  for info in zin.infolist():zout.writestr(info,replacements.get(info.filename,zin.read(info.filename)))
 log={'source':str(SRC),'output':str(DST),'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'authored_paragraphs':before,'wording_unchanged':True,'tables':table_log,'native_equations':53,'images_unchanged':True}
 (OUT/'build_log.json').write_text(json.dumps(log,indent=2),encoding='utf-8')
 print('Created',DST.name,'with unchanged wording, 20 tables, 53 native equations and original images.')
