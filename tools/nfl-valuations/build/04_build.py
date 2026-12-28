"""Join everything, engineer as-of features, fit the panel models and write site data (JSON for the page, CSVs for download)."""
import os,sys,json,math,itertools; sys.path.insert(0,os.path.dirname(__file__))
import numpy as np,pandas as pd
from scipy import stats
from reference import *
OUT=os.environ.get('NFL_OUT','work'); RAW=os.environ.get('NFL_RAW',OUT+'/raw'); SITE=os.path.abspath(os.path.dirname(__file__)+'/..')
val=pd.read_csv(OUT+'/valuations.csv'); S=pd.read_csv(OUT+'/seasons.csv'); old=pd.read_csv(OUT+'/old_seasons.csv'); sb=pd.read_csv(OUT+'/superbowls.csv'); sb=sb[sb.game<=60]
my=pd.read_csv(OUT+'/metro_years.csv',dtype={'cbsa':str}); ms=pd.read_csv(OUT+'/metro_static.csv',dtype={'cbsa':str}).set_index('cbsa')
cp=pd.read_csv(RAW+'/cpin.csv'); cp.columns=['d','v']; cp['v']=pd.to_numeric(cp.v,errors='coerce'); cp=dict(zip(cp.d.str[:7],cp.v))
EV={(r.team,r.release):r.ev for r in val.itertuples()}; REV={(r.team,r.release):r.revenue for r in val.itertuples() if r.revenue==r.revenue}; OI={(r.team,r.release):r.oi for r in val.itertuples()}
Ys=list(range(1998,2027)); Ts=sorted(TEAMS); CPI={y:cp[RELEASE[y][0][:7]] for y in Ys}; assert all(v==v for v in CPI.values())
SE={(r.team,r.season):r for r in S.itertuples()}; WP={(r.team,r.season):r.wp for r in old.itertuples()}; WP.update({k:r.wp for k,r in SE.items()})
present={y:[t for t in Ts if (t,y) in EV] for y in Ys}
P95=my.set_index(['cbsa','year'])
def pop(t,s,adj=True):
    c=metro(t,s); p=sum(P95.loc[(x,s),'pop'] for x in c)
    n=sum(1 for u in Ts if (u,s) in WP and set(metro(u,s))&set(c)) if adj else 1
    return p/max(n,1)
def inc(t,s): c=metro(t,s); return sum(P95.loc[(x,s),'pop']*P95.loc[(x,s),'pcinc'] for x in c)/sum(P95.loc[(x,s),'pop'] for x in c)
def stad(t,s):
    for a,b,n,yr in STADIUMS[t]:
        if a<=s and (b is None or s<=b): return n,s-yr
    return None,None
SBW={}; 
for r in sb.itertuples(): SBW.setdefault(r.winner,[]).append(r.season)
def stock(t,last,h,pre=False):
    L=[s for s in SBW.get(t,[])+(PRE_SB.get(t,[]) if pre else []) if s<=last]
    return float(sum(1 if h is None else 2**(-(last-s)/h) for s in L))
assert [round(2**(-30/h),6) for h in (5,10,20,30)]==[0.015625,0.125,0.353553,0.5]
def roll(t,last,n,f):
    v=[f(t,s) for s in range(last-n+1,last+1)]
    return None if any(x is None for x in v) else sum(v)/n
fwp=lambda t,s: WP.get((t,s)); fmade=lambda t,s: SE[(t,s)].made if (t,s) in SE else None; fpw=lambda t,s: SE[(t,s)].pw if (t,s) in SE else None
rows=[]
for y in Ys:
    mean=np.mean([EV[(t,y)] for t in present[y]])
    for t in present[y]:
        s=y-1; q=SE.get((t,s)); st,age=stad(t,s)
        rows.append(dict(team=t,release=y,season=s,ev=EV[(t,y)],revenue=REV.get((t,y)),oi=OI.get((t,y)),real=EV[(t,y)]*CPI[2026]/CPI[y],rel=EV[(t,y)]/mean,
          win_share=WP.get((t,s)),w=q.w if q else None,l=q.l if q else None,t=q.t if q else None,made=q.made if q else None,post_wins=q.pw if q else None,bye=q.bye if q else None,sb_app=q.sbapp if q else None,sb_win=int(s in SBW.get(t,[])),
          win3=roll(t,s,3,fwp),win5=roll(t,s,5,fwp),playoffs5=roll(t,s,5,fmade),sb_titles=stock(t,s,None),sb10=sum(1 for x in SBW.get(t,[]) if s-9<=x<=s),stock20=stock(t,s,20),
          pop=pop(t,s),metro_pop=pop(t,s,False),income=inc(t,s),stadium=st,stadium_age=age,national=NATIONAL[s][0] if s in NATIONAL else None))
