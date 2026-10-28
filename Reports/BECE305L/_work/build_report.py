"""Fill a retained Word template with the final antenna course-project report."""
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import re
import zipfile

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor, Twips

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
I3 = ROOT / "Iteration_3_Symmetry"
REFERENCE = Path(r"C:\Users\Slegion\Downloads\Course project templet_BECE305L.docx")
FINAL = HERE.parent / "BECE305L_Antenna_Course_Project_Report.docx"
EXPECTED_HASH = "0668d3cd91a133ad8ee6a0285710c7d3e0fed5bf49ac6182feefe1cec2cdf4ab"
assert hashlib.sha256(REFERENCE.read_bytes()).hexdigest() == EXPECTED_HASH
assert (HERE / "artifact.md").is_file()
rel = json.loads((I3 / "results/release_validation.json").read_text())
metrics = json.loads((I3 / "results/phase7/p9_final/metrics_Iteration1_FR4.json").read_text())
derived = json.loads((HERE / "derived_report_values.json").read_text())

# Retain the source package, including its native EMF logo and custom XML.
doc = Document(REFERENCE)
source_paras = [deepcopy(p._p) for p in doc.paragraphs]
source_table_pr = deepcopy(doc.tables[0]._tbl.tblPr)
cover_logo = deepcopy(source_paras[7])
for child in list(doc._element.body):
    if child.tag != qn("w:sectPr"):
        doc._element.body.remove(child)
source_inventory = {}
with zipfile.ZipFile(REFERENCE) as z:
    for name in z.namelist():
        source_inventory[name] = {"bytes":len(z.read(name)), "sha256":hashlib.sha256(z.read(name)).hexdigest()}
(HERE / "template_package_inventory.json").write_text(json.dumps(source_inventory,indent=2))

def getstyle(name, base="Normal"):
    try:
        return doc.styles[name]
    except KeyError:
        s = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = doc.styles[base]
        return s


def font(style, size, bold=False):
    style.font.name = "Times New Roman"
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0,0,0)
    rf = style.element.get_or_add_rPr().get_or_add_rFonts()
    for key in ("asciiTheme","hAnsiTheme","eastAsiaTheme","cstheme"):
        rf.attrib.pop(qn("w:"+key),None)
    rf.set(qn("w:ascii"),"Times New Roman")
    rf.set(qn("w:hAnsi"),"Times New Roman")


normal = getstyle("Normal")
font(normal,12)
pf=normal.paragraph_format
pf.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
pf.line_spacing=1.5
pf.space_before=Pt(0)
pf.space_after=Pt(6)
pf.widow_control=True
for name,size,bold,align,before,after in [
    ("Title",16,True,WD_ALIGN_PARAGRAPH.CENTER,0,8),
    ("Heading 1",16,True,WD_ALIGN_PARAGRAPH.CENTER,0,10),
    ("Heading 2",14,True,WD_ALIGN_PARAGRAPH.LEFT,12,5),
    ("Front Heading",14,True,WD_ALIGN_PARAGRAPH.CENTER,0,14),
    ("Chapter Label",16,True,WD_ALIGN_PARAGRAPH.CENTER,0,5),
    ("Caption",11,False,WD_ALIGN_PARAGRAPH.CENTER,4,8),
    ("Report Table",11,False,WD_ALIGN_PARAGRAPH.LEFT,0,0),
    ("Table Caption",11,True,WD_ALIGN_PARAGRAPH.LEFT,6,4),
    ("Reference",12,False,WD_ALIGN_PARAGRAPH.JUSTIFY,0,7),
    ("Equation",11,False,WD_ALIGN_PARAGRAPH.LEFT,3,5),
    ("Figure Block",12,False,WD_ALIGN_PARAGRAPH.CENTER,4,0),
    ("TOC 1",12,False,WD_ALIGN_PARAGRAPH.LEFT,0,3),
    ("TOC 2",12,False,WD_ALIGN_PARAGRAPH.LEFT,0,1),
    ("List Entry",11,False,WD_ALIGN_PARAGRAPH.LEFT,0,4),
]:
    st=getstyle(name);font(st,size,bold)
    sf=st.paragraph_format
    sf.alignment=align;sf.space_before=Pt(before);sf.space_after=Pt(after)
    sf.line_spacing=1.5 if name in ("Title","Heading 1","Heading 2","Front Heading","Chapter Label") else 1.1
    sf.keep_with_next=name in ("Heading 1","Heading 2","Front Heading","Chapter Label","Table Caption","Figure Block")
    sf.keep_together=name not in ("Reference","List Entry")
    st.element.get_or_add_pPr().remove(st.element.pPr.find(qn("w:pBdr"))) if st.element.pPr is not None and st.element.pPr.find(qn("w:pBdr")) is not None else None
