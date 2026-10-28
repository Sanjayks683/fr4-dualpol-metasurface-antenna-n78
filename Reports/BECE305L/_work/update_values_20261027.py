"""Update verified numeric values only; preserve all other DOCX bytes/parts."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import os
import shutil
from lxml import etree as E

HERE = Path(__file__).resolve().parent
WORK = HERE / "values_20261027"
WORK.mkdir(exist_ok=True)
REPORT = HERE.parent / "BECE305L_Antenna_Course_Project_Report_Completed.docx"
BACKUP = WORK / "before_values.docx"
if BACKUP.exists():
    assert REPORT.read_bytes() == BACKUP.read_bytes(), "Original changed after backup; re-inspect before editing."
else:
    shutil.copy2(REPORT, BACKUP)

replacements = [
    ("length 34.5 mm; ", "length 35.5 mm; "),
    (" = 10.5 to 45 mm, ", " = 10.5 to 46 mm, "),
    ("extend 10 mm beyond their board edges", "extend 11 mm beyond their board edges"),
    ("rod, 34.5 mm long", "rod, 35.5 mm long"),
    ("produced isolation above 35 dB, with a measured 12% impedance bandwidth from 3.24 to 3.66 GHz",
     "produced isolation above 30 dB, with a measured 9.9% impedance bandwidth from 3.35 to 3.70 GHz"),
    ("3.24–3.66 GHz; 12%", "3.35–3.70 GHz; 9.9%"),
    (">Over 35 dB</w:t>", ">Over 30 dB</w:t>"),
]
with ZipFile(BACKUP) as original:
    prior = original.read("word/document.xml")
    updated = prior
    edits = []
    for old, new in replacements:
        a, b = old.encode("utf-8"), new.encode("utf-8")
        assert updated.count(a) == 1, (old, updated.count(a))
        updated = updated.replace(a, b, 1)
        edits.append({"before": old, "after": new})
    # Substitutions occur inside existing text nodes; no structure/style is rewritten.
    N = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main", "m": "http://schemas.openxmlformats.org/officeDocument/2006/math"}
    a, b = E.fromstring(prior), E.fromstring(updated)
    at, bt = a.findall(".//w:t", N), b.findall(".//w:t", N)
    assert len(at) == len(bt)
    numeric_only = []
    import re
    for x, y in zip(at, bt):
        if x.text != y.text:
            assert re.sub(r"[0-9.]", "", x.text or "") == re.sub(r"[0-9.]", "", y.text or ""), (x.text, y.text)
            numeric_only.append({"before": x.text, "after": y.text})
    for x, y in zip(at, bt):
        x.text = y.text = "__TEXT__"
    assert E.tostring(a) == E.tostring(b), "A non-text property was changed."
    temp = WORK / "updated.docx"
    with ZipFile(temp, "w") as output:
        output.comment = original.comment
        for entry in original.infolist():
            output.writestr(entry, updated if entry.filename == "word/document.xml" else original.read(entry.filename))

with ZipFile(BACKUP) as a, ZipFile(temp) as b:
    assert a.namelist() == b.namelist()
    assert b.testzip() is None
    changed_parts = [n for n in a.namelist() if a.read(n) != b.read(n)]
    assert changed_parts == ["word/document.xml"], changed_parts

if "--stage-only" not in __import__("sys").argv:
    os.replace(temp, REPORT)
record = {"report": str(REPORT), "backup": str(BACKUP), "changed_package_parts": changed_parts,
          "numeric_text_nodes_changed": numeric_only, "replacement_groups": edits,
          "all_nontext_XML_properties_unchanged": True, "all_other_package_parts_byte_identical": True,
          "sha256_before": hashlib.sha256(BACKUP.read_bytes()).hexdigest(),
          "sha256_after": hashlib.sha256((temp if temp.exists() else REPORT).read_bytes()).hexdigest()}
(WORK / "edits.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps({"changed_text_nodes": len(numeric_only), "changed_parts": changed_parts, "all_formatting_preserved": True}))
