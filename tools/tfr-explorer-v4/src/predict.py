"""Five-year-ahead TFR forecasts from rolling origins; no information after the origin is used."""
from paths import *
import pandas as pd,numpy as np,json,itertools,math
O=OUT;P=pd.read_pickle(O+'panel.pkl').sort_values(['c','y'])
H=5;BL=dict(development=['gdp','mort','urb'],insecurity=['unemp','wui'],internet=['net'],education=['educ'],parents=['par'])
V=[v for b in BL.values() for v in b];g=P.groupby('c')
D=P[['c','y','tfr']+V].copy()
D[V]=g[V].ffill(limit=3)            # last value known at the origin, at most three years old
for v in ['tfr']+V:D[v+'_d']=D[v]-D.groupby('c')[v].shift(5)
D['dy']=D.groupby('c').tfr.shift(-H)-D.tfr;D=D[D.y>=1995]
feat={b:[x for v in vs for x in(v,v+'_d')] for b,vs in BL.items()};allf=[x for f in feat.values() for x in f];base=['tfr','tfr_d']
D=D.dropna(subset=base+allf);print('rows',len(D),D.c.nunique(),D.y.min(),D.y.max())
def ridge(tr,te,F,a):
    X=tr[F].values;m,s=X.mean(0),X.std(0);s[s==0]=1;Z=(X-m)/s;y=tr.dy.values;ym=y.mean();b=np.linalg.solve(Z.T@Z+a*len(Z)*np.eye(len(F)),Z.T@(y-ym));return ym+((te[F].values-m)/s)@b
RES=[]
AL=[.001,.01,.03,.1,.3,1,3]
OR=list(range(2005,2019));res=[];names=list(BL);subs=[c for k in range(6) for c in itertools.combinations(names,k)]
for o in OR:
    tr=D[D.y+H<=o];te=D[(D.y==o)&D.dy.notna()]
    if len(tr)<150 or len(te)<20:print('skip',o,len(tr),len(te));continue
    r=dict(o=o,n=len(te),persist=te.dy.abs().mean(),trend=(te.dy-te.tfr_d).abs().mean(),half=(te.dy-.5*te.tfr_d).abs().mean());err={}
    vy=sorted(tr.y.unique())[-2:];it=tr[tr.y+H<=vy[0]] if len(tr[tr.y+H<=vy[0]])>=80 else None;va=tr[tr.y.isin(vy)]
    for s in subs:
        F=base+[x for b in s for x in feat[b]]
        a=.03 if it is None else min(AL,key=lambda a:np.abs(va.dy.values-ridge(it,va,F,a)).mean())
        p=ridge(tr,te,F,a);err['+'.join(s)]=float(np.abs(te.dy.values-p).mean());res.append((o,'+'.join(s),te.c.values,np.abs(te.dy.values-p)))
    r['m']=err;res.append((o,'persist',te.c.values,te.dy.abs().values));res.append((o,'trend',te.c.values,(te.dy-te.tfr_d).abs().values));r_=r;RES.append(r)
T=pd.concat([pd.DataFrame(dict(o=o,m=m,c=c,e=e)) for o,m,c,e in res]);mae=T.groupby('m').e.mean()
v=lambda s:mae['']-mae['+'.join([n for n in names if n in s])];n=5;sh={b:sum(math.factorial(len(s))*math.factorial(n-1-len(s))/math.factorial(n)*(v(s+(b,))-v(s)) for k in range(n) for s in itertools.combinations([x for x in names if x!=b],k)) for b in names}
piv=T.pivot_table(index=['c','o'],columns='m',values='e');full='+'.join(names);rng=np.random.default_rng(1);cs=piv.index.get_level_values(0).unique();G={c:piv.loc[c] for c in cs};bs=lambda a,b:np.percentile([(lambda z:(z[a]-z[b]).mean())(pd.concat([G[c] for c in rng.choice(cs,len(cs))])) for _ in range(500)],[2.5,97.5])
print({k:round(float(mae[k]),4) for k in('persist','trend','')+tuple(names)+(full,)});print('shapley',{k:round(x,4) for k,x in sh.items()},'sum',sum(sh.values()),'gain',v(tuple(names)));cis={k:bs(*k.split('>')).round(4).tolist() if k!='ar>full' else bs('',full).round(4).tolist() for k in('persist>trend','ar>full')};cis['persist>ar']=bs('persist','').round(4).tolist();print(cis)
json.dump(dict(origins=[{k:(round(float(x),4) if not isinstance(x,(dict,int)) else x) for k,x in r.items() if k!='m'}|dict(ar=round(r['m'][''],4),full=round(r['m'][full],4)) for r in RES],mae={k:round(float(x),5) for k,x in mae.items()},shap={k:round(x,5) for k,x in sh.items()},gain=round(float(v(tuple(names))),5),ci=cis,n=int(len(piv)),nc=len(cs)),open(O+'predict.json','w'))