doc.styles["Equation"].font.name="Courier New"
doc.styles["Reference"].paragraph_format.left_indent=Pt(20)
doc.styles["Reference"].paragraph_format.first_line_indent=Pt(-20)
doc.styles["TOC 2"].paragraph_format.left_indent=Pt(14)
doc.styles["List Entry"].paragraph_format.right_indent=Pt(22)
for name in ("Hyperlink", "FollowedHyperlink"):
    if name in doc.styles:
        doc.styles[name].font.color.rgb=RGBColor(0,0,0)
        doc.styles[name].font.underline=False


def field(p, code, cached="", hidden=False):
    r=p.add_run()
    if hidden:r.font.hidden=True
    a=OxmlElement("w:fldChar");a.set(qn("w:fldCharType"),"begin");r._r.append(a)
    t=OxmlElement("w:instrText");t.set(qn("xml:space"),"preserve");t.text=" "+code+" ";r._r.append(t)
    sep=OxmlElement("w:fldChar");sep.set(qn("w:fldCharType"),"separate");r._r.append(sep)
    if cached:
        tx=OxmlElement("w:t");tx.text=cached;r._r.append(tx)
    b=OxmlElement("w:fldChar");b.set(qn("w:fldCharType"),"end");r._r.append(b)


def toc_entry(p, text, level=1):
    # TC fields are intrinsically nonprinting. Font-level vanish would make Word
    # ignore them when collecting TOC entries.
    field(p,'TC "'+text.replace('"',"'")+'" \\f R \\l '+str(level))


bookmark_counter=1
def bookmark(p,name):
    global bookmark_counter
    b=OxmlElement("w:bookmarkStart");b.set(qn("w:id"),str(bookmark_counter));b.set(qn("w:name"),name)
    e=OxmlElement("w:bookmarkEnd");e.set(qn("w:id"),str(bookmark_counter))
    p._p.insert(0,b);p._p.append(e);bookmark_counter+=1


def p(text="",style=None,align=None):
    pp=doc.add_paragraph(text,style)
    if align is not None:pp.alignment=align
    return pp


def centred(text,size=12,bold=False,italic=False,before=0,after=5):
    pp=p("",align=WD_ALIGN_PARAGRAPH.CENTER)
    pp.paragraph_format.space_before=Pt(before);pp.paragraph_format.space_after=Pt(after)
    rr=pp.add_run(text);rr.font.size=Pt(size);rr.bold=bold;rr.italic=italic
    return pp


def front_heading(text,entry=True):
    pp=p(text,"Front Heading")
    if entry:toc_entry(pp,text.title())
    return pp


def break_page():
    pp=p()
    pp.paragraph_format.space_after=Pt(0)
    pp.paragraph_format.line_spacing=1
    pp.add_run().add_break(WD_BREAK.PAGE)


def apply_page_system(sec,roman=False):
    sec.page_width=Twips(11909);sec.page_height=Twips(16834)
    sec.left_margin=Twips(2160);sec.right_margin=Twips(1440)
    sec.top_margin=Twips(1440);sec.bottom_margin=Twips(1440)
    sec.header_distance=Twips(720);sec.footer_distance=Twips(720)
    sp=sec._sectPr
    borders=sp.find(qn("w:pgBorders"))
    if borders is not None:sp.remove(borders)
    borders=OxmlElement("w:pgBorders")
    borders.set(qn("w:offsetFrom"),"page")
    for side in ("top","left","bottom","right"):
        el=OxmlElement("w:"+side)
        for k,v in {"val":"double","sz":"6","space":"24","color":"000000"}.items():el.set(qn("w:"+k),v)
        borders.append(el)
    sp.append(borders)
    num=sp.find(qn("w:pgNumType"))
    if num is None:num=OxmlElement("w:pgNumType");sp.append(num)
    num.set(qn("w:fmt"),"lowerRoman" if roman else "decimal");num.set(qn("w:start"),"1")


sec=doc.sections[0]
apply_page_system(sec,True)
sec.different_first_page_header_footer=True
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
footer.paragraph_format.space_after=Pt(0)
field(footer,"PAGE")
for rr in footer.runs:rr.font.name="Times New Roman";rr.font.size=Pt(10)

