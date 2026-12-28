"""Household payments: Consumer Expenditure Survey interview microdata, 2023Q2-2026Q1.
Run from the cache folder. Writes out/ce.json and CSVs. See README for definitions."""
import pandas as pd, numpy as np, json, itertools
from collections import OrderedDict
# One file per interview quarter. 2025Q1 comes from the 2024 release: the 2025 release's copy (fmli251x)
# omits January and part of the sample. 2024Q1 is the same sample in both releases.
FILES=OrderedDict((q,(y,f'bls/intrvw{y}/fmli{q}.csv')) for q,y in
  [('232',23),('233',23),('234',23),('241',23),('242',24),('243',24),('244',24),('251',24),('252',25),('253',25),('254',25),('261',25)])
REP=[f'WTREP{i:02d}' for i in range(1,45)];IMP=[f'FINCBTX{i}' for i in range(1,6)];W='FINLWT21'
IB=[-1e12,3e4,5e4,75e3,1e5,1.5e5,2e5,3e5,1e12];IL=['Under $30K','$30–50K','$50–75K','$75–100K','$100–150K','$150–200K','$200–300K','$300K or more']
PB=[0.005,20,35,60,100,150,250,1e9];PL=['Under $20','$20–34','$35–59','$60–99','$100–149','$150–249','$250 or more']
F=[]
for q,(y,f) in FILES.items():
    d=pd.read_csv(f,usecols=['NEWID','CUID',W,'FINCBTXM','FAM_SIZE','AGE_REF','REGION','QINTRVMO','QINTRVYR','INTERI','FINCBTXI']+REP+IMP,dtype={'NEWID':str,'CUID':str},low_memory=False);d['q']=q;d['rel']=y;F.append(d)
F=pd.concat(F,ignore_index=True);F['NEWID']=F.NEWID.str.zfill(8);F[REP]=F[REP].fillna(0)
assert F.NEWID.is_unique
S=[]
for y in(23,24,25):
    s=pd.read_csv(f'bls/intrvw{y}/expn{y}/sub{y}.csv',dtype={'NEWID':str,'QYEAR':str},low_memory=False);s['rel']=y;S.append(s)
S=pd.concat(S,ignore_index=True);S['NEWID']=S.NEWID.str.zfill(8);S['q']=S.QYEAR.str[2:]
# keep each quarter's records only from the release used for its household file
S=S[[FILES.get(q,(None,))[0]==r for q,r in zip(S.q,S.rel)]]
S['code']=S.S17CODEA.astype(float);A=S[S.code==830].copy();own=A[A.S17GFTCA.astype(float)==1].copy()
own['mo']=own.SUBMO.astype(float);own['x']=own.SUBEXPX.astype(float)
assert not own.duplicated(['NEWID','SEQNO','q']).any() and own.NEWID.isin(F.NEWID).all()
rec=own[own.mo==13];irr=own[own.mo!=13]
F['pay']=F.NEWID.map(rec.groupby('NEWID').x.sum()).fillna(0.);F['nrec']=F.NEWID.map(rec.groupby('NEWID').size()).fillna(0).astype(int)
F['irr']=F.NEWID.map(irr.groupby('NEWID').x.sum()).fillna(0.)
F['broad']=F.pay+F.irr/3   # average monthly outlay over the three-month reference period
F['cu']=F.CUID;F['single']=F.FAM_SIZE==1
F.to_pickle('out/F.pkl')
WT=F[[W]+REP].values.astype(float)            # n x 45
cut=lambda v,b:np.digitize(v,b[1:-1])
IC=[cut(F[c].values,IB) for c in IMP];ICM=cut(F.FINCBTXM.values,IB)
def pc(v): return np.where(v>0,1+cut(v,PB),0)
def combine(th):
    """th: 5 implicates x 45 weights x ... -> point, se. BRR variance (divide by 44) plus Rubin between-implicate term."""
    th=np.asarray(th);pt=th[:,0].mean(0);w=((th[:,1:]-th[:,:1])**2).sum(1)/44;b=th[:,0].var(0,ddof=1);return pt,np.sqrt(w.mean(0)+1.2*b)
