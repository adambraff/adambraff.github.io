"""Best-model race for fertility and births, 1 to 10 years ahead. Nothing after the origin is used to fit, tune or set ranges."""
from paths import *
import os,pandas as pd,numpy as np,json,sys,warnings;warnings.filterwarnings('ignore')
import lightgbm as lgb
CR=json.load(open(OUT+'countries_raw.json'));pn=pd.read_pickle(OUT+'panel.pkl')
def load():
    f=OUT+'best_in.pkl'
    if os.path.exists(f):return pd.read_pickle(f)
    rd=lambda n,c,q:pd.concat([q(x) for x in pd.read_csv(WPP+f'WPP2024_{n}.csv.gz',usecols=['LocID','ISO3_code','LocTypeName','ParentID','Time']+c,chunksize=10**6,low_memory=False)])
    k=lambda x:x[(x.LocTypeName=='Country/Area')&(x.Time<=2023)]
    I=rd('Demographic_Indicators_Medium',['TPopulation1July','Births','TFR','MAC','Q5'],k)
    F=rd('Fertility_by_Age5',['Variant','AgeGrpStart','ASFR'],lambda x:k(x[(x.Variant=='Medium')&x.AgeGrpStart.between(10,50)]))
    W=rd('PopulationByAge5GroupSex_Medium',['AgeGrpStart','PopFemale'],lambda x:k(x[x.AgeGrpStart<=50]))
    pd.to_pickle((I,F,W),f);return I,F,W

I,F,W=load()
big=set(I[(I.Time==2000)&(I.TPopulation1July>=1000)].ISO3_code);I=I[I.ISO3_code.isin(big)]
Y=np.arange(1950,2024);cs=sorted(big);nC=len(cs);par=I.drop_duplicates('ISO3_code').set_index('ISO3_code').ParentID.reindex(cs).values
g=lambda v:I.pivot(index='ISO3_code',columns='Time',values=v).reindex(index=cs,columns=Y).values
TF,MAC,BI,Q5=g('TFR'),g('MAC'),g('Births'),g('Q5')
ages=[10,15,20,25,30,35,40,45,50]
AS=np.stack([F[(F.AgeGrpStart==a)].pivot(index='ISO3_code',columns='Time',values='ASFR').reindex(index=cs,columns=Y).values for a in ages],2)
WO=np.stack([W[(W.AgeGrpStart==a)].pivot(index='ISO3_code',columns='Time',values='PopFemale').reindex(index=cs,columns=Y).values for a in range(0,55,5)],2)
def lag(M,k):
    o=np.full(M.shape,np.nan);o[:,k:]=M[:,:-k];return o
X={'tfr':TF}
for k in(1,3,5,10):X[f'd{k}']=TF-lag(TF,k)
X['tfr2']=TF**2/10
X['mac']=MAC;X['dmac']=MAC-lag(MAC,5)
X['young']=AS[:,:,:3].sum(2)/AS.sum(2)*100;X['dyoung']=X['young']-lag(X['young'],5)
R=np.full(TF.shape,np.nan);N=R.copy()
d5=X['d5'];
for j in range(5,len(Y)):
    for i in range(nC):
        m=(par==par[i]);m[i]=False
        if m.sum()<2:m=np.ones(nC,bool);m[i]=False
        R[i,j]=d5[m,j].mean()
        w=np.exp(-.5*((TF[:,j]-TF[i,j])/.25)**2);w[i]=0;N[i,j]=(w@d5[:,j])/max(w.sum(),1e-9) if w.sum()>.5 else d5[np.argsort(abs(TF[:,j]-TF[i,j]))[1:6],j].mean()
X['reg']=R;X['near']=N
pn=pn.sort_values(['c','y']);EC=['gdp','mort','urb','educ','net','unemp','wui']
for v in EC:
    z=pn.pivot(index='c',columns='y',values=v).reindex(index=cs,columns=Y).ffill(axis=1,limit=3).values;X[v]=z;X[v+'_d']=z-lag(z,5)
