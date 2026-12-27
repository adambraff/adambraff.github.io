"""GSS: weighted decomposition with raking in both directions, schooling trends, and family-size ideals."""
from paths import *
import pandas as pd,numpy as np,json,itertools
O=OUT;F=RAW+'gss/GSS_stata/gss7224_r3a.dta'
g=pd.read_stata(F,columns='year id age sex marital educ degree relig childs chldidel wtssps vstrat vpsu sample mode'.split(),convert_categoricals=False,convert_missing=False)
print(len(g),'missing weight by year',g[g.wtssps.isna()].groupby('year').size().to_dict(),'vstrat missing',g[g.vstrat.isna()].groupby('year').size().to_dict());print('chldidel',sorted(g.chldidel.dropna().unique()),'childs',sorted(g.childs.dropna().unique()));print('sample 82/87',g[g.year.isin([1982,1987])].groupby(['year','sample']).agg(n=('id','size'),w=('wtssps','mean')).to_string())
g=g[~g['sample'].isin([4,5,7])]  # black oversamples of 1982 and 1987
g['d']=g.year//10*10;g['w']=g.wtssps
g['mar']=np.select([g.marital==1,g.marital.isin([2,3,4]),g.marital==5],[0,1,2],-1);g['ed']=np.select([g.educ.isna(),g.educ<12,g.educ==12,g.educ<16],[-1,0,1,2],3);g['re']=np.where(g.relig.isna(),-1,(g.relig==4).astype(int))
g.to_pickle(O+'gss.pkl')
W=g[(g.sex==2)&g.age.between(40,55)&g.childs.notna()&(g.mar>=0)&(g.ed>=0)&(g.re>=0)&g.w.notna()].copy();CO=['mar','ed','re'];K=dict(mar=3,ed=4,re=2)
def arr(x):return dict(h=x.childs.values.astype(float),w=x.w.values.astype(float),**{c:x[c].values.astype(int) for c in CO})
def rake(A,T,cols,it=200):
    w=A['w']/A['w'].sum()
    for i in range(it):
        mx=0
        for c in cols:
            t=np.bincount(T[c],T['w'],K[c])/T['w'].sum();s=np.bincount(A[c],w,K[c])
            if ((t>0)&(s<=0)).any():return None
            w=w*np.divide(t,s,out=np.zeros(K[c]),where=s>0)[A[c]]
        mx=max(np.abs(np.bincount(A[c],w,K[c])-np.bincount(T[c],T['w'],K[c])/T['w'].sum()).max() for c in cols)
        if mx<1e-10:break
    return w,mx
mean=lambda A,w=None:((A['w'] if w is None else w)@A['h'])/(A['w'] if w is None else w).sum()
def share(a,b,cols):
    A,B=mean(a),mean(b);r1,r2=rake(b,a,cols),rake(a,b,cols)
    if r1 is None or r2 is None:return None
    l=mean(b,r1[0]);e=mean(a,r2[0]);return dict(A=A,B=B,late=l,early=e,s1=(l-B)/(A-B),s2=(A-e)/(A-B),w1=r1[0],w2=r2[0],mx=max(r1[1],r2[1]))
ess=lambda w:w.sum()**2/(w@w)
def cap(A,T,cols,q=5): # cap relative weight at q times the mean, re-rake alternately
    w,_=rake(A,T,cols);
    for _ in range(50):
        w=np.minimum(w,q*w.mean());A2=dict(A,w=w);w,_=rake(A2,T,cols,1)
    w=np.minimum(w,q*w.mean());return mean(A,w)
def plan(x): # sampling units by year and stratum; interviews without a usable unit are resampled as individuals
    G=[]
    for _,q in x.reset_index(drop=True).groupby(['year','vstrat'],dropna=False):
        if q.vstrat.isna().any() or q.vpsu.isna().any() or q.vpsu.nunique()<2:G.append(('r',q.index.values,None,len(q)))
        else:G.append(('p',q.index.values,np.unique(q.vpsu.values,return_inverse=True)[1],q.vpsu.nunique()))
    return len(x),G
def mult(pl,rng): # Rao-Wu rescaling: draw n-1 of n units with replacement and scale by n/(n-1)
    n,G=pl;m=np.ones(n)
    for t,ix,u,k in G:
        if t=='r':m[ix]=np.bincount(rng.integers(0,k,k),minlength=k) if k>1 else 1
        else:m[ix]=np.bincount(rng.integers(0,k,k-1),minlength=k)[u]*k/(k-1)
    return m
