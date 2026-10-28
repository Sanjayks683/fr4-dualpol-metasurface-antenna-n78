from pathlib import Path
import json,csv,numpy as np
R=Path(r'C:\Users\Slegion\Documents\Ansoft');O=R/'Reports/BECE305L/_work/verify_report_20261028';st=json.loads((O/'report_structure.json').read_text());results=[]
def check(name,actual,expected,tol):
 a=np.array(actual,float);e=np.array(expected,float);err=float(np.max(abs(a-e)))
 results.append({'check':name,'pass':bool(err<=tol),'max_error':err,'tolerance':tol,'actual':a.tolist(),'report':e.tolist()})
def net(p):
 hdr='';vals=[]
 for line in p.read_text().splitlines():
  s=line.strip()
  if s.startswith('#'):hdr=s.upper().split()
  elif s and not s.startswith('!'):vals += [float(x) for x in s.split('!')[0].split()]
 a=np.array(vals).reshape(-1,9);f=a[:,0]*{'HZ':1e-9,'KHZ':1e-6,'MHZ':1e-3,'GHZ':1}[hdr[1]];v=a[:,1::2]+1j*a[:,2::2]
 if hdr[3]=='MA':v=a[:,1::2]*np.exp(1j*np.deg2rad(a[:,2::2]))
 if hdr[3]=='DB':v=10**(a[:,1::2]/20)*np.exp(1j*np.deg2rad(a[:,2::2]))
 return f,v
P=R/'Iteration_3_Symmetry/results/phase7/p9_final';f,s=net(P/'DualPol_Patch_3p5GHz_Iteration1_FR4.s2p');db=20*np.log10(abs(s));band=(f>=3.3-1e-8)&(f<=3.8+1e-8)
check('Nominal worst S11/S22/isolation',[max(db[band,0]),max(db[band,3]),-max(db[band,1])],[-11.71,-13.85,53.96],.0051)
actual=np.array([[freq,db[np.argmin(abs(f-freq)),0],db[np.argmin(abs(f-freq)),3],-db[np.argmin(abs(f-freq)),1]] for freq in np.arange(3.3,3.81,.1)])
check('Table 4.1 every numeric cell',actual,st['tables'][12][1:],.0051)
for idx,col in enumerate([0,3]):
 freqs=f[db[:,col]<=-10];check('Minus 10 dB band P%d'%(idx+1),[freqs.min(),freqs.max()],[[3.205,3.920],[3.205,4.160]][idx],1e-7)
 vswr=(1+abs(s[band,col]))/(1-abs(s[band,col]));check('Max VSWR P%d'%(idx+1),[max(vswr)],[[1.70],[1.51]][idx],.0051)
param=[]
for port in [1,2]:
 with open(P/('antenna_parameters_P%d.csv'%port)) as h:a=np.array(list(csv.reader(h))[1:],float)
 param.append(a)
actual=np.column_stack((param[0][:,0],10*np.log10(param[0][:,1]),10*np.log10(param[1][:,1]),param[0][:,6]*100,param[1][:,6]*100))
check('Table 4.2 every numeric cell',actual,st['tables'][13][1:],.051)
for j,name in enumerate(['g6_abl_neither','g6_abl_dummy','g6_abl_offset']):
 ff,ss=net(R/('Iteration_3_Symmetry/results/g6/'+name+'.s2p'));dd=20*np.log10(abs(ss));bb=(ff>=3.3-1e-8)&(ff<=3.8+1e-8)
 row=st['tables'][14][j+1];exp=[float(x.replace('−','-')) for x in row[2].split('/')]+[float(row[3])]
 check('Table 4.3 '+name,[max(dd[bb,0]),max(dd[bb,3]),-max(dd[bb,1])],exp,.0051)
casefiles=['g3/g3_s60_h375','g4/g4_h425','g4/g4_pa030','g4/g4_pa060','g4/g4_h375_pa030','g4/g4_h375_pa060','g3/g3_s60_eps42','g4/g4_eps46','g3/g3_s60_h375_eps42','g4/g4_h425_eps46','g4/g4_ms05','g4/g4_round','g5/g5_gap425','g5/g5_gap475','g5/g5_rod_dx10','g5/g5_rod_dxm05','g5/g5_rod_dy03','g5/g5_h375_eps42_gap425','g5/g5_h375_eps42_gap475']
for row,cf in zip(st['tables'][16][1:],casefiles):
 ff,ss=net(R/('Iteration_3_Symmetry/results/'+cf+'.s2p'));dd=20*np.log10(abs(ss));bb=(ff>=3.3-1e-8)&(ff<=3.8+1e-8)
 check('Table 4.5 '+row[0],[max(dd[bb,0]),max(dd[bb,3]),-max(dd[bb,1])],row[1:],.0051)
ff,ss=net(R/'Iteration_3_Symmetry/results/g6/p9_final_discrete.s2p');yy=np.interp(ff,f,db[:,1]);err=max(abs(20*np.log10(abs(ss[:,1]))-yy));results.append({'check':'Direct-vs-interpolated isolation <= 0.03 dB','pass':bool(err<=.03),'max_error':float(err)})
results.append({'check':'Report file unchanged','pass':__import__('hashlib').sha256(Path(st['source']).read_bytes()).hexdigest()==st['sha256']})
(O/'numeric_checks.json').write_text(json.dumps(results,indent=2));print('CHECKS',len(results),'PASS',sum(x['pass'] for x in results));print(json.dumps([x for x in results if not x['pass']],indent=2))