# Cover: same elements and order as the supplied template, with identities blank.
TITLE="Single Ended Dual Polarized Metasurface Antenna on FR4 for 5G NR n78"
pp=p("Single Ended Dual Polarized\nMetasurface Antenna on FR4\nfor 5G NR n78","Title")
pp.paragraph_format.space_before=Pt(14)
centred("A Course Project Report for",12,italic=True,before=15)
centred("Antenna and Microwave Engineering",14,True)
centred("(Course Code: ECE305L)",13,True)
centred("Submitted by",12,italic=True,before=22)
for n in range(1,4):
    centred("Student "+str(n)+"  ____________________   Reg. No.  ______________",12,True,after=6)
centred("Under the Guidance of",12,italic=True,before=24)
centred("________________________________",12,True,after=6)
centred("Assistant Professor",12,True,after=3)
centred("School of Electronics Engineering (SENSE)",12,True)
centred("VELLORE INSTITUTE OF TECHNOLOGY, VELLORE – 632014",12,True,before=8,after=6)
# Copy only the original drawing run; retain its package relationship unchanged.
lp=p("",align=WD_ALIGN_PARAGRAPH.CENTER)
lp.paragraph_format.space_before=Pt(12);lp.paragraph_format.space_after=Pt(8)
for run in cover_logo.findall(qn("w:r")):
    if run.find(".//"+qn("w:drawing")) is not None:lp._p.append(deepcopy(run))
centred("NOVEMBER 2026",12,True,before=4)
break_page()

front_heading("DECLARATION")
p('We hereby declare that the course project report entitled “'+TITLE+'”, submitted to the School of Electronics Engineering (SENSE), Vellore Institute of Technology, Vellore, for the partial fulfilment and evaluation of the course Antenna and Microwave Engineering, is a record of the project work carried out by us under the supervision of ________________________________, Department of Communication Engineering, School of Electronics Engineering (SENSE).')
p('The report presents the antenna design, theoretical analysis, full-wave simulation, validation studies and fabrication preparation. Results obtained by simulation are identified as such, and published work used in developing the project is acknowledged in the references.')
p('Place: Vellore\nDate: ____________________',align=WD_ALIGN_PARAGRAPH.LEFT)
for n in range(1,4):
    pp=p('Student '+str(n)+' signature: __________________________\nName: ____________________   Reg. No.: ____________________',align=WD_ALIGN_PARAGRAPH.RIGHT)
    pp.paragraph_format.space_before=Pt(12);pp.paragraph_format.space_after=Pt(8)
break_page()

front_heading("CERTIFICATE")
p('This is to certify that the course project report entitled “'+TITLE+'”, submitted by the students listed below to the School of Electronics Engineering (SENSE), Vellore Institute of Technology, Vellore, is a record of the course project work carried out under my guidance and supervision during the Academic Year 2026–2027.')
for n in range(1,4):p('Student '+str(n)+': __________________________   Reg. No.: ____________________')
p('The report covers the formulation, modelling and analysis of a dual-polarized n78 antenna, including its simulation results, numerical checks and preparation for prototype evaluation.')
pp=p('Signature of course faculty: __________________________\nName: __________________________________________\nCourse faculty\nSchool of Electronics Engineering (SENSE)\nVellore Institute of Technology, Vellore – 632014',align=WD_ALIGN_PARAGRAPH.RIGHT)
pp.paragraph_format.space_before=Pt(22)
break_page()

front_heading("ABSTRACT")
p('This project develops a two-port, single-ended, dual-polarized antenna for the complete 5G NR n78 band from 3.3 to 3.8 GHz. The antenna combines an aperture-coupled patch with a 3 × 3 metasurface on three standard FR4 boards separated by air gaps. Semi-rigid coax feeds leave only short microstrip sections on the lossy laminate, while the patch and metasurface copper face the air gaps. The released board stack measures 70 × 70 × 10.9 mm.')
p('The design addresses residual feed asymmetry through a passive mirror conductor and a −0.45 mm printed patch offset. At the same 6.0 mm port-1 stub length, a controlled four-way simulation shows that these features together improve the worst in-band isolation from 45.76 to 53.96 dB. The hardware model includes conductor loss, coax transitions and nylon supports. It gives worst reflection coefficients of −11.71 and −13.85 dB, fractional bandwidths of 20.1% and 25.9%, peak realized gain of 7.66–8.77 dBi and radiation efficiency of 86.2–90.2%.')
p('Additional mesh paths give 53.2–55.4 dB isolation, with the nonconverged alternative path identified separately. Nineteen manufacturing and as-built cases retain n78 matching, although the tightest combined error leaves only 0.24 dB of port-1 margin. The project concludes with a checked fabrication package and a measurement plan, together with an assessment of sustainable-development relevance and complex engineering problem attributes. All performance values are simulated; prototype measurements are required to establish the experimental result.')
pp=p();rr=pp.add_run('Keywords: ');rr.bold=True
pp.add_run('dual polarization, aperture coupling, metasurface, FR4, n78, passive compensation, port isolation, HFSS.').italic=True
break_page()

