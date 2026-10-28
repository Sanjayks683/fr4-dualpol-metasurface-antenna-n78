"""Map each picture in the report DOCX to its figure caption and to the montage file it came from."""
import hashlib
import re
import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
SRC = Path(r"C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\BECE305L_Antenna_Course_Project_Report_Ansys_Images.docx")
FIG = Path(r"C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\_work\ansys_images_20261027")
z = zipfile.ZipFile(SRC)
rels = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="(media/[^"]+)"', z.read("word/_rels/document.xml.rels").decode()))
doc = z.read("word/document.xml").decode("utf-8")
known = {}
for p in list(FIG.rglob("*.png")):
    known.setdefault(hashlib.sha256(p.read_bytes()).hexdigest(), []).append(str(p.relative_to(FIG)))
for m in re.finditer(r'r:embed="(rId\d+)"', doc):
    rid = m.group(1)
    after = re.sub(r"<[^>]+>", "", doc[m.end():m.end() + 6000])
    cap = re.search(r"(Figure \d\.\d[^.]{0,60})", after)
    data = z.read("word/" + rels[rid])
    print(rid, rels[rid], len(data), "->", cap.group(1) if cap else "?", "| source:",
          known.get(hashlib.sha256(data).hexdigest(), "-"))
