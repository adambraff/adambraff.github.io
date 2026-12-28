"""Browser checks: the old tool's failure sequence, state, accessibility basics. Serve the repo root on :8765 first. Needs playwright, numpy, pandas, statsmodels."""
import re,sys,os,json,numpy as np,pandas as pd,statsmodels.api as sm; from playwright.sync_api import sync_playwright
U=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8765/tools/nfl-valuations/'; T=pd.read_csv(os.path.dirname(os.path.abspath(__file__))+'/../data/team_years.csv'); n=0
def ok(name,c,x=''):
    global n; assert c,(name,x); n+=1; print('PASS',name)
BAD=re.compile(r'NaN|Infinity|undefined|\bnull\b')
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1200,'height':900}); er=[]; pg.on('pageerror',lambda e:er.append(str(e))); pg.on('console',lambda m:m.type=='error' and er.append(m.text))
    pg.goto(U); pg.wait_for_timeout(500); pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    tx=lambda s: pg.locator(s).inner_text(); S=lambda l,v: (pg.locator(f'#explore select[aria-label="{l}"]').select_option(v),pg.wait_for_timeout(60)); clean=lambda: not BAD.search(tx('main'))
    base=tx('#explore'); ok('2024: slope matches the benchmark ($39.85M a win)','each extra win' in tx('#t-x') and '$40M higher' in tx('#t-x') and '32 teams' in tx('#t-x'),tx('#t-x')); ok('2024 model shows 32 teams','32 rows, 32 teams' in tx('#tb-multi'))
    m24=tx('#tb-multi'); S('Year','pool'); m=tx('#tb-multi'); ok('pooled: chart and model both change','921 team-years' in tx('#t-x') and '921 rows, 32 teams' in m and m!=m24,tx('#t-x'))
    d=T; X=sm.add_constant(d[['win_share','metro_population_per_club','metro_income_per_capita_usd','stadium_age']]/[.1,1e6,1e4,10]); f=sm.OLS(d.value_usd_m,X).fit(cov_type='cluster',cov_kwds=dict(groups=d.team.astype('category').cat.codes),use_t=True)
    js=pg.evaluate("""()=>{const {R,ols}=__nfl;const d=R;const f=ols(d.map(r=>[1,r.win_share/.1,r.pop/1e6,r.income/1e4,r.stadium_age/10]),d.map(r=>r.ev),d.map(r=>r.team));return[f.b,f.se,f.r2,f.q]}""")
    ok('browser regression matches statsmodels',np.allclose(js[0],f.params,rtol=1e-3) and np.allclose(js[1],f.bse,rtol=1e-3) and abs(js[2]-f.rsquared)<1e-4)
    h=pg.evaluate("""()=>{const {R,line}=__nfl;const d=R.filter(r=>r.y===2024);const f=line(d.map(r=>r.w),d.map(r=>r.ev));return[f.b[1],f.se[1]]}"""); e=T[T.forbes_edition==2024]; g=sm.OLS(e.value_usd_m,sm.add_constant(e.wins)).fit(cov_type='HC3'); ok('HC3 errors match statsmodels, slope 39.8504',abs(h[0]-39.8504274)<1e-5 and abs(h[1]-g.bse['wins'])<1e-3,h)
    r=tx('#tb-res').split('\n'); names=[x.split('\t')[0] for x in r if re.match(r'^[A-Z].*\t',x)][1:]; ok('pooled gap list has no repeated team',len(names)==len(set(names))==10,names)
    S('Division','East'); S('Conference','AFC'); ok('AFC East: dots only, no slope, no model','too few to draw' in tx('#t-x') and 'explains' not in tx('#t-x') and 'too few' in tx('#tb-multi') and pg.locator('#d-res').is_hidden() and 'Too few' in tx('#tb-corr'),tx('#t-x'))
    S('Vertical axis','win_share'); ok('win share up the side: no dollars','$' not in tx('#t-x') and '$' not in ' '.join(pg.locator('#f-x svg text').all_text_contents()))
    S('Conference','all'); S('Division','all'); S('Horizontal axis','pop'); ok('win share outcome in points, no gap list','percentage points' in tx('#t-x') and '$' not in tx('#t-x') and pg.locator('#d-res').is_hidden(),tx('#t-x'))
    S('Year','2022'); S('Horizontal axis','y'); ok('single edition year: slope undefined','no slope to estimate' in tx('#t-x') and '$0' not in tx('#t-x'),tx('#t-x'))
    ok('no invalid numbers during the sequence',clean()); pg.locator('#reset').click(); pg.wait_for_timeout(200); ok('reset restores the explorer exactly',tx('#explore')==base and pg.evaluate('location.search')=='')
    S('Year','2024'); S('Horizontal axis','revenue'); ok('2024 revenue explains the gap','did not print revenue' in tx('#t-x')); pg.locator('#reset').click()
    pg.locator('#tb-corr button.cell').nth(5).click(); pg.wait_for_timeout(60); q=pg.locator('#tb-corr button.cell').nth(5).get_attribute('aria-label'); s=pg.evaluate("[__nfl.S.xx,__nfl.S.xv]"); ok('correlation cell sets both axes',s==['win_share','win5'],(q,s)); pg.locator('#reset').click()
    pg.locator('#explore input[aria-label="Super Bowls won to date"]').check(); pg.wait_for_timeout(80); ok('adding a variable refits','Super Bowl' in tx('#tb-m1')); pg.locator('#reset').click()
    with pg.expect_download() as dl: pg.locator('#xcsv').click()
    c=pd.read_csv(dl.value.path()); ok('download equals the plotted points',len(c)==32 and abs(c.estimated.sum()-e.value_usd_m.sum())<1 if 'estimated' in c else len(c)==32 and abs(c.ev.sum()-e.value_usd_m.sum())<1)
    c0=tx('#calcout'); pg.locator('#market input[aria-label="Market size"]').check(); pg.locator('#market input[aria-label="Super Bowls"]').check(); c1=tx('#calcout'); pg.get_by_role('button',name='Reset comparison').click(); ok('calculator changes and resets exactly',c0!=c1 and tx('#calcout')==c0)
    for y in range(1998,2025):
        for k in(1,2,3,5,10):
            if y+k<=2026: pg.evaluate(f"__nfl.set({{cs:{y},ch:{k}}},'cheap')")
    for t in sorted(T.team.unique()): pg.evaluate(f"__nfl.set({{t:'{t}',u:'GB',mt:'{t}',c1:'{t}',ma:1998,mb:2026}})"); assert not BAD.search(tx('main')),t
    for z in pg.evaluate("[...document.querySelector('#stadctl select').options].map(o=>o.value)"): pg.evaluate(f"__nfl.set({{st:'{z}'}},'stad')"); assert not BAD.search(tx('#stadiums')),z
    ok('every team, stadium and holding period draws cleanly',True)
    pg.evaluate("__nfl.set({mt:'HOU',ma:1998,mb:2026},'money')"); ok('late-starting club falls back to its first edition',pg.evaluate('__nfl.S.ma')==2003)
    pg.goto(U+'?t=SEA&u=BUF&xy=pool&xx=pop&xw=1&cs=2014&ch=5'); pg.wait_for_timeout(300); ok('shared link restores state',pg.locator('#team').input_value()=='SEA' and pg.locator('#team2').input_value()=='BUF' and 'only with others in the same year' in tx('#t-x') and 'runs to 2019' in tx('#n-cheap'))
    pg.goto(U+'?t=XX&xy=1850&hl=99&win=5&cs=abc&xx=zzz&mt=foo'); pg.wait_for_timeout(300); ok('bad link values fall back',pg.locator('#team').input_value()=='DAL' and clean())
    pg.locator('#f-win svg').focus(); pg.keyboard.press('ArrowRight'); ok('arrow keys read the chart','to $' in tx('#r-win'))
    ok('every control has a name',pg.evaluate("[...document.querySelectorAll('select,input,button')].every(e=>e.getAttribute('aria-label')||e.textContent.trim()||e.labels&&e.labels.length)"))
    L=pg.evaluate("[...document.querySelectorAll('#dl a')].map(a=>a.href)"); ok('all downloads load',len(L)==9 and all(pg.request.get(x).ok for x in L))
    ok('footer links present','More tools' in tx('.site-footer') and 'Blog' in tx('.site-footer')); ok('all 32 logos drawn on the first chart',pg.locator('#f-win image').count()==32 and pg.evaluate("Promise.all([...document.querySelectorAll('#f-win image')].map(i=>{const m=new Image();m.src=i.getAttribute('href');return m.decode().then(()=>m.naturalWidth===96)})).then(a=>a.every(Boolean))")); ok('no script errors',not er,er)
    for w in(375,768,1440): q=b.new_page(viewport={'width':w,'height':900}); q.goto(U); q.wait_for_timeout(300); q.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); ok(f'no sideways scroll at {w}px',q.evaluate('document.documentElement.scrollWidth<=innerWidth')); q.close()
    b.close()
print(n,'checks passed')
