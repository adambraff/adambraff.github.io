"""US monthly births and the response to unexpected widening in credit spreads (local projections)."""
from paths import *
import pandas as pd,numpy as np,json,calendar,sys
O=OUT;R=RAW
B=pd.concat([pd.read_csv(O+f'nat/{y}.csv',names=['m','a','o','n']).assign(y=y) for y in range(1968,2026)],ignore_index=True)
tot=B.groupby('y').n.sum();unk=B[B.m==0].n.sum();print('unknown month',unk,'unknown order by decade',(B[B.o==9].groupby(B.y//10*10).n.sum()/B.groupby(B.y//10*10).n.sum()).round(4).to_dict(),'unknown age',int(B[B.a==59].n.sum()))
B=B[B.m>0];B['g']=(B.a.clip(15,44)-15)//5;B.loc[B.a==59,'g']=0  # under 15 with 15-19, 45+ with 40-44
B['og']=np.select([B.o==1,B.o==2,B.o==9],['1','2','u'],'3')
p=pd.concat([c[c.ISO3_code=='USA'] for c in pd.read_csv(WPP+'WPP2024_PopulationByAge5GroupSex_Medium.csv.gz',usecols=['ISO3_code','Time','AgeGrpStart','PopFemale'],chunksize=200000,low_memory=False)])
p=p[p.AgeGrpStart.between(15,40)&p.Time.between(1966,2027)].pivot_table(index='Time',columns='AgeGrpStart',values='PopFemale')*1000
ix=pd.period_range('1968-01','2025-12',freq='M');t=np.array([q.year+(q.month-.5)/12 for q in ix]);E=np.column_stack([np.interp(t,p.index+.5,p[a]) for a in p.columns]);wt=p.loc[2000].values/p.loc[2000].sum()
days=np.array([calendar.monthrange(q.year,q.month)[1] for q in ix])
def series(sel,gs):
    q=B[sel].groupby(['y','m','g']).n.sum().unstack('g').reindex(columns=range(6)).fillna(0);q=q.reindex(pd.MultiIndex.from_arrays([ix.year,ix.month])).values
    w=wt[gs]/wt[gs].sum();return (q[:,gs]/E[:,gs]*w).sum(1)*1000/days*365.25   # annualized per 1,000 women
al=list(range(6));S={'all':series(B.o>0,al),'first':series(B.og=='1',al),'second':series(B.og=='2',al),'third':series(B.og=='3',al),'u25':series(B.o>0,[0,1]),'25-34':series(B.o>0,[2,3]),'35+':series(B.o>0,[4,5])}
Y=pd.DataFrame(S,index=ix);counts=B.groupby(['y','m']).n.sum().reindex(pd.MultiIndex.from_arrays([ix.year,ix.month])).values
def fred(k):
    d=pd.read_csv(R+f'fred_{k}.csv');d.columns=['d','v'];d['v']=pd.to_numeric(d.v,errors='coerce');return pd.Series(d.v.values,index=pd.PeriodIndex(d.d,freq='M')).groupby(level=0).mean()
import os
for k in('CPIAUCSL','PAYEMS'):
    if not os.path.exists(R+f'fred_{k}.csv'):os.system(f"curl -sSL --http1.1 -m 60 -o {R}fred_{k}.csv 'https://fred.stlouisfed.org/graph/fredgraph.csv?id={k}'")
sp,un,gs,cu=fred('BAA10YM'),fred('UNRATE'),fred('GS10'),fred('T10Y3MM');cpi=fred('CPIAUCSL');inf=100*np.log(cpi).diff(12);rec=fred('USREC')
e=pd.read_excel(R+'epu_us.xlsx');e=e[pd.to_numeric(e.Month,errors='coerce').notna()];epu=pd.Series(pd.to_numeric(e.iloc[:,2]).values,index=pd.PeriodIndex([f'{int(a)}-{int(b):02d}' for a,b in zip(e.Year,e.Month)],freq='M')).sort_index()/100;epu=epu[epu.index>=pd.Period('1960-01','M')]
def innov(s,start=60,L=3):
    s=s.dropna();v=s.values;out={}
    for i in range(start,len(v)):
        X=np.column_stack([np.ones(i-L)]+[v[L-1-k:i-1-k] for k in range(L)]);b=np.linalg.lstsq(X,v[L:i],rcond=None)[0];out[s.index[i]]=v[i]-np.r_[1,v[i-1:i-1-L:-1]]@b
    return pd.Series(out)
X={'spread':innov(sp),'curve':innov(-cu),'epu':innov(epu),'unemp':innov(un)};LV={'spread':sp,'curve':-cu,'epu':epu,'unemp':un}
HB=[(-24,-13),(0,5),(6,8),(9,12),(13,24),(25,48),(49,60)]
def nw(Z,x,y,L):  # OLS with Newey-West errors, coefficient on x (partialled out)
    Q,_=np.linalg.qr(Z);xs=x-Q@(Q.T@x);ys=y-Q@(Q.T@y);b=xs@ys/(xs@xs);u=(ys-b*xs)*xs;n=len(y);v=u@u
    for l in range(1,L+1):v+=2*(1-l/(L+1))*(u[l:]@u[:-l])
    return b,np.sqrt(max(v,1e-30)*n/(n-Z.shape[1]-1))/(xs@xs),xs,ys
def design(k,ctl=False):
    i=pd.DataFrame(index=ix);tt=np.arange(len(ix))/120;c=[np.ones(len(ix)),tt,tt**2]+[(ix.month==m).astype(float) for m in range(2,13)]
    c+=[LV[k].reindex(ix-l).values for l in(1,2,3)]
    if ctl:c+=[s.reindex(ix-l).values for s in(un,gs,inf) for l in(1,2,3) if not(s is un and k=='unemp')]
    return np.column_stack(c)
def lp(k,yn,h0,h1,ctl=False,omit=None,full=False,start=None,cum=False):
    y=100*np.log(Y[yn].values);n=len(y);x=X[k].reindex(ix).values;D=design(k,ctl);pre=np.array([y[i-12:i].mean() if i>=12 else np.nan for i in range(n)])
    if h0<0: out=np.array([y[i+h0:i+h1+1].mean() if i+h0>=0 else np.nan for i in range(n)])
    else:out=np.array([y[i+h0:i+h1+1].mean() if i+h1<n else np.nan for i in range(n)])
    lag=np.column_stack([np.r_[[np.nan]*l,y[:-l]] for l in range(1,13)]) if h0>=0 else None
    Z=np.column_stack([D]+([lag] if lag is not None else []));dep=out-pre
    if cum:dep=dep*(h1-h0+1)/12   # percent of one year's births
    ok=~(np.isnan(Z).any(1)|np.isnan(dep)|np.isnan(x))
    if omit:
        a,b=[pd.Period(q,'M') for q in omit];inx=(ix>=a)&(ix<=b);hit=np.array([inx[max(0,i+min(h0,-12)):max(0,min(n,i+max(h1,0)+1))].any() for i in range(n)]);ok&=~hit
    if start:ok&=ix>=pd.Period(start,'M')
    if ok.sum()<120:return None
    b,se,xs,ys=nw(Z[ok],x[ok],dep[ok],max(abs(h0),abs(h1))+12);r=dict(b=round(b,3),se=round(se,3),lo=round(b-1.96*se,3),hi=round(b+1.96*se,3),n=int(ok.sum()))
    if full:return r,xs,ys,ix[ok]
    return r
if __name__=='__main__':
    for k in X:print(k,'innovation sd',round(X[k].reindex(ix).std(),3),X[k].index[0])
    out=dict(main=lp('spread','all',9,12));print('MAIN',out['main'])
    out['ctl']=lp('spread','all',9,12,True);print('controls',out['ctl'])
    OM={'2020 to 2021':('2020-01','2021-12'),'1973 to 1975':('1973-11','1975-03'),'1980 to 1982':('1980-01','1982-11'),'2007 to 2009':('2007-12','2009-06')};out['omit']={k:lp('spread','all',9,12,omit=v) for k,v in OM.items()};print(out['omit'])
    out['bins']={k:{('%d to %d'%h):lp(k,'all',*h) for h in HB} for k in X};[print(k,{h:(v and (v['b'],v['lo'],v['hi'])) for h,v in q.items()}) for k,q in out['bins'].items()]
    out['groups']={g:{('%d to %d'%h):lp('spread',g,*h) for h in HB} for g in S};[print(g,{h:(v['b'],v['lo'],v['hi']) for h,v in q.items()}) for g,q in out['groups'].items()]
    out['ugroups']={g:{('%d to %d'%h):lp('unemp',g,*h) for h in HB} for g in S};print('unemp first',{h:(v['b'],v['lo'],v['hi']) for h,v in out['ugroups']['first'].items()})
    H=list(range(-24,-12))+list(range(0,61));out['path']={k:[[h]+[lp(k,'all',h,h)[q] for q in('b','lo','hi')] for h in H] for k in X}
    out['cum']={k:{str(h):lp(k,'all',0,h,cum=True) for h in(12,24,36,60)} for k in('spread','unemp')};print('cum',out['cum'])
    out['uomit']={k:lp('unemp','all',9,12,omit=v) for k,v in OM.items()};print('unemp omit',out['uomit'])
    # simultaneous bands: moving-block bootstrap of the score path, 36-month blocks
    for k in('spread','unemp'):
        F=[lp(k,'all',h,h,full=True) for h in H];idx0=sorted(set.intersection(*[set(f[3]) for f in F]));pos=[{d:i for i,d in enumerate(f[3])} for f in F]
        U=np.column_stack([[ (f[2][q[d]]-f[0]['b']*f[1][q[d]])*f[1][q[d]]/(f[1]@f[1])*len(f[1])/len(idx0)  for d in idx0] for f,q in zip(F,pos)]);rng=np.random.default_rng(5);n=len(idx0);nb=int(np.ceil(n/36));U=U-U.mean(0);dr=np.array([U[np.concatenate([np.arange(s,s+36) for s in rng.integers(0,n-36,nb)])[:n]].sum(0) for _ in range(1000)]);sd=dr.std(0);crit=float(np.percentile(np.abs(dr/sd).max(1),95));out.setdefault('simult',{})[k]=[[h,round(f[0]['b']-crit*s,3),round(f[0]['b']+crit*s,3)] for h,f,s in zip(H,F,sd)];print(k,'simultaneous crit',round(crit,2),'months in common',n)
    # was exposure trending? decade means; fitted share
    out['levels']={k:{str(d):round(float(v[(v.index.year//10*10)==d].mean()),2) for d in range(1970,2030,10)} for k,v in LV.items() if k!='epu'};print(out['levels'])
    # planted response check
    out['series']=dict(start='1968-01',**{k:[round(float(v),2) for v in Y[k]] for k in Y},counts=[int(v) for v in counts],spread=[None if np.isnan(v) else round(float(v),2) for v in sp.reindex(ix).values],innov=[None if np.isnan(v) else round(float(v),3) for v in X['spread'].reindex(ix).values],unemp=[round(float(v),1) if v==v else None for v in un.reindex(ix).values],rec=[int(v) if v==v else 0 for v in rec.reindex(ix).values])
    out['sce']=None
    s=pd.read_excel(R+'sce.xlsx','Job separation expectation',header=None);print(s.iloc[:7,:4].to_string()[-500:])
    json.dump(out,open(O+'monthly.json','w'))
