"""Team seasons 1970-2025. 1999+ from nflverse game results; 1970-98 regular-season win shares from Rodney Fort's compilation."""
import os,sys; sys.path.insert(0,os.path.dirname(__file__)); import pandas as pd
RAW=os.environ.get('NFL_RAW','raw'); OUT=os.environ.get('NFL_OUT','work'); LAST=2025
g=pd.read_csv(RAW+'/games.csv',low_memory=False); g=g[(g.season<=LAST)&g.result.notna()]
fix={'OAK':'LV','SD':'LAC','STL':'LAR','LA':'LAR'}
for c in('home_team','away_team'): g[c]=g[c].replace(fix)
a=[]
for r in g.itertuples():
    for t,o,pf,pa,h in((r.home_team,r.away_team,r.home_score,r.away_score,1),(r.away_team,r.home_team,r.away_score,r.home_score,0)):
        a.append((r.season,t,r.game_type,pf,pa,h,r.stadium,r.location))
a=pd.DataFrame(a,columns='season team type pf pa home stadium loc'.split()); rows=[]
for (s,t),d in a.groupby(['season','team']):
    R=d[d.type=='REG']; P=d[d.type!='REG']; w=int((R.pf>R.pa).sum()); l=int((R.pf<R.pa).sum()); ti=int((R.pf==R.pa).sum())
    ty=set(P.type); h=R[(R.home==1)&(R['loc']=='Home')].stadium
    rows.append(dict(season=s,team=t,w=w,l=l,t=ti,g=len(R),wp=(w+.5*ti)/len(R),made=int(len(P)>0),bye=int(len(P)>0 and 'WC' not in ty),pw=int((P.pf>P.pa).sum()),sbapp=int('SB' in ty),sbwin=int(((P.type=='SB')&(P.pf>P.pa)).sum()),home_stadium=h.mode().iloc[0] if len(h) else ''))
S=pd.DataFrame(rows)
sb=pd.read_csv(OUT+'/superbowls.csv'); sb=sb[sb.game<=60]
for r in sb[sb.season>=1999].itertuples():
    assert S[(S.season==r.season)&(S.sbwin==1)].team.tolist()==[r.winner],r
    assert set(S[(S.season==r.season)&(S.sbapp==1)].team)=={r.winner,r.loser},r
for s,d in S.groupby('season'): assert d.w.sum()==d.l.sum() and d.t.sum()%2==0,s
st=pd.read_csv(RAW+'/standings.csv'); st['team']=st.team.replace(fix); st=st[st.season<=LAST]
m=S.merge(st,on=['season','team'],suffixes=('','_s')); assert len(m)==len(st); bad=m[(m.w!=m.wins)|(m.l!=m.losses)|(m.t!=m.ties)]; print('standings mismatches',len(bad),'of',len(m))
assert S[(S.season==2022)&(S.team=='PIT')][['w','l']].values.tolist()==[[9,8]]
assert set(S[(S.season==2022)&S.team.isin(['BUF','CIN'])].g)=={16}
# 1970-98 win shares, using the ties-corrected sheet where it applies
f=pd.read_excel(RAW+'/fort/NFLWinning/NFLWinPercIndex.xls',header=None); hdr=[int(float(x)) if str(x).replace('.0','').isdigit() else x for x in f.iloc[1]]
from forbes_parse import team
old=[]
for r in f.iloc[2:].values.tolist():
    if r[0]!='NFL': continue
    loc,nm=str(r[1]).strip(),str(r[2]).strip(); k=team(nm)
    if (loc,nm)==('Baltimore','Colts'): k='IND'
    if nm=='Oilers': k='TEN'
    if 'Browns' in nm: k='CLE'
    if not k: continue
    for y,x in zip(hdr,r):
        if isinstance(y,int) and 1970<=y<=2001:
            try: v=float(x)
            except: continue
            if v==v and 0<=v<=1: old.append((y,k,v,loc+' '+nm))
O=pd.DataFrame(old,columns='season team wp src'.split()); 
print('dups',O[O.duplicated(['season','team'],keep=False)].sort_values(['team','season']).head(6).to_string())
c=O[O.season>=1999].merge(S,on=['season','team']); print('Fort v games 1999-2001 max gap',(c.wp_x-c.wp_y).abs().max(),len(c)); print(O[O.season<1999].groupby('season').size().to_dict())
O=O[O.season<1999].drop_duplicates(['season','team'])
O[['season','team','wp']].to_csv(OUT+'/old_seasons.csv',index=False); S.to_csv(OUT+'/seasons.csv',index=False)
S=S.sort_values(['team','season']); S['chg']=S.home_stadium!=S.groupby('team').home_stadium.shift()
print(S[S.chg&(S.season>1999)][['team','season','home_stadium']].to_string())
print(S.groupby('season').agg(n=('team','size'),g=('g','max'),made=('made','sum')).T.to_string())