if __name__=='__main__':
    X={d:W[W.d==d] for d in range(1970,2030,10)};a,b=arr(X[1970]),arr(X[2020]);rng=np.random.default_rng(11)
    dec={str(d):dict(n=len(x),m=round(mean(arr(x)),3),un=round(float(x.childs.mean()),3),y=sorted(int(v) for v in x.year.unique())) for d,x in X.items()};print(dec)
    combos=[c for k in range(1,4) for c in itertools.combinations(CO,k)];pt={c:share(a,b,c) for c in combos};bt={c:[] for c in combos};bad=0;means={d:[] for d in X};PL={d:plan(x) for d,x in X.items()};AR={d:arr(x) for d,x in X.items()}
    # design units per decade
    for i in range(1000):
        Z={d:dict(AR[d],w=AR[d]['w']*mult(PL[d],rng)) for d in X}
        for d in Z:means[d].append(mean(Z[d]))
        aa,bb=Z[1970],Z[2020]
        for c in combos:
            r=share(aa,bb,c)
            if r is None:bad+=1
            else:bt[c].append((r['s1'],r['s2'],(r['s1']+r['s2'])/2))
    out={}
    for c in combos:
        r=pt[c];q=np.percentile(np.array(bt[c]),[2.5,97.5],axis=0);out['+'.join(c)]=dict(late=round(r['late'],3),early=round(r['early'],3),s=[round(100*v,1) for v in(r['s1'],r['s2'],(r['s1']+r['s2'])/2)],ci=[[round(100*q[0][k],1),round(100*q[1][k],1)] for k in range(3)],ess=[round(ess(r['w1'])),round(ess(r['w2']))],mxw=[round(float(r['w1'].max()*len(r['w1'])),1),round(float(r['w2'].max()*len(r['w2'])),1)],cap=[round(100*(cap(b,a,c)-r['B'])/(r['A']-r['B']),1),round(100*(r['A']-cap(a,b,c))/(r['A']-r['B']),1)]);print(c,out['+'.join(c)])
    print('invalid replicates',bad)
    # path by decade holding 1970s mix (late at early mix) and each decade's mix applied to 1970s
    path={}
    for c in combos:path['+'.join(c)]=dict(late=[round(mean(arr(X[d]),rake(arr(X[d]),a,c)[0]),3) if d>1970 else round(mean(a),3) for d in X],early=[round(mean(a,rake(a,arr(X[d]),c)[0]),3) if d>1970 else round(mean(a),3) for d in X])
    edu={};
    for d,x in X.items():
        edu[d]=[(lambda q:[round(float(np.average(q.childs,weights=q.w)),2),len(q),round(100*float(q.w.sum()/x.w.sum()),1)])(x[x.ed==k]) for k in range(4)]
    x54={d:round(float(np.average(x[x.age>=45].childs,weights=x[x.age>=45].w)),3) for d,x in X.items()}
    mix={c:{str(d):[round(100*float(x.w[x[c]==k].sum()/x.w.sum()),1) for k in range(K[c])] for d,x in X.items()} for c in CO}
    print('edu',edu);print('45-55',x54);print('mix',mix);dec_ci={str(d):np.percentile(means[d],[2.5,97.5]).round(3).tolist() for d in X};print(dec_ci)
    se={d:np.std(means[d]) for d in X};d90=mean(arr(X[1990]));print('share of decline done by 1990s',(pt[('mar',)]['A']-d90)/(pt[('mar',)]['A']-pt[('mar',)]['B']))
    # ideals: additive cells, sex x 5-year age x survey decade / birth decade
    I=g[g.childs.notna()&g.chldidel.between(0,7)&g.w.notna()&g.age.notna()].copy();I['gap']=I.chldidel-I.childs;I['ab']=((I.age.clip(upper=84)-15)//5).astype(int);I.loc[I.age<20,'ab']=0;I['b']=((I.year-I.age)//10*10).astype(int);cells=[]
    for ty,k in(('s','d'),('b','b')):
        for (s,ab,dv),q in I.groupby(['sex','ab',k]):
            if len(q)<10:continue
            w=q.w.values;cells.append([ty,int(s),int(ab),int(dv),len(q)]+[round(float(v),3) for v in(w.sum(),(w**2).sum(),w@q.childs,w@q.chldidel,w@q.gap,w@(q.gap**2),w@(q.childs**2),w@(q.chldidel**2),w[q.gap>0].sum(),w[q.gap<0].sum())]+[int(q.age.min()),int(q.age.max())])
    chk={}
    for d in range(1970,2030,10):
        q=I[(I.sex==2)&I.age.between(40,54)&(I.d==d)];w=q.w;m=np.average(q.gap,weights=w);pl=plan(q);B=[np.average(q.gap,weights=w*mult(pl,rng)) for _ in range(1000)];kish=np.sqrt(np.average((q.gap-m)**2,weights=w)*(w**2).sum()/w.sum()**2);chk[d]=(len(q),round(m,3),round(float(np.average(q.childs,weights=w)),3),round(float(np.average(q.chldidel,weights=w)),3),round(float(np.std(B)),3),round(float(kish),3))
    print('ideals',chk);nn=g[g.childs.notna()&(g.sex==2)&g.age.between(40,54)&g.year.ge(2020)];print('2020s ideal codes',nn.chldidel.value_counts(dropna=False).to_dict())
    lost=sum(1 for ty,k in(('s','d'),('b','b')) for _,q in I.groupby(['sex','ab',k]) if len(q)<10)
    qm=g[(g.sex==2)&g.age.between(40,54)&g.childs.notna()&g.chldidel.notna()];many={int(d):round(100*float(np.average(x.chldidel==8,weights=x.w)),1) for d,x in qm.groupby('d')}
    json.dump(dict(many=many,dec=dec,decci=dec_ci,combo=out,path=path,edu={str(k):v for k,v in edu.items()},x54=x54,mix=mix,cells=cells,lost=lost,design=round(float(np.median([v[4]/v[5] for v in chk.values()])),2),bad=bad),open(O+'survey.json','w'),default=float);print(len(cells),'cells; dropped',lost)