front_heading("TABLE OF CONTENTS",False)
tp=p();field(tp,'TOC \\f R \\h \\z')
break_page()

# Pre-scan caption slots so their lists precede the body and stay field-linked.
body=(HERE/"report_body.md").read_text(encoding="utf-8").replace("5 × 10⁻⁷", "5\u00a0×\u00a010⁻⁷")
figure_specs=[]
for match in re.finditer(r"\[\[FIG ([^|]+)\|([^|]+)\|([^]]+)\]\]",body):
    figure_specs.append(match.groups())

T={}
def table_data(key,num,title,headers,rows,widths):T[key]=(num,title,headers,rows,widths)
table_data("literature","2.1","Relevant published antennas and the present design",["Study","Feed or approach","Reported band or bandwidth","Isolation"],[
    ["Liu et al. [4]","Differential; mode control","36%","53 dB"],
    ["Ta et al. [5]","Differential metasurface","2.93–3.90 GHz","Over 43 dB"],
    ["Chen et al. [6]","Multiple decoupling methods","3.3–3.8 GHz","45 dB"],
    ["Guo et al. [7]","Hybrid single-ended feed","3.24–3.66 GHz; 12%","Over 35 dB"],
    ["Le Thi et al. [9]","Crossed slot; HIS","3.02–4.02 GHz","Over 25 dB"],
    ["Present work","Single-ended; combined compensation","20.1% / 25.9%","54.0 dB simulated"]
],[1.16,1.65,1.7,1.26])
table_data("specifications","3.1","Design requirements and modelling assumptions",["Quantity","Requirement or model value"],[
    ["Service band","3.3–3.8 GHz, 5G NR n78"],["Ports","Two single-ended ports, 50 Ω reference"],["Polarization","Two orthogonal linear polarizations"],
    ["Input matching target","S11 and S22 at or below −10 dB throughout n78"],["Nominal isolation objective","At least 40 dB in simulation"],["Gain and radiation efficiency aims","Approximately 8 dBi; above 80%"],
    ["Substrate","FR4, nominal εr = 4.4, tan δ = 0.02"],["Board thickness and footprint","0.8 mm each; 70 × 70 mm"],["Assembly gaps","4.0 mm and 4.5 mm, target tolerance ±0.1 mm"]
],[2.0,3.77])
table_data("dimensions","3.2","Released antenna dimensions",["Part or parameter","Dimension and placement"],[
    ["Patch","29.25 × 27.00 mm; centre x = −0.45 mm"],["Port-1 H-ended slot","17.25 × 1.50 mm; y = −6 mm; end arms 2 mm"],["Port-2 slot","21.50 × 1.50 mm; y = +9 mm"],
    ["Microstrip width","1.53 mm"],["Junction-to-slot length, P1 / P2","9.5 / 5.0 mm"],["Open stub, P1 / P2","6.0 / 3.75 mm"],["Port-2 pad","2.5 × 1.5 mm"],["Metasurface cells and gaps","3 × 3 cells; 9.0 × 9.5 mm; gaps 0.5 mm"],
    ["Coax dimensions","Outer diameter 2.2 mm; dielectric 1.68 mm; pin 0.51 mm"],["Launch and stitching","Shield-to-trace gap 1 mm; via diameter 0.6 mm; pitch 4 mm"],
    ["Mirror conductor","Diameter 2.2 mm; length 34.5 mm; x = 10.5 to 45 mm, y = −6 mm"],["Ground strips","3.0 mm wide"],["Ground–patch / upper air gap","4.0 / 4.5 mm"],["Board-stack height","10.9 mm; connectors and hardware extend beyond it"]
],[2.02,3.75])
table_data("network_samples","4.1","Simulated network response at selected frequencies",["Frequency GHz","S11 dB","S22 dB","Isolation dB"],[[f"{row[0]:.1f}"]+[f"{v:.2f}" for v in row[1:]] for row in derived["sampled_network"]],[1.5,1.35,1.35,1.57])
ff=metrics["far_field"]
table_data("radiation","4.2","Simulated peak gain and radiation efficiency",["Frequency GHz","P1 gain dBi","P2 gain dBi","P1 efficiency %","P2 efficiency %"],[[f"{freq:.1f}",f"{ff['P1']['peak_realized_gain_dBi'][i]:.2f}",f"{ff['P2']['peak_realized_gain_dBi'][i]:.2f}",f"{ff['P1']['radiation_efficiency_pct'][i]:.1f}",f"{ff['P2']['radiation_efficiency_pct'][i]:.1f}"] for i,freq in enumerate(ff["P1"]["freq_GHz"])],[1.17,1.15,1.15,1.15,1.15])
table_data("ablation","4.3","Feature ablation at the same 6.0 mm port-1 stub",["Mirror","Offset","Worst S11 / S22 dB","Minimum isolation dB"],[
    ["No","No","−11.60 / −14.03","45.76"],["Yes","No","−11.77 / −13.97","48.26"],["No","Yes","−11.54 / −13.97","47.72"],["Yes","Yes","−11.71 / −13.85","53.96"]
],[.75,.75,2.15,2.12])
table_data("mesh","4.4","Fixed-geometry mesh and sweep checks",["Check","Elements","Worst isolation","Status"],[
    ["Release setting","43,388","53.96 dB","Converged"],["Separate nominal run","43,388","53.99 dB","Converged"],
    ["ΔS target 0.0025","46,367","53.24 dB","Converged"],["Three converged passes","46,367","53.24 dB","Converged; same mesh"],
    ["30% refinement path","45,427","55.42 dB","Not converged at pass cap"],["Direct frequency check","Same mesh","Within 0.03 dB of interpolation","Checked frequencies only"]
],[1.65,1.0,1.5,1.62])
labels={
    "g3_s60_h375":"Ground–patch gap 3.75 mm","g4_h425":"Ground–patch gap 4.25 mm","g4_pa030":"Patch offset −0.30 mm","g4_pa060":"Patch offset −0.60 mm",
    "g4_h375_pa030":"Gap 3.75 mm; offset −0.30 mm","g4_h375_pa060":"Gap 3.75 mm; offset −0.60 mm","g3_s60_eps42":"FR4 εr = 4.2","g4_eps46":"FR4 εr = 4.6",
    "g3_s60_h375_eps42":"Gap 3.75 mm; εr = 4.2","g4_h425_eps46":"Gap 4.25 mm; εr = 4.6","g4_ms05":"Metasurface x shift 0.5 mm","g4_round":"Round conductors and solder fillets",
    "g5_gap425":"Upper air gap 4.25 mm","g5_gap475":"Upper air gap 4.75 mm","g5_rod_dx10":"Rod inner end 1.0 mm further out","g5_rod_dxm05":"Rod inner end 0.5 mm closer","g5_rod_dy03":"Rod lateral shift 0.3 mm",
    "g5_h375_eps42_gap425":"Gap 3.75 mm; εr = 4.2; upper gap 4.25 mm","g5_h375_eps42_gap475":"Gap 3.75 mm; εr = 4.2; upper gap 4.75 mm"}
