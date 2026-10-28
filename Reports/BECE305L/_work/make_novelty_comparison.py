"""Two-page, evidence-qualified comparison of the final mirror-conductor design."""
from pathlib import Path
import re
import json
from copy import deepcopy
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree as E

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'Final_Design_Novelty_and_Literature_Comparison.docx'
WORK=HERE/'novelty_comparison_20261024'
WORK.mkdir(exist_ok=True)
doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.26736);sec.page_height=Inches(11.69028)
sec.left_margin=sec.right_margin=Inches(.85)
sec.top_margin=sec.bottom_margin=Inches(.72)
sec.header_distance=sec.footer_distance=Inches(.35)
CONTENT=(sec.page_width-sec.left_margin-sec.right_margin)/914400
for name,size,bold,align in [('Normal',11,False,WD_ALIGN_PARAGRAPH.JUSTIFY),('Title',15,True,WD_ALIGN_PARAGRAPH.CENTER),('Heading 1',12,True,WD_ALIGN_PARAGRAPH.LEFT),('Caption',10,True,WD_ALIGN_PARAGRAPH.LEFT)]:
    s=doc.styles[name];s.font.name='Times New Roman';s.font.size=Pt(size);s.font.bold=bold;s.font.color.rgb=RGBColor(0,0,0)
    s.paragraph_format.alignment=align;s.paragraph_format.space_before=Pt(0);s.paragraph_format.space_after=Pt(5)
    s.paragraph_format.line_spacing=1.08;s.paragraph_format.widow_control=True
    if name!='Normal':s.paragraph_format.keep_with_next=True
    borders=s.element.get_or_add_pPr().find(qn('w:pBdr'))
    if borders is not None:s.element.pPr.remove(borders)
border=OxmlElement('w:pgBorders');border.set(qn('w:offsetFrom'),'page')
for side in ('top','left','bottom','right'):
    b=OxmlElement('w:'+side)
    for k,v in {'val':'double','sz':'6','space':'24','color':'000000'}.items():b.set(qn('w:'+k),v)
    border.append(b)
sec._sectPr.append(border)
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
footer.paragraph_format.space_after=Pt(0)
rr=footer.add_run();rr.font.name='Times New Roman';rr.font.size=Pt(9)
begin=OxmlElement('w:fldChar');begin.set(qn('w:fldCharType'),'begin');rr._r.append(begin)
code=OxmlElement('w:instrText');code.text=' PAGE ';rr._r.append(code)
end=OxmlElement('w:fldChar');end.set(qn('w:fldCharType'),'end');rr._r.append(end)
doc.core_properties.title='Final Design Novelty Analysis and Literature Comparison'
doc.core_properties.author='';doc.core_properties.last_modified_by=''

def mathsub(base,index,size):
    math=OxmlElement('m:oMath');sub=OxmlElement('m:sSub')
    for tag,text in [('m:e',base),('m:sub',index)]:
        e=OxmlElement(tag);r=OxmlElement('m:r');rp=OxmlElement('w:rPr')
        f=OxmlElement('w:rFonts');f.set(qn('w:ascii'),'Cambria Math');f.set(qn('w:hAnsi'),'Cambria Math');rp.append(f)
        sz=OxmlElement('w:sz');sz.set(qn('w:val'),str(round(size*2)));rp.append(sz);r.append(rp)
        t=OxmlElement('m:t');t.text=text;r.append(t);e.append(r);sub.append(e)
    math.append(sub);return math

def write(p,text,bold=False,size=11):
    cursor=0
    for match in re.finditer(r'λ0|S11|S22|S21',text):
        if match.start()>cursor:
            run=p.add_run(text[cursor:match.start()]);run.bold=bold;run.font.size=Pt(size);run.font.name='Times New Roman'
        token=match.group();p._p.append(mathsub(token[0],token[1:],size));cursor=match.end()
    if cursor<len(text):
        run=p.add_run(text[cursor:]);run.bold=bold;run.font.size=Pt(size);run.font.name='Times New Roman'

def para(text='',style=None,size=11,bold=False,after=5):
    p=doc.add_paragraph(style=style);write(p,text,bold,size);p.paragraph_format.space_after=Pt(after);return p

