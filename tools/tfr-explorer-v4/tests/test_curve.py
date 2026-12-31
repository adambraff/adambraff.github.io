"""Clicks every dot in the specification curve and checks that the page then shows that model.
Usage: python3 tests/test_curve.py  (needs Playwright and Chrome, and none of the raw data)"""
import os,sys,http.server,threading,functools
from playwright.sync_api import sync_playwright
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None;H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=T)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{srv.server_port}/index.html';bad=0
def ok(n,v,x=''):
    global bad;print('pass' if v else 'FAIL',n,x);bad+=not v
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']);L=[]
    def page(h='',w=1360):
        g=b.new_context(viewport=dict(width=w,height=860),reduced_motion='reduce').new_page();g.on('pageerror',lambda e:L.append(str(e)));g.goto(U+h);g.wait_for_function('window.READY===1');g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)");return g
    # A range that ends within a hundredth of a standard error of zero is left out of the zero check, because rounding in the stored data decides it.
    # For each dot: estimate and range against the Python curve, text, scatter slope, highlighted dot, and the shared link.
    g=page();r=g.evaluate("""()=>{const o={n:0,fit:0,wrong:[],text:[],slope:[],dot:[],link:[]},nl=q=>q.querySelector('circle').getAttribute('fill')==INK;
      for(const key in D.M.fam){const[f,s]=key.split('|');for(const ly of f=='rel'?[1]:[0,1]){Object.assign(st,{f,s,ly,l:0});focal();
        const C=D.M.fam[key].curve.filter(z=>z[0]==ly&&z[3]!=null),ids=[...document.querySelectorAll('#spec [data-k]')].map(q=>q.dataset.k);
        for(const id of ids){const[fe,m]=id.split('|').map(Number),z=C.find(z=>z[1]==fe&&z[2]==m),tag=key+' lag'+ly+' '+id;document.querySelector(`#spec [data-k="${id}"]`).onclick();const R=fitNow(),u=FOC[f].u,se=(z[5]-z[4])/4;o.n++;
          const e=Math.max(...['b','lo','hi'].map((k,i)=>Math.abs(R[k]-z[3+i])/se));if(!(e<.05))o.wrong.push(tag);else o.fit=Math.max(o.fit,e);
          const t=$('coT').textContent;if(!t.includes(Math.abs(z[3]*u).toFixed(2)+(z[3]<0?' fewer':' more'))&&Math.abs(R.b*u-z[3]*u)*200<Math.abs(Math.abs(z[3]*u*100)%1-.5)||Math.min(Math.abs(z[4]),Math.abs(z[5]))>.01*se&&/excludes zero/.test(t)!=(z[4]*z[5]>0))o.text.push(tag);
          let a=0,d=0;R.xs.forEach((v,i)=>{a+=v*R.ys[i];d+=v*v});if(Math.abs(a/d-R.b)>1e-6*Math.max(1,Math.abs(R.b)))o.slope.push(tag);
          const on=[...document.querySelectorAll('#spec [data-k]')].filter(nl).map(q=>q.dataset.k);if(on.join()!=id)o.dot.push(tag+' lit '+on);
          const q=read(hash());if(['f','s','l','k','ly','fe'].some(k=>q[k]!==st[k]))o.link.push(tag)}}}return o}""")
    ok(f"{r['n']} dots: estimate and range match Python",not r['wrong'],f"{len(r['wrong'])} wrong, largest gap among the rest {r['fit']:.4f} standard errors {r['wrong'][:2]}")
    for k,t in(('text','written estimate agrees'),('slope','scatterplot slope agrees'),('dot','the selected dot is the one highlighted'),('link','the shared link restores it')):ok(t,not r[k],(len(r[k]),r[k][:2]))
    # The reported case, with real clicks: internet use, own country, child mortality only.
    g=page('#v4&c=KOR&t=0.75&l=4');T4="document.getElementById('coT').textContent";ok('older links keep year effects',g.evaluate("Math.abs(fitNow().b-D.M.fam['net|all'].steps.adj.b)<1e-5"))
    g.locator('#spec [data-k="0|2"]').click(position=dict(x=2,y=60));t=g.evaluate(T4);ok('child mortality only, own country: positive and uncertain','more' in t and 'includes zero' in t,t);ok('the text does not claim the year is held fixed','the year' not in g.inner_text('#coD'),g.inner_text('#coD'))
    g.wait_for_timeout(300);h=g.evaluate('location.hash');ok('reload shows the same estimate',page(h).evaluate(T4)==t,h)
    y=g.locator('#ctl [value=yr]');ok('the year box is clear',y.count()==1 and not y.is_checked())
    if y.count():
        y.click();ok('checking the year moves to the matching dot',g.evaluate("fitNow().b")!=0 and g.evaluate("[...document.querySelectorAll('#spec [data-k]')].filter(q=>q.querySelector('circle').getAttribute('fill')==INK).map(q=>q.dataset.k).join()")=='1|2')
        g.locator('#ctl [value=yr]').click();g.click('#lad2 [data-i="2"]');g.click('#lad3 [data-i="4"]');ok('the step button holds the year fixed again',g.locator('#ctl [value=yr]').is_checked())
    q=page('#v4&c=KOR&t=0.75&l=4&fe=c&k=mort',375);ok('no sideways scroll on a phone',q.evaluate("document.documentElement.scrollWidth<=innerWidth"));ok('no page errors',not L,L[:3]);b.close()
print('failed',bad);sys.exit(bool(bad))
