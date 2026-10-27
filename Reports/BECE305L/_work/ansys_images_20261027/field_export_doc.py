from pypdf import PdfReader
p=PdfReader(r'S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\Help\HFSS\HFSSScriptingGuide.pdf')
def walk(xs):
 for x in xs:
  if isinstance(x,list):walk(x)
  elif x.title in ['ExportPlotImageToFile','ExportPlotImageWithViewToFile','UpdateAllFieldsPlots','UpdateQuantityFieldsPlots']:
   n=p.get_destination_page_number(x);print(x.title,n+1)
   for i in range(n,n+2):print(p.pages[i].extract_text())
walk(p.outline)