D=pd.DataFrame(rows); D['local']=D.revenue-D.national; D['mult']=D.ev/D.revenue; D['lv']=np.log(D.ev)
D=D.sort_values(['team','release']); D['dlv']=D.groupby('team').lv.diff(); D.loc[D.groupby('team').release.diff()!=1,'dlv']=np.nan; D['dwp']=D.groupby('team').win_share.diff()
assert (D.stadium_age>=0).all() and D.win_share.notna().all()
# ---------- regression helpers ----------
def ols(X,y,cl=None):
    Q,R=np.linalg.qr(X); assert np.linalg.matrix_rank(X)==X.shape[1]
    b=np.linalg.solve(R,Q.T@y); e=y-X@b; n,k=X.shape; XX=np.linalg.inv(R.T@R)
    if cl is None: V=XX@(X.T@((e/(1-np.einsum('ij,jk,ik->i',X,XX,X)))[:,None]**2*X))@XX; df=n-k
    else:
        g=pd.factorize(cl)[0]; G=g.max()+1; M=np.zeros((k,k))
        for j in range(G): u=X[g==j].T@e[g==j]; M+=np.outer(u,u)
        V=XX@M@XX*G/(G-1)*(n-1)/(n-k); df=G-1
    return b,np.sqrt(np.diag(V)),e,df
def within(d,x,y,fe,cl='team'):
    X=[d[x].astype(float).values]; 
    for f in fe: X+= [ (d[f]==v).astype(float).values for v in sorted(d[f].unique())[(1 if f!=fe[0] else 0):]]
    X=np.column_stack(X); b,se,e,df=ols(X,d[y].values,d[cl].values); q=stats.t.ppf(.975,df)
    return dict(b=b[0],se=se[0],lo=b[0]-q*se[0],hi=b[0]+q*se[0],n=len(d),teams=int(d.team.nunique()),years=int(d.release.nunique()),first=int(d.release.min()),last=int(d.release.max()))
pct=lambda r,k: dict(est=100*(math.exp(k*r['b'])-1),lo=100*(math.exp(k*r['lo'])-1),hi=100*(math.exp(k*r['hi'])-1),n=r['n'],teams=r['teams'],first=r['first'],last=r['last'])
M={}
M['wins']=[dict(id='level',label='Same team, level of value',**pct(within(D,'win_share','lv',['release','team']),.1)),
 dict(id='growth',label='One-year growth, all teams',**pct(within(D.dropna(subset=['dlv']),'win_share','dlv',['release']),.1)),
 dict(id='growth_ex',label='One-year growth, without Dallas',**pct(within(D.dropna(subset=['dlv']).query("team!='DAL'"),'win_share','dlv',['release']),.1)),
 dict(id='dchange',label='One-year growth on change in win share',**pct(within(D.dropna(subset=['dlv','dwp']),'dwp','dlv',['release']),.1))]
_g=D.dropna(subset=['dlv']); M['wins_checks']=dict(year_cluster=pct(within(_g,'win_share','dlv',['release'],'release'),.1),early=pct(within(_g[_g.release<=2012],'win_share','dlv',['release']),.1),late=pct(within(_g[_g.release>=2013],'win_share','dlv',['release']),.1),
 drop_year=[min(x:=[within(_g[_g.release!=y],'win_share','dlv',['release'])['b']*.1 for y in range(1999,2027)]),max(x)],drop_team=[min(x:=[within(_g[_g.team!=t],'win_share','dlv',['release'])['b']*.1 for t in Ts]),max(x)],team_fe=pct(within(_g,'win_share','dlv',['release','team']),.1),by_year={int(y):float(np.polyfit(d.win_share,d.dlv,1)[0]*.1) for y,d in _g.groupby('release')},r2=float(np.corrcoef(_g.win_share-_g.groupby('release').win_share.transform('mean'),_g.dlv-_g.groupby('release').dlv.transform('mean'))[0,1]**2))
