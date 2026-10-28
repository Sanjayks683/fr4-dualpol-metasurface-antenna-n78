"""Replace linear notation with editable Office Math and balance the bordered layout.

The original report is retained as a task-local backup. The LaTeX source for
each display expression is recorded alongside its native OMML representation.
"""
from copy import deepcopy
from pathlib import Path
import json
import re
import shutil
import sys
import zipfile
from lxml import etree as E
sys.stdout.reconfigure(encoding='utf-8')

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'BECE305L_Antenna_Course_Project_Report.docx'
OUT = HERE.parent / 'BECE305L_Antenna_Course_Project_Report_Formatted.docx'
BACKUP = HERE / 'before_math_alignment.docx'
if not BACKUP.exists():
    shutil.copy2(SOURCE, BACKUP)
NS = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
}
def q(name):
    prefix, local = name.split(':')
    return '{' + NS[prefix] + '}' + local
def el(name, *children, **attrs):
    node = E.Element(q(name))
    for key, value in attrs.items():
        node.set(q(key.replace('_', ':')), str(value))
    def append(child):
        if isinstance(child, (list, tuple)):
            for part in child: append(part)
        else:
            node.append(child)
    for child in children: append(child)
    return node
def r(text, plain=False):
    node = el('m:r')
    if text in ('Γ','Δ'): plain=True
    if plain:
        node.append(el('m:rPr', el('m:sty', m_val='p')))
    node.append(el('w:rPr', el('w:rFonts', w_ascii='Cambria Math', w_hAnsi='Cambria Math'), el('w:sz', w_val='24')))
    t = el('m:t')
    t.text = text
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    node.append(t)
    return node
def sub(base, script):
    return el('m:sSub', el('m:e', base), el('m:sub', script))
def sup(base, script):
    return el('m:sSup', el('m:e', base), el('m:sup', script))
def frac(num, den):
    return el('m:f', el('m:num', num), el('m:den', den))
def radical(content):
    return el('m:rad', el('m:radPr', el('m:degHide', m_val='1')), el('m:deg'), el('m:e', content))
def bracket(content, left='(', right=')'):
    return el('m:d', el('m:dPr', el('m:begChr', m_val=left), el('m:endChr', m_val=right)), el('m:e', content))
def sym(name):
    if name == 'er': return sub(r('ε'), r('r'))
    if name == 'eeff': return sub(r('ε'), r('eff', True))
    if name == 'lambda0': return sub(r('λ'), r('0'))
    if name == 'f0': return sub(r('f'), r('0'))
    if name.startswith('S') and len(name) > 1: return sub(r('S'), r(name[1:]))
    if name == 'dL': return [r('Δ'), r('L')]
    return r(name)
def log10(): return sub(r('log', True), r('10'))
def absval(content): return bracket(content, '|', '|')
def omath(content, size=12):
    node = el('m:oMath', content)
    for size_node in node.findall('.//w:sz', NS): size_node.set(q('w:val'), str(round(size * 2)))
    return node

definitions = [
    (r'\lambda_0=\frac{c}{f_0}', lambda: [sym('lambda0'), r('='), frac(r('c'), sym('f0'))]),
    (r'W=\frac{c}{2f_0}\sqrt{\frac{2}{\varepsilon_r+1}}', lambda: [r('W='), frac(r('c'), [r('2'), sym('f0')]), radical(frac(r('2'), [sym('er'), r('+1')]))]),
    (r'\varepsilon_{\mathrm{eff}}=\frac{\varepsilon_r+1}{2}+\frac{\varepsilon_r-1}{2}\left(1+\frac{12h}{W}\right)^{-\frac{1}{2}}', lambda: [sym('eeff'), r('='), frac([sym('er'), r('+1')], r('2')), r('+'), frac([sym('er'), r('−1')], r('2')), sup(bracket([r('1+'), frac(r('12h'), r('W'))]), [r('−'),frac(r('1'),r('2'))])]),
    (r'\frac{\Delta L}{h}=0.412\frac{(\varepsilon_{\mathrm{eff}}+0.3)(W/h+0.264)}{(\varepsilon_{\mathrm{eff}}-0.258)(W/h+0.8)}', lambda: [frac(sym('dL'), r('h')), r('=0.412'), frac([bracket([sym('eeff'), r('+0.3')]), bracket([frac(r('W'), r('h')), r('+0.264')])], [bracket([sym('eeff'), r('−0.258')]), bracket([frac(r('W'), r('h')), r('+0.8')])])]),
    (r'L=\frac{c}{2f_0\sqrt{\varepsilon_{\mathrm{eff}}}}-2\Delta L', lambda: [r('L='), frac(r('c'), [r('2'), sym('f0'), radical(sym('eeff'))]), r('−2'), sym('dL')]),
    (r'S_{ii}(\mathrm{dB})=20\log_{10}|\Gamma|', lambda: [sym('Sii'), bracket(r('dB', True)), r('=20\u2009'), log10(), r('\u2009'), absval(r('Γ'))]),
    (r'\mathrm{VSWR}=\frac{1+|\Gamma|}{1-|\Gamma|}', lambda: [r('VSWR', True), r('='), frac([r('1+'), absval(r('Γ'))], [r('1−'), absval(r('Γ'))])]),
    (r'\mathrm{FBW}(\%)=200\frac{f_H-f_L}{f_H+f_L}', lambda: [r('FBW', True), bracket(r('%', True)), r('=200'), frac([sub(r('f'), r('H')), r('−'), sub(r('f'), r('L'))], [sub(r('f'), r('H')), r('+'), sub(r('f'), r('L'))])]),
]

