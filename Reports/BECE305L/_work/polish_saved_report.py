"""Targeted final visual fixes without rebuilding Word's cached contents fields."""
from pathlib import Path
import zipfile
from lxml import etree

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/"BECE305L_Antenna_Course_Project_Report.docx"
N={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main",
   "wp":"http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
   "a":"http://schemas.openxmlformats.org/drawingml/2006/main",
   "r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
with zipfile.ZipFile(OUT) as z:
    entries=[(info,z.read(info.filename)) for info in z.infolist()]
parts={i.filename:b for i,b in entries}
root=etree.fromstring(parts["word/document.xml"])
fixes=0
for para in root.findall(".//w:p",N):
    txt="".join(para.xpath(".//w:t/text()",namespaces=N))
    if txt.startswith("Place: Vellore"):
        pp=para.find("w:pPr",N)
        if pp is None:pp=etree.Element("{"+N["w"]+"}pPr");para.insert(0,pp)
        align=pp.find("w:jc",N)
        if align is None:align=etree.SubElement(pp,"{"+N["w"]+"}jc")
        align.set("{"+N["w"]+"}val","left");fixes+=1
for para in root.findall(".//w:p",N):
    nodes=para.findall(".//w:t",N)
    joined="".join(t.text or "" for t in nodes)
    start=joined.find("5 × 10⁻⁷")
    if start>=0:
        offset=0
        for text in nodes:
            chars=list(text.text or "")
            for k in range(len(chars)):
                if offset+k in (start+1,start+3):chars[k]="\u00a0"
            offset+=len(chars);text.text="".join(chars)
        fixes+=1
assert fixes==2,fixes
workflow=next(e for e in root.findall(".//wp:inline",N) if e.find("wp:docPr",N).get("descr")=="Design and validation sequence used for the project")
rid=workflow.find(".//a:blip",N).get("{"+N["r"]+"}embed")
rels=etree.fromstring(parts["word/_rels/document.xml.rels"])
target=next(e.get("Target") for e in rels if e.get("Id")==rid)
parts["word/"+target]=(HERE/"figures/workflow.png").read_bytes()
parts["word/document.xml"]=etree.tostring(root,xml_declaration=True,encoding="UTF-8",standalone=True)
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as z:
    for info,_ in entries:z.writestr(info,parts[info.filename])
print("Polished declaration alignment, scientific number wrapping and workflow connector.")