d9=D[(D.release>=2000)].dropna(subset=['dlv','made'])
M['success']=[dict(id=x,label=l,**pct(within(d9,x,'dlv',['release']),1)) for x,l in(('made','Made the playoffs'),('post_wins','Each postseason win'),('sb_app','Reached the Super Bowl'),('sb_win','Won the Super Bowl'))]
bt=D[D.release>=1998].groupby('team').agg(w=('win_share','mean'),r=('rel',lambda x: np.log(x).mean()),n=('rel','size')); r_=stats.linregress(bt.w,bt.r); M['between']=dict(b10=100*(math.exp(.1*r_.slope)-1),lo=100*(math.exp(.1*(r_.slope-stats.t.ppf(.975,30)*r_.stderr))-1),hi=100*(math.exp(.1*(r_.slope+stats.t.ppf(.975,30)*r_.stderr))-1),n=len(bt))
wt=pd.read_csv(RAW+'/win_totals.csv'); wt['team']=wt.team.replace({'OAK':'LV','SD':'LAC','STL':'LAR','LA':'LAR'}); wl={(r.team,r.season):r.line for r in wt.itertuples()}
D['line']=[wl.get((r.team,r.season)) for r in D.itertuples()]; D['games']=[SE[(r.team,r.season)].g if (r.team,r.season) in SE else np.nan for r in D.itertuples()]
# totals average above half a win per game, so center them within season before taking the surprise
D['exp']=D.line-D.groupby('release').line.transform('mean')+D.games/2; D['wins_eq']=D.win_share*D.games; D['surprise']=D.wins_eq-D.exp
u=D.dropna(subset=['dlv','surprise']); X=np.column_stack([u.surprise,u.exp]+[(u.release==y).astype(float) for y in sorted(u.release.unique())]); b,se,e,df=ols(X,u.dlv.values,u.team.values); q=stats.t.ppf(.975,df)
M['surprise']=[dict(label=l,est=100*(math.exp(b[i])-1),lo=100*(math.exp(b[i]-q*se[i])-1),hi=100*(math.exp(b[i]+q*se[i])-1),n=len(u),teams=int(u.team.nunique()),first=int(u.release.min()),last=int(u.release.max())) for i,l in((0,'Each win above the preseason line'),(1,'Each win expected before the season'))]
M['line_mae']=dict(line=float((u.wins_eq-u.exp).abs().mean()),flat=float((u.wins_eq-u.games/2).abs().mean()))
# ---------- playoff/titles aftermath ----------
def path(t,base,lo,hi):
    o={}
    for k in range(lo,hi+1):
        y=base+k
        if (t,y) in EV and (t,base) in EV:
            c=[u for u in present[y] if (u,base) in EV]; o[k]=100*(EV[(t,y)]/EV[(t,base)])/(np.mean([EV[(u,y)] for u in c])/np.mean([EV[(u,base)] for u in c]))
    return o
# ---------- cohorts ----------
def coh(y,h,rank='cur'):
    e=y+h
    if e>2026: return None
    if rank=='cur': k={t:EV[(t,y)] for t in present[y]}
    elif rank=='lag': k={t:EV[(t,y-1)] for t in present[y] if (t,y-1) in EV}
    else: k={t:(EV[(t,y)]+EV[(t,y-1)])/2 for t in present[y] if (t,y-1) in EV}
    if len(k)<24: return None
    o=sorted(k,key=lambda t:(k[t],EV.get((t,y-1),0),t)); n=8; lo,hi=o[:n],o[-n:]
    if any((t,e) not in EV for t in lo+hi): return None
    f=lambda c:dict(teams=c,growth=100*np.mean([EV[(t,e)]/EV[(t,y)]-1 for t in c]),dollars=float(np.mean([EV[(t,e)]-EV[(t,y)] for t in c])),median=100*float(np.median([EV[(t,e)]/EV[(t,y)]-1 for t in c])),cagr=100*(np.mean([EV[(t,e)]/EV[(t,y)] for t in c])**(1/h)-1))
    return dict(start=y,h=h,low=f(lo),high=f(hi))