def table(headers,rows,widths,size=10):
    t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    total=round(CONTENT*1440)
    sizes=[round(total*x/sum(widths))for x in widths];sizes[-1]=total-sum(sizes[:-1])
    pr=t._tbl.tblPr;tw=pr.find(qn('w:tblW'));tw.set(qn('w:type'),'dxa');tw.set(qn('w:w'),str(total))
    grid=t._tbl.tblGrid
    for col,width in zip(grid,sizes):col.set(qn('w:w'),str(width))
    borders=OxmlElement('w:tblBorders')
    for side in ('top','left','bottom','right','insideH','insideV'):
        b=OxmlElement('w:'+side)
        for key,val in {'val':'single','sz':'4','color':'B0B0B0'}.items():b.set(qn('w:'+key),val)
        borders.append(b)
    pr.append(borders)
    for vals in rows:t.add_row()
    for j,(row,vals)in enumerate(zip(t.rows,[headers]+rows)):
        trpr=row._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
        if j==0:trpr.append(OxmlElement('w:tblHeader'))
        for k,(cell,value)in enumerate(zip(row.cells,vals)):
            cell.width=Inches(sizes[k]/1440);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcpr=cell._tc.get_or_add_tcPr();margins=OxmlElement('w:tcMar')
            for side,amount in [('top',65),('bottom',65),('left',75),('right',75)]:
                m=OxmlElement('w:'+side);m.set(qn('w:w'),str(amount));m.set(qn('w:type'),'dxa');margins.append(m)
            tcpr.append(margins)
            if j==0 or (j==len(rows)and str(vals[0]).startswith('This work')):
                sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E7E7E7'if j==0 else'F4F4F4');tcpr.append(sh)
            p=cell.paragraphs[0];p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0);p.paragraph_format.line_spacing=1.02
            write(p,str(value),bold=(j==0),size=size)
    return t

para('Novelty Analysis and Results Comparison','Title',15,True,7)
p=para('Final single-ended dual-polarized FR4 antenna for 5G NR n78',size=11,after=8);p.alignment=WD_ALIGN_PARAGRAPH.CENTER
para('The design combines a passive mirror conductor with a −0.45 mm printed patch offset and a 6.0 mm port-1 stub. Its strongest contribution is the controlled reduction of residual coupling while retaining two single-ended coax inputs, a 3 × 3 metasurface and an all-FR4 board stack.',after=7)
para('Table 1  Published performance and the position of the final design','Caption',10,True,4)
rows=[
 ['Liu et al. (2021) [1]\n4 × 4 metasurface; differential feeds','36% impedance bandwidth','53 dB reported','Gain NR;\n0.05 λ0','A similar isolation level already exists. Our single-ended input arrangement is the distinction; their bandwidth and profile are stronger.'],
 ['Ta et al. (2021) [2]\nDifferentially fed metasurface','2.93–3.90 GHz; 28.4%','>43 dB M','>8 dBi M;\nheight ≈8 mm','Our higher nominal isolation figure needs no differential network. Their prototype is wider-band and thinner, with comparable gain.'],
 ['Chen et al. (2023) [3]\nSlot feed, balun and multiple decoupling features','3.3–3.8 GHz; full n78','>52 dB S;\n45 dB M','Gain NR;\n0.08 λ0','Our 53.96 dB simulated figure is only modestly above their simulated floor. They already demonstrate measured n78 operation.'],
 ['Guo et al. (2023) [4]\nHybrid feed; 5 × 5 metasurface','3.24–3.66 GHz; 12%*','>35 dB summary*','5.32 dBi at 3.5 GHz;\n0.18 λ0 reported','Our model covers all n78 with higher predicted gain. Only nine metasurface cells are used; this does not establish a smaller overall antenna.'],
 ['Zhang et al. (2026) [5]\nSingle-ended; 3 × 3 filtering metasurface','3.30–4.05 GHz; 20.41%','>32 dB reported','Gain NR;\n0.045 λ0','Closest architectural precedent. Our joint compensation targets greater isolation; their much lower profile and integrated filtering remain advantages.'],
 ['Ciydem and Miran (2021) [6]\nHybrid slot/probe feeds','40.7% / 35.6%; full n78','>47 dB reported','Gain NR here;\n10.6 mm','Their bandwidth and >22 dB front-to-back ratio are stronger at similar height. Our board outline is 70 × 70 mm versus their 110 × 110 mm.'],
 ['This work\nTwo single-ended coax feeds; mirror conductor plus patch offset','P1: 20.1%;\nP2: 25.9%;\nfull 3.3–3.8 GHz','53.96 dB S;\n53.24 dB on stricter mesh','7.66–8.77 dBi S;\n10.9 mm board stack\n(0.127 λ0 at 3.5 GHz)','86.2–90.2% radiation efficiency in the hardware model. A strong isolation/feed-integration result; a prototype is still required.'],
]
table(['Study and architecture','Matched band / bandwidth','Isolation','Gain and profile','Where our design stands'],rows,[1.43,1.0,.74,1.08,2.32],10.5)
p=para('M = explicitly measured; S = simulated; NR = not reported in the abstract consulted. Other values retain the authors’ reported status. Heights use different wavelength definitions; Ta’s height is calculated from 0.078 wavelengths at 2.93 GHz. Our 70 × 70 × 10.9 mm board envelope excludes protruding conductors, connectors and hardware.',size=9.5,after=4)
p.paragraph_format.space_before=Pt(4)
para('* Guo’s abstract/Table 2 report 12% and >35 dB; Section 3 instead describes measured coverage near 3.35–3.70 GHz and isolation better than about 30 dB. These summary figures should not be treated as a consistent measured minimum.',size=9.3,after=0)

