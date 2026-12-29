"""Browser tests for the demo. Usage: python3 ask/test_demo.py DEMO.html [SCREENSHOT_FOLDER]  (needs Playwright and Chrome)"""
import os,sys,re
from playwright.sync_api import sync_playwright
U='file://'+os.path.abspath(sys.argv[1]);SH=sys.argv[2] if len(sys.argv)>2 else None;bad=0
def ok(n,v,x=''):
    global bad;print('pass' if v else 'FAIL',n,x);bad+=not v
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']);L=[];R=[]
    def page(w=1360,h=860,x=''):
        c=b.new_context(viewport=dict(width=w,height=h),reduced_motion='reduce');g=c.new_page();g.on('pageerror',lambda e:L.append(str(e)));g.on('request',lambda q:R.append(q.url) if q.url.startswith('http') else 0);g.goto(U+x);g.wait_for_function('window.ASK');return g
    shot=lambda g,n:SH and g.screenshot(path=f'{SH}/{n}.png')
    g=page();S='JSON.stringify(st)';ids=g.evaluate('ASK.CANNED.map(k=>k.id)');ok('12 questions',len(ids)==12)
    ok('a button in all 10 steps',g.locator('.askb').count()==10,g.locator('.askb').count())
    g.locator('#what .askb').click();shot(g,'open')
    for i in ids:
        s0=g.evaluate(S);h0=g.evaluate('location.hash');q=g.evaluate('i=>ASK.CANNED.find(k=>k.id==i).q()',i);g.evaluate('q=>ASK.ask(q)',q);g.wait_for_selector('#askB .row');t=g.inner_text('#askB').split('What the live')[0]
        print('\n##',t.replace('\n\n','\n'));ok(i+': clean text, and asking changes nothing',not re.search('NaN|undefined|null|Infinity',t) and g.evaluate(S)==s0 and g.evaluate('location.hash')==h0)
        if g.locator('#askGo').count():
            y0=g.evaluate('scrollY');g.click('#askGo');g.wait_for_timeout(250);s1=g.evaluate(S);w=g.evaluate('i=>{const k=ASK.CANNED.find(k=>k.id==i),v=k.act(k.facts());const r=$(v.to).getBoundingClientRect();return[Object.entries(v.set).every(([a,b])=>st[a]===b),r.top<innerHeight&&r.bottom>0,location.hash==hash(),JSON.stringify(read(location.hash))==JSON.stringify({...st,showRate:undefined})]}',i)
            ok(i+': chart shows it, in view, with a working link',all(w),w);shot(g,'show-'+i);g.click('#askU');g.wait_for_timeout(250);ok(i+': Undo restores settings and place',g.evaluate(S)==s0 and abs(g.evaluate('scrollY')-y0)<3)
    g=page();a=g.evaluate("(()=>{const k=i=>ASK.CANNED.find(k=>k.id==i).facts();return[k('shrink').people_2100,k('steady'),k('migrants')]})()")
    g.evaluate("Object.assign(st,{c:'KOR',t:2.1,m:'un',r:'2040',y:2100});renderAll(0)");ok('South Korea at 2.1 matches the chart',a[0] in g.inner_text('#futH'),a[0])
    w=g.evaluate("(()=>{const o=[],keep=st;for(const c of Object.keys(D.C)){st={...DEF,c,t:nowT(c)};for(const k of ASK.CANNED){const t=JSON.stringify([k.q(),k.a(k.facts())]);if(/NaN|undefined|null|Infinity/.test(t))o.push(c+k.id)}const f=ASK.CANNED[1].facts(),m=ASK.CANNED[2].facts();if(f.rate_needed&&(+f.rate_needed>8.9||+f.rate_needed>Math.max(4,Math.ceil(D.C[f.code].t[75]+.5))))o.push(c+' rate off slider '+f.rate_needed);if(m.net_migrants_per_1000_a_year>20||m.net_migrants_per_1000_a_year<=0)o.push(c+' mig '+m.net_migrants_per_1000_a_year)}st=keep;return o})()");ok('answers are clean for every country',not w,w[:8])
    g=page();g.locator('#why .askb').click();h=g.evaluate('location.hash');g.fill('#askQ','how much of the decline did smartphones cause');g.keyboard.press('Enter');g.wait_for_selector('#askGo');g.click('#askGo');g.wait_for_timeout(200);g.go_back();g.wait_for_timeout(300);ok('Back undoes the chart change',g.evaluate('st.l')==0)
    g.locator('#why .askb').click();g.fill('#askQ','<img src=x onerror=alert(1)>');g.keyboard.press('Enter');g.wait_for_timeout(200);ok('an unknown question says so, and typed HTML stays text','no canned answer' in g.inner_text('#askB') and g.locator('#askB img').count()==0)
    g.keyboard.press('Escape');ok('Escape closes and returns focus',g.evaluate("$('ask').hidden&&document.activeElement.className=='askb'"))
    for w_ in(390,360):
        g=page(w_,780);g.locator('#what .askb').click();g.evaluate("ASK.ask(ASK.CANNED[0].q())");g.wait_for_selector('#askGo');shot(g,f'phone{w_}-answer');ok(f'nothing wider than a {w_}px phone',g.evaluate("document.documentElement.scrollWidth<=innerWidth&&$('ask').scrollWidth<=innerWidth"));g.click('#askGo');g.wait_for_timeout(250);shot(g,f'phone{w_}-show')
    ok('no page errors',not L,L[:3]);ok('no network requests',not R,R[:3])
print('failures:',bad);sys.exit(bad>0)