C=[c for h in(1,2,3,5,10) for y in Ys if (c:=coh(y,h))]; Cl=[c for h in(1,2,3,5,10) for y in Ys if y>1998 and (c:=coh(y,h,'lag'))]; Ca=[c for h in(1,2,3,5,10) for y in Ys if y>1998 and (c:=coh(y,h,'avg'))]
rng=np.random.default_rng(7)
def summ(L,h):
    g=np.array([c['low']['growth']-c['high']['growth'] for c in L if c['h']==h]); dl=np.array([c['low']['dollars']-c['high']['dollars'] for c in L if c['h']==h]); a=np.array([c['low']['cagr']-c['high']['cagr'] for c in L if c['h']==h])
    b=max(h,3); n=len(a); bs=[np.mean(np.concatenate([a[i:i+b] for i in rng.integers(0,n-b+1,size=math.ceil(n/b))])[:n]) for _ in range(4000)] if n>b else [np.nan]
    no=[c for c in L if c['h']==h][::h]
    return dict(h=h,n=n,low_wins_pct=int((g>0).sum()),low_wins_usd=int((dl>0).sum()),mean_gap=float(g.mean()),cagr_gap=float(a.mean()),lo=float(np.percentile(bs,2.5)),hi=float(np.percentile(bs,97.5)),nonoverlap_n=len(no),nonoverlap_wins=sum(c['low']['growth']>c['high']['growth'] for c in no))
M['cohort_summary']={k:[summ(L,h) for h in(1,2,3,5,10)] for k,L in(('cur',C),('lag',Cl),('avg',Ca))}; M['cohorts']=C
M['dispersion']=[dict(y=y,sdlog=float(np.std([math.log(EV[(t,y)]) for t in present[y]],ddof=1)),p9010=float(np.percentile([EV[(t,y)] for t in present[y]],90)/np.percentile([EV[(t,y)] for t in present[y]],10)),minmed=float(min(EV[(t,y)] for t in present[y])/np.median([EV[(t,y)] for t in present[y]])),maxmin=max(EV[(t,y)] for t in present[y])/min(EV[(t,y)] for t in present[y])) for y in Ys]
M['league']=[dict(y=y,n=len(present[y]),mean=float(D[D.release==y].ev.mean()),median=float(D[D.release==y].ev.median()),q1=float(D[D.release==y].ev.quantile(.25)),q3=float(D[D.release==y].ev.quantile(.75)),rev=None if y==2024 else float(D[D.release==y].revenue.sum()),mult_agg=None if y==2024 else float(D[D.release==y].ev.sum()/D[D.release==y].revenue.sum()),mult_mean=None if y==2024 else float(D[D.release==y].mult.mean()),cpi=CPI[y]) for y in Ys]
# ---------- one-year-ahead forecasts ----------
Fc=[]
for y in range(2006,2027):
    tr=D[(D.release<y)].dropna(subset=['dlv']); te=D[D.release==y].dropna(subset=['dlv']); lg=tr.groupby('release').dlv.mean().mean()
    lagm=lambda d: d.lv-d.dlv; 
    def rel(d): p=lagm(d); return p-p.groupby(d.release).transform('mean')
    trd=tr.dlv-tr.groupby('release').dlv.transform('mean'); f={}
    f['last value']=lagm(te); f['plus average league growth']=lagm(te)+lg
    b1=np.linalg.lstsq(np.column_stack([rel(tr)]),trd,rcond=None)[0]; f['plus catch-up']=lagm(te)+lg+b1[0]*rel(te)
    wc=lambda d: d.win_share-d.groupby('release').win_share.transform('mean')
    b2=np.linalg.lstsq(np.column_stack([rel(tr),wc(tr)]),trd,rcond=None)[0]; f['plus last season’s wins']=lagm(te)+lg+b2[0]*rel(te)+b2[1]*wc(te)
    for k,v in f.items():
        e=te.lv-v; Fc+= [dict(y=y,model=k,team=t,err=float(z),rerr=float(z-e.mean())) for t,z in zip(te.team,e)]