tolrows=[]
for key in rel["tolerance_cases"]:
    n=rel["runs"][key]["network"]
    tolrows.append([labels[key],f"{n['S11_worst_dB']:.2f}",f"{n['S22_worst_dB']:.2f}",f"{n['isolation_min_dB']:.2f}"])
table_data("tolerances","4.5","Nineteen tolerance and as-built simulation cases",["Case","Worst S11 dB","Worst S22 dB","Minimum isolation dB"],tolrows,[2.55,1.0,1.0,1.22])
table_data("reflector","4.6","Reflector trade-offs for the released boards",["Quantity","Unbacked","10 mm plate spacing","15 mm plate spacing"],[
    ["Minimum isolation","54.0 dB","42.7 dB","48.1 dB"],["Peak gain, both ports","7.66–8.77 dBi","8.03–8.83 dBi","8.26–9.26 dBi"],
    ["Front-to-back ratio","9.6–13.3 dB","18.3–27.5 dB","17.8–30.7 dB"],["Worst local beam XPD","19.4 dB","11.4 dB","13.5 dB"],
    ["Stack plus plate spacing","10.9 mm","20.9 mm","25.9 mm"]
],[1.62,1.25,1.45,1.45])
table_data("sdg","5.1","Project relevance to selected sustainable development goals",["Goal and target","Engineering connection","Evidence and limitation"],[
    ["SDG 9 Industry Innovation and Infrastructure; target 9.5","Research on a single-ended n78 antenna using familiar PCB processes.","Simulation, controlled feature comparison and reproducible board files. Network deployment and affordability are not measured."],
    ["SDG 7 Affordable and Clean Energy; target 7.3","Reduce RF feed loss through short FR4 lines and air-facing radiators.","Simulated radiation efficiency 86–90%. No claim of measured whole-network energy savings."],
    ["SDG 12 Responsible Consumption and Production; targets 12.2 and 12.5","Use a replaceable board stack, reuse viable prototype parts and plan responsible disposal.","Modular artwork and parts list are available. Material savings, recyclability and lifecycle impact have not been quantified."]
],[1.53,2.0,2.24])
table_data("cep","6.1","Complex engineering problem attributes and project evidence",["Attribute","Application to this project","Assessment"],[
    ["WP1 Depth of knowledge","Electromagnetic boundary conditions, aperture coupling, transmission lines and embedded-port radiation must be considered together.","Strong: first-principles estimates are checked by full-wave solutions."],
    ["WP2 Conflicting requirements","Bandwidth, isolation, gain, loss, height, cost and assembly accuracy compete.","Strong: stub and reflector decisions show explicit trade-offs."],
    ["WP3 Depth of analysis","Residual coupling is not resolved by an isolated-patch formula; suitable feed, field and numerical models are needed.","Strong: parametric tuning, feature ablation and mesh checks."],
    ["WP4 Unfamiliar issues","Small feed asymmetries and numerical error matter at coupling levels around −54 dB.","Strong within the course project: saved-setup verification and direct-sweep checks."],
    ["WP5 Limits of codes","A service-band allocation or PCB process rule does not prescribe a geometry that meets the coupled RF targets.","Applicable to design synthesis; manufacturing and safety rules still apply."],
    ["WP6 Stakeholders and disciplines","The proposed build links antenna design, PCB manufacture, mechanical assembly and laboratory measurement.","Partial: practical needs are considered; broad stakeholder collaboration is not yet documented."],
    ["WP7 Interdependence","Patch, slots, feed launch, metasurface, gaps, supports and test cables interact.","Strong: one component change can alter several performance measures."]
],[1.42,2.55,1.8])

