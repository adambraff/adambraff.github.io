"""Country-panel estimates: progressive comparison, specification curve, checks, prediction."""
from paths import *
import pandas as pd,numpy as np,json,itertools,sys
from scipy import stats
O=OUT;P=pd.read_pickle(O+'panel.pkl');REL={tuple([k.split('|')[0],int(k.split('|')[1])]):v for k,v in json.load(open(O+'rel.json')).items()};NM=json.load(open(O+'names.json'))
OECD='AUS AUT BEL CAN CZE DNK FIN FRA DEU GRC HUN ISL IRL ITA JPN KOR LUX MEX NLD NZL NOR POL PRT SVK ESP SWE CHE TUR GBR USA'.split()
CT=['gdp','mort','urb','unemp','educ','net','wui'];FOC=['wui','epu','unemp','house','net','educ','marry','par'];DEF=['gdp','mort','urb']
def dem(X,ids,w=None,tol=1e-12):
    X=X.astype(float).copy()
    if not ids:return X-X.mean(0)
    B=[(i,np.bincount(i)) for i in ids]
    for _ in range(5000):
        m=0
        for i,n in B:
            a=np.column_stack([np.bincount(i,X[:,k],minlength=len(n)) for k in range(X.shape[1])])/n[:,None];X-=a[i];m=max(m,np.abs(a).max())
        if len(ids)==1 or m<tol:break
    return X
def cl(e,x,ix):
    s=np.bincount(ix,e*x);return (s**2).sum()
def fit(y,x,C,ci,yi,fe):
    ids={'none':[],'c':[ci],'cy':[ci,yi],'y':[yi]}[fe];Z=dem(np.column_stack([y,x,C]) if C is not None and C.shape[1] else np.column_stack([y,x]),ids)
    y0,x0,C0=Z[:,0],Z[:,1],Z[:,2:];
    if (x0@x0)<1e-10*max(1,((x-x.mean())**2).sum()):return None
    if C0.shape[1]:
        Q,Rr=np.linalg.qr(C0);keep=np.abs(np.diag(Rr))>1e-9*np.abs(np.diag(Rr)).max();Q=Q[:,keep];xs=x0-Q@(Q.T@x0);ys=y0-Q@(Q.T@y0)
    else:xs,ys=x0,y0
    if xs@xs<1e-9*(x0@x0):return None
    b=xs@ys/(xs@xs);e=ys-b*xs;gc,gy=len(set(ci)),len(set(yi));cy=ci.astype(np.int64)*10000+yi
    u=np.unique(cy,return_inverse=True)[1];v=cl(e,xs,ci)*gc/(gc-1)+cl(e,xs,yi)*gy/(gy-1)-cl(e,xs,u)
    if v<=0:v=max(cl(e,xs,ci)*gc/(gc-1),cl(e,xs,yi)*gy/(gy-1))
    se=np.sqrt(v)/(xs@xs);t=stats.t.ppf(.975,min(gc,gy)-1);return dict(b=b,se=se,lo=b-t*se,hi=b+t*se,n=len(y),gc=gc,gy=gy,rem=(xs@xs)/(x0@x0),fe=(x0@x0)/((x-x.mean())**2).sum(),r2w=1-(e@e)/(y0@y0),xs=xs,ys=ys)
r5=lambda d:None if d is None else {k:(round(float(v),6) if isinstance(v,(float,np.floating)) else int(v)) for k,v in d.items() if k not in('xs','ys')}
def frame(f,lag,sample,ctl):
    D=P[['c','y','tfr']].copy();L=P[['c','y']+sorted(set([f]+ctl))].copy();L['y']+=lag;D=D.merge(L,on=['c','y'],how='left');D=D[(D.y>=1991)&(D.y<=2023)]
    if sample=='oecd':D=D[D.c.isin(OECD)]
    return D
def frozen(f,sample):  # rows with every control present at lag 0 and lag 1, and at least five years per country
    ctl=[c for c in CT if c!=f];a=frame(f,1,sample,ctl).dropna();b=frame(f,0,sample,ctl).dropna();k=a.merge(b[['c','y']],on=['c','y']);n=k.groupby('c').y.transform('size');return k[n>=5][['c','y']],ctl
