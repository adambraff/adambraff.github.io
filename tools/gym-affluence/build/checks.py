"""Numerical acceptance checks on the published files."""
import pandas as pd,numpy as np,json,re,pathlib
T=pathlib.Path(__file__).resolve().parent.parent;Q=T/'data';h=(T/'index.html').read_text();D=json.loads(re.search(r'const D=(\{.*?\});\n</script>',h,re.S)[1]);n=0
def ok(c,m):
    global n;assert c,m;n+=1
for hh in('all','one'):
    V=D['ce']['views'][hh];cell=np.array(V['cell'],float)
    ok(abs(cell[:8].sum()-100)<.02,'joint table sums to 100');ok(np.allclose(cell[8],cell[6:8].sum(0),atol=.002),'pooled group equals its parts')
    ok(np.allclose(np.array(V['col'],float)[:8].sum(0),100,atol=.1),'payment groups sum to 100');ok(np.allclose(np.array(V['row'],float).sum(1),100,atol=.1),'income rows sum to 100')
    # row and column shares describe the same cells (implicate averaging allows a small difference)
    pay=cell[:,1:];ok(np.nanmax(abs(100*pay/pay.sum(1,keepdims=True)-np.array(V['row'],float)))<.6,'row shares match joint cells');ok(np.nanmax(abs(100*cell[:8]/cell[:8].sum(0)-np.array(V['col'],float)[:8]))<.6,'column shares match joint cells')
s=pd.read_csv(Q/'spending_by_income.csv');ok((abs(s.p/100*s.m-s.a)<.12).all(),'participation x amount = average')
d=pd.read_csv(Q/'spending_decomposition.csv');ok((abs(d.participation_dollars+d.payment_size_dollars-d.gap)<.001).all(),'split adds to the gap')
for c in D['geo']['chains']: ok(abs(c['metro']+c['gap']-c['local'])<.02,'metro + gap = local '+c['c'])
for k,v in D['geo']['matrix'].items(): ok(0<=v[0]<=100 and '|'.join(k.split('|')[::-1]) not in D['geo']['matrix'],'matrix stored once, reciprocal derived')
p=pd.read_csv(Q/'prices.csv');z=p[p.annual_fee.notna()];ok((abs(z.steady_monthly-(z.monthly_dues+z.annual_fee/12))<.011).all(),'steady-state price');ok(p[p.annual_fee.isna()].steady_monthly.isna().all(),'unknown fees stay missing')
c=pd.read_csv(Q/'clubs.csv');ok(len(c)==sum(x['n'] for x in D['geo']['chains'] if not x['b']),'club counts agree');ok(not c.duplicated(['chain','lat','lon']).any(),'no repeated clubs')
m=pd.read_csv(Q/'market_estimates.csv');I=D['ix']['idx'];tot=0
for f in(Q/'markets').glob('*.json'):
    for k,v in json.loads(f.read_text()).items():
        r=next(x for x in I if x[0]==k);ok(len(v['c'])==sum(r[9]),'market club count '+k);tot+=len(v['c'])
ok(tot==int(c.metro.notna().sum()),'explorer covers every metro club')
txt=re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S);ok('[[' not in txt,'no unfilled numbers')
for w in('earlier version','previous version','first version','February 2026','replaced','corrected','replication','Gymdesk','Placer'): ok(w.lower() not in h.lower(),'no version history or excluded source: '+w)
print(n,'checks passed')