table_order=re.findall(r"\[\[TABLE (\w+)\]\]",body)
front_heading("LIST OF FIGURES")
def list_entry(text,target):
    pp=p("", "List Entry")
    pp.paragraph_format.tab_stops.add_tab_stop(Inches(5.77),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
    pp.add_run(text+"\t");field(pp,'PAGEREF '+target+' \\h')
for key,num,title in figure_specs:list_entry("Figure "+num+"  "+title,"fig_"+key)
front_heading("LIST OF TABLES")
for key in table_order:
    num,title,*_=T[key];list_entry("Table "+num+"  "+title,"table_"+key)

# Same page geometry, Arabic pagination restarted for Chapter 1.
sec=doc.add_section(WD_SECTION_START.NEW_PAGE)
apply_page_system(sec,False)
sec.different_first_page_header_footer=False
sec.footer.is_linked_to_previous=False
fp=sec.footer.paragraphs[0];fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
fp.paragraph_format.space_after=Pt(0);field(fp,"PAGE")
for rr in fp.runs:rr.font.name="Times New Roman";rr.font.size=Pt(10)

figures={key:HERE/"figures"/(key+".png") for key,_,_ in figure_specs if key!="field_parity"}
figures["field_parity"]=I3/"results/fields_p9/field_parity_final.png"


def add_table(key):
    num,title,headers,rows,widths=T[key]
    cp=p("Table "+num+"  "+title,"Table Caption");bookmark(cp,"table_"+key)
    tab=doc.add_table(rows=1,cols=len(headers));tab.alignment=WD_TABLE_ALIGNMENT.CENTER
    tab.autofit=False
    # The source's restrained light-grey header is reused rather than a new colour theme.
    for col,w in zip(tab.columns,widths):col.width=Inches(w)
    pr=tab._tbl.tblPr
    borders=OxmlElement("w:tblBorders")
    for side in ("top","bottom","left","right","insideH","insideV"):
        el=OxmlElement("w:"+side)
        for k,v in {"val":"single","sz":"4","color":"B0B0B0"}.items():el.set(qn("w:"+k),v)
        borders.append(el)
    pr.append(borders)
    for i,text in enumerate(headers):tab.rows[0].cells[i].text=text
    for row in rows:
        cells=tab.add_row().cells
        for cell,text in zip(cells,row):cell.text=str(text)
    for j,row in enumerate(tab.rows):
        rp=row._tr.get_or_add_trPr()
        nosplit=OxmlElement("w:cantSplit");rp.append(nosplit)
        if j==0:
            rep=OxmlElement("w:tblHeader");rp.append(rep)
        for k,cell in enumerate(row.cells):
            cell.width=Inches(widths[k]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcpr=cell._tc.get_or_add_tcPr()
            margins=OxmlElement("w:tcMar")
            for side,value in (("top","45"),("bottom","45"),("left","80"),("right","80")):
                z=OxmlElement("w:"+side);z.set(qn("w:w"),value);z.set(qn("w:type"),"dxa");margins.append(z)
            tcpr.append(margins)
            if j==0:
                shade=OxmlElement("w:shd");shade.set(qn("w:fill"),"D9D9D9");tcpr.append(shade)
            for para in cell.paragraphs:
                para.style=doc.styles["Report Table"]
                para.paragraph_format.keep_with_next=j==0
                for rr in para.runs:rr.bold=j==0
    # Avoid a table's final row being separated from its immediate short note if possible.
    return tab


chapters=[]
for block in re.split(r"\n\s*\n",body.strip()):
    block=block.strip()
    if block.startswith("# CHAPTER"):
        prefix,title=block[2:].split(" | ",1)
        pp=p(prefix,"Chapter Label")
        # Keep successive chapters in natural flow; no empty title-only pages.
        if not chapters:pp.paragraph_format.space_before=Pt(0)
        else:pp.paragraph_format.space_before=Pt(22)
        hp=p(title,"Heading 1")
        chapnum=prefix.split()[-1]
        toc_entry(hp,"Chapter "+chapnum+"  "+title.title())
        chapters.append(title)
    elif block.startswith("## "):
        title=block[3:]
        pp=p(title,"Heading 2");toc_entry(pp,title,2)
    elif block.startswith("[[TABLE"):
        add_table(re.fullmatch(r"\[\[TABLE (\w+)\]\]",block)[1])
    elif block.startswith("[[FIG"):
        key,num,title=re.fullmatch(r"\[\[FIG ([^|]+)\|([^|]+)\|([^]]+)\]\]",block).groups()
        pp=p("","Figure Block");rr=pp.add_run();pic=rr.add_picture(str(figures[key]),width=Inches(5.74))
        # Accessible names survive native Word saves.
        pic._inline.docPr.set("descr",title)
        cp=p("Figure "+num+"  "+title,"Caption");bookmark(cp,"fig_"+key)
    elif block.startswith("[[EQ"):
        text=block[len("[[EQ "):-2].replace("\\n","\n")
        pp=p(text,"Equation")
        for rr in pp.runs:rr.font.name="Courier New"
    else:
        p(" ".join(block.splitlines()))

rp=p("REFERENCES","Heading 1")
rp.paragraph_format.space_before=Pt(22);toc_entry(rp,"References")
references=[
    'C. A. Balanis, Antenna Theory: Analysis and Design, 4th ed. Hoboken, NJ: Wiley, 2016.',
    'D. M. Pozar, “Microstrip antenna aperture-coupled to a microstripline,” Electronics Letters, vol. 21, no. 2, pp. 49–50, 1985. doi:10.1049/el:19850034.',
    'F. H. Lin and Z. N. Chen, “Resonant metasurface antennas with resonant apertures: Characteristic mode analysis and dual-polarized broadband low-profile design,” IEEE Transactions on Antennas and Propagation, vol. 69, no. 6, pp. 3512–3516, 2021. doi:10.1109/TAP.2020.3028246.',
    'S. Liu, D. Yang, Y. Chen, X. Zhang and Y. Xiang, “High isolation and low cross-polarization of low-profile dual-polarized antennas via metasurface mode optimization,” IEEE Transactions on Antennas and Propagation, vol. 69, no. 5, pp. 2999–3004, 2021. doi:10.1109/TAP.2020.3030107.',
    'S. X. Ta, N. Nguyen-Trong, V. C. Nguyen, K. K. Nguyen and D. N. Chien, “Broadband dual-polarized antenna using metasurface for full-duplex applications,” IEEE Antennas and Wireless Propagation Letters, vol. 20, no. 2, pp. 254–258, 2021. doi:10.1109/LAWP.2020.3047231.',
    'J. H. Chen, L. H. Ye, T. Liu and D.-L. Wu, “A low-profile dual-polarized patch antenna with simple feed and multiple decoupling techniques,” IEEE Antennas and Wireless Propagation Letters, vol. 22, no. 8, pp. 1883–1887, 2023. doi:10.1109/LAWP.2023.3268344.',
    'H. Guo, D. Zhang, Y. Juan, Z. Ding and J. He, “A hybrid-fed dual-polarized patch antenna with metasurface coverage for 5G applications,” Progress In Electromagnetics Research Letters, vol. 111, pp. 121–129, 2023. doi:10.2528/PIERL23040403.',
    'R. K. Wu, S. Cao, Y. Liu and S. Cai, “A wideband low-profile dual-polarized antenna based on a metasurface,” Electronics, vol. 12, no. 23, article 4739, 2023. doi:10.3390/electronics12234739.',
    'C. H. Le Thi, S. X. Ta, X. Q. Nguyen and K. K. Nguyen, “Design of compact broadband dual-polarized antenna for 5G applications,” International Journal of RF and Microwave Computer-Aided Engineering, 2021. doi:10.1002/mmce.22615.',
    'G. Wolosinski, V. Fusco and P. Rulikowski, “High-performance balun for a dual-polarized dipole antenna,” IET Microwaves, Antennas and Propagation, 2019. doi:10.1049/iet-map.2018.5294.',
    'United Nations Department of Economic and Social Affairs, “Goal 9 Industry Innovation and Infrastructure,” Sustainable Development Goals. https://sdgs.un.org/goals/goal9. Accessed 20 October 2026.',
    'United Nations Department of Economic and Social Affairs, “Goal 7 Affordable and Clean Energy,” Sustainable Development Goals. https://sdgs.un.org/goals/goal7. Accessed 20 October 2026.',
    'United Nations Department of Economic and Social Affairs, “Goal 12 Responsible Consumption and Production,” Sustainable Development Goals. https://sdgs.un.org/goals/goal12. Accessed 20 October 2026.',
    'International Engineering Alliance, Graduate Attributes and Professional Competences, version 2021.1, approved 21 June 2021, section 4. https://www.ieagreements.org/assets/Uploads/IEA-Graduate-Attributes-and-Professional-Competencies-2021.1-Sept-2021.pdf. Accessed 20 October 2026.'
]
for i,text in enumerate(references,1):p('['+str(i)+'] '+text,"Reference")

doc.core_properties.title=TITLE
doc.core_properties.subject="Course project report for Antenna and Microwave Engineering"
doc.core_properties.author=""
doc.core_properties.last_modified_by=""
doc.core_properties.keywords="FR4, metasurface, dual polarization, n78, course project"
doc.core_properties.comments=""
settings=doc.settings.element
update=settings.find(qn("w:updateFields"))
if update is None:update=OxmlElement("w:updateFields");settings.append(update)
update.set(qn("w:val"),"true")
# Student and guide identities stay blank; avoid stale proofing highlights from the sample.
for para in doc.paragraphs:
    for rr in para.runs:
        rr.font.highlight_color=None
        rr.font.strike=False
doc.save(FINAL)

# python-docx serializes relationship XML even when it is untouched. Restore the
# preserve-only package members verbatim from the retained reference.
preserved=[n for n in source_inventory if n.startswith("customXml/") or n in ("word/media/image1.emf","word/theme/theme1.xml")]
with zipfile.ZipFile(FINAL) as current, zipfile.ZipFile(REFERENCE) as source:
    members=[(info, source.read(info.filename) if info.filename in preserved else current.read(info.filename)) for info in current.infolist()]
with zipfile.ZipFile(FINAL,"w",zipfile.ZIP_DEFLATED) as target:
    for info,data in members:target.writestr(info,data)

with zipfile.ZipFile(FINAL) as z:
    checks={n:hashlib.sha256(z.read(n)).hexdigest()==source_inventory[n]["sha256"] for n in preserved}
    assert all(checks.values()),checks
(HERE/"package_preservation.json").write_text(json.dumps(checks,indent=2))
(HERE/"report_structure.json").write_text(json.dumps({"chapters":chapters,"figures":figure_specs,"tables":{k:{"number":T[k][0],"title":T[k][1]} for k in table_order},"reference_count":len(references)},indent=2))
assert hashlib.sha256(REFERENCE.read_bytes()).hexdigest()==EXPECTED_HASH
print(FINAL)
print("Chapters",len(chapters),"Figures",len(figure_specs),"Tables",len(table_order),"References",len(references))
