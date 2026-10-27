"""Replace only existing PNG media; preserve every other DOCX ZIP member exactly."""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
import zipfile,hashlib,json
from lxml import etree
ROOT=Path(r'C:\Users\Slegion\Documents\Ansoft')
OUT=ROOT/'Reports/BECE305L/_work/ansys_images_20261027'
SRC=ROOT/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Values_Updated.docx'
DST=ROOT/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Ansys_Images.docx'
FIG=OUT/'report_figures';FIG.mkdir(exist_ok=True)
font=ImageFont.truetype(r'C:\Windows\Fonts\timesbd.ttf',30)
def load(name):return Image.open(OUT/name).convert('RGB')
def fit(im,box):return ImageOps.contain(im,box,Image.Resampling.LANCZOS)
def centered(canvas,im,box):
 x,y,w,h=box;im=fit(im,(w,h));canvas.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
def save(im,name):
 p=FIG/name;im.save(p,dpi=(216,216));return p
# Montage consists exclusively of cropped native Ansys model images plus panel labels.
ge=Image.new('RGB',(1242,990),'white');dr=ImageDraw.Draw(ge)
dr.text((26,8),'(a) Plan view',font=font,fill='black');dr.text((652,8),'(b) Three-dimensional model',font=font,fill='black')
centered(ge,load('geometry_top.png').crop((300,10,945,550)),(10,50,610,535))
centered(ge,load('geometry_isometric.png').crop((95,175,1090,850)),(635,50,595,535))
dr.text((26,610),'(c) Layer arrangement',font=font,fill='black')
centered(ge,load('geometry_front.png'),(0,655,1242,335))
mapping={'word/media/image2.png':save(ge,'geometry.png')}
for dest,top,bottom in [('image4.png','matching.png','coupling.png'),('image6.png','gain_both_ports.png','efficiency_both_ports.png')]:
 im=Image.new('RGB',(1242,1110),'white');im.paste(load(top),(0,0));im.paste(load(bottom),(0,560));mapping['word/media/'+dest]=save(im,dest)
mapping['word/media/image5.png']=OUT/'vswr.png'
mapping['word/media/image9.png']=OUT/'feature_comparison.png'
patterns=Image.new('RGB',(1242,1200),'white')
for p,plane,box in [(1,'E',(0,0,621,600)),(1,'H',(621,0,621,600)),(2,'E',(0,600,621,600)),(2,'H',(621,600,621,600))]:centered(patterns,load('pattern_P%d_%s.png'%(p,plane)),box)
mapping['word/media/image7.png']=save(patterns,'patterns.png')
# HFSS field renderer produced blank/native-no-data frames. The existing map uses the
# original complex HFSS grid data and is retained as the user-permitted fallback.
fallbacks={'word/media/image3.png':'Workflow diagram has no native HFSS equivalent.',
           'word/media/image8.png':'Native field render exports are blank; retain the validated complex-HFSS-grid parity visualization.'}
with zipfile.ZipFile(SRC) as zin,zipfile.ZipFile(DST,'w') as zout:
 for info in zin.infolist():zout.writestr(info,mapping[info.filename].read_bytes() if info.filename in mapping else zin.read(info.filename))
checks={'source':str(SRC),'output':str(DST),'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'native_media_replaced':{k:str(v) for k,v in mapping.items()},'fallback_media':fallbacks}
with zipfile.ZipFile(SRC) as a,zipfile.ZipFile(DST) as b:
 changed=[n for n in a.namelist() if a.read(n)!=b.read(n)]
 assert set(changed)==set(mapping),(changed,list(mapping))
 assert a.namelist()==b.namelist()
 assert a.read('word/document.xml')==b.read('word/document.xml')
 assert a.read('word/media/image1.emf')==b.read('word/media/image1.emf')
 ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
 root=etree.fromstring(b.read('word/document.xml'))
 checks.update(changed_package_members=changed,all_non_image_parts_identical=True,math_objects=len(root.findall('.//m:oMath',ns)),tables=len(root.findall('.//w:tbl',ns)),source_images_retained=list(fallbacks))
 for n in mapping:
  import io
  im=Image.open(io.BytesIO(b.read(n)));im.verify()
(OUT/'report_image_checks.json').write_text(json.dumps(checks,indent=2))
print(json.dumps(checks,indent=2))
