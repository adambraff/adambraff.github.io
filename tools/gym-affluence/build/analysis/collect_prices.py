"""First-party club prices from public club pages. One request at a time per site. Stores only price, product, status and amenity fields."""
import json,re,html,subprocess,time,datetime,sys
from concurrent.futures import ThreadPoolExecutor
D=datetime.date(2026,12,27).isoformat()
def get(u): 
    r=subprocess.run(['curl','-sL','-m','40','--retry','1','-A','Mozilla/5.0','-w','\n@@%{http_code}',u],capture_output=True).stdout.decode('utf8','ignore');t,c=r.rsplit('\n@@',1);return t,c
feat=lambda s:[f['properties'] for f in json.load(open(f'atp/{s}.geojson'))['features'] if f['properties'].get('addr:country') in('US',None)]
def crunch(t):
    m=[json.loads(html.unescape(x)) for x in re.findall(r'data-react-class="LocationStep"[^>]*?data-react-props="([^"]*)"',t)] or [json.loads(html.unescape(x)) for x in re.findall(r'data-react-props="([^"]*)"',t) if '&quot;plans&quot;' in x]
    c=m[0].get('club') or m[0];P=[]
    for p in c.get('plans') or []:
        for m in p.get('mms_prices') or []:
            if m.get('base_price'): P.append(dict(plan=p['category'],term=m['payment_type'],dues=m['base_price'],annual=m.get('annual_fee'),enroll=m.get('enrollment_fee'),processing=m.get('recurring_processing_fee')))
    return dict(id=c['id'],status=c.get('status'),opened=(c.get('opened_at') or '')[:10] or None,club_type=c.get('club_type'),amen=[a['name'] for a in c.get('amenities') or []],plans=P,currency=c.get('currency'))
def eos(t):
    s=t.replace('\\\\','\\').replace('\\"','"');P=[]
    for m in re.finditer(r'"planType":"(\w+)".{0,200}?"header":"([^"]+)","baseMonthlyPayment":([\d.]+).{0,900}?"baseEnrollmentFee":([\d.]+|null).{0,900}?"annualFeeWithTax":([\d.]+|null).{0,3000}?"isMonthToMonthVariant":(true|false)',s,re.S):
        n=lambda x:None if x=='null' else float(x);P.append(dict(plan=m[2],term='month to month' if m[6]=='true' else 'other',dues=n(m[3]),enroll=n(m[4]),annual=n(m[5])))
    v=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'<script.*?</script>','',t,flags=re.S)));m=re.search(r'As low as \$ ?(\d+) ?(\d\d)',v)
    return dict(low=float(m[1]+'.'+m[2]) if m else None,plans=[dict(x) for x in {tuple(sorted(p.items(),key=str)) for p in P}],presale='presale' in v[:3000].lower(),amen=sorted(set(re.findall(r'"name":"([^"\\]{3,60})"',s)))[:80])
def vasa(t):
    L=[json.loads(m) for m in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>',t,re.S) if 'makesOffer' in m];out=dict(plans=[],amen=[])
    for l in L:
        for n in l.get('@graph',[l]):
            for o in n.get('makesOffer',[]) or []: out['plans'].append(dict(plan=o['name'].replace(' membership',''),dues=o['priceSpecification']['price'],annual=None,enroll=None,term=None))
            out['amen']+=[a['name'] for a in n.get('amenityFeature',[]) or [] if a.get('value')]
    e=re.findall(r'sale cross-out">\$([\d.]+)',t);out['enroll_regular']=[float(x) for x in e]
    v=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'<script.*?</script>','',t,flags=re.S)));out['annual_text']=[v[max(0,m.start()-90):m.end()+90] for m in re.finditer(r'(?i)annual (?:club )?(?:enhancement )?fee',v)][:2];return out
def onelife(t):
    m=re.search(r'<script type="application/ld\+json">(.*?)</script>',t,re.S);g=re.search(r'"latitude":\s*(-?[\d.]+),\s*"longitude":\s*(-?[\d.]+)',t);A={k:(re.search(rf'"{k}":\s*"([^"]*)"',t) or [0,None])[1] for k in('streetAddress','addressLocality','addressRegion','postalCode')}
    v=re.sub(r'<[^>]+>','|',re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S));v=re.sub(r'(\s*\|\s*)+','|',re.sub(r'[ \t\r\n]+',' ',v));P=[dict(plan=a.strip(),dues=float(b+'.'+c),enroll=float(d),annual=None,term='12-month agreement') for a,b,c,d in re.findall(r'\|([^|$]{2,40})\|\$\|(\d+)\|(\d\d)\|/mo\*?\|\+ \$(\d+) One Time',v)]
    d=re.search(r'"description":\s*"([^"]*)"',t);i=v.find('Club Features|');return dict(lat=float(g[1]) if g else None,lon=float(g[2]) if g else None,**A,plans=P,desc=d and d[1],amen=v[i+14:i+500].split('|TAKE A')[0].split('|') if i>0 else [],soon=bool(re.search('(?i)coming soon|presale|pre-sale|opening soon',v)))
def lifetime(t):
    m=re.search(r'"startingPrice":"([\d.]+)"',t);k=lambda f:(re.search(rf'"{f}":"([^"]*)"',t) or [0,None])[1];q=re.search(r'([\d,]{5,8})[- ]+(?:[a-z-]+ ){0,3}(?:square[- ]f|sq\.? ?f)',t,re.I)
    v=re.sub(r'<[^>]+>',' ',t);q=re.search(r'([\d,]{5,8})[- ]+(?:[a-z-]+ ){0,3}(?:square[- ]f|sq\.? ?f)',v,re.I)
    slug=t.rsplit('mmsClubId',1)[0];nav=sorted(set(re.findall(r'/locations/[a-z]{2}/[a-z0-9-]+/([a-z0-9/-]+)\.html',t)))
    return dict(plans=[dict(plan='Starting price, one adult',dues=float(m[1]),annual=None,enroll=None,term='month to month')] if m else [],opened=(k('openDate') or '')[:10] or None,level=k('membershipLevel'),status=k('open'),sqft=int(q[1].replace(',','')) if q else None,nav=nav)
def run(name,items,fn):
    out=[]
    for ref,u,p in items:
        try:
            t,c=get(u);r=fn(t if fn is crunch else html.unescape(t))
        except Exception as e: r=dict(error=repr(e)[:120]);c=locals().get('c')
        out.append(dict(chain=name,ref=ref,url=u,http=c,date=D,city=p.get('addr:city'),st=p.get('addr:state'),addr=p.get('addr:street_address'),**{k:v for k,v in r.items()}));json.dump(out,open(f'prices/{name}.json','w'));time.sleep(.5)
    return name,len(out),sum(bool(o.get('plans')) for o in out),sum('error' in o for o in out)
J=[('crunch',[(p['ref'],p['website'],p) for p in feat('crunch_fitness')],crunch),('eos',[(p['ref'],p['website'],p) for p in feat('eos_fitness_us')],eos),('vasa',[(p['ref'],p['website'],p) for p in feat('vasa_fitness_us')],vasa),('lifetime',[(p['ref'],p['website'],p) for p in feat('life_time') if 'Work' not in (p.get('name') or '')],lifetime),('onelife',[(u.rsplit('/',1)[-1],u,{}) for u in open('prices/ol_urls.txt').read().split()],onelife)]
if len(sys.argv)>1: J=[(n,i[:3],f) for n,i,f in J]
with ThreadPoolExecutor(5) as e:
    for r in e.map(lambda a:run(*a),J): print(r)
