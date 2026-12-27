"""Extra checks on the monthly result: circular-shift placebo, planted response, historical contribution."""
from paths import *
import numpy as np,json,pandas as pd,monthly as M
rng=np.random.default_rng(3);ix=M.ix
def main_b(x,yy=None,h=(9,12),k='spread'):
    old=M.X[k];oy=M.Y['all'].copy();M.X[k]=x
    if yy is not None:M.Y['all']=yy
    r=M.lp(k,'all',*h);M.X[k]=old;M.Y['all']=oy;return r
out={}
for k in('spread','unemp'):
    x=M.X[k].reindex(ix);b0=main_b(x,k=k)['b'];b=np.array([main_b(pd.Series(np.roll(x.values,s),index=ix),k=k)['b'] for s in range(24,len(ix)-24,1)]);out[k]=dict(b=float(b0),n=len(b),p=round(float((np.abs(b)>=abs(b0)).mean()),4),q=[round(float(v),3) for v in np.percentile(b,[2.5,97.5])]);print(k,out[k])
# planted response: independent shocks, a 5% drop at month +10 only, with full catch-up at +20
z=pd.Series(rng.normal(size=len(ix)),index=ix);y=100*np.log(M.Y['all'].values);base=np.polyval(np.polyfit(np.arange(len(ix)),y,2),np.arange(len(ix)))+rng.normal(size=len(ix))*.5;pl=base.copy()
for i in range(len(ix)):
    if i>=10:pl[i]-=5*z.values[i-10]
    if i>=20:pl[i]+=5*z.values[i-20]
M.X['planted']=z;M.LV['planted']=M.sp;M.Y['planted']=np.exp(pl/100);P=[M.lp('planted','planted',h,h)['b'] for h in range(0,31)];C=M.lp('planted','planted',0,24,cum=True);print('planted: h10',P[10],'h20',P[20],'others max',max(abs(v) for i,v in enumerate(P) if i not in(10,20)),'cum24',C['b'],'expected',0);out['planted']=dict(h10=float(P[10]),h20=float(P[20]),other=float(max(abs(v) for i,v in enumerate(P) if i not in(10,20))),cum=float(C['b']))
# historical contribution of the estimated path
m=json.load(open(OUT+'monthly.json'))
for k in('spread','unemp'):
    path={h:b for h,b,_,_ in m['path'][k] if h>=0};B=np.array([path[h] for h in range(61)]);x=M.X[k].reindex(pd.period_range('1963-01','2025-12',freq='M')).fillna(0).values;f=np.array([(B*x[i-60:i+1][::-1]).sum() for i in range(60,len(x))]);act=100*np.log(M.Y['all']);A=act.groupby(ix.year).mean();FF=pd.Series(f,index=ix).groupby(ix.year).mean();out['contrib_'+k]={f'{a}-{b}':dict(actual=round(float(A[b]-A[a]),1),fitted=round(float(FF[b]-FF[a]),1)) for a,b in((1970,2025),(2007,2011),(2007,2025),(1990,2025))};out['fit_'+k]=[round(float(v),2) for v in FF];out['actual']=[round(float(v),2) for v in A]
    print(k,out['contrib_'+k])
json.dump(out,open(OUT+'checks.json','w'))
