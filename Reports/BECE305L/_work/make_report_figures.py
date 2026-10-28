"""Readable report-size scientific figures from the released HFSS exports.

Uses the managed Python runtime, NumPy and ReportLab; no design files are changed.
"""
from pathlib import Path
import importlib.util
import json
import math
import re
import sys

import numpy as np
import pypdfium2 as pdfium
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
I3 = ROOT / "Iteration_3_Symmetry"
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else HERE / "figures"
OUT.mkdir(exist_ok=True)
for name, fn in (("TNR", "times.ttf"), ("TNR-B", "timesbd.ttf"), ("TNR-I", "timesi.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(Path(r"C:\Windows\Fonts") / fn)))

spec = importlib.util.spec_from_file_location("audit_readers", I3 / "audit_20261017/audit_results.py")
readers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(readers)
FINAL = I3 / "results/phase7/p9_final"
f, s, _ = readers.read_s2p(FINAL / "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p")
m = json.loads((FINAL / "metrics_Iteration1_FR4.json").read_text())
BLUE, RED, GREEN, GRAY = "#1f5fae", "#b54824", "#28754d", "#5a6068"
W = 414


def start(name, h):
    return canvas.Canvas(str(OUT / (name + ".pdf")), pagesize=(W, h))


def finish(c, name):
    c.save()
    doc = pdfium.PdfDocument(str(OUT / (name + ".pdf")))
    doc[0].render(scale=3.0).to_pil().save(OUT / (name + ".png"))
    doc.close()


def label(c, x, y, text, size=11, bold=False, align="left", color="#000000"):
    c.setFillColor(colors.HexColor(color))
    if re.search(r'\bS(?:11|22|21)\b',text):
        fragments=[]
        pos=0
        for match in re.finditer(r'\bS(11|22|21)\b',text):
            if match.start()>pos:fragments.append((text[pos:match.start()],"TNR-B" if bold else "TNR",size,0))
            fragments.extend([('S','TNR-I',size,0),(match.group(1),'TNR',size*.72,-size*.18)])
            pos=match.end()
        if pos<len(text):fragments.append((text[pos:],"TNR-B" if bold else "TNR",size,0))
        width=sum(pdfmetrics.stringWidth(s,font,pt) for s,font,pt,_ in fragments)
        pen=x-width/2 if align=='center' else x-width if align=='right' else x
        for s,font,pt,rise in fragments:
            c.setFont(font,pt);c.drawString(pen,y+rise,s)
            pen+=pdfmetrics.stringWidth(s,font,pt)
        return
    c.setFont("TNR-B" if bold else "TNR", size)
    getattr(c, {"left": "drawString", "center": "drawCentredString", "right": "drawRightString"}[align])(x, y, text)


def axes(c, box, xr, yr, xt, yt, xlabel, ylabel, title=None, band=False):
    x, y, w, h = box
    X = lambda v: x + w * (v - xr[0]) / (xr[1] - xr[0])
    Y = lambda v: y + h * (v - yr[0]) / (yr[1] - yr[0])
    if band:
        c.setFillColor(colors.HexColor("#f3efe4"))
        c.rect(X(3.3), y, X(3.8) - X(3.3), h, fill=1, stroke=0)
    c.setLineWidth(0.35)
    c.setStrokeColor(colors.HexColor("#d4d4d4"))
    for v in xt:
        c.line(X(v), y, X(v), y + h)
        label(c, X(v), y - 14, f"{v:g}", 10, align="center")
    for v in yt:
        c.line(x, Y(v), x + w, Y(v))
        label(c, x - 6, Y(v) - 3, f"{v:g}", 10, align="right")
    c.setStrokeColor(colors.black)
    c.setLineWidth(0.65)
    c.rect(x, y, w, h)
    label(c, x + w / 2, y - 30, xlabel, 11, align="center")
    c.saveState()
    c.translate(x - 37, y + h / 2)
    c.rotate(90)
    label(c, 0, 0, ylabel, 11, align="center")
    c.restoreState()
    if title:
        label(c, x, y + h + 12, title, 11, True)
    return X, Y


def curve(c, box, X, Y, xx, yy, color=BLUE, dash=None, width=1.4):
    c.saveState()
    cl = c.beginPath()
    cl.rect(*box)
    c.clipPath(cl, stroke=0, fill=0)
    c.setStrokeColor(colors.HexColor(color))
    c.setLineWidth(width)
    c.setDash(dash or [])
    p = c.beginPath()
    for i, (a, b) in enumerate(zip(xx, yy)):
        (p.moveTo if i == 0 else p.lineTo)(X(a), Y(b))
    c.drawPath(p)
    c.restoreState()


def legend(c, entries, y, x=57, step=165):
    for i, (text, color, dash) in enumerate(entries):
        px = x + (i % 2) * step
        py = y - (i // 2) * 15
        c.setStrokeColor(colors.HexColor(color))
        c.setLineWidth(1.5)
        c.setDash(dash or [])
        c.line(px, py + 3, px + 22, py + 3)
        c.setDash([])
        label(c, px + 27, py, text, 10)


# Figure 3.1: plan and stack, deliberately schematic in the vertical dimension.
c = start("geometry", 330)
label(c, 104, 312, "(a) Plan view", 12, True, "center")
label(c, 309, 312, "(b) Layer stack", 12, True, "center")
cx, cy, scale = 103, 181, 2.25
def xy(a, b): return cx + a * scale, cy + b * scale
def rect(a, b, w, h, fill, stroke="#000000", dash=None):
    c.setFillColor(colors.HexColor(fill)); c.setStrokeColor(colors.HexColor(stroke)); c.setDash(dash or [])
    c.rect(*xy(a, b), w * scale, h * scale, fill=1, stroke=1); c.setDash([])
rect(-35, -35, 70, 70, "#f5f5f5")
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        rect(i*9.5-4.5, j*10-4.75, 9, 9.5, "#e7edf3", "#8c9cad")
c.setStrokeColor(colors.HexColor("#9b6a10")); c.setLineWidth(1.2)
c.rect(*xy(-15.075, -13.5), 29.25*scale, 27*scale, fill=0, stroke=1)
rect(-0.75, -14.625, 1.5, 17.25, "#303030")
for arm_y in (-14.625, 2.625):
    rect(-1, arm_y-0.75, 2, 1.5, "#303030")
rect(-10.75, 8.25, 21.5, 1.5, "#303030")
rect(-9.5, -6.765, 15.5, 1.53, "#1f5fae", "#1f5fae")
rect(-0.765, 5.25, 1.53, 8.75, "#b54824", "#b54824")
rect(-45, -7.1, 34.5, 2.2, "#9ea3a8")
rect(10.5, -7.1, 34.5, 2.2, "#d4d8dc")
rect(-1.1, 15, 2.2, 30, "#9ea3a8")
c.setStrokeColor(colors.black);c.setDash([2,2]);c.line(*xy(0,-35),*xy(0,35));c.setDash([])
label(c, 1, 157, "P1", 10, True)
label(c, 114, 285, "P2", 10, True)
label(c, 154, 157, "Mirror rod", 9)
label(c, 103, 88, "70 mm", 10, align="center")
label(c, 103, 72, "Patch offset x = -0.45 mm", 10, align="center")
label(c, 103, 57, "3 x 3 metasurface above patch", 10, align="center")
# Stack diagram and labels, with deliberate vertical spacing for readability.
sy = 110
layers=[("Feed board",12,"#d9e4cf","0.8 mm"),("Ground to patch air gap",48,None,"4.0 mm"),
        ("Patch board",12,"#d9e4cf","0.8 mm"),("Patch to metasurface air gap",52,None,"4.5 mm"),
        ("Metasurface board",12,"#d9e4cf","0.8 mm")]
for name,h,fill,value in layers:
    c.setStrokeColor(colors.black);c.setLineWidth(.6)
    if fill:
        c.setFillColor(colors.HexColor(fill));c.rect(240,sy,160,h,fill=1)
        label(c,320,sy+3,name+"  "+value,9,align="center")
    else:
        label(c,320,sy+h/2+5,name.replace("Ground to patch ","G-P ").replace("Patch to metasurface ","P-MS "),9,align="center")
        label(c,320,sy+h/2-9,value,10,align="center")
    sy+=h
label(c,320,94,"Copper faces the adjacent air gap",9,align="center")
label(c,320,78,"Total board stack 10.9 mm",10,True,"center")
label(c,207,20,"Plan dimensions are to scale; vertical spacing is schematic.",10,align="center")
finish(c,"geometry")

# Figure 3.2: model-to-validation design sequence.
c=start("workflow",190)
steps=["Set n78 and 50 ohm targets","Synthesize feed and patch","Build the coupled HFSS model",
       "Tune stub and compensation","Check mesh and tolerances","Release boards and test plan"]
for i,t in enumerate(steps):
    col=i%3;row=i//3;x=6+col*138;y=112-row*82
    c.setFillColor(colors.HexColor("#f3f3f3"));c.setStrokeColor(colors.black);c.roundRect(x,y,127,48,4,fill=1)
    words=t.split();cut=(len(words)+1)//2
    label(c,x+63.5,y+28," ".join(words[:cut]),10.5,align="center")
    label(c,x+63.5,y+13," ".join(words[cut:]),10.5,align="center")
    if col<2:
        c.line(x+127,y+24,x+137,y+24);c.line(x+137,y+24,x+133,y+27);c.line(x+137,y+24,x+133,y+21)
c.setStrokeColor(colors.black);c.setLineWidth(0.75)
link=c.beginPath();link.moveTo(345.5,112);link.lineTo(345.5,95);link.lineTo(69.5,95);link.lineTo(69.5,78)
c.drawPath(link);c.line(69.5,78,66.5,83);c.line(69.5,78,72.5,83)
label(c,207,9,"Dimensions are iterated when matching or robustness checks fail.",10,align="center")
finish(c,"workflow")

c=start("sparameters",370)
for box,xr,yr,yt,title,series in [((51,212,351,103),(2.8,4.2),(-40,0),[-40,-30,-20,-10,0],"(a) Input matching",[("S11",s[:,0],BLUE,[]),("S22",s[:,3],RED,[5,3])]),
    ((51,54,351,103),(2.8,4.2),(-70,-30),[-70,-60,-50,-40,-30],"(b) Interport coupling",[("S21",s[:,1],GREEN,[])])]:
    X,Y=axes(c,box,xr,yr,[2.8,3.0,3.3,3.5,3.8,4.0,4.2],yt,"Frequency (GHz)","S parameter (dB)",title,True)
    for name,v,color,dash in series: curve(c,box,X,Y,f,readers.db(v),color,dash)
legend(c,[("S11 port 1",BLUE,[]),("S22 port 2",RED,[5,3])],354)
label(c,207,8,"Shading denotes n78, 3.3 to 3.8 GHz; lower panel shows S21.",10,align="center")
finish(c,"sparameters")

c=start("vswr",240)
box=(51,50,351,153)
X,Y=axes(c,box,(3.0,4.1),(1,3),[3.0,3.3,3.5,3.8,4.1],[1,1.5,2,2.5,3],"Frequency (GHz)","VSWR",band=True)
for v,color,dash in [(s[:,0],BLUE,[]),(s[:,3],RED,[5,3])]:
    curve(c,box,X,Y,f,(1+np.abs(v))/(1-np.abs(v)),color,dash)
legend(c,[("Port 1",BLUE,[]),("Port 2",RED,[5,3])],220)
finish(c,"vswr")

c=start("gain_efficiency",370)
for j,(key,yr,yt,ylab,title) in enumerate([("peak_realized_gain_dBi",(7,9.2),[7,7.5,8,8.5,9],"Realized gain (dBi)","(a) Peak realized gain"),
    ("radiation_efficiency_pct",(80,94),[80,85,90],"Radiation efficiency (%)","(b) Radiation efficiency")]):
    box=(51,215-j*162,351,104)
    X,Y=axes(c,box,(3.3,3.8),yr,[3.3,3.4,3.5,3.6,3.7,3.8],yt,"Frequency (GHz)",ylab,title)
    for p,color,dash in [("P1",BLUE,[]),("P2",RED,[5,3])]:
        curve(c,box,X,Y,m["far_field"][p]["freq_GHz"],m["far_field"][p][key],color,dash)
legend(c,[("Port 1",BLUE,[]),("Port 2",RED,[5,3])],354)
finish(c,"gain_efficiency")

c=start("patterns",400)
for j,port in enumerate(("P1","P2")):
    hdr,a=readers.csv_data(FINAL/("farfield_cuts_"+port+".csv"));th=a[:,0]
    box=(51,245-j*190,351,100)
    X,Y=axes(c,box,(-90,90),(-50,0),[-90,-60,-30,0,30,60,90],[-50,-40,-30,-20,-10,0],"Angle from broadside (degrees)","Normalized gain (dB)","Port "+str(j+1)+" at 3.5 GHz")
    for plane,phi,color in (("E",0 if port=="P1" else 90,BLUE),("H",90 if port=="P1" else 0,RED)):
        def col(q):return a[:,next(i for i,h in enumerate(hdr) if h.startswith(q+" [") and "Freq='3.5GHz'" in h and "Phi='%ddeg'"%phi in h)]
        et=col("re(rETheta)")+1j*col("im(rETheta)");ep=col("re(rEPhi)")+1j*col("im(rEPhi)")
        ph=np.deg2rad(phi);ex=et*np.cos(ph)-ep*np.sin(ph);ey=et*np.sin(ph)+ep*np.cos(ph)
        co,cross=(ex,ey) if port=="P1" else (ey,ex);total=np.abs(et)**2+np.abs(ep)**2
        cod=col("dB(RealizedGainTotal)")+10*np.log10(np.maximum(np.abs(co)**2/total,1e-15))
        cxd=col("dB(RealizedGainTotal)")+10*np.log10(np.maximum(np.abs(cross)**2/total,1e-15))
        curve(c,box,X,Y,th,cod-cod.max(),color,[])
        curve(c,box,X,Y,th,cxd-cod.max(),color,[2,2])
    legend(c,[("E plane co-pol",BLUE,[]),("H plane co-pol",RED,[]),("E plane cross-pol",BLUE,[2,2]),("H plane cross-pol",RED,[2,2])],box[1]+box[3]+45)
finish(c,"patterns")

c=start("ablation",255)
box=(51,54,351,146)
X,Y=axes(c,box,(3.3,3.8),(40,70),[3.3,3.4,3.5,3.6,3.7,3.8],[40,45,50,55,60,65,70],"Frequency (GHz)","Isolation (dB)")
variants=[("Neither",I3/"results/g6/g6_abl_neither.s2p",GRAY,[2,2]),
    ("Mirror only",I3/"results/g6/g6_abl_dummy.s2p",RED,[5,3]),
    ("Offset only",I3/"results/g6/g6_abl_offset.s2p",GREEN,[6,2,1,2]),
    ("Both features",FINAL/"DualPol_Patch_3p5GHz_Iteration1_FR4.s2p",BLUE,[])]
for name,p,color,dash in variants:
    ff,ss,_=readers.read_s2p(p);curve(c,box,X,Y,ff,-readers.db(ss[:,1]),color,dash)
legend(c,[(name,color,dash) for name,_,color,dash in variants],236)
finish(c,"ablation")

# Record reproducible report values, including the VSWR derived from raw data.
b=readers.mask(f)
data={"vswr_max":{p:float(((1+np.abs(s[:,i]))/(1-np.abs(s[:,i])))[b].max()) for p,i in (("P1",0),("P2",3))},
      "frequencies":[3.3,3.4,3.5,3.6,3.7,3.8],"sampled_network":[]}
for freq in data["frequencies"]:
    k=int(np.argmin(abs(f-freq)))
    data["sampled_network"].append([freq,float(readers.db(s[k,0])),float(readers.db(s[k,3])),float(-readers.db(s[k,1]))])
(HERE/"derived_report_values.json").write_text(json.dumps(data,indent=2)+"\n")
print("Report figures:",", ".join(p.name for p in OUT.glob("*.png")))
print("Derived VSWR:",data["vswr_max"])