Fc=pd.DataFrame(Fc); M['forecast']=[dict(model=k,mape=100*float((np.exp(d.err.abs())-1).mean()),rel=100*float(d.rerr.abs().mean()),n=len(d)) for k,d in Fc.groupby('model',sort=False)]
M['forecast_years']={k:[100*float(x) for x in d.groupby('y').rerr.apply(lambda z:z.abs().mean())] for k,d in Fc.groupby('model',sort=False)}
# ---------- championship half-life ----------
D['rl']=D.lv-D.groupby('release').lv.transform('mean'); D['lpop']=np.log(D['pop']); D['linc']=np.log(D.income); D['age']=D.stadium_age.clip(upper=40)
Hs=[('none',None),('5',5),('10',10),('20',20),('30',30),('perm',None)]
for k,h in Hs[1:]:
    D['s'+k]=[stock(r.team,r.season,h) for r in D.itertuples()]; D['p'+k]=[stock(r.team,r.season,h,True) for r in D.itertuples()]
    D['w'+k]=[sum((WP.get((r.team,s),0)>.5)*(1 if h is None else 2**(-(r.season-s)/h)) for s in range(1970,r.season+1)) for r in D.itertuples()]
base=['lpop','linc','age','win3']
def dem(d,c): return (d[c]-d.groupby('release')[c].transform('mean')).values
def roro(feat,years):
    E={}
    for y in years:
        tr=H[H.release<y]; te=H[H.release==y]; cs=base+([feat] if feat else [])
        b=np.linalg.lstsq(np.column_stack([dem(tr,c) for c in cs]),tr.rl.values,rcond=None)[0]; p=np.column_stack([dem(te,c) for c in cs])@b
        for t,a in zip(te.team,(te.rl-te.rl.mean()).values-p): E[(t,y)]=a
    return E
H=D.dropna(subset=['win3']); VAL=range(2008,2021); TST=range(2021,2027)
def score(pre):
    out=[]; B={'v':roro(None,VAL),'t':roro(None,TST)}
    for k,h in Hs:
        f=None if k=='none' else pre+k; r=dict(k=k)
        for nm,yrs in(('v',VAL),('t',TST)):
            E=B[nm] if f is None else roro(f,yrs); r['mae_'+nm]=100*float(np.mean([abs(x) for x in E.values()]))
            ts=sorted({t for t,_ in E}); dd={t:[abs(E[q])-abs(B[nm][q]) for q in E if q[0]==t] for t in ts}; bs=[]
            for _ in range(2000):
                s=rng.integers(0,len(ts),len(ts)); z=[v for i in s for v in dd[ts[i]]]; bs.append(np.mean(z))
            r['d_'+nm]=100*float(np.mean([v for q in dd.values() for v in q])); r['lo_'+nm],r['hi_'+nm]=[100*float(x) for x in np.percentile(bs,[2.5,97.5])]; r['n_'+nm]=len(E)
        if f:
            X=np.column_stack([dem(H,c) for c in base+[f]]); b,se,_,df=ols(X,H.rl.values,H.team.values); q=stats.t.ppf(.975,df); r.update(b=100*(math.exp(b[-1])-1),blo=100*(math.exp(b[-1]-q*se[-1])-1),bhi=100*(math.exp(b[-1]+q*se[-1])-1))
        out.append(r)
    return out
M['halflife']={'s':score('s'),'p':score('p'),'w':score('w')}; M['halflife_meta']=dict(n=len(H),teams=int(H.team.nunique()),val=[2008,2020],test=[2021,2026])
M['titles']={t:dict(sb=SBW.get(t,[]),pre=PRE_SB.get(t,[])) for t in Ts}
# ---------- lag grid ----------
GR=[]; need=lambda r: all((r.team,s) in SE for s in range(r.season-6,r.season+1)); G=D[D.release>=2006]; G=G[[need(r) for r in G.itertuples()]]
for m,l,f in(('win','Regular-season win share',fwp),('made','Playoff appearances per season',fmade),('pw','Postseason wins per season',fpw)):
    for n,lag in itertools.product((1,2,3,5),(0,1,2)):
        x=pd.Series([roll(r.team,r.season-lag,n,f) for r in G.itertuples()],index=G.index); assert x.notna().all()
        xd=(x-x.groupby(G.release).transform('mean')); yd=G.rl-G.rl.groupby(G.release).transform('mean'); g=G.dlv-G.groupby('release').dlv.transform('mean')
        # held out by franchise: does adding x to year means reduce squared error in relative value?
        sse=0
        for t in G.team.unique(): i=G.team==t; b=(xd[~i]*yd[~i]).sum()/(xd[~i]**2).sum(); sse+=((yd[i]-b*xd[i])**2).sum()
        GR.append(dict(m=m,label=l,n=n,lag=lag,r=float(np.corrcoef(xd,yd)[0,1]),rg=float(np.corrcoef(xd,g)[0,1]),oos=float(1-sse/(yd**2).sum())))