OWN=['tfr','tfr2','d1','d3','d5','d10'];AGE=['mac','dmac','young','dyoung'];NB=['reg','near'];ECO=[x for v in EC for x in(v,v+'_d')]
SETS={'own':OWN,'ages':OWN+AGE,'near':OWN+AGE+NB,'eco':OWN+AGE+NB+ECO};H=range(1,11);AL=[1e-4,1e-3,.01,.1]
S={k:np.stack([X[f] for f in v],2) for k,v in SETS.items()}
yi=lambda y:y-1950
def pairs(s,h,o,lo=1960):   # training pairs: input year t, outcome t+h<=o
    t=np.arange(lo,o-h+1);A=S[s][:,yi(lo):yi(o-h)+1];d=TF[:,yi(lo)+h:yi(o)+1]-TF[:,yi(lo):yi(o-h)+1];return A,d,t
def prep(A):
    M=np.isnan(A);return A,M
def ridge(A,y,B,a,coef=False):
    mu=np.nanmean(A,0);mu=np.nan_to_num(mu);sd=np.nanstd(A,0);sd=np.where(~(sd>1e-9),1,sd);miss=np.isnan(A).any(0)
    f=lambda Q:np.hstack([np.nan_to_num((np.where(np.isnan(Q),mu,Q)-mu)/sd),np.isnan(Q)[:,miss].astype(float)])
    Z=f(A);ym=y.mean();z0=Z.mean(0);b=np.linalg.solve((Z-z0).T@(Z-z0)+a*len(Z)*np.eye(Z.shape[1]),(Z-z0).T@(y-ym))
    p=ym+(f(B)-z0)@b
    return (p,b/sd,ym-b@(mu/sd)-b@z0) if coef else p     # only used with no missing inputs
def fitr(s,h,o,coef=False):
    A,d,t=pairs(s,h,o);sh=A.shape[2];B=S[s][:,yi(o)];v=t>=o-h-1;w=t+h<=(o-h-1)     # validation: last two outcome years, trained on pairs finished before those inputs
    fl=lambda q:(A[:,q].reshape(-1,sh),d[:,q].ravel())
    a=.001
    if w.sum()>=5:
        Aw,dw=fl(w);Av,dv=fl(v);a=min(AL,key=lambda a:abs(dv-ridge(Aw,dw,Av,a)).mean())
    A1,d1=fl(np.ones(len(t),bool));k=~np.isnan(d1)&~np.isnan(A1[:,0]);return ridge(A1[k],d1[k],B,a,coef)
def fitg(s,h,o):
    A,d,t=pairs(s,h,o);sh=A.shape[2];ds=lgb.Dataset(A.reshape(-1,sh),d.ravel())
    m=lgb.train(dict(objective='l1',num_leaves=15,learning_rate=.05,min_data_in_leaf=60,feature_fraction=.8,bagging_fraction=.7,bagging_freq=1,verbose=-1,num_threads=2,seed=1),ds,250);return m.predict(S[s][:,yi(o)])
def simple(k,h,o):
    j=yi(o)
    if k=='same':return np.zeros(nC)
    if k=='trend':return d5[:,j]*h/5
    A,d,t=pairs('own',h,o);q=A[:,:,4].ravel();e=d.ravel();return (q@e)/(q@q)*d5[:,j]
if __name__=='__main__':
    O1=list(range(1985,2000));O2=list(range(2005,2023));P={}
    for o in O1+O2:
        for h in H:
            if o in O1 and o+h>2004 or o+h>2023:continue
            r={k:simple(k,h,o) for k in('same','trend','damped')}
            for s in SETS:r['r_'+s]=fitr(s,h,o)
            r['g_near']=fitg('near',h,o);r['g_eco']=fitg('eco',h,o);r['mix']=(r['r_near']+r['g_near'])/2;P[o,h]=r
        print(o,flush=True)
    pd.to_pickle(P,OUT+'best_race.pkl')
    ks=list(next(iter(P.values())))
    for nm,Os in(('SELECTION 1985-99',O1),('TEST 2005-22',O2)):
        T={k:np.array([[np.nanmean([abs(P[o,h][k][i]-(TF[i,yi(o+h)]-TF[i,yi(o)])) for o in Os if (o,h) in P]) for h in H] for i in range(nC)]) for k in ks}
        print(nm);[print(f'{k:8s} {T[k].mean():.4f}  h1 {T[k][:,0].mean():.4f} h5 {T[k][:,4].mean():.4f} h10 {T[k][:,9].mean():.4f}') for k in ks]