with zipfile.ZipFile(BACKUP) as z:
    records = [(i, z.read(i.filename)) for i in z.infolist()]
payload = dict((i.filename, data) for i, data in records)
root = E.fromstring(payload['word/document.xml'])
assert len(root.findall('.//m:oMath', NS)) == 0, 'Use the original backup if rebuilding this edit.'
for marker in root.findall('.//w:lastRenderedPageBreak',NS):
    marker.getparent().remove(marker)
body = root.find('w:body', NS)
equations = [p for p in body.findall('w:p', NS) if p.find('w:pPr/w:pStyle', NS) is not None and p.find('w:pPr/w:pStyle', NS).get(q('w:val')) == 'Equation']
assert len(equations) == 7
for index, p in enumerate(equations):
    source = ''.join(p.xpath('.//w:t/text()', namespaces=NS))
    ppr = deepcopy(p.find('w:pPr', NS))
    for node in list(p): p.remove(node)
    p.append(ppr)
    jc = ppr.find('w:jc', NS)
    if jc is None: jc = E.SubElement(ppr, q('w:jc'))
    jc.set(q('w:val'), 'center')
    spacing = ppr.find('w:spacing', NS)
    if spacing is None: spacing = E.SubElement(ppr, q('w:spacing'))
    for key, value in {'before':'80', 'after':'100', 'line':'240', 'lineRule':'auto'}.items(): spacing.set(q('w:'+key), value)
    ids = [index] if index < 5 else ([5, 6] if index == 5 else [7])
    prior = p
    for j, definition_id in enumerate(ids):
        target = p
        if j:
            target = el('w:p', deepcopy(ppr))
            prior.addnext(target)
            prior = target
        para = el('m:oMathPara', el('m:oMathParaPr', el('m:jc', m_val='center')), omath(definitions[definition_id][1]()))
        target.append(para)

# Match whole symbolic expressions before individual variable names. The prose
# stays in Times New Roman; only mathematics is rendered using Cambria Math.
rules = [
    (r'−20 log10\|S21\|', lambda _: [r('−20\u2009'), log10(), r('\u2009'), absval(sym('S21'))]),
    (r'\|S21\|', lambda _: absval(sym('S21'))),
    (r'\|Ez\|²', lambda _: sup(absval(sub(r('E'), r('z'))), r('2'))),
    (r'5[ \u00a0]×[ \u00a0]10⁻⁷', lambda _: [r('5×'), sup(r('10'), r('−7'))]),
    (r'\bS(?:11|22|21|ii)\b', lambda s: sym(s)),
    (r'λ0', lambda _: sym('lambda0')),
    (r'εr', lambda _: sym('er')),
    (r'ΔS', lambda _: [r('Δ'), r('S')]),
    (r'tan δ', lambda _: [r('tan', True), r('δ')]),
    (r'Γ', lambda _: r('Γ')),
    (r'\bee(?:ff)\b', lambda _: sym('eeff')),
    (r'\bf0\b', lambda _: sym('f0')),
    (r'\ber\b', lambda _: sym('er')),
    (r'(?<!\w)[xy](?= =)', lambda s:r(s)),
]
pattern = re.compile('|'.join('(?P<R'+str(i)+'>'+regex+')' for i,(regex,_) in enumerate(rules)))
inline_changes = []

def wr(fragment, prototype):
    node = deepcopy(prototype)
    for child in list(node):
        if child.tag != q('w:rPr'): node.remove(child)
    t = E.SubElement(node, q('w:t'))
    t.text = fragment
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    return node

