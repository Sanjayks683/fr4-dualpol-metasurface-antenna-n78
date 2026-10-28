"""Build BECE305L_..._Final.docx from the Ansys-images version with the 27 Oct review fixes:
  1. references renumbered in order of first citation (Le Thi -> [7], Guo -> [9]); Table 2.1 rows and the list follow;
  2. Fig. 4.3 / 4.6 legends no longer hide data; 3. Fig. 4.4 uses one radial scale (images re-exported from HFSS);
  5. 12 pt space between a table and the body paragraph after it;
  7. hyphenation / title case in the title, headings, TC fields and the cached TOC;
  8. (28 Oct) Zhang et al. 2026, the closest published design, cited as [10] in Section 2.4 and Table 2.1;
  9. (28 Oct) Section 3.7: labelled layer-by-layer views exported from HFSS (layers/), Figures 3.3-3.11, Tables 3.3-3.11.
Item 6 (Table 3.2 continued) and the page-number refresh need Word's layout and are done in finish_in_word.py.
Every replacement asserts its expected count, so a changed source fails loudly instead of being half-edited."""
import io
import json
import re
import zipfile
from copy import deepcopy
from pathlib import Path

from lxml import etree
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
REP = HERE.parents[1]
SRC = REP / "BECE305L_Antenna_Course_Project_Report_Ansys_Images.docx"
DST = HERE / "stage1.docx"
ANSYS = HERE / "ansys"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def q(tag):
    return "{%s}%s" % (W, tag)


def replace_in_runs(nodes, old, new):
    """Replace every occurrence of old in the concatenated text of nodes, even when it spans several runs."""
    n = 0
    while True:
        texts = [t.text or "" for t in nodes]
        full = "".join(texts)
        i = full.find(old)
        if i < 0:
            return n
        j = i + len(old)
        pos = 0
        first = True
        for node, text in zip(nodes, texts):
            a, b = pos, pos + len(text)
            pos = b
            if b <= i or a >= j:
                continue
            keep_head = text[:max(0, i - a)]
            keep_tail = text[max(0, j - a):] if j < b else ""
            node.text = keep_head + (new if first else "") + keep_tail
            node.set(XML_SPACE, "preserve")
            first = False
        n += 1