def joint(mask,col='pay'):
    P=pc(F[col].values);out=np.zeros((5,45,8,8))
    for k in range(5):
        ix=IC[k]*8+P
        for r in range(45): out[k,r]=np.bincount(ix[mask],WT[mask,r],64).reshape(8,8)
    n=np.bincount((ICM*8+P)[mask],minlength=64).reshape(8,8)
    cu=np.zeros((8,8),int);g=F[mask].assign(i=ICM[mask],p=P[mask]).groupby(['i','p']).cu.nunique()
    for (i,p),v in g.items(): cu[i,p]=v
    return out,n,cu
r1=lambda x,d=2:json.loads(json.dumps(np.round(np.asarray(x,float),d).tolist()).replace('NaN','null'))
def pool(J): # 9 income groups: eight bands plus pooled $200K+
    return np.concatenate([J,J[...,6:8,:].sum(-2,keepdims=True)],-2)
out={'il':IL+['$200K or more'],'pl':['None reported']+PL,'views':{}}
rows=[]
for name,mask in(('all',np.ones(len(F),bool)),('one',F.single.values)):
    J,n,cu=joint(mask);J9=pool(J);n9=np.vstack([n,n[6:8].sum(0)]);tot=J.sum((-1,-2))
    ps=J9[...,1:];rs,rse=combine(ps/ps.sum(-1,keepdims=True));  # among payers in income group: share by payment
    cs,cse=combine(ps/J[...,1:].sum(-2,keepdims=True))            # among payment band: share by income
    c0,c0se=combine(J9/J.sum(-2,keepdims=True))                   # incl zero column
    al,ase=combine(J9/tot[...,None,None])
    out['views'][name]=dict(cell=r1(al*100,4),cell_se=r1(ase*100,4),col=r1(c0*100,2),col_se=r1(c0se*100,2),row=r1(rs*100,2),row_se=r1(rse*100,2),n=n9.tolist())
    for i in range(9):
        for j in range(8): rows.append(dict(households=name,income=out['il'][i],payment=out['pl'][j],n=n9[i,j],share_all=al[i,j],share_all_se=ase[i,j],share_of_payment_band=c0[i,j],share_of_payment_band_se=c0se[i,j],share_of_payers_in_income_group=rs[i,j-1] if j else None,share_of_payers_se=rse[i,j-1] if j else None))
pd.DataFrame(rows).round(6).to_csv('out/joint_cells.csv',index=False)
# participation and spending
def spend(mask,col):
    v=F[col].values;pos=(v>0);T=np.zeros((5,45,9,3))
    for k in range(5):
        for r in range(45):
            w=WT[mask,r];i=IC[k][mask]
            for c,u in enumerate((np.ones(mask.sum()),pos[mask].astype(float),v[mask])): b=np.bincount(i,w*u,8);T[k,r,:8,c]=b;T[k,r,8,c]=b[6]+b[7]
    p=T[...,1]/T[...,0];m=T[...,2]/T[...,1];return p,m,p*m
def wmed(v,w):
    o=np.argsort(v);c=np.cumsum(w[o]);return v[o][np.searchsorted(c,c[-1]/2)]