def idx(s):return np.unique(s,return_inverse=True)[1]
T91=P[P.y==1991].set_index('c').tfr
def start(D,f):  # country and year effects, plus a separate effect of 1991 fertility in every year
    t=D.c.map(T91).values;return r5(fit(D.tfr.values,D[f].values,pd.get_dummies(D.y).values.astype(float)[:,1:]*(t-t.mean())[:,None],idx(D.c),idx(D.y),'cy'))
OUT={}
if __name__=='__main__':
  for f in FOC:
    for s in('all','oecd'):
        K,ctl=frozen(f,s)
        if K.c.nunique()<8:print(f,s,'too few',K.c.nunique());continue
        res={};D1=frame(f,1,s,ctl).merge(K);D0=frame(f,0,s,ctl).merge(K);sd=D1[f].std();rows=D1
        ci,yi=idx(D1.c),idx(D1.y)
        m=D1.groupby('c')[['tfr',f]].mean();lr=stats.linregress(m[f],m.tfr);tq=stats.t.ppf(.975,len(m)-2)
        steps={'between':dict(b=lr.slope,se=lr.stderr,lo=lr.slope-tq*lr.stderr,hi=lr.slope+tq*lr.stderr,n=len(m),gc=len(m),gy=None)}
        F=lambda D,fe,cs:fit(D.tfr.values,D[f].values,D[cs].values if cs else None,ci,yi,fe)
        steps['c']=r5(F(D1,'c',[]));steps['cy']=r5(F(D1,'cy',[]));steps['adj']=r5(F(D1,'cy',[c for c in DEF if c!=f]));steps['full']=r5(F(D1,'cy',ctl));steps['start']=start(D1,f)
        # five-year changes, year effects
        A=D1[['c','y','tfr',f]];B=A.copy();B['y']+=5;d=A.merge(B,on=['c','y'],suffixes=('','_0'));d['dy']=d.tfr-d.tfr_0;d['dx']=d[f]-d[f+'_0'];d=d[d.y%5==3]
        steps['d5']=r5(fit(d.dy.values,d.dx.values,None,idx(d.c),idx(d.y),'y')) if d.c.nunique()>=8 and d.y.nunique()>1 else None
        # wider sample, simplest model
        w=frame(f,1,s,[]).dropna();n=w.groupby('c').y.transform('size');w=w[n>=5];wide=r5(fit(w.tfr.values,w[f].values,None,idx(w.c),idx(w.y),'cy'))
        # population weights sensitivity: weighted two-way fixed effects via dummies
        pw=D1.merge(P[['c','y','pop']]);W=np.sqrt(pw['pop'].values);cs=[c for c in DEF if c!=f];X=np.column_stack([pw[[f]+cs].values,pd.get_dummies(pw.c).values.astype(float),pd.get_dummies(pw.y).values[:,1:].astype(float)]);popb=np.linalg.lstsq(X*W[:,None],pw.tfr.values*W,rcond=None)[0][0]
        # leave one out on default adjustment
        lo=[]
        for c in sorted(set(D1.c)):
            q=(D1.c!=c).values;z=fit(D1.tfr.values[q],D1[f].values[q],D1[cs].values[q] if cs else None,idx(D1.c[q]),idx(D1.y[q]),'cy');lo.append((c,round(z['b'],6)))
        ly=[]
        for a in range(1991,2024,5):
            q=~D1.y.between(a,a+4).values
            if q.sum()<len(q) and D1.y[q].nunique()>4:z=fit(D1.tfr.values[q],D1[f].values[q],D1[cs].values[q] if cs else None,idx(D1.c[q]),idx(D1.y[q]),'cy');ly.append((f'{a}-{a+4}',round(z['b'],6)))
        lo.sort(key=lambda z:z[1])
        curve=[]
        for lag,D in((1,D1),(0,D0)):
            for fe in('c','cy'):
                for k in range(len(ctl)+1):
                    for cs2 in itertools.combinations(ctl,k):
                        z=F(D,fe,list(cs2));mask=sum(1<<CT.index(c) for c in cs2);curve.append([lag,1 if fe=='cy' else 0,mask]+([round(z['b'],6),round(z['lo'],6),round(z['hi'],6),round(z['rem'],4)] if z else [None]*4))
        OUT[f+'|'+s]=dict(steps=steps,wide=wide,popb=round(float(popb),6),loo=[lo[0],lo[-1]],loy=ly,sd=round(float(sd),4),ctl=ctl,curve=curve,n=len(K),nc=int(K.c.nunique()),y0=int(K.y.min()),y1=int(K.y.max()))
        q=[c for c in curve if c[3] is not None and c[0]==1 and c[1]==1];g=lambda z:'%.4f [%.4f,%.4f]'%(z['b'],z['lo'],z['hi']) if z else 'NA'
        print(f'{f:6}{s:5} n{len(K)} c{K.c.nunique()} {K.y.min()}-{K.y.max()} sd{sd:.2f} | btw',g(steps['between']),'| c',g(steps['c']),'| cy',g(steps['cy']),'| adj',g(steps['adj']),'| full',g(steps['full']),'rem%.2f'%steps['full']['rem'],'| d5',g(steps['d5']),'| wide',g(wide),'| pop %.4f'%popb,'| neg share 2way %.2f'%np.mean([c[3]<0 for c in q]),'loo',lo[0],lo[-1])
  # religion: waves
  T={(r.c,r.y):r.tfr for r in P.itertuples()};X={(r.c,r.y):r for r in P.itertuples()};rr=[]
  for (c,y),v in REL.items():
    t=[T[c,k] for k in range(y,y+3) if (c,k) in T and k<=2023];g=X.get((c,y))
    if t and g is not None:rr.append(dict(c=c,y=y,rel=v,tfr=np.mean(t),gdp=g.gdp,mort=g.mort,urb=g.urb))
  rr=pd.DataFrame(rr).dropna();rr=rr[rr.groupby('c').y.transform('size')>=2];
  for s in('all','oecd'):
    D=rr[rr.c.isin(OECD)] if s=='oecd' else rr;ci,yi=idx(D.c),idx(D.y);m=D.groupby('c')[['tfr','rel']].mean();lr=stats.linregress(m.rel,m.tfr);tq=stats.t.ppf(.975,len(m)-2)
    st={'between':dict(b=round(lr.slope,6),se=round(lr.stderr,6),lo=lr.slope-tq*lr.stderr,hi=lr.slope+tq*lr.stderr,n=len(m),gc=len(m),gy=None)}
    for k,fe,cs in(('c','c',[]),('cy','cy',[]),('adj','cy',DEF)):st[k]=r5(fit(D.tfr.values,D.rel.values,D[cs].values if cs else None,ci,yi,fe))
    st['start']=start(D,'rel');st['full']=None;st['d5']=None
    cv=[]
    for fe in('c','cy'):
      for k in range(4):
        for cs in itertools.combinations(DEF,k):z=fit(D.tfr.values,D.rel.values,D[list(cs)].values if cs else None,ci,yi,fe);cv.append([1,int(fe=='cy'),sum(1<<CT.index(c) for c in cs)]+[round(z[q],6) for q in('b','lo','hi','rem')])
    OUT['rel|'+s]=dict(steps=st,ctl=DEF,sd=round(float(D.rel.std()),3),n=len(D),nc=int(D.c.nunique()),y0=int(D.y.min()),y1=int(D.y.max()),curve=cv,wide=None,popb=None,loo=None,loy=[]);print('rel',s,len(D),D.c.nunique(),{k:(round(v['b'],4),round(v['lo'],4),round(v['hi'],4)) for k,v in st.items() if v})
  rr.to_pickle(O+'relpanel.pkl')
  # pathway comparison in Europe: add marriage age
  PW={}
  for f in('wui','unemp','house'):
    a=frame(f,1,'all',DEF+['marry']).dropna();a=a[a.groupby('c').y.transform('size')>=5];ci,yi=idx(a.c),idx(a.y);PW[f]={k:r5(fit(a.tfr.values,a[f].values,a[cs].values,ci,yi,'cy')) for k,cs in(('without',DEF),('with',DEF+['marry']))};print('path',f,PW[f]['without'],PW[f]['with'])
  json.dump(dict(fam=OUT,path=PW),open(O+'models.json','w'),default=float)
