"""Browser acceptance tests. Usage: python3 tests/test_page.py  (needs Playwright and Chrome)"""
import os,sys,json,http.server,threading,functools
from playwright.sync_api import sync_playwright
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=T);H.log_message=lambda *a:None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{srv.server_port}/index.html';bad=0
def ok(n,v,x=''):
    global bad;print('pass' if v else 'FAIL',n,x);bad+=not v
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']);L=[]
    def page(h='',w=1360,ht=860,rm='reduce'):
        c=b.new_context(viewport=dict(width=w,height=ht),reduced_motion=rm);g=c.new_page();g.on('pageerror',lambda e:L.append(str(e)));g.on('console',lambda m:L.append(m.text) if m.type=='error' and 'favicon' not in m.text and '404' not in m.text else 0);g.goto(U+h);g.wait_for_function('window.READY===1');return g
    S="([i,v])=>{const e=document.getElementById(i);e.value=v;e.dispatchEvent(new Event('input'))}";arr="JSON.stringify([S,births,scaleB])";txt=lambda g,i:g.evaluate(f"document.getElementById('{i}').textContent")
    g=page();g.select_option('#country','USA');g.evaluate(S,['tfr','2.1']);g.click('#migM [data-v=zero]');g.evaluate(S,['yr','2060']);g.wait_for_timeout(300);a=g.evaluate(arr);h=g.evaluate('location.hash');g.reload();g.wait_for_function('window.READY===1');ok('USA 2.10, zero migration, 2060: reload gives identical arrays',a==g.evaluate(arr) and '2060' in txt(g,'futH'),h);ok('a shared link gives identical arrays',page(h).evaluate(arr)==a);ok('every flow is zero',g.evaluate("S.every(s=>!s.net)"))
    g.evaluate("location.hash='#v4&c=JPN&t=1.50&m=rate&g=-4'");g.wait_for_timeout(300);x=g.evaluate(arr);ok('negative migration restores',page('#v4&c=JPN&t=1.50&m=rate&g=-4').evaluate(arr)==x and g.evaluate("S[3].net<0"))
    g=page('#KOR-2.10');ok('old v3 links work with UN migration',g.evaluate("st.c=='KOR'&&st.t==2.1&&st.m=='un'"));g=page('#v4&c=ZZZ&t=99&m=x&f=nope&y=abc');ok('a bad link falls back to defaults',g.evaluate("st.c=='KOR'&&st.m=='un'&&st.f=='net'&&st.y==2100"))
    g=page();g.select_option('#country','FRA');g.wait_for_timeout(150);g.select_option('#country','NER');g.wait_for_timeout(150);g.go_back();g.wait_for_timeout(300);ok('Back returns to the previous country',g.evaluate("st.c")=='FRA');g.click('#reset');ok('Reset',g.evaluate("st.t==nowT('FRA')&&st.m=='un'"))
    w=g.evaluate("(()=>{const r=[];for(const c of['KOR','USA','NER','WLD','ARE']){st={...DEF,c};st.t=1;run();const a=[scaleB,...wid().slice(0,76)].join();st.t=4;run();r.push(a==[scaleB,...wid().slice(0,76)].join())}return r})()");ok('past stripes never change with the future setting',all(w),w)
    g=page('#v4&c=NER&t=6.00');ok('icon count matches its key',g.evaluate("(()=>{const n=[...document.querySelectorAll('#babies strong')].map(e=>+e.textContent),k=[...document.querySelectorAll('#babies .kids')].map(e=>e.children.length),u=+(document.getElementById('genK').textContent.match(/Each figure is (\\d+)/)||[0,1])[1];return n.every((v,i)=>Math.round(v/u)==k[i])})()"),txt(g,'genK')[:28])
    g=page();r=g.evaluate("(()=>{const o=[];for(const m of['later','later']){st.d=m;st.dr=1;st.dc=2;delay();o.push($('delTxt').textContent)}st.dr=0;st.d='later';delay();o.push($('delH').textContent);return o})()");ok('delay of one year per decade reads 1.80, none reads right','1.80' in r[0] and '1.80' in r[1] and 'right' in r[2])
    n=0
    B=json.load(open(os.environ.get('DATA',T+'/work')+'/out/best.json'));CR=json.load(open(os.environ.get('DATA',T+'/work')+'/out/countries_raw.json'));w=0
    for c in('KOR','USA','NER','SWE','IND'):
        for o in(1996,2005,2013,2023):
            for h in(1,4,5,8,10):
                t=B['c'][c]['t'];j=o-1950;k=B['co'][str(o)][h-1];r=max(.4,t[j]+k[0]+k[1]*t[j]+k[2]*t[j]**2/10+sum(a*(t[j]-t[j-z]) for a,z in zip(k[3:],(1,3,5,10))));a,b_=B['c'][c]['r'][o-1985];m=a**(h/5) if h<=5 else a**(2-h/5)*b_**(h/5-1);q=g.evaluate("([c,o,h])=>{const p=fcast(c,o,h);return[p.r,p.b]}",[c,o,h]);w=max(w,abs(q[0]-r),abs(q[1]/(CR[c]['b'][j]*r/t[j]*m)-1))
    ok('page forecasts match Python in 100 cases',w<1e-6,w);ok('forecast hides the outcome when none is known',g.evaluate("(()=>{st.fo=2023;st.fh=5;best();return !/Actual/.test($('bfs').textContent)&&/scored yet/.test($('bfT').textContent)})()"))
    bad_=g.evaluate("(()=>{const o=[];for(const c of Object.keys(D.BF.c))for(const v of['b','r'])for(const y of[1996,2013,2023])for(const h of[1,10]){Object.assign(st,{c,fv:v,fo:y,fh:h});best();const t=$('best').innerText+$('bfs').innerHTML+$('bfw').innerHTML;if(/NaN|undefined|Infinity/.test(t))o.push(c+v+y+h)}return o})()");ok('every country forecast draws cleanly',not bad_,bad_[:4])
    g=page();r=[]
    for v in('n','cbr','tfr'):g.click(f'#ms [data-v={v}]');r.append(g.evaluate("[...document.querySelectorAll('#msv rect')].map(e=>+e.getAttribute('width'))"))
    ok('France leads on births and on the rate, Argentina on births per person',r[0][1]>r[0][0] and r[1][0]>r[1][1] and r[2][1]>r[2][0]);g.evaluate(S,['bage','50']);ok('the rate adds up to the published figure',txt(g,'bldT').split('had ')[1][:4]=='0.72',txt(g,'bldT'))
    ok('all babies wear pink',g.evaluate("!$('babies').innerHTML.includes(BLUE)"));h=page('#v4&c=USA&t=1.6&fo=2010&fh=7&fv=r&ms=tfr');ok('forecast settings come back from a link',h.evaluate("st.fo==2010&&st.fh==7&&st.fv=='r'&&$('foO').textContent=='2010'&&$('fhO').textContent=='2017'"))
    for f in g.evaluate("Object.keys(FOC)"):
        for s in('all','oecd'):
            g.evaluate("([f,s])=>{st.f=f;st.s=s;for(const l of[0,1,2,3,4,5]){st.l=l;st.al=Math.min(l,3);allRows();focal()}magnitude()}",[f,s]);n+=6
            if g.evaluate("/NaN|undefined|Infinity/.test(document.getElementById('why').innerText+document.getElementById('sca').innerHTML+document.getElementById('spec').innerHTML)"):ok(f'no broken numbers {f} {s}',False)
    ok(f'{n} explanation views draw without broken numbers',True);d=g.evaluate("(()=>{st.f='unemp';st.s='oecd';st.l=4;st.k='gdp.mort.urb';const r=fitNow();let a=0,b=0;r.xs.forEach((v,i)=>{a+=v*r.ys[i];b+=v*v});return[Math.abs(a/b-r.b),r.b,D.M.fam['unemp|oecd'].steps.adj.b]})()");ok('scatter slope = model slope = Python',d[0]<1e-8 and abs(d[1]-d[2])<1e-5,d)
    z=g.evaluate("(()=>{const o=[];for(const k in D.M.fam){const[f,s]=k.split('|');st.f=f;st.s=s;const r=fitNow(5),p=D.M.fam[k].steps.start;o.push(Math.abs(r.b-p.b)/p.se,Math.abs(r.lo-p.lo)/p.se)}return Math.max(...o)})()");ok('start-alike comparison matches Python for every factor',z<.02,z)
    g.evaluate("st.f='net';st.s='all';allRows();focal()");g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)");g.locator('#spec [data-k]').nth(70).click();ok('a dot in the model chart loads the scatterplot',g.evaluate("st.l>=1"),g.evaluate("st.k"))
    for e in('unemp','epu','curve','spread'):g.click(f'#ex [data-v={e}]')
    ok('births response shows and compares the guess','guessed' in txt(g,'lpT'))
    for m in('ed','re','mar'):g.click(f'#mx [data-v={m}]')
    ok('survey mix headline',"%" in txt(g,'mxH'),txt(g,'mxH'))
    for q in(('sex','1'),('by','b'),('sex','0')):g.click(f'#{q[0]} [data-v="{q[1]}"]')
    ok('birth-decade view',len(txt(g,'gapH'))>10,txt(g,'gapH'))
    for c,un,pe in(('ISR',.602,.095),('KOR',.432,.328),('USA',.110,.125)):
        z=g.evaluate("c=>{const r=ur(c);return[miss(r.un,r.act),miss([r.start,r.start,r.start,r.start],r.act)]}",c);ok(f'forecast scores by hand: {c}',abs(z[0]-un)<.006 and abs(z[1]-pe)<.006,[round(v,3) for v in z])
    ok('nothing later than 2001 is shown before the reveal',not g.evaluate("/Actual|estimate of the past/.test(document.getElementById('gsvg').textContent)"));g.locator('#gsvg [data-i="0"]').focus();g.keyboard.press('ArrowUp');ok('keyboard moves a forecast point',g.evaluate("mine[0]>ur('ISR').start"));g.evaluate("mine=Array(5).fill(ur(q[gi]).start)");g.click('#gshow');t=txt(g,'gres');ok('a flat forecast equals no change',t.split('missed by ')[1][:4]==t.split('missed by ')[-1][:4],t);g.click('#gnext');g.evaluate("mine=[...ur(q[gi]).un,ur(q[gi]).un20]");g.click('#gshow');ok('identical forecasts tie','tie' in txt(g,'gres'))
    g.click('#chips [data-h=pho]');g.click('#chips [data-h=rel]');ok('chosen explanations return at the end',g.evaluate("document.querySelectorAll('#rev h3').length")==2)
    for w,h in((375,812),(768,1024),(1360,860)):
        q=page('',w,h);z=q.evaluate("[document.documentElement.scrollWidth,innerWidth]");ok(f'no sideways scroll at {w}px',z[0]<=z[1],z)
    g=page('#survey');g.wait_for_timeout(300);ok('chapter links open the chapter',abs(g.evaluate("document.getElementById('survey').getBoundingClientRect().top"))<120)
    for f in g.evaluate("[...document.querySelectorAll('a[href^=\"data/\"]')].map(a=>a.getAttribute('href'))"):ok('download exists: '+f,os.path.getsize(T+'/'+f)>200)
    g=page('',1360,860,'no-preference');g.mouse.move(900,200);g.wait_for_timeout(400);g.evaluate(S,['tfr','2.1']);g.wait_for_timeout(300);ok('motion on: stripes and tooltip respond','babies' in txt(g,'tip'));ok('no page errors',not L,L[:3]);b.close()
print('failed',bad);sys.exit(bool(bad))
