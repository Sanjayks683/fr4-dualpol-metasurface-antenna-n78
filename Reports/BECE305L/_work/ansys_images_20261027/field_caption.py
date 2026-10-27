import zipfile,lxml.etree as ET
p=r'Reports\BECE305L\BECE305L_Antenna_Course_Project_Report_Values_Updated.docx'
with zipfile.ZipFile(p) as z:r=ET.fromstring(z.read('word/document.xml'))
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
ps=[''.join(p.itertext()) for p in []]
for p in r.findall('.//w:body/w:p',ns):
 t=''.join(p.xpath('.//w:t/text()',namespaces=ns))
 if any(s in t.lower() for s in ['parity','field distribut','figure 4.5','normalis','normaliz']):print(t)