M['grid']=GR; M['grid_meta']=dict(n=len(G),teams=int(G.team.nunique()),first=2006,last=2026)
# ---------- stadium events ----------
rel_after=lambda d: next((y for y in Ys if RELEASE[y][0]>=d),None)
SEV=[]
def grp(ts,base):
    p=[path(t,base,-4,6) for t in ts]; return {k-1:float(np.mean([q[k] for q in p])) for k in range(-4,7) if all(k in q for q in p)}
used={}
for i,nm,ts,cd,ct,od,ty,pub,note,url in STADIUM_EVENTS:
    e=dict(id=i,name=nm,teams=ts,commit=cd,commit_text=ct,open=od,type=ty,public=pub,note=note,url=url)
    for a,dt in(('commit',cd),('open',od)):
        if dt and rel_after(dt): z=rel_after(dt) if a=='commit' else int(dt[:4])+1; e[a+'_release']=z; e[a+'_path']={str(k):v for k,v in grp(ts,z-1).items()} if z<=2026 and all((t,z-1) in EV for t in ts) else {}
    if pub: e['public_real']=[round(p*CPI[2026]/cp[(cd or od)[:7]]) for p in pub]
    SEV.append(e)
M['stadiums']=SEV
# aligned openings: every new or rebuilt building used from 2001 on, shared buildings averaged into one event
op={'NY':(['NYG','NYJ'],2010),'LA':(['LAR','LAC'],2020),'DAL':(['DAL'],2009),'SF':(['SF'],2014),'MIN':(['MIN'],2016),'ATL':(['ATL'],2017),'LV':(['LV'],2020),'IND':(['IND'],2008),'ARI':(['ARI'],2006),'PHI':(['PHI'],2003)}; op.update({k:([k],v) for k,v in OTHER_OPENINGS.items()})
AL=[]; win={t:[y for ts,y in op.values() if t in ts] for t in Ts}
for k,(ts,yr) in op.items():
    base=yr  # the edition released around the first kickoff is the last pre-opening observation
    ctrl=[t for t in Ts if all((t,y) in EV for y in range(max(1998,base-3),min(2026,base+3)+1)) and not any(abs(o-yr)<=5 for o in win[t]) and t not in ts and not(t=='LAR' and 2011<=yr<=2021) and not (t=='LAC' and 2012<=yr<=2021)]
    p=grp(ts,base); c={}
    for j in range(-4,7):
        z=[path(t,base,j,j).get(j) for t in ctrl]; z=[v for v in z if v]; 
        if z: c[j-1]=float(np.mean(z))
    AL.append(dict(id=k,teams=ts,year=yr,path={str(a):b for a,b in p.items()},gap={str(a):p[a]-c[a] for a in p if a in c},nctrl=len(ctrl)))
M['aligned']=AL
def agg(key,ks,bal=None):
    o=[]
    for j in range(-5,6):
        z=[e[key][str(j)] for e in AL if str(j) in e[key] and (bal is None or all(str(q) in e[key] for q in bal))]
        if z: s=np.std(z,ddof=1)/math.sqrt(len(z)); q=stats.t.ppf(.975,len(z)-1); o.append(dict(k=j,mean=float(np.mean(z)),lo=float(np.mean(z)-q*s),hi=float(np.mean(z)+q*s),n=len(z)))
    return o
