"""Restore untouched template parts and remove personal metadata after Word's save."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import zipfile
import sys
from lxml import etree

HERE=Path(__file__).resolve().parent
REF=Path(r"C:\Users\Slegion\Downloads\Course project templet_BECE305L.docx")
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/"BECE305L_Antenna_Course_Project_Report.docx"
with zipfile.ZipFile(REF) as z:
    preserved={n:z.read(n) for n in z.namelist() if n.startswith("customXml/") or n in ("word/media/image1.emf","word/theme/theme1.xml")}
with zipfile.ZipFile(OUT) as z:
    records=[(i,z.read(i.filename)) for i in z.infolist()]
body_hash=hashlib.sha256(dict((i.filename,b) for i,b in records)["word/document.xml"]).hexdigest()
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as z:
    for info,data in records:
        if info.filename in preserved:data=preserved[info.filename]
        elif info.filename=="docProps/core.xml":
            root=etree.fromstring(data)
            for key in ("{http://purl.org/dc/elements/1.1/}creator","{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}lastModifiedBy"):
                el=root.find(key)
                if el is not None:el.text=""
            for key in ("{http://purl.org/dc/terms/}created","{http://purl.org/dc/terms/}modified"):
                el=root.find(key)
                if el is not None:el.text="2026-10-20T00:00:00Z"
            data=etree.tostring(root,xml_declaration=True,encoding="UTF-8",standalone=True)
        z.writestr(info,data)
with zipfile.ZipFile(OUT) as z:
    assert hashlib.sha256(z.read("word/document.xml")).hexdigest()==body_hash
    checks={n:z.read(n)==b for n,b in preserved.items()}
    assert all(checks.values())
(HERE/"package_preservation.json").write_text(json.dumps(checks,indent=2))
assert hashlib.sha256(REF.read_bytes()).hexdigest()=="0668d3cd91a133ad8ee6a0285710c7d3e0fed5bf49ac6182feefe1cec2cdf4ab"
print("Preserved template parts and cleared personal metadata; body and cached fields unchanged.")
