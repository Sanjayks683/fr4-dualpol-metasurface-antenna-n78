from pathlib import Path
import re,json
src=Path(r'_sym_work/Sym_p9_final.aedt');txt=src.read_text(errors='replace')
parts=txt.split("$begin 'GeometryPart'")[1:]
out=[]
for p in parts:
 att=p.split("$end 'Attributes'")[0]
 name=re.search(r"Name='([^']+)'",att);mat=re.search(r"MaterialValue='([^']+)'",att)
 if name:
  d={'name':name.group(1),'material':mat.group(1) if mat else None}
  if name.group(1) in ['Air_Box','Port1_Coax_Shield','Port2_Coax_Shield','Dummy_Coax_Shield','Port1_Via_1','Port2_Via_1']:
   d['first_operation']=p.split("$begin 'Operation'")[1].split("$end 'Operation'")[0][:2300]
  out.append(d)
path=Path('Reports/BECE305L/_work/verify_report_20261028/model_parts.json');path.write_text(json.dumps(out,indent=2))
print('OBJECTS',len(out))
for x in out:
 if 'first_operation' in x:print(json.dumps(x,indent=2))
print('MATERIALS',[(x['name'],x['material']) for x in out if x['name'].startswith(('Port','Dummy'))])