sp=[];dec=[]
out['spend']={}
for name,mask in(('all',np.ones(len(F),bool)),('one',F.single.values)):
    for col in('pay','broad'):
        p,m,a=spend(mask,col);E=[combine(z) for z in(p,m,a)];L=[]
        for i in range(9):
            g=mask&((ICM==i) if i<8 else (ICM>=6));pos=g&(F[col].values>0);md=wmed(F[col].values[pos],WT[pos,0])
            r=dict(l=out['il'][i],n=int(g.sum()),npay=int(pos.sum()),cu=int(F.cu[g].nunique()),p=round(E[0][0][i]*100,2),pse=round(E[0][1][i]*100,2),m=round(E[1][0][i],2),mse=round(E[1][1][i],2),a=round(E[2][0][i],2),ase=round(E[2][1][i],2),med=round(float(md),2));L.append(r);sp.append(dict(households=name,measure='recurring' if col=='pay' else 'all payments, monthly average',**r))
        out['spend'][name+'_'+col]=L
        if col=='pay':
            D={}
            for i,j in itertools.combinations(range(9),2):
                if j==8 and i>5: continue
                x=(p[...,j]-p[...,i])*(m[...,i]+m[...,j])/2;y=(m[...,j]-m[...,i])*(p[...,i]+p[...,j])/2
                assert np.allclose(x+y,a[...,j]-a[...,i]);(X,xs),(Y,ys),(G,gs)=combine(x),combine(y),combine(a[...,j]-a[...,i])
                stable=abs(G)>1.96*gs;sh=combine(x/(x+y)) if stable else (None,None)
                D[f'{i}-{j}']=[round(float(z),3) for z in(X,xs,Y,ys,G,gs)]+([round(float(sh[0]*100),1),round(float(sh[1]*100),1)] if stable else [None,None])
                dec.append(dict(households=name,lower=out['il'][i],higher=out['il'][j],participation_dollars=X,participation_se=xs,payment_size_dollars=Y,payment_size_se=ys,gap=G,gap_se=gs,participation_share=sh[0],participation_share_se=sh[1]))
            out.setdefault('dec',{})[name]=D
pd.DataFrame(sp).to_csv('out/spending_by_income.csv',index=False);pd.DataFrame(dec).round(4).to_csv('out/spending_decomposition.csv',index=False)
# six common bins for the time diary comparison
c6=np.array([0,1,2,3,4,5,5,5]);T=np.zeros((5,45,6,2))
for k in range(5):
    for r in range(45):
        i=c6[IC[k]];T[k,r,:,0]=np.bincount(i,WT[:,r],6);T[k,r,:,1]=np.bincount(i,WT[:,r]*(F.pay.values>0),6)
e=combine(T[...,1]/T[...,0]);out['six']=[[round(a*100,2),round(b*100,2)] for a,b in zip(*e)]
# overall margins
J,_,_=joint(np.ones(len(F),bool));t=J.sum((-1,-2));inc=combine(J.sum(-1)/t[...,None]);out['margin_income']=[r1(inc[0]*100),r1(inc[1]*100)];out['p200']=[round(float(x)*100,2) for x in combine(J[...,6:,:].sum((-1,-2))/t)]
# adjusted gradient: logit of income >= 200K on payment band, household size, age, region, year; standardized over payers
def logit(X,y,w,b=None):
    b=np.zeros(X.shape[1]) if b is None else b.copy()
    for _ in range(25):
        p=1/(1+np.exp(-X@b));g=X.T@(w*(y-p));H=(X*(w*p*(1-p))[:,None]).T@X+1e-9*np.eye(X.shape[1])*w.sum();s=np.linalg.solve(H,g);b+=s
        if abs(s).max()<1e-8: break
    return b
out['adj']={}
for name in('all','one'):
    M=(F.pay.values>0)&(F.single.values if name=='one' else True);d=F[M];band=cut(d.pay.values,PB)
    Zp=np.eye(7)[band];a=(d.AGE_REF.values-45)/10;fs=np.minimum(d.FAM_SIZE.values,6);C=[a,a**2]+[d.REGION.values==r for r in(1,2,3)]+[d.QINTRVYR.values==y for y in(2024,2025,2026)]
    if name=='all': C+=[fs==k for k in range(2,7)]
    C=np.column_stack(C).astype(float);X=np.c_[Zp,C];TH=np.zeros((5,45,7));wt=WT[M]
    for k in range(5):
        y=(d[IMP[k]].values>=2e5).astype(float);b=None
        for r in range(45):
            b=logit(X,y,wt[:,r],b)
            base=C@b[7:]
            for j in range(7): TH[k,r,j]=np.average(1/(1+np.exp(-(base+b[j]))),weights=wt[:,r])
    e=combine(TH);out['adj'][name]=[r1(e[0]*100),r1(e[1]*100)]
