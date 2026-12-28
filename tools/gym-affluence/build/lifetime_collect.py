import json,re,subprocess,time,csv
d=json.load(open('atp/life_time.geojson'))['features'];out=[]
for f in d:
    p=f['properties']
    if p.get('addr:country')!='US' or 'Work' in (p.get('name') or ''): continue
    t=subprocess.run(['curl','-sL','-m','30','-A','Mozilla/5.0','-w','\n@@%{http_code} %{url_effective}',p['website']],capture_output=True).stdout.decode('utf8','ignore')
    m=re.search(r'"startingPrice":"([^"]*)"',t);k=re.search(r'starts?\s+at\s+\$(\d+)',t)
    out.append([p['ref'],p['name'],p['addr:city'],p['addr:state'],*f['geometry']['coordinates'],m and m[1],k and k[1],t.rsplit('@@',1)[-1]])
    csv.writer(open('lt_prices.csv','w')).writerows(out);time.sleep(.6)
print(len(out),sum(bool(o[6]) for o in out),sum(bool(o[7]) for o in out),[o for o in out if o[6] and o[7] and o[6]!=o[7]][:9]);print(out[:4]);print([(o[1],o[-1]) for o in out if not o[6]])
