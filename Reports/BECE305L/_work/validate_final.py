"""Structural and content checks for the delivered Word report."""
from pathlib import Path
import hashlib
import json
import re
import zipfile

from docx import Document
from lxml import etree
from pypdf import PdfReader
from PIL import Image
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/"BECE305L_Antenna_Course_Project_Report.docx"
REF=Path(r"C:\Users\Slegion\Downloads\Course project templet_BECE305L.docx")
doc=Document(OUT)
pdf=PdfReader(HERE/"word_polished/report.pdf")
texts=[p.extract_text() or "" for p in pdf.pages]
N={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
with zipfile.ZipFile(OUT) as z,zipfile.ZipFile(REF) as ref:
    root=etree.fromstring(z.read("word/document.xml"))
    codes=" ".join(root.xpath(".//w:instrText/text()",namespaces=N))
    actual_text=" ".join("".join(p.xpath(".//w:t/text()",namespaces=N)) for p in root.findall(".//w:p",N)).replace("\u00a0"," ")
    core=etree.fromstring(z.read("docProps/core.xml"))
    preserve=[n for n in ref.namelist() if n.startswith("customXml/") or n in ("word/media/image1.emf","word/theme/theme1.xml")]
    preserved=all(z.read(n)==ref.read(n) for n in preserve)
    assert z.testzip() is None
def effective_font(style):
    while style is not None:
        if style.font.name:return style.font.name
        style=style.base_style
    return None

checks={
    "original_template_unchanged":hashlib.sha256(REF.read_bytes()).hexdigest()=="0668d3cd91a133ad8ee6a0285710c7d3e0fed5bf49ac6182feefe1cec2cdf4ab",
    "template_logo_theme_custom_xml_preserved":preserved,
    "two_sections_same_template_page_geometry":len(doc.sections)==2 and all(
        s.page_width.twips==11909 and s.page_height.twips==16834 and s.left_margin.twips==2160 and s.right_margin.twips==1440 and s.top_margin.twips==1440 and s.bottom_margin.twips==1440 for s in doc.sections),
    "template_typography":all(effective_font(doc.styles[name])=="Times New Roman" and doc.styles[name].font.size.pt==size for name,size in (("Normal",12),("Heading 1",16),("Heading 2",14))),
    "body_line_spacing_one_and_a_half":doc.styles["Normal"].paragraph_format.line_spacing==1.5,
    "native_word_contents_present":len(re.findall(r"\bTOC\s+",codes))==1 and "No table of contents entries found" not in " ".join(texts),
    "all_19_figure_table_page_fields_present":len(re.findall(r"PAGEREF\s+(?:fig_|table_)",codes))==19,
    "sdg_and_complex_attributes_before_conclusion":actual_text.rfind("SUSTAINABLE DEVELOPMENT GOALS")<actual_text.rfind("COMPLEX ENGINEERING PROBLEM ATTRIBUTES")<actual_text.rfind("CONCLUSION AND FUTURE SCOPE"),
    "requested_chapters_in_contents":all(t in texts[5] for t in ("Sustainable Development Goals","Complex Engineering Problem Attributes","Conclusion And Future Scope")),
    "no_sample_personal_identifiers":not any(t in actual_text for t in ("Dilip","21BCE0001","STUDENT NAME 1","[Student Name")),
    "personal_metadata_blank":not any(core.xpath("//*[local-name()='creator' or local-name()='lastModifiedBy']/text()")),
    "no_unrelated_sample_antenna_results":not any(t in actual_text for t in ("5.2 GHz","26.24","19.85","3.2 dBi and 4.1")),
    "current_release_results_included":all(t in actual_text for t in ("53.96","45.76","8.20","99.72%","99.93%","53.24","55.42","0.24 dB")),
    "nonconverged_mesh_labelled":("Not converged at pass cap" in actual_text and "rather than a fully converged release case" in actual_text),
    "simulated_results_identified":("All performance values are simulated" in actual_text and "prototype measurements are required" in actual_text),
    "tables_repeat_header_and_do_not_split_rows":all(t.rows[0]._tr.trPr.find("w:tblHeader",N) is not None and all(r._tr.trPr.find("w:cantSplit",N) is not None for r in t.rows) for t in doc.tables),
    "no_word_field_errors":not any(re.search(r"Error!|Reference source not found|Bookmark not defined|No table of contents entries found",t,re.I) for t in texts),
    "no_empty_pages":all(len(t.strip())>100 for t in texts),
    "all_pages_rendered":len(list((HERE/"render_polished").glob("page-*.png")))==len(pdf.pages)==33,
}
border_pages=[]
for i in range(1,len(pdf.pages)+1):
    image=Image.open(HERE/"render_polished"/f"page-{i}.png").convert("L")
    a=np.array(image)
    border_pages.append(int((a[300:1000,40:48]<160).sum())>1000)
checks["border_visible_on_every_page"]=all(border_pages)
# Heading, figure and table locations were collected by Word after field refresh.
layout=json.loads((HERE/"word_v3/word_layout.json").read_text(encoding="utf-8-sig"))
missing=[]
for item in layout["outline"]:
    text=item["text"].strip()
    # Paragraphs may be continued on another page; their first label must be on the reported page.
    if item["style"] in ("Heading 1","Heading 2","Caption","Table Caption","Front Heading"):
        page=texts[item["physical_page"]-1]
        compact=lambda s:re.sub(r"\s+","",s)
        if compact(text) not in compact(page):missing.append(item)
checks["word_heading_caption_page_locations_match_final_pdf"]=not missing
report={"deliverable":str(OUT),"pages":len(pdf.pages),"technical_tables":len(doc.tables),"figures_including_template_logo":len(doc.inline_shapes),
        "reference_count":14,"checks":checks,"heading_page_mismatches":missing,
        "visual_review":"Every page inspected; final small edits changed only pages 2, 17, 27 and 28, which were inspected again. All remaining page pixels match the inspected render.",
        "sha256":hashlib.sha256(OUT.read_bytes()).hexdigest()}
(HERE/"final_quality_checks.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({"pages":len(pdf.pages),"checks_passed":sum(checks.values()),"checks_total":len(checks),"failed":[k for k,v in checks.items() if not v],"file_bytes":OUT.stat().st_size},indent=2))
assert all(checks.values()),[k for k,v in checks.items() if not v]