M['aligned_avg']=agg('gap',None)
# ---------- local revenue ----------
L=D[D.release.isin([2023,2025,2026])&D.local.notna()]; Q=L.groupby('team').agg(local=('local','mean'),lpop=('lpop','mean'),linc=('linc','mean'),age=('age','mean'),ev=('ev','last'),win=('win5','last')).reset_index(); assert len(Q)==32
Q['ll']=np.log(Q.local); grpm={'NYG':'NY','NYJ':'NY','LAR':'LA','LAC':'LA'}; Q['g']=Q.team.map(lambda t:grpm.get(t,t))
Q['aff']=[math.log(sum(ms.loc[c,'hh200k'] for c in metro(t,2025))/(2 if t in grpm else 1)) for t in Q.team]; Q['big']=[math.log(sum(ms.loc[c,'workplaces500'] for c in metro(t,2025))/(2 if t in grpm else 1)) for t in Q.team]
def loo(cs,y='ll'):
    p=np.zeros(len(Q))
    for g in Q.g.unique():
        i=(Q.g==g).values; X=np.column_stack([np.ones(len(Q))]+[Q[c] for c in cs]); b=np.linalg.lstsq(X[~i],Q[y].values[~i],rcond=None)[0]; p[i]=X[i]@b
    return p
MM={}
for nm,cs in(('No market information',[]),('Population',['lpop']),('Population and income',['lpop','linc']),('Population, income, stadium age',['lpop','linc','age']),('High-income households',['aff']),('Large workplaces',['big'])):
    p=loo(cs); MM[nm]=dict(cs=cs,mae=float(np.mean(np.abs(np.exp(p)-Q.local))),mape=100*float(np.mean(np.abs(np.exp(p)/Q.local-1))),r2=float(1-((Q.ll-p)**2).sum()/((Q.ll-loo([]))**2).sum()))
    if cs==['lpop']: Q['exp']=np.exp(p); sdr=float(np.std(Q.ll-p,ddof=2))
    if cs==['lpop','linc','age']: Q['exp3']=np.exp(p)
M['local_models']=MM; tq=stats.t.ppf(.9,30)
M['local']=[dict(team=r.team,local=r.local,exp=r.exp,exp3=r.exp3,lo=r.exp*math.exp(-tq*sdr),hi=r.exp*math.exp(tq*sdr)) for r in Q.itertuples()]
gbalt=None
_m=METRO['GB']; METRO['GB']=['24580']; Q2=Q.lpop.copy(); Q.loc[Q.team=='GB','lpop']=math.log(np.mean([pop('GB',s) for s in(2022,2024,2025)])); pa=np.exp(loo(['lpop'])); M['gb_alt']=float(pa[(Q.team=='GB').values][0]); Q['lpop']=Q2; METRO['GB']=_m
# ---------- comparison calculator ----------
K=D[(D.release>=2015)].dropna(subset=['win5']); cs=['lpop','linc','age','s20','win5']
X=np.column_stack([dem(K,c) for c in cs]); b,se,e,df=ols(X,K.rl.values,K.team.values); q=stats.t.ppf(.975,df)
cond=float(np.linalg.cond((X-X.mean(0))/X.std(0))); vif=[float(1/(1-np.corrcoef(X[:,i],X[:,[j for j in range(5) if j!=i]]@np.linalg.lstsq(X[:,[j for j in range(5) if j!=i]],X[:,i],rcond=None)[0])[0,1]**2)) for i in range(5)]
h=[]; h0=[]
for g in K.team.unique():
    gg={'NYG','NYJ'} if g in('NYG','NYJ') else {'LAR','LAC'} if g in('LAR','LAC') else {g}; i=K.team.isin(gg).values; bb=np.linalg.lstsq(X[~i],K.rl.values[~i],rcond=None)[0]; j=(K.team==g).values&(K.release==2026).values; h+=list(K.rl.values[j]-X[j]@bb); h0+=list(K.rl.values[j])
