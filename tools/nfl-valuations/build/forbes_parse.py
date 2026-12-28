"""Shared helpers for reading the Forbes tables in Rodney Fort's public workbooks."""
import pandas as pd, re, warnings
warnings.filterwarnings('ignore')
KEY=[('ARI','arizona','cardinals'),('ATL','atlanta','falcons'),('BAL','baltimore','ravens'),('BUF','buffalo','bills'),('CAR','carolina','panthers'),('CHI','chicago','bears'),('CIN','cincinnati','bengals'),('CLE','cleveland','browns'),('DAL','dallas','cowboys'),('DEN','denver','broncos'),('DET','detroit','lions'),('GB','green bay','packers'),('HOU','houston','texans'),('IND','indianapolis','colts'),('JAX','jacksonville','jaguars'),('KC','kansas city','chiefs'),('LAC','san diego','chargers'),('LAR','st. louis','rams'),('LV','oakland','raiders'),('MIA','miami','dolphins'),('MIN','minnesota','vikings'),('NE','new england','patriots'),('NO','new orleans','saints'),('NYG','giants','giants'),('NYJ','jets','jets'),('PHI','philadelphia','eagles'),('PIT','pittsburgh','steelers'),('SEA','seattle','seahawks'),('SF','san francisco','49ers'),('TB','tampa','buccaneers'),('TEN','tennessee','titans'),('WAS','washington','redskins')]
def team(s):
    s=str(s).lower().split('/')[0]
    if len(s)>40: return None
    for a,c,n in KEY:
        if re.search(r'\b'+re.escape(n)+r'\b',s): return a
    for a,c,n in KEY:
        if c in s: return a
    for k,a in {'commanders':'WAS','las vegas':'LV','st louis':'LAR','st.louis':'LAR','dolpins':'MIA'}.items():
        if k in s: return a
    return None
def money(x):
    if x is None or x!=x: return None
    s=str(x).replace(',','').replace('\xa0','').replace('$','').strip()
    m=re.match(r'^(-?[\d.]+)\s*([BM]?)',s)
    if not m: return None
    v=float(m.group(1)); return round(v*1000,3) if m.group(2)=='B' else v
