import re,sys,csv; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); OUT=os.environ.get('NFL_OUT','.'); RAW=os.environ.get('NFL_RAW',OUT+'/raw'); from forbes_parse import team
s=open(RAW+'/wiki/sb.txt').read(); rows=[]
for b in s.split('\n|-')[1:]:
    m=re.search(r'\{\{Sort\|(\d\d)\|',b) 
    if not m: continue
    n=int(m.group(1)); names=re.findall(r'\[\[(?:\d{4} )?([A-Z0-9][^\]|]*?)(?: season)?(?:\|[^\]]*)?\]\]',b)
    t=[]
    for x in names:
        if 'Colts' in x: k='IND'
        elif 'Cardinals' in x: k='ARI'
        else: k=team(x) if re.search(r'(Packers|Chiefs|Raiders|Jets|Vikings|Colts|Cowboys|Dolphins|Redskins|Steelers|Broncos|Rams|Eagles|49ers|Bengals|Bears|Patriots|Giants|Bills|Chargers|Falcons|Titans|Ravens|Buccaneers|Panthers|Seahawks|Cardinals|Saints)',x) and not re.search('Stadium|Field|Dome',x) else None
        if k and k not in t: t.append(k)
    rows.append((n,1965+n,t[:2]))
rows=[r for r in rows if len(r[2])==2]; seen={}
for r in rows: seen.setdefault(r[0],r)
print(len(seen)); print([(k,v[1],'/'.join(v[2])) for k,v in sorted(seen.items())])
csv.writer(open(OUT+'/superbowls.csv','w')).writerows([('game','season','winner','loser')]+[(k,v[1],v[2][0],v[2][1]) for k,v in sorted(seen.items())])
from collections import Counter; print(Counter(v[2][0] for v in seen.values()))