# pooled bands used in prose
def share200(mask):
    th=np.zeros((5,45))
    for k in range(5):
        h=F[IMP[k]].values>=2e5
        th[k]=(WT[mask]*h[mask,None]).sum(0)/WT[mask].sum(0)
    e=combine(th);return dict(v=round(float(e[0])*100,2),se=round(float(e[1])*100,2),n=int(mask.sum()),cu=int(F.cu[mask].nunique()))
v=F.pay.values;s1=F.single.values
out['check']={'one_lt35':share200(s1&(v>0)&(v<35)),'one_250':share200(s1&(v>=250)),'all_lt35':share200((v>0)&(v<35)),'all_250':share200(v>=250)}
# elasticity: log recurring payment on log income among payers with positive income
def ols(X,y,w): return np.linalg.solve((X*w[:,None]).T@X,(X*w[:,None]).T@y)
th=np.zeros((5,45));r2=[]
for k in range(5):
    x=F[IMP[k]].values;M=(v>0)&(x>0);X=np.c_[np.ones(M.sum()),np.log(x[M]),np.log(F.FAM_SIZE[M]),F.AGE_REF[M]/10,(F.AGE_REF[M]/10)**2];y=np.log(v[M])
    for r in range(45): th[k,r]=ols(X,y,WT[M,r])[1]
e=combine(th);out['elasticity']=[round(float(e[0]),3),round(float(e[1]),3)]
# household bootstrap as a check on the BRR interval
g=np.random.default_rng(5);d=F[v>=250];cu,ix=np.unique(d.cu,return_inverse=True);N=np.bincount(ix,d[W]*(d.FINCBTXM>=2e5));Dn=np.bincount(ix,d[W]);bs=[N[z].sum()/Dn[z].sum() for z in(g.integers(0,len(cu),len(cu)) for _ in range(1000))]
out['boot_250_se']=round(float(np.std(bs))*100,2)
imp=F.FINCBTXI.astype(float);dup=own.groupby(['NEWID','x','mo']).size()
out['flow']=[['Interviews, April 2023 to March 2026 (none in October or November 2025)',len(F)],['Separate households in those interviews',int(F.cu.nunique())],['Household-by-income-band combinations (a household can change bands between interviews)',int(F.assign(i=ICM).groupby('i').cu.nunique().sum())],['Interviews with some income imputed by BLS',int((imp!=100).sum())],['Interviews missing income after imputation',int(F.FINCBTXM.isna().sum())],['Health club records (item 830)',len(A)],['Records bought for someone outside the household, excluded',int(len(A)-len(own))],['Own-use records with the same amount every month',len(rec)],['Own-use records with one-time or varying amounts',len(irr)],['Zero or negative amounts',int((own.x<=0).sum())],['Interviews with a recurring payment',int((F.pay>0).sum())],['Interviews with more than one recurring record',int((F.nrec>1).sum())],['Interviews with any payment',int((F.broad>0).sum())],['Average weighted households (millions)',round(F[W].sum()/1e6/(11+1/3),1)]]
pd.DataFrame(out['flow'],columns=['step','count']).to_csv('out/sample_flow.csv',index=False)
b=F.broad.values;out['broad']={'p_rec':round(100*np.average(v>0,weights=F[W]),2),'p_any':round(100*np.average(b>0,weights=F[W]),2),'tail_rec':round(100*np.average(v[v>0]>=250,weights=F[W][v>0]),2),'tail_any':round(100*np.average(b[b>0]>=250,weights=F[W][b>0]),2),'rich250_any':share200(b>=250),'rich_irr_only':share200((v==0)&(b>0))}
json.dump(out,open('out/ce.json','w'),ensure_ascii=False)
print(json.dumps({k:out[k] for k in('flow','check','broad','elasticity','boot_250_se','p200','adj','six')},ensure_ascii=False,indent=0))
print('BRR col se 250+',out['views']['all']['col_se'][8][7],out['views']['all']['col'][8]);print('rich row',out['views']['all']['row'][8]);
for r in out['spend']['all_pay']: print(r)
print(out['dec']['all']['0-7'],out['dec']['all']['3-8'],out['dec']['one']['0-7']);print('one',out['views']['one']['col'][8],out['views']['one']['col_se'][8],[x[-1] for x in out['views']['one']['n']])
