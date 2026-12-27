import json,gzip,base64,pandas as pd,numpy as np
C=json.load(open('countries_raw.json'));G=json.load(open('gss.json'));Fz=json.load(open('freeze.json'))
R=[r for r in pd.read_pickle('unrows.pkl') if r[0]==2000 and r[1]!='WLD' and r[1] in C];e=np.array([r[3][5]-r[4][5] for r in R])
un=dict(n=len(R),mae=round(float(abs(e).mean()),2),high=round(100*float((e>0).mean())),out=round(100*float(np.mean([(r[4][5]<r[5][5]) or (r[4][5]>r[6][5]) for r in R]))));print(un)
keep='ISR KAZ KOR SWE CHL USA BRA COL GEO THA JAM ETH NGA PHL IND POL MEX FRA EGY UZB ARE TUR HUN CHN VNM RUS JPN'.split()
g={r[1]:[[round(float(v),2) for v in r[i][1:]] for i in(3,5,6)] for r in R if r[1] in keep};print(len(g),[k for k in keep if k not in g])
O={k:dict(n=c['n'],m=c['m'],f=c['f'],b=c['b'],t=c['t'],mac=[c['mac'][63],c['mac'][73]],P=c['P'],mm=c['mm'][0],srb=c['srb'],a=c['a'],g=c['g'],s0=[[round(x,3) for x in y] for y in c['s0']],s1=[[round(x,3) for x in y] for y in c['s1']]) for k,c in C.items()}
z=base64.b64encode(gzip.compress(json.dumps(dict(C=O,G=G['y'],F=Fz,U=g,u=un),separators=(',',':')).encode(),9)).decode();print(len(z),len(G['b']))
open('blob.js','w').write(f'const DATA_GZ="{z}",GSS_GZ="{G["b"]}";')
