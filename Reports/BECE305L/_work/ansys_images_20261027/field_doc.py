from pypdf import PdfReader
p=PdfReader(r'S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\Help\HFSS\HFSSScriptingGuide.pdf')
for i in range(1488,1497):print('PAGE',i+1,p.pages[i].extract_text())
