"""Validate the completed two-student report and retain a local QA record."""
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from pypdf import PdfReader
from PIL import Image,ImageChops
import numpy as np
import hashlib
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent
WORK=HERE/'two_students_20261024'
OUT=HERE.parent/'BECE305L_Antenna_Course_Project_Report_Completed.docx'
SOURCE=WORK/'user_edited_before_completion.docx'
N={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
q=lambda s:'{'+N[s.split(':')[0]]+'}'+s.split(':')[1]
with ZipFile(OUT)as z,ZipFile(SOURCE)as s:
    root=E.fromstring(z.read('word/document.xml'))
    prior=E.fromstring(s.read('word/document.xml'))
    core=E.fromstring(z.read('docProps/core.xml'))
    image_parts=[i for i in s.namelist()if i.startswith('word/media/')]
    images_equal=all(z.read(i)==s.read(i)for i in image_parts)
    zip_ok=z.testzip()is None

def txt(p):return ''.join(p.xpath('.//w:t/text()|.//m:t/text()',namespaces=N))
def after_abstract(tree):
    body=list(tree.find('w:body',N))
    start=next(i for i,p in enumerate(body)if p.tag==q('w:p')and txt(p)=='ABSTRACT')
    return re.sub(r'\s+',' ',''.join(txt(n)for n in body[start:])).strip()

alltext=' '.join(txt(p)for p in root.findall('.//w:p',N))
pdf=PdfReader(WORK/'word_final/report.pdf')
pages=[p.extract_text()or''for p in pdf.pages]
codes=' '.join(root.xpath('.//w:instrText/text()',namespaces=N))
students=[('K S SANJAY SRI RAMNATH','24BEC0209'),('SIDHANT MENON','24BEC0252')]
front_nodes=list(root.find('w:body',N))
front_end=next(i for i,p in enumerate(front_nodes)if p.tag==q('w:p')and txt(p)=='ABSTRACT')
front=' '.join(txt(p)for p in front_nodes[:front_end])
blank_paras=[txt(p)for p in root.findall('.//w:p',N)if '_'in txt(p)]
checks={
    'valid_docx_package':zip_ok,
    'both_student_names_and_ids_in_all_three_sections':all(front.count(name)==3 and front.count(reg)==3 for name,reg in students),
    'guide_name_completed_in_cover_declaration_certificate':len(re.findall('DILIP KUMAR CHOUDHARY',front,re.I))==3,
    'no_third_student_or_unfilled_name_registration_fields':not re.search(r'Student\s*3|Name:\s*_{2,}|Reg\.?\s*No\.?\s*:\s*_{2,}',front),
    'only_signatures_and_signing_date_left_blank':len(blank_paras)==4 and all(('Signature'in p or 'Date:'in p)for p in blank_paras),
    'all_user_technical_text_and_results_preserved':after_abstract(prior)==after_abstract(root),
    'all_images_preserved_from_user_edited_file':images_equal,
    'all_53_native_math_objects_preserved':len(root.findall('.//m:oMath',N))==len(prior.findall('.//m:oMath',N))==53,
    'all_8_native_display_equations_preserved':len(root.findall('.//m:oMathPara',N))==8,
    'centred_page_block_and_border_geometry_preserved':all(p.find('w:pgMar',N).get(q('w:left'))==p.find('w:pgMar',N).get(q('w:right'))=='1800' and p.find('w:pgBorders',N)is not None for p in root.findall('.//w:sectPr',N)),
    'cover_names_centred_without_space_padding':all(p.find('w:pPr/w:jc',N).get(q('w:val'))=='center' and not re.search(r' {3,}',txt(p))for p in front_nodes[:14]if any(name in txt(p)for name,_ in students)),
    'no_author_metadata_added':not core.xpath("//*[local-name()='creator' or local-name()='lastModifiedBy']/text()"),
    'contents_and_all_19_figure_table_page_fields_preserved':len(re.findall(r'\bTOC\s+',codes))==1 and len(re.findall(r'PAGEREF\s+(?:fig_|table_)',codes))==19,
    'no_word_field_errors':not re.search(r'Error!|Bookmark not defined|Reference source not found|No table of contents entries found',' '.join(pages)),
    'no_blank_pages':all(len(t.strip())>100 for t in pages),
    'all_33_pages_rendered':len(list((WORK/'render_final').glob('page-*.png')))==len(pages)==33,
}
# Both original declaration lines and the faculty signature line stay unfilled.
checks['two_student_and_one_faculty_signature_lines']=sum('Signature'in p for p in blank_paras)==3
border=[]
for i in range(1,len(pages)+1):
    a=np.array(Image.open(WORK/'render_final'/f'page-{i}.png').convert('L'))
    border.append(int((a[300:1000,40:48]<160).sum())>1000 and int((a[300:1000,-48:-40]<160).sum())>1000)
checks['border_visible_on_all_pages']=all(border)
layout=json.loads((WORK/'word_final/word_layout.json').read_text(encoding='utf-8-sig'))
compact=lambda s:re.sub(r'\s+','',s)
missing=[item for item in layout['outline']if item['style']in('Heading 1','Heading 2','Caption','Table Caption','Front Heading')and compact(item['text'])not in compact(pages[item['physical_page']-1])]
checks['updated_heading_caption_page_numbers_correct']=not missing
report={'deliverable':str(OUT),'pages':len(pages),'checks':checks,'remaining_blanks':blank_paras,'heading_page_mismatches':missing,
        'visual_review':'All final page PNGs inspected; student and guide identity blocks checked at native render resolution.',
        'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest()}
(WORK/'final_checks.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({'pages':len(pages),'passed':sum(checks.values()),'total':len(checks),'failed':[k for k,v in checks.items()if not v]},indent=2))
assert all(checks.values()),[k for k,v in checks.items()if not v]
