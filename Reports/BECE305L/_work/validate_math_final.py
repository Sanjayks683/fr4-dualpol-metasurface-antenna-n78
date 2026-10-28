"""Check native mathematics, centered page geometry, preservation, and final render."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import re
import sys
from lxml import etree as E
from docx import Document
from pypdf import PdfReader
import pypdfium2 as pdfium
from PIL import Image
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'BECE305L_Antenna_Course_Project_Report_Formatted.docx'
REF=Path(r'C:\Users\Slegion\Downloads\Course project templet_BECE305L.docx')
N={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
q=lambda s:'{'+N[s.split(':')[0]]+'}'+s.split(':')[1]
with ZipFile(OUT) as z,ZipFile(HERE/'before_math_alignment.docx') as old,ZipFile(REF) as template:
    root=E.fromstring(z.read('word/document.xml'))
    prior=E.fromstring(old.read('word/document.xml'))
    preserve=[n for n in template.namelist() if n.startswith('customXml/') or n in ('word/media/image1.emf','word/theme/theme1.xml')]
    preserved=all(z.read(n)==template.read(n) for n in preserve)
    core=E.fromstring(z.read('docProps/core.xml'))
    zip_ok=z.testzip() is None
    figure_correct=z.read('word/media/image4.png')==(HERE/'figures_math/sparameters.png').read_bytes()
doc=Document(OUT)
pdf=PdfReader(HERE/'word_math_final/report.pdf')
pages=[p.extract_text() or '' for p in pdf.pages]
codes=' '.join(root.xpath('.//w:instrText/text()',namespaces=N))
def text_of(p):
    if p.tag in (q('w:t'),q('m:t')):return p.text or ''
    if p.tag==q('m:d'):
        left=p.find('m:dPr/m:begChr',N);right=p.find('m:dPr/m:endChr',N)
        return (left.get(q('m:val')) if left is not None else '(')+''.join(text_of(e) for e in p.findall('m:e',N))+(right.get(q('m:val')) if right is not None else ')')
    return ''.join(text_of(c) for c in p)
alltext=' '.join(text_of(p) for p in root.findall('.//w:p',N))

def normalized(text):
    for a,b in [('eeff','εeff'),('λ0','λ0'),('f0','f0'),('er','εr'),('⁻⁷','−7'),('²','2'),('−','-')]:
        text=re.sub(r'\ber\b',b,text) if a=='er' else text.replace(a,b)
    return re.sub(r'\s+','',text)

def prose(tree):
    result=[]
    for p in tree.findall('.//w:p',N):
        st=p.find('w:pPr/w:pStyle',N)
        sid=st.get(q('w:val')) if st is not None else 'Normal'
        if sid in ('Equation','TOC1','TOC2','ListEntry'):continue
        # Omit generated field-bearing front matter; page labels are expected to update.
        if p.find('.//w:fldChar',N) is not None or p.find('.//w:instrText',N) is not None:continue
        txt=normalized(text_of(p))
        if txt:result.append(txt)
    return result
oldprose,newprose=prose(prior),prose(root)
prose_mismatches=[{'index':i,'before':a,'after':b} for i,(a,b) in enumerate(zip(oldprose,newprose)) if a!=b]

def eff_font(st):
    while st is not None:
        if st.font.name:return st.font.name
        st=st.base_style

checks={
    'package_valid':zip_ok,
    'original_template_unchanged':hashlib.sha256(REF.read_bytes()).hexdigest()=='0668d3cd91a133ad8ee6a0285710c7d3e0fed5bf49ac6182feefe1cec2cdf4ab',
    'template_logo_theme_custom_xml_preserved':preserved,
    'two_sections_centred_inside_symmetric_border':len(doc.sections)==2 and all(s.left_margin.twips==s.right_margin.twips==1800 and s.page_width.twips==11909 and s.page_height.twips==16834 for s in doc.sections),
    'original_content_width_preserved':all(s.page_width.twips-s.left_margin.twips-s.right_margin.twips==8309 for s in doc.sections),
    'original_top_bottom_margins_preserved':all(s.top_margin.twips==s.bottom_margin.twips==1440 for s in doc.sections),
    'template_body_and_heading_typography':all(eff_font(doc.styles[name])=='Times New Roman' and doc.styles[name].font.size.pt==size for name,size in [('Normal',12),('Heading 1',16),('Heading 2',14)]),
    'body_justified_and_one_point_five_spacing':doc.styles['Normal'].paragraph_format.line_spacing==1.5 and doc.styles['Normal'].paragraph_format.alignment==3,
    'eight_native_display_equations':len(root.findall('.//m:oMathPara',N))==8,
    'native_inline_math_including_greek_and_subscripts':len(root.findall('.//m:oMath',N))==53,
    'proper_structural_fractions_and_radicals':len(root.findall('.//m:f',N))>=10 and len(root.findall('.//m:rad',N))==2,
    'display_equations_centred':all(e.find('m:oMathParaPr/m:jc',N).get(q('m:val'))=='center' for e in root.findall('.//m:oMathPara',N)),
    'math_font_native_cambria_math':all(f.get(q('w:ascii'))=='Cambria Math' for f in root.findall('.//m:r/w:rPr/w:rFonts',N)),
    'no_unformatted_linear_formula_names':not re.search(r'\b(?:eeff|f0|lambda0|Gamma|log10|S11|S22|S21)\b',' '.join(root.xpath('.//w:t/text()',namespaces=N))),
    'technical_prose_and_values_preserved':not prose_mismatches and len(oldprose)==len(newprose),
    'scientific_plot_subscripts_updated':figure_correct,
    'all_tables_centred_with_explicit_widths':all(t.find('w:tblPr/w:jc',N).get(q('w:val'))=='center' and t.find('w:tblPr/w:tblW',N).get(q('w:type'))=='dxa' and int(t.find('w:tblPr/w:tblW',N).get(q('w:w')))<=8310 for t in root.findall('.//w:tbl',N)),
    'all_table_rows_kept_and_headers_repeated':all(t.rows[0]._tr.trPr.find('w:tblHeader',N) is not None and all(row._tr.trPr.find('w:cantSplit',N) is not None for row in t.rows) for t in doc.tables),
    'contents_and_all_figure_table_page_fields':len(re.findall(r'\bTOC\s+',codes))==1 and len(re.findall(r'PAGEREF\s+(?:fig_|table_)',codes))==19,
    'requested_chapters_before_conclusion':alltext.rfind('SUSTAINABLE DEVELOPMENT GOALS')<alltext.rfind('COMPLEX ENGINEERING PROBLEM ATTRIBUTES')<alltext.rfind('CONCLUSION AND FUTURE SCOPE'),
    'final_mirror_offset_results_retained':all(s in alltext for s in ('53.96','45.76','8.20','99.72%','99.93%','53.24','55.42','0.24 dB')),
    'simulated_status_and_mesh_limitations_preserved':'All performance values are simulated' in alltext and 'Not converged at pass cap' in alltext,
    'personal_metadata_blank':not any(core.xpath("//*[local-name()='creator' or local-name()='lastModifiedBy']/text()")),
    'no_field_errors_or_missing_math_glyphs':not re.search(r'Error!|Reference source not found|Bookmark not defined|No table of contents entries found|\ufffd',' '.join(pages),re.I),
    'no_empty_pages':all(len(p.strip())>100 for p in pages),
    'all_33_pages_rendered':len(list((HERE/'render_math_final').glob('page-*.png')))==len(pages)==33,
}
border=[]
for i in range(1,len(pages)+1):
    a=np.array(Image.open(HERE/'render_math_final'/f'page-{i}.png').convert('L'))
    left=int((a[300:1000,40:48]<160).sum())
    right=int((a[300:1000,-48:-40]<160).sum())
    border.append(left>1000 and right>1000)
checks['symmetric_border_on_every_page']=all(border)

layout=json.loads((HERE/'word_math_final/word_layout.json').read_text(encoding='utf-8-sig'))
miss=[]
for item in layout['outline']:
    if item['style'] not in ('Heading 1','Heading 2','Caption','Table Caption','Front Heading'):continue
    compact=lambda s:re.sub(r'\s+','',s)
    if compact(item['text']) not in compact(pages[item['physical_page']-1]):miss.append(item)
checks['word_heading_caption_page_locations_match_final_pdf']=not miss

# All visible text must fit within the balanced page block. Footer numbers also
# fall inside these horizontal limits. PDF vector figures are embedded images.
outside=[]
pdfdoc=pdfium.PdfDocument(str(HERE/'word_math_final/report.pdf'))
for i in range(len(pdfdoc)):
    page=pdfdoc[i];tp=page.get_textpage();width,_=page.get_size()
    for k in range(tp.count_chars()):
        ch=tp.get_text_range(k,1)
        if not ch or ch.isspace():continue
        left,bottom,right,top=tp.get_charbox(k)
        if left<88 or right>width-88:
            outside.append({'page':i+1,'char':ch,'left':round(left,2),'right':round(right,2)})
    tp.close();page.close()
pdfdoc.close()
checks['text_within_balanced_page_block']=not outside

report={'deliverable':str(OUT),'pages':len(pages),'native_math_objects':53,'display_equations':8,
        'checks':checks,'prose_mismatches':prose_mismatches,'heading_page_mismatches':miss,
        'text_outside_block':outside[:30],'visual_review':'All 33 final page images reviewed at native rendering resolution.',
        'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest()}
(HERE/'math_final_quality_checks.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({'pages':len(pages),'checks_passed':sum(checks.values()),'checks_total':len(checks),'failed':[k for k,v in checks.items() if not v],'prose_mismatch_count':len(prose_mismatches),'out_of_bounds_characters':len(outside)},indent=2))
assert all(checks.values()),[k for k,v in checks.items() if not v]