def para_text(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def edit(paras, old, new, expected, kind="t", where=None):
    total = 0
    for p in paras:
        if where and not where(p):
            continue
        total += replace_in_runs(list(p.iter(q(kind))), old, new)
    assert total == expected, "%r: %d replacements, expected %d" % (old, total, expected)
    return total


z = zipfile.ZipFile(SRC)
root = etree.fromstring(z.read("word/document.xml"))
body = root.find("w:body", NS)
paras = list(root.iter(q("p")))
log = []

# ---- 7. hyphenation and title case (visible text, TC field codes, cached TOC entries) ----
for old, new, nt, ni in [
    ("Single Ended Dual Polarized", "Single-Ended Dual-Polarized", 3, 0),
    ("2.4 Single Ended Metasurface", "2.4 Single-Ended Metasurface", 2, 1),
    ("and As Built Geometry", "and As-Built Geometry", 2, 1),
    ("Practical Trade Offs", "Practical Trade-Offs", 2, 1),
    ("List Of Figures", "List of Figures", 1, 1),
    ("List Of Tables", "List of Tables", 1, 1),
    ("Design And Analysis", "Design and Analysis", 1, 1),
    ("Results And Discussion", "Results and Discussion", 1, 1),
    ("Conclusion And Future Scope", "Conclusion and Future Scope", 1, 1),
]:
    edit(paras, old, new, nt, "t")
    edit(paras, old, new, ni, "instrText")
    log.append("text: %s -> %s (%d visible, %d field)" % (old, new, nt, ni))
assert not any("Single Ended" in para_text(p) for p in paras)

# ---- 1. citation order: first citations run [6] Chen, [9] Le Thi, [8] Wu, [7] Guo -> renumber 9->7, 7->9 ----
def cites(p):
    return re.findall(r"\[(\d+)\]", para_text(p))

body_cites = [c for p in paras if not p.xpath("ancestor::w:tbl", namespaces=NS)
              and (p.find("w:pPr/w:pStyle", NS) is None or p.find("w:pPr/w:pStyle", NS).get(q("val")) != "Reference")
              for c in cites(p)]
assert body_cites.count("7") == 1 and body_cites.count("9") == 1, body_cites
in_table = lambda p: bool(p.xpath("ancestor::w:tbl", namespaces=NS))
edit(paras, "[9]", "[7]", 1, where=lambda p: not in_table(p) and para_text(p).startswith("Le Thi et al."))
edit(paras, "[7]", "[9]", 1, where=lambda p: not in_table(p) and para_text(p).startswith("Guo et al. presented"))

# Table 2.1: renumber and put Le Thi [7] before Guo [9]
lit = next(t for t in body.findall("w:tbl", NS) if para_text(t.find("w:tr", NS)).startswith("Study"))
rows = lit.findall("w:tr", NS)
guo = next(r for r in rows if para_text(r).startswith("Guo et al. [7]"))
lethi = next(r for r in rows if para_text(r).startswith("Le Thi et al. [9]"))
assert rows.index(lethi) == rows.index(guo) + 1
replace_in_runs(list(guo.iter(q("t"))), "[7]", "[9]")
replace_in_runs(list(lethi.iter(q("t"))), "[9]", "[7]")
guo.addprevious(lethi)  # moves the Le Thi row above Guo

# Reference list: relabel and swap so the list reads [7] Le Thi, [8] Wu, [9] Guo
refs = [p for p in body.findall("w:p", NS)
        if p.find("w:pPr/w:pStyle", NS) is not None and p.find("w:pPr/w:pStyle", NS).get(q("val")) == "Reference"]
r7 = next(p for p in refs if para_text(p).startswith("[7] H. Guo"))
r9 = next(p for p in refs if para_text(p).startswith("[9] C. H. Le Thi"))
replace_in_runs(list(r7.iter(q("t"))), "[7]", "[9]")
replace_in_runs(list(r9.iter(q("t"))), "[9]", "[7]")
placeholder = etree.Element(q("p"))
r7.addprevious(placeholder)
r9.addprevious(r7)
placeholder.addprevious(r9)
body.remove(placeholder)
nums = [int(re.match(r"\[(\d+)\]", para_text(p)).group(1)) for p in body.findall("w:p", NS)
        if p.find("w:pPr/w:pStyle", NS) is not None and p.find("w:pPr/w:pStyle", NS).get(q("val")) == "Reference"]
assert nums == list(range(1, 15)), nums
first_seen = []
for p in paras:
    if p.find("w:pPr/w:pStyle", NS) is not None and p.find("w:pPr/w:pStyle", NS).get(q("val")) == "Reference":
        continue
    for c in re.findall(r"\[(\d+)\]", para_text(p)):
        if int(c) not in first_seen:
            first_seen.append(int(c))
assert first_seen == sorted(first_seen), first_seen
log.append("citations in first-use order: %s" % first_seen)

# ---- 8 (28 Oct). Zhang et al. 2026, the closest published design, becomes [10] in Section 2.4 and Table 2.1 ----
# Details checked against Crossref and the abstract (OpenAlex): vol. 25, no. 3, pp. 1169-1173; > 32 dB, XPD > 25 dB,
# 20.41% (3.30-4.05 GHz), 0.045 lambda0, no differential feeding. The abstract does not say whether results are measured.
is_ref = lambda p: p.find("w:pPr/w:pStyle", NS) is not None and p.find("w:pPr/w:pStyle", NS).get(q("val")) == "Reference"
for n in range(14, 9, -1):  # descending, so [10] -> [11] never meets the old [11]
    edit(paras, "[%d]" % n, "[%d]" % (n + 1), 1, where=lambda p: not is_ref(p))
    edit(refs, "[%d] " % n, "[%d] " % (n + 1), 1, where=lambda p: para_text(p).startswith("[%d] " % n))


def clone_para(src, text):
    """Copy of src with the same paragraph and run formatting and a single run holding text."""
    p = deepcopy(src)
    rpr = p.find("w:r/w:rPr", NS)
    for child in list(p):
        if etree.QName(child).localname != "pPr":
            p.remove(child)
    r = etree.SubElement(p, q("r"))
    if rpr is not None:
        r.append(deepcopy(rpr))
    t = etree.SubElement(r, q("t"))
    t.text = text
    t.set(XML_SPACE, "preserve")
    return p


guo_p = next(p for p in body.findall("w:p", NS) if para_text(p).startswith("Guo et al. presented"))
guo_p.addnext(clone_para(guo_p,
    "Zhang et al. reported the published design closest in architecture to the present antenna [10]. It combines a "
    "3 × 3 metasurface, a cross-shaped slot in the ground plane and orthogonal microstrip feed lines, without "
    "differential feeding. The antenna covers 3.30–4.05 GHz (20.41%) with isolation greater than 32 dB and "
    "cross-polarization discrimination above 25 dB at a profile of 0.045 λ0, while stubs on the feed lines add a "
    "filtering response. It is therefore the most direct benchmark for this project: the same single-ended feeding "
    "principle, with isolation in the low-30 dB range."))
edit(body.findall("w:p", NS),
     "The present antenna follows a related objective but uses a 3 × 3 metasurface and two slot-coupled single-ended feeds.",
     "The present antenna follows the same objective. Like the design of Zhang et al., it uses a 3 × 3 metasurface and "
     "two slot-coupled single-ended feeds, but each feed has its own offset slot instead of a shared cross-shaped slot.", 1)

guo_row = next(r for r in lit.findall("w:tr", NS) if para_text(r).startswith("Guo et al. [9]"))
zhang_row = deepcopy(guo_row)
for cell, text in zip(zhang_row.findall("w:tc", NS), ["Zhang et al. [10]", "Single-ended; cross slot; 3 × 3 metasurface",
                                                      "3.30–4.05 GHz; 20.4%", "Over 32 dB"]):
    cp = cell.find("w:p", NS)
    cell.replace(cp, clone_para(cp, text))
guo_row.addnext(zhang_row)

r9_now = next(p for p in body.findall("w:p", NS) if is_ref(p) and para_text(p).startswith("[9] "))
r9_now.addnext(clone_para(r9_now,
    "[10] X. Zhang, G. Cheng, L. Yang, Y. Li, X. Du, L. Li and Z. Huang, “A metasurface-based dual-polarized filtering "
    "antenna with high isolation and wide out-of-band suppression,” IEEE Antennas and Wireless Propagation Letters, "
    "vol. 25, no. 3, pp. 1169–1173, 2026. doi:10.1109/LAWP.2025.3650577."))

all_p = list(root.iter(q("p")))
nums = [int(re.match(r"\[(\d+)\]", para_text(p)).group(1)) for p in body.findall("w:p", NS) if is_ref(p)]
assert nums == list(range(1, 16)), nums
first_seen = []
for p in all_p:
    if is_ref(p):
        continue
    for c in re.findall(r"\[(\d+)\]", para_text(p)):
        if int(c) not in first_seen:
            first_seen.append(int(c))
assert first_seen == list(range(1, 16)), first_seen
log.append("Zhang 2026 added as [10]; later refs +1; citations in first-use order: %s" % first_seen)

# ---- 9 (28 Oct). Section 3.7: labelled layer-by-layer HFSS views of every model object, one table per figure ----
# Figures and table rows come from layers/ (build_figures.py: views exported from a copy of _sym_work/Sym_p9_final.aedt,
# labels placed from the model coordinates read back from HFSS, coverage of all 45 objects asserted there).
LAYERS = HERE / "layers"
FIGS = json.loads((LAYERS / "figures.json").read_text(encoding="utf-8"))
assert [f["key"] for f in FIGS] == ["assembly", "elevations", "layer1_feed", "layer1_ground", "layer2_patch",
                                    "layer3_ms", "spacer", "port1_transition", "domain"]
LEAD = {
    "assembly": "Figure 3.3 shows the complete model as exported from HFSS, with the air box hidden and the FR4 boards "
                "drawn semi-transparent so that every layer is visible. Table 3.3 lists the principal parts; the "
                "following figures take each layer in turn.",
    "elevations": "The two elevations in Figure 3.4 give the stack heights: the three 0.8 mm boards, the 4.0 mm and "
                  "4.5 mm air gaps, the coaxial cables under the feed board and the corner hardware.",
    "layer1_feed": "Layer 1 is the feed board. Its underside, Figure 3.5, carries both microstrip feeds, the two "
                   "semi-rigid coaxial cables on their via-stitched ground strips and the passive mirror cable. The "
                   "view looks down through the board, so x and y point the same way as in the other plan views.",
    "layer1_ground": "The top of the feed board is the ground plane, Figure 3.6. It contains only the two coupling "
                     "slots and the four clearance holes, and both slots are centred on the x = 0 symmetry plane.",
    "layer2_patch": "Layer 2, Figure 3.7, is the patch board. The patch is printed on its underside, so the "
                    "strongest fields lie in air rather than in FR4.",
    "layer3_ms": "Layer 3, Figure 3.8, is the metasurface board with the 3 × 3 cell array, also printed on the "
                 "underside.",
    "spacer": "The four corner stacks hold the boards at the specified gaps. Each stack is one nylon object in the "
              "model; Figure 3.9 shows one of them with the boards hidden.",
    "port1_transition": "Figure 3.10 is a close-up of the port-1 feed, where the coaxial centre conductor rises onto "
                        "the microstrip.",
    "domain": "Finally, Figure 3.11 shows the solution region: the air box with its radiation boundary and the two "
              "wave ports at the cable ends.",
}
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_ = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
paras_now = list(root.iter(q("p")))


def style_of(p):
    s = p.find("w:pPr/w:pStyle", NS)
    return s.get(q("val")) if s is not None else None


def find_p(style, start):
    return next(p for p in paras_now if style_of(p) == style and para_text(p).startswith(start))


h36 = find_p("Heading2", "3.6 Fabrication")
last36 = next(p for p in paras_now if para_text(p).startswith("Both air gaps are specified"))
cap_tpl = find_p("Caption", "Figure 3.1")
blk_tpl = cap_tpl.getprevious()
assert style_of(blk_tpl) == "FigureBlock"
tcap_tpl = find_p("TableCaption", "Table 3.2")
tbl_tpl = tcap_tpl.getnext()
assert etree.QName(tbl_tpl).localname == "tbl"
lof_tpl = find_p("ListEntry", "Figure 3.2")
lot_tpl = find_p("ListEntry", "Table 3.2")
toc_tpl = find_p("TOC2", "3.6 Fabrication")
bm_id = max(int(b.get(q("id"))) for b in root.iter(q("bookmarkStart"))) + 1
doc_pr = max(int(e.get("id")) for e in root.iter("{%s}docPr" % WP)) + 1


def retitle(p, old, new, kinds=("t", "instrText")):
    n = sum(replace_in_runs(list(p.iter(q(k))), old, new) for k in kinds)
    assert n >= 1, (old, para_text(p))
    return p


def rebookmark(p, name):
    global bm_id
    for b in p.iter(q("bookmarkStart")):
        b.set(q("id"), str(bm_id))
        b.set(q("name"), name)
    for b in p.iter(q("bookmarkEnd")):
        b.set(q("id"), str(bm_id))
    bm_id += 1
    return p


def list_entry(tpl, old_text, new_text, bookmark):
    e = retitle(deepcopy(tpl), old_text, new_text, ("t",))
    for it in e.iter(q("instrText")):
        if "PAGEREF" in (it.text or ""):
            it.text = " PAGEREF %s \\h " % bookmark
    return e


# Heading 3.7 with its TC field and a new hidden bookmark; contents entry after the one for 3.6
H37 = "3.7 Layer-by-Layer Component Identification"
h37 = rebookmark(retitle(deepcopy(h36), "3.6 Fabrication and Assembly Preparation", H37), "_Toc243729937")
toc37 = retitle(deepcopy(toc_tpl), "3.6 Fabrication and Assembly Preparation", H37, ("t",))
toc37.find("w:hyperlink", NS).set(q("anchor"), "_Toc243729937")
for it in toc37.iter(q("instrText")):
    if "PAGEREF" in (it.text or ""):
        it.text = " PAGEREF _Toc243729937 \\h "
toc_tpl.addnext(toc37)

new_body = [h37, clone_para(last36,
    "This section identifies every part of the released HFSS model layer by layer. The views were exported directly "
    "from the final HFSS project, and each carries letter labels that the table after it explains, with the HFSS object "
    "name, material and position. The model holds 45 objects (32 solids and 13 conductor sheets), two wave ports, one "
    "radiation boundary and four finite-conductivity boundaries; every object appears in at least one of Tables "
    "3.3–3.11. Labels are local to each figure, and coordinates are in millimetres from the centre of the ground plane.")]
media_layers, rels_add = {}, []
widths = [700, 2050, 2100, 1650, 1809]  # Label | Component | HFSS object | Material | Size and position (sum 8309)
hdr_tr = tbl_tpl.findall("w:tr", NS)[0]


def cell(src_tc, text, width, header):
    tc = deepcopy(src_tc)
    tc.find("w:tcPr/w:tcW", NS).set(q("w"), str(width))
    if not header:
        shd = tc.find("w:tcPr/w:shd", NS)
        shd.getparent().remove(shd)
    p = tc.find("w:p", NS)
    newp = clone_para(p, text)
    if not header:
        for tag in ("w:pPr/w:keepNext", "w:r/w:rPr"):
            e = newp.find(tag, NS)
            if e is not None:
                e.getparent().remove(e)
    tc.replace(p, newp)
    return tc


def make_table(rows):
    t = deepcopy(tbl_tpl)
    for tr in t.findall("w:tr", NS):
        t.remove(tr)
    grid = t.find("w:tblGrid", NS)
    for g in list(grid):
        grid.remove(g)
    for w in widths:
        etree.SubElement(grid, q("gridCol")).set(q("w"), str(w))
    src_tc = hdr_tr.find("w:tc", NS)
    for i, row in enumerate([["Label", "Component", "HFSS object", "Material", "Size and position"]] + rows):
        tr = deepcopy(hdr_tr)
        for tc in tr.findall("w:tc", NS):
            tr.remove(tc)
        if i:
            th = tr.find("w:trPr/w:tblHeader", NS)
            th.getparent().remove(th)
        for text, w in zip(row, widths):
            tr.append(cell(src_tc, text, w, i == 0))
        t.append(tr)
    return t


MAX_W, MAX_H = 5248656, 4140000  # EMU: text width (as Figure 3.1) and 11.5 cm
lof_at, lot_at = lof_tpl, lot_tpl
for k, f in enumerate(FIGS):
    fno, tno = "3.%d" % (k + 3), "3.%d" % (k + 3)
    img = Image.open(LAYERS / f["image"])
    cx = MAX_W
    cy = int(cx * img.height / img.width)
    if cy > MAX_H:
        cy, cx = MAX_H, int(MAX_H * img.width / img.height)
    rid = "rId%d" % (900 + k)
    target = "media/layer_%s.png" % f["key"]
    media_layers["word/" + target] = (LAYERS / f["image"]).read_bytes()
    rels_add.append('<Relationship Id="%s" Type="%s/image" Target="%s"/>' % (rid, REL, target))
    blk = deepcopy(blk_tpl)
    for e in blk.iter("{%s}extent" % WP):
        e.set("cx", str(cx)); e.set("cy", str(cy))
    for e in blk.iter("{%s}ext" % A_):
        e.set("cx", str(cx)); e.set("cy", str(cy))
    for e in blk.iter("{%s}docPr" % WP):
        e.set("id", str(doc_pr)); e.set("name", "Picture %d" % doc_pr); e.set("descr", f["caption"])
        doc_pr += 1
    for e in blk.iter("{%s}cNvPr" % PIC):
        e.set("name", "layer_%s.png" % f["key"])
    for e in blk.iter("{%s}blip" % A_):
        e.set("{%s}embed" % REL, rid)
    fig_bm, tab_bm = "fig_layer_%s" % f["key"], "table_layer_%s" % f["key"]
    cap = rebookmark(retitle(deepcopy(cap_tpl), para_text(cap_tpl), "Figure %s  %s" % (fno, f["caption"]), ("t",)), fig_bm)
    ttitle = "Components labelled in Figure %s" % fno
    tcap = rebookmark(retitle(deepcopy(tcap_tpl), para_text(tcap_tpl), "Table %s  %s" % (tno, ttitle), ("t",)), tab_bm)
    new_body += [clone_para(last36, LEAD[f["key"]]), blk, cap, tcap, make_table(f["rows"])]
    if f.get("note"):
        new_body.append(clone_para(last36, f["note"]))
    e = list_entry(lof_tpl, para_text(lof_tpl).rstrip("0123456789"), "Figure %s  %s" % (fno, f["caption"]), fig_bm)
    lof_at.addnext(e); lof_at = e
    e = list_entry(lot_tpl, para_text(lot_tpl).rstrip("0123456789"), "Table %s  %s" % (tno, ttitle), tab_bm)
    lot_at.addnext(e); lot_at = e
at = last36
for el in new_body:
    at.addnext(el)
    at = el
caps = [para_text(p) for p in root.iter(q("p")) if style_of(p) == "Caption" and para_text(p).startswith("Figure 3.")]
tcaps = [para_text(p) for p in root.iter(q("p")) if style_of(p) == "TableCaption" and para_text(p).startswith("Table 3.")]
assert [c.split()[1] for c in caps] == ["3.%d" % i for i in range(1, 12)], caps
assert [c.split()[1] for c in tcaps] == ["3.%d" % i for i in range(1, 12)], tcaps
log.append("Section 3.7: %d figures, %d tables, %d table rows" % (len(FIGS), len(FIGS), sum(len(f["rows"]) for f in FIGS)))

# ---- 5. 12 pt before a body paragraph that directly follows a table ----
spaced = []
for tbl in body.findall("w:tbl", NS):
    nxt = tbl.getnext()
    if nxt is None or etree.QName(nxt).localname != "p" or nxt.find("w:pPr/w:pStyle", NS) is not None:
        continue
    ppr = nxt.find("w:pPr", NS)
    if ppr is None:
        ppr = etree.SubElement(nxt, q("pPr"))
        nxt.remove(ppr)
        nxt.insert(0, ppr)
    sp = ppr.find("w:spacing", NS)
    if sp is None:
        sp = etree.SubElement(ppr, q("spacing"))
    sp.set(q("before"), "240")
    spaced.append(para_text(nxt)[:40])
log.append("12 pt before: %s" % spaced)

# ---- 2/3. re-exported HFSS charts, assembled exactly like the original montages ----
def load(name):
    return Image.open(ANSYS / name).convert("RGB")


def png(im):
    b = io.BytesIO()
    im.save(b, "PNG", dpi=(216, 216))
    return b.getvalue()


ge = Image.new("RGB", (1242, 1110), "white")
ge.paste(load("gain_both_ports.png"), (0, 0))
ge.paste(load("efficiency_both_ports.png"), (0, 560))
pat = Image.new("RGB", (1242, 1200), "white")
for (port, plane), (x, y) in zip([(1, "E"), (1, "H"), (2, "E"), (2, "H")], [(0, 0), (621, 0), (0, 600), (621, 600)]):
    im = ImageOps.contain(load("pattern_P%d_%s.png" % (port, plane)), (621, 600), Image.Resampling.LANCZOS)
    pat.paste(im, (x + (621 - im.width) // 2, y + (600 - im.height) // 2))
media = {"word/media/image6.png": png(ge), "word/media/image7.png": png(pat),
         "word/media/image9.png": (ANSYS / "feature_comparison.png").read_bytes()}
for name, data in media.items():
    old = Image.open(io.BytesIO(z.read(name)))
    new = Image.open(io.BytesIO(data))
    assert old.size == new.size, (name, old.size, new.size)  # same pixels -> same layout in Word

xml = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
assert all('Id="rId%d"' % (900 + k) not in rels for k in range(len(FIGS)))
rels = rels.replace("</Relationships>", "".join(rels_add) + "</Relationships>")
new_media = {k: v for k, v in media_layers.items()}
with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as out:
    for info in z.infolist():
        if info.filename == "word/document.xml":
            out.writestr(info, xml)
        elif info.filename == "word/_rels/document.xml.rels":
            out.writestr(info, rels)
        elif info.filename in media:
            out.writestr(info, media[info.filename])
        else:
            out.writestr(info, z.read(info.filename))
    for name, data in new_media.items():
        out.writestr(name, data)
log.append("layer figures added: %s" % sorted(new_media))
log.append("media replaced: %s" % sorted(media))
print("\n".join(log))
print("wrote", DST)