c26=K[K.release==2026]; mu={c:float(c26[c].mean()) for c in cs}
M['calc']=dict(vars=cs,b=[float(x) for x in b],lo=[float(x) for x in b-q*se],hi=[float(x) for x in b+q*se],mean=mu,mlv=float(c26.lv.mean()),teams={r.team:dict(v={c:float(getattr(r,c)) for c in cs},ev=r.ev,pop=r.pop if not callable(r.pop) else None,income=r.income,sa=int(r.stadium_age),titles=int(r.sb_titles)) for r in c26.rename(columns={'pop':'pop'}).itertuples()},sd=float(np.std(h,ddof=0)),mape=100*float(np.mean(np.abs(np.exp(-np.array(h))-1))),mape0=100*float(np.mean(np.abs(np.exp(-np.array(h0))-1))),n=len(K),teams_n=int(K.team.nunique()),cond=cond,vif=vif,range={c:[float(K[c].min()),float(K[c].max())] for c in cs})
# ---------- sales ----------
SL=[]
for i,t,mo,lab,pr,stg,stake,ok,note,src in SALES:
    y=max(k for k in Ys if RELEASE[k][0][:7]<mo); pv=EV[(t,y)]; m0=RELEASE[y][0]; el=(int(mo[:4])-int(m0[:4]))*12+int(mo[5:])-int(m0[5:7])
    ny=y+1; lgm=None
    if ny in Ys and (t,ny) in EV: o=[u for u in present[ny] if u!=t and (u,y) in EV]; g=np.mean([EV[(u,ny)] for u in o])/np.mean([EV[(u,y)] for u in o]); span=(int(RELEASE[ny][0][:4])-int(m0[:4]))*12+int(RELEASE[ny][0][5:7])-int(m0[5:7]); lgm=float(g**(el/span)-1)
    SL.append(dict(id=i,team=t,month=mo,label=lab,price=pr,prior=pv,edition=y,months=el,premium=100*(pr/pv-1),adj=None if lgm is None else 100*(pr/(pv*(1+lgm))-1),league=None if lgm is None else 100*lgm,stage=stg,stake=stake,ok=ok,note=note,src=[SOURCES[s][2] if s in SOURCES else s for s in src]))
o=[s for s in SL if s['ok']]; M['sales']=SL; M['sales_sum']=dict(n=len(o),medabs=float(np.median([abs(s['prior']/s['price']-1)*100 for s in o])),medprem=float(np.median([s['premium'] for s in o])),meanprem=float(np.mean([s['premium'] for s in o])),above=sum(s['premium']>0 for s in o),adj_med=float(np.median([s['adj'] for s in o if s['adj'] is not None])))
# ---------- write ----------
def cl(x):
    if isinstance(x,dict): return {str(k):cl(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [cl(v) for v in x]
    if isinstance(x,(np.integer,)): return int(x)
    if isinstance(x,(float,np.floating)): 
        assert not math.isinf(x); return None if x!=x else float(f'{x:.6g}')
    return x
cols=['ev','revenue','oi','win_share','w','l','t','made','bye','post_wins','sb_app','sb_win','win3','win5','playoffs5','sb_titles','sb10','stock20','pop','income','stadium_age','national']
page=dict(teams={t:list(TEAMS[t]) for t in Ts},releases={y:list(RELEASE[y]) for y in Ys},cpi=CPI,cols=cols,rows=[[r.team,r.release,r.stadium]+[None if getattr(r,c) is None or getattr(r,c)!=getattr(r,c) else getattr(r,c) for c in cols] for r in D[['team','release','stadium']+cols].rename(columns={}).itertuples()] if False else [[r['team'],int(r['release']),r['stadium']]+[r[c] for c in cols] for r in D.to_dict('records')],M=M,sources=SOURCES,built='2026-12-28')
json.dump(cl(page),open(OUT+'/page.json','w'),ensure_ascii=False,separators=(',',':'),allow_nan=False); D.to_pickle(OUT+'/D.pkl')
D.to_pickle(OUT+'/D.pkl'); json.dump(cl(M),open(OUT+'/models.json','w'))
print('page bytes',os.path.getsize(OUT+'/page.json'))
if __name__=='__main__':
    P=lambda k: print(k,json.dumps(cl(M[k]),default=str)[:1800])
    for k in('wins','wins_checks','success','between','surprise','line_mae','cohort_summary','forecast','halflife','aligned_avg','local_models','gb_alt','sales_sum'): P(k)
    print({k:v for k,v in cl(M['calc']).items() if k!='teams'}); print([(s['id'],s['edition'],s['prior'],round(s['premium']),s['adj'] and round(s['adj'])) for s in SL])
    print([(g['m'],g['n'],g['lag'],round(g['r'],2),round(g['rg'],2),round(g['oos'],3)) for g in GR],M['grid_meta']); print(sorted([(round(100*(r['local']/r['exp']-1)),r['team'],round(r['local'])) for r in cl(M['local'])]))
