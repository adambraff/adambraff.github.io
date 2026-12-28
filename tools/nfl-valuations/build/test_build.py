"""Data and model checks. Usage: NFL_OUT=... python3 test_build.py (needs pandas, numpy, statsmodels)."""
import os,sys,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,statsmodels.formula.api as smf
OUT=os.environ.get('NFL_OUT','work'); H=os.path.dirname(os.path.abspath(__file__)); T=pd.read_csv(H+'/../data/team_years.csv'); D=pd.read_pickle(OUT+'/D.pkl'); M=json.load(open(OUT+'/models.json')); n=0
def ok(name,c):
    global n; assert c,name; n+=1; print('PASS',name)
near=lambda a,b,t=1e-3: abs(a-b)<=t*max(1,abs(b))
ok('29 editions, unique team-years',T.forbes_edition.nunique()==29 and not T.duplicated(['team','forbes_edition']).any())
ok('club counts 30/31/32',[int((T.forbes_edition==y).sum()) for y in(1998,1999,2000,2002,2003,2026)]==[30,30,31,31,32,32])
ok('each season: wins equal losses, even ties',all(d.wins.sum()==d.losses.sum() for y,d in T[T.forbes_edition>=2003].groupby('forbes_edition')) and all(d.ties.sum()%2==0 for y,d in T[T.forbes_edition>=2000].groupby('forbes_edition')))
g=lambda t,y,c: T[(T.team==t)&(T.forbes_edition==y)][c].iloc[0]
ok('Pittsburgh 2022 was 9-8',(g('PIT',2023,'wins'),g('PIT',2023,'losses'))==(9,8))
ok('canceled game: Buffalo and Cincinnati played 16',all(g(t,2023,'wins')+g(t,2023,'losses')==16 for t in('BUF','CIN')))
ok('ties count half',near(g('DAL',2026,'win_share'),7.5/17))
ok('titles are as of 2019: KC, PHI, TB, LAR one each',all(g(t,2019,'super_bowls_to_date')==1 for t in('KC','PHI','TB','LAR')))
ok('February title counts for that year’s edition only',g('PHI',2024,'super_bowls_to_date')==1 and g('PHI',2025,'super_bowls_to_date')==2 and g('SEA',2026,'super_bowls_to_date')==2)
ok('stadiums at the 2019 edition',[g(t,2019,'home_stadium').split(',')[0] for t in('LV','LAR','LAC')]==['Oakland Coliseum','Los Angeles Memorial Coliseum','Dignity Health Sports Park'])
ok('no negative stadium ages',(T.stadium_age>=0).all())
ok('expansion: Houston and Cleveland start when they played',T[T.team=='HOU'].forbes_edition.min()==2003 and T[T.team=='CLE'].forbes_edition.min()==2000)
ok('incomplete windows are blank',T[(T.team=='HOU')&(T.forbes_edition<2005)].win_share_3yr.isna().all() and T[(T.team=='HOU')&(T.forbes_edition==2005)].win_share_3yr.notna().all())
ok('missed playoffs are true zeroes',T[(T.forbes_edition>=2000)].postseason_wins.notna().all())
ok('2024 revenue left blank, never estimated',T[T.forbes_edition==2024].revenue_usd_m.isna().all() and T[T.forbes_edition!=2024].revenue_usd_m.notna().all())
P=pd.read_csv(H+'/../data/value_bridges.csv',keep_default_na=False,na_values=['']); ch=P.end_value_usd_m-P.start_value_usd_m
ok('bridges add up',(ch-P.revenue_effect_usd_m-P.multiple_effect_usd_m).abs().max()<.2 and (P.shared_revenue_effect_usd_m+P.local_revenue_effect_usd_m-P.revenue_effect_usd_m).abs().max()<.2)
ok('bridges include negative contributions',(P.multiple_effect_usd_m<0).any() and (P.local_revenue_effect_usd_m<0).any())
from importlib import import_module
ok('decay weights at 30 years',[round(2**(-30/h),6) for h in(5,10,20,30)]==[0.015625,0.125,0.353553,0.5])
f=smf.ols('dlv~win_share+C(release)',D.dropna(subset=['dlv'])).fit(cov_type='cluster',cov_kwds=dict(groups=D.dropna(subset=['dlv']).team.astype('category').cat.codes),use_t=True); w=[x for x in M['wins'] if x['id']=='growth'][0]
ok('winning model matches statsmodels',near(100*(math.exp(.1*f.params['win_share'])-1),w['est']) and near(100*(math.exp(.1*f.conf_int().loc['win_share',0])-1),w['lo']) and near(100*(math.exp(.1*f.conf_int().loc['win_share',1])-1),w['hi']))
f=smf.ols('lv~win_share+C(release)+C(team)',D).fit(cov_type='cluster',cov_kwds=dict(groups=D.team.astype('category').cat.codes),use_t=True); w=M['wins'][0]
ok('two-way level model matches statsmodels',near(100*(math.exp(.1*f.params['win_share'])-1),w['est']))
d=D[D.release>=2000].dropna(subset=['dlv','made']); f=smf.ols('dlv~made+C(release)',d).fit(); ok('playoff model matches statsmodels',near(100*(math.exp(f.params['made'])-1),M['success'][0]['est']))
K=D[D.release>=2015].copy(); f=smf.ols('rl~lpop+linc+age+s20+win5+C(release)',K).fit(); ok('calculator coefficients match statsmodels',all(near(f.params[c],b) for c,b in zip(M['calc']['vars'],M['calc']['b'])))
c=[x for x in M['cohorts'] if x['start']==2024 and x['h']==2][0]; ok('2024 cohorts: 84.49% v 58.38%, $3.68B v $4.39B',near(c['low']['growth'],84.49405) and near(c['high']['growth'],58.37767) and near(c['low']['dollars'],3681.25) and near(c['high']['dollars'],4387.5))
ok('Forbes multiples 8.3x (2022) and 13.4x (2026) reproduced',[round(l['mult_agg'],1) for l in M['league'] if l['y'] in(2022,2026)]==[8.3,13.4])
B=T.pivot(index='team_name',columns='forbes_edition'); q=pd.DataFrame({'team':B.index,'ev24':B['value_usd_m'][2024].astype(int).values,'ev26':B['value_usd_m'][2026].astype(int).values})
for y in(23,24,25):
    for a,b in(('w','wins'),('l','losses'),('t','ties')): q[f'{a}{y}']=B[b][2001+y].astype(int).values
q.to_csv(OUT+'/benchmark_export.csv',index=False)
print(n,'checks passed')
