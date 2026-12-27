"""UN 2000-revision forecasts scored against later estimates, with contemporaneous history only."""
from paths import *
import pandas as pd,numpy as np,json
B=OUT;E=pd.read_pickle(B+'ed.pkl')[2000];C=json.load(open(B+'countries_raw.json'));O=OUT
S=[2000,2005,2010,2015];rows=[];hist={}
for k,c in C.items():
    if k=='WLD':continue
    x=E[E.LocID==c['id']];g=lambda v:{int(t[:4]):float(z) for t,z in zip(x[x.Variant==v].Time,x[x.Variant==v].TFR)};m,l,h=g('Medium'),g('Low'),g('High')
    if not all(s in m for s in(1990,1995,*S,2020)):continue
    a=[float(np.mean(c['t'][s-1950:s-1945])) for s in S];part=float(np.mean(c['t'][70:74]));p0=m[1995];d=m[1995]-m[1990]
    rows.append(dict(c=k,n=c['n'],pop=c['P'][0],start=p0,rev=float(np.mean(c['t'][45:50])),act=a,part=part,un=[m[s] for s in S],un20=m[2020],lo=[l.get(s) for s in S],hi=[h.get(s) for s in S],pers=[p0]*4,trend=[max(1.0,p0+d*(i+1)) for i in range(4)],hist=[[s,m[s]] for s in range(1950,2000,5) if s in m]))
ae=lambda r,f:np.abs(np.array(r[f])-r['act']);out=dict(n=len(rows))
for tag,sel in(('all',rows),('low',[r for r in rows if r['start']<2.5]),('high',[r for r in rows if r['start']>=2.5])):
    q={}
    for f in('un','pers','trend'):
        e=np.array([ae(r,f) for r in sel]);b=np.array([r[f][3]-r['act'][3] for r in sel]);q[f]=dict(mae=round(e.mean(),3),final=round(e[:,3].mean(),3),med=round(float(np.median(e.mean(1))),3),bias=round(b.mean(),3),beat=int(sum(e[i].mean()<ae(r,'un').mean()-1e-12 for i,r in enumerate(sel))),mpop=round(float(np.average(e.mean(1),weights=[r['pop'] for r in sel])),3))
    out[tag]=dict(n=len(sel),**q);print(tag,out[tag])
out['outside']=round(100*np.mean([(r['act'][3]<r['lo'][3]) or (r['act'][3]>r['hi'][3]) for r in rows]));e=np.array([r['un'][3]-r['act'][3] for r in rows]);s=np.array([r['start'] for r in rows]);import scipy.stats as st;lr=st.linregress(s,e);out['slope']=[round(lr.slope,3),round(lr.stderr,3),round(lr.rvalue,2)];ch=np.array([r['un'][3]-r['start'] for r in rows]);out['conv']=dict(low_up=int((ch[s<2.1]>0).sum()),low_n=int((s<2.1).sum()),high_down=int((ch[s>=2.1]<0).sum()),high_n=int((s>=2.1).sum()));print(out['outside'],out['slope'],out['conv'])
for k in('ISR','KOR','USA'):r=next(r for r in rows if r['c']==k);print(k,'start',r['start'],'act',np.round(r['act'],3),'un',r['un'],'mae un',ae(r,'un').mean().round(3),'pers',ae(r,'pers').mean().round(3),'trend',np.round(r['trend'],2),ae(r,'trend').mean().round(3))
out['rows']=[{k:([round(z,2) if z is not None else None for z in v] if isinstance(v,list) and k!='hist' else round(v,2) if isinstance(v,float) else v) for k,v in r.items()}|dict(act=[round(z,4) for z in r['act']]) for r in rows];json.dump(out,open(O+'unfc.json','w'),default=float)