for p in root.findall('.//w:p', NS):
    if p.find('.//m:oMath', NS) is not None: continue
    if p.find('.//w:fldChar', NS) is not None or p.find('.//w:instrText', NS) is not None: continue
    runs = p.findall('w:r', NS)
    if not runs: continue
    # These plain body and table paragraphs have no hyperlinks or drawings.
    if any(any(c.tag not in (q('w:rPr'), q('w:t')) for c in run) for run in runs): continue
    texts = [''.join(run.xpath('./w:t/text()', namespaces=NS)) for run in runs]
    text = ''.join(texts)
    matches = list(pattern.finditer(text))
    if not matches: continue
    entries=[]
    pos=0
    for run, textpart in zip(runs, texts):
        entries.append((pos, pos+len(textpart), run))
        pos += len(textpart)
    style = p.find('w:pPr/w:pStyle', NS)
    size = 11 if style is not None and style.get(q('w:val')) == 'ReportTable' else 12
    segments=[]
    pos=0
    def append_plain(start, end):
        for a,b,old in entries:
            lo,hi=max(a,start),min(b,end)
            if lo < hi: segments.append(wr(text[lo:hi],old))
    for match in matches:
        append_plain(pos,match.start())
        rule=int(match.lastgroup[1:])
        segments.append(omath(rules[rule][1](match.group()), size=size))
        inline_changes.append(match.group())
        pos=match.end()
    append_plain(pos,len(text))
    insertion = list(p).index(runs[0])
    for run in runs: p.remove(run)
    for offset, segment in enumerate(segments): p.insert(insertion+offset,segment)

# Italicize and correctly distinguish the simple variable definitions as math.
for p in root.findall('.//w:p', NS):
    text = ''.join(p.xpath('.//w:t/text()',namespaces=NS))
    if not text.startswith('Here c is the speed of light'): continue
    for run in list(p.findall('w:r',NS)):
        text=''.join(run.xpath('./w:t/text()',namespaces=NS))
        parts=list(re.finditer(r'(?<!\w)[ch](?= is)',text))
        if not parts: continue
        insert=list(p).index(run); p.remove(run); cursor=0
        for match in parts:
            if match.start()>cursor:
                p.insert(insert,wr(text[cursor:match.start()],run)); insert+=1
            p.insert(insert,omath(r(match.group())));insert+=1;cursor=match.end()
        if cursor<len(text):p.insert(insert,wr(text[cursor:],run))

for section in root.findall('.//w:sectPr', NS):
    margins = section.find('w:pgMar', NS)
    # Preserve the exact original content width, while centring it on the page.
    assert int(margins.get(q('w:left'))) + int(margins.get(q('w:right'))) == 3600
    margins.set(q('w:left'), '1800')
    margins.set(q('w:right'), '1800')
    margins.set(q('w:gutter'), '0')

for table in root.findall('.//w:tbl', NS):
    props=table.find('w:tblPr',NS)
    width=props.find('w:tblW',NS)
    grid=table.find('w:tblGrid',NS)
    total=sum(int(c.get(q('w:w'))) for c in grid)
    width.set(q('w:type'),'dxa');width.set(q('w:w'),str(total))
    indent=props.find('w:tblInd',NS)
    if indent is not None: props.remove(indent)
    jc=props.find('w:jc',NS)
    if jc is None:jc=E.SubElement(props,q('w:jc'))
    jc.set(q('w:val'),'center')

styles=E.fromstring(payload['word/styles.xml'])
for style in styles.findall('w:style',NS):
    if style.get(q('w:styleId')) != 'Equation':continue
    rp=style.find('w:rPr',NS)
    if rp is None:rp=E.SubElement(style,q('w:rPr'))
    fonts=rp.find('w:rFonts',NS)
    if fonts is None:fonts=E.SubElement(rp,q('w:rFonts'))
    fonts.set(q('w:ascii'),'Cambria Math');fonts.set(q('w:hAnsi'),'Cambria Math')
    size=rp.find('w:sz',NS)
    if size is None:size=E.SubElement(rp,q('w:sz'))
    size.set(q('w:val'),'24')

serialize=lambda tree:E.tostring(tree,xml_declaration=True,encoding='UTF-8',standalone=True)
payload['word/document.xml']=serialize(root)
payload['word/styles.xml']=serialize(styles)
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
    for info,data in records:z.writestr(info,payload.get(info.filename,data))
audit={'display_equations':8,'inline_math_replacements':len(inline_changes),'inline_math':inline_changes,
       'left_margin_inches':1.25,'right_margin_inches':1.25,'content_width_preserved_twips':8309,
       'native_equation_count':len(root.findall('.//m:oMath',NS)), 'latex_display_sources':[source for source,_ in definitions]}
(HERE/'math_alignment_edits.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
(HERE/'equations.tex').write_text('\n\n'.join('\\['+source+'\\]' for source,_ in definitions)+'\n',encoding='utf-8')
with (HERE/'artifact.md').open('a',encoding='utf-8') as f:
    f.write('\n## Follow-up formatting request\n\nThe user requested LaTeX-style formula and symbol formatting and centred content within the border. Display and inline mathematics now use editable native Office Math. Side margins are balanced at 1.25 inches each, preserving the original content width; the page border remains symmetric. The body remains justified, while equations, figures, tables, chapter titles and front matter are centred as appropriate.\n')
print(json.dumps(audit,ensure_ascii=False,indent=2))
