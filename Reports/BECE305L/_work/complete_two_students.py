"""Complete the saved user edits for a two-student course report.

Restrict OOXML changes to the cover, declaration and certificate; all technical
content, native math, images, styles, borders and geometry are retained.
"""
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib
import json
import re
import sys
from lxml import etree as E

sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent
WORK=HERE/'two_students_20261024'
SOURCE=WORK/'user_edited_before_completion.docx'
OUT=HERE.parent/'BECE305L_Antenna_Course_Project_Report_Completed.docx'
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
q=lambda key:'{'+NS[key.split(':')[0]]+'}'+key.split(':')[1]
STUDENTS=[('K S SANJAY SRI RAMNATH','24BEC0209'),('SIDHANT MENON','24BEC0252')]
GUIDE='DR. DILIP KUMAR CHOUDHARY'

with ZipFile(SOURCE) as z:
    records=[(i,z.read(i.filename))for i in z.infolist()]
parts={i.filename:data for i,data in records}
root=E.fromstring(parts['word/document.xml'])
body=root.find('w:body',NS)
paras=body.findall('w:p',NS)
text=lambda p:''.join(p.xpath('.//w:t/text()',namespaces=NS))

# These are verified values explicitly entered by the user, not inferred identities.
assert all(name in ' '.join(text(p)for p in paras[:15]) and reg in ' '.join(text(p)for p in paras[:15]) for name,reg in STUDENTS)
assert GUIDE in ' '.join(text(p)for p in paras[:15])

def setting(parent,name,attrs):
    node=parent.find('w:'+name,NS)
    if node is None:node=E.SubElement(parent,q('w:'+name))
    for key,val in attrs.items():node.set(q('w:'+key),str(val))
    return node

def props(p,align='left',before=0,after=8,lines=1.25):
    pr=p.find('w:pPr',NS)
    if pr is None:pr=E.Element(q('w:pPr'));p.insert(0,pr)
    setting(pr,'jc',{'val':align})
    setting(pr,'spacing',{'before':round(before*20),'after':round(after*20),'line':round(lines*240),'lineRule':'auto'})
    setting(pr,'ind',{'left':0,'right':0,'firstLine':0})
    setting(pr,'keepLines',{'val':1})
    return pr

def run(p,t,bold=False,size=12,br=False):
    node=E.SubElement(p,q('w:r'))
    pr=E.SubElement(node,q('w:rPr'))
    setting(pr,'rFonts',{'ascii':'Times New Roman','hAnsi':'Times New Roman','cs':'Times New Roman'})
    if bold:setting(pr,'b',{'val':1})
    setting(pr,'sz',{'val':round(size*2)})
    setting(pr,'color',{'val':'000000'})
    if br:E.SubElement(node,q('w:br'))
    el=E.SubElement(node,q('w:t'));el.set('{http://www.w3.org/XML/1998/namespace}space','preserve');el.text=t
    return node

def clear(p):
    for node in list(p):
        if node.tag!=q('w:pPr'):p.remove(node)

changes=[]
cover_rows=[p for p in paras[:15] if re.match(r'\s*Student [12]',text(p))]
assert len(cover_rows)==2
for p,(name,reg) in zip(cover_rows,STUDENTS):
    clear(p);props(p,'center',after=9,lines=1.15)
    run(p,name,True,12)
    run(p,'Registration No.: '+reg,size=12,br=True)
    changes.append('Cover identity: '+name+' / '+reg)

guide_cover=next(p for p in paras[:15] if text(p).strip()==GUIDE)
clear(guide_cover);props(guide_cover,'center',after=5,lines=1.15);run(guide_cover,GUIDE,True,12)

declaration=next(p for p in paras if text(p).startswith('We hereby declare'))
decl=text(declaration)
decl,n=re.subn(r'under the supervision of _+,','under the supervision of Dr. Dilip Kumar Choudhary,',decl)
assert n==1
clear(declaration);run(declaration,decl)
changes.append('Guide inserted in declaration')

signature_rows=[p for p in paras if re.match(r'Student [12] signature:',text(p))]
assert len(signature_rows)==2
for p,(name,reg) in zip(signature_rows,STUDENTS):
    clear(p);props(p,'right',before=10,after=9,lines=1.3)
    run(p,'Signature: __________________________')
    run(p,name,True,br=True)
    run(p,'Registration No.: '+reg,br=True)
    changes.append('Declaration identity: '+name+' / '+reg)

third_rows=[p for p in paras if re.match(r'Student 3(?: signature)?:',text(p))]
assert len(third_rows)==2
for p in third_rows:body.remove(p)
changes.append('Removed third-student signature and certificate entries')

certificate_rows=[p for p in paras if re.match(r'Student [12]:',text(p))]
assert len(certificate_rows)==2
for p,(name,reg) in zip(certificate_rows,STUDENTS):
    clear(p);pr=props(p,'left',before=2,after=9,lines=1.2)
    oldtabs=pr.find('w:tabs',NS)
    if oldtabs is not None:pr.remove(oldtabs)
    tabs=E.SubElement(pr,q('w:tabs'));tab=E.SubElement(tabs,q('w:tab'));tab.set(q('w:val'),'right');tab.set(q('w:pos'),'8309')
    run(p,name,True)
    tabrun=E.SubElement(p,q('w:r'));E.SubElement(tabrun,q('w:tab'))
    run(p,'Reg. No.: '+reg)
    changes.append('Certificate identity: '+name+' / '+reg)

faculty=next(p for p in paras if text(p).startswith('Signature of course faculty:'))
clear(faculty);props(faculty,'right',before=14,after=6,lines=1.4)
run(faculty,'Signature of course faculty: __________________________')
run(faculty,GUIDE,True,br=True)
run(faculty,'Assistant Professor',br=True)
run(faculty,'School of Electronics Engineering (SENSE)',br=True)
run(faculty,'Vellore Institute of Technology, Vellore – 632014',br=True)
changes.append('Guide name and designation inserted in certificate')

assert not any('Student 3' in text(p)for p in root.findall('.//w:p',NS))
assert len(root.findall('.//m:oMath',NS))==53
parts['word/document.xml']=E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
core=E.fromstring(parts['docProps/core.xml'])
for node in core.xpath("//*[local-name()='creator' or local-name()='lastModifiedBy']"):node.text=''
parts['docProps/core.xml']=E.tostring(core,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(OUT,'w',ZIP_DEFLATED) as z:
    for info,data in records:z.writestr(info,parts[info.filename])

# Confirm that the technical body from ABSTRACT onward is byte-for-byte identical
# before Word refreshes its cached page fields.
def tail(tree):
    nodes=list(tree.find('w:body',NS));start=next(i for i,p in enumerate(nodes)if p.tag==q('w:p') and text(p)=='ABSTRACT')
    return [E.tostring(n)for n in nodes[start:]]
source_root=E.fromstring(dict((i.filename,b)for i,b in records)['word/document.xml'])
assert tail(source_root)==tail(root)
audit={'source':str(SOURCE),'output':str(OUT),'students':STUDENTS,'guide':GUIDE,'changes':changes,
       'signatures_and_signing_date_left_blank':True,'technical_body_identical_before_word_refresh':True,
       'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'native_math_objects':53}
(WORK/'completion_edits.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps(audit,indent=2,ensure_ascii=False))