doc.add_page_break()
para('Novelty Assessment and Supporting Evidence','Heading 1',13,True,6)
para('The defensible candidate contribution is the specific combination of a grounded passive mirror conductor and a compensating printed patch offset in this single-ended slot-coupled metasurface stack. Metasurfaces, aperture coupling, differential isolation and passive feed balancing are established ideas [1–7]. The comparison supports an engineering contribution; it does not establish a universal first-use claim.',size=10.5,after=6)
table(['Aspect','Evidence in the released design','Assessment'],[
 ['Combined compensation','At the same 6.0 mm stub, the mirror and offset together improve minimum n78 isolation from 45.76 to 53.96 dB.','Strongest specific contribution: an 8.20 dB simulated improvement with input matching changing by less than 0.25 dB across the controls.'],
 ['Feed and materials','Two single-ended coax ports; no differential network or balun; three FR4 boards with air-facing copper.','Useful integration of known methods. FR4, a 3 × 3 metasurface or single-ended feeding alone should not be claimed as new [4–6].'],
 ['Numerical and assembly evidence','Stricter converged mesh: 53.24 dB. Nineteen geometry/material cases: minimum isolation 50.59–56.19 dB.','Supports robustness within the tested cases. The 55.42 dB alternative mesh path is not converged; sensitivity ranges are not confidence bounds.'],
], [1.12,2.57,2.88],10)
para('Table 2  Controlled feature comparison with the same released feed stub','Caption',10,True,4)
table(['Mirror conductor','Patch offset','Worst S11 / S22 in n78','Minimum isolation'],[
 ['Absent','0 mm','−11.60 / −14.03 dB','45.76 dB'],
 ['Present','0 mm','−11.77 / −13.97 dB','48.26 dB'],
 ['Absent','−0.45 mm','−11.54 / −13.97 dB','47.72 dB'],
 ['Present','−0.45 mm','−11.71 / −13.85 dB','53.96 dB'],
], [1.25,1.0,2.50,1.82],10)
p=para('Practical standing. Both ports cover n78, with maximum VSWR about 1.70/1.51. Broadside XPD is at least 48.2 dB, but the worst local ratio within the principal-plane half-power beam is 19.4 dB. The unbacked front-to-back ratio is 9.6–13.3 dB. The narrowest tested matching margin is only 0.24 dB, so production air gaps remain specified to ±0.1 mm. These limitations preclude a claim of superiority in every metric.',size=10.5,after=5)
p.paragraph_format.space_before=Pt(4)
para('Conclusion. The design stands out most clearly for its demonstrated combination of passive geometric compensation and single-ended high isolation. Fabricated four-way controls and repeated cable-controlled measurements are needed to confirm the 8.20 dB benefit and establish comparisons with measured prototypes.',size=10.5,after=6)
para('References','Heading 1',11,True,3)
refs=[
 ('1','S. Liu et al., “High isolation and low cross-polarization of low-profile dual-polarized antennas via metasurface mode optimization,” IEEE TAP 69(5), 2999–3004, 2021.','10.1109/TAP.2020.3030107'),
 ('2','S. X. Ta et al., “Broadband dual-polarized antenna using metasurface for full-duplex applications,” IEEE AWPL 20(2), 254–258, 2021.','10.1109/LAWP.2020.3047231'),
 ('3','J. H. Chen et al., “A low-profile dual-polarized patch antenna with simple feed and multiple decoupling techniques,” IEEE AWPL 22(8), 1883–1887, 2023.','10.1109/LAWP.2023.3268344'),
 ('4','H. Guo et al., “A hybrid-fed dual-polarized patch antenna with metasurface coverage for 5G applications,” PIER Letters 111, 121–129, 2023.','10.2528/PIERL23040403'),
 ('5','X. Zhang et al., “A metasurface-based dual-polarized filtering antenna with high isolation and wide out-of-band suppression,” IEEE AWPL 25(3), 1169–1173, 2026.','10.1109/LAWP.2025.3650577'),
 ('6','M. Ciydem and E. A. Miran, “A low-profile hybrid-fed dual-polarized antenna with high isolation and high cross-polar discrimination,” ACES Journal 36(9), 1164–1172, 2021.','10.47037/2021.aces.j.36097'),
 ('7','G. Wolosinski et al., “High-performance balun for a dual-polarized dipole antenna,” IET Microwaves Antennas and Propagation, 2019.','10.1049/iet-map.2018.5294'),
]
for number,title,doi in refs:
    p=para('['+number+'] '+title+' doi:'+doi,size=9,after=2)
    p.paragraph_format.line_spacing=1.0;p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
para('Project evidence: Iteration_3_Symmetry/results/phase7/p9_final; results/g6; results/release_validation.json. Literature checked 24 October 2026.',size=8.5,after=0)
doc.save(OUT)
(WORK/'content_record.json').write_text(json.dumps({'output':str(OUT),'comparators':6,'references':refs,'purpose':'Two-page standalone supplement; main report unchanged','final_design':'6.0 mm stub, −0.45 mm patch offset, mirror conductor','critical_literature_note':'Guo abstract and measured-results section disagree'},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(str(OUT))
