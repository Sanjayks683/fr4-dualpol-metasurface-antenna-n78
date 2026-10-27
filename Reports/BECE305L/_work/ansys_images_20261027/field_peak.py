import numpy as np,json
from pathlib import Path
out={}
for p in (1,2):
 rows=[]
 for line in Path('Iteration_3_Symmetry/results/fields_p9/Ez_Port%d.fld'%p).read_text().splitlines():
  try:r=[float(v) for v in line.split()];rows.append(r) if len(r)>=5 else None
  except ValueError:pass
 a=np.array(rows);z=a[:,3]+1j*a[:,4];k=np.argmax(abs(z))
 out[str(p)]={'phase_deg':float(-np.angle(z[k],deg=True)),'peak_V_per_m':float(abs(z[k]))}
Path('Reports/BECE305L/_work/ansys_images_20261027/field_peak_parameters.json').write_text(json.dumps(out,indent=2))
print(out)
