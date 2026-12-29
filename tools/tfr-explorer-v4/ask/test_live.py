"""The question box, the real server code in Cloudflare's local runtime, and a fake AI. Nothing leaves this computer.
Usage: python3 ask/test_live.py WRANGLER_PATH [SCREENSHOT_FOLDER]  (needs Playwright, Chrome, Node and Wrangler)"""
import os,sys,subprocess,threading,functools,http.server,tempfile,time,urllib.request
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__));SH=sys.argv[2] if len(sys.argv)>2 else None;bad=0;assert os.path.exists(sys.argv[1]),'Wrangler not found: run npm install in ask/worker'
def ok(n,v,x=''):
    global bad;print('pass' if v else 'FAIL',n,'' if v else x);bad+=not v
D=tempfile.mkdtemp();subprocess.run([sys.executable,H+'/build_demo.py',D+'/index.html','http://127.0.0.1:8798/ask'],check=True)
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=D);h.log_message=lambda *a:None;srv=http.server.ThreadingHTTPServer(('127.0.0.1',8797),h);threading.Thread(target=srv.serve_forever,daemon=True).start()
fake=subprocess.Popen(['node',H+'/worker/test/fake_ai.js']);env={k:v for k,v in os.environ.items() if 'proxy' not in k.lower()};env.update(WRANGLER_SEND_METRICS='false',CI='1')
w=subprocess.Popen([os.path.abspath(sys.argv[1]),'dev','--port','8798','--ip','127.0.0.1','--local','--persist-to',D+'/state','--var','ENABLED:on','OPENROUTER_API_KEY:fake','OPENROUTER_URL:http://127.0.0.1:8799/','ALLOWED_ORIGINS:http://127.0.0.1:8797'],cwd=H+'/worker',env=env,stdout=open(D+'/log','w'),stderr=subprocess.STDOUT)
try:
    for i in range(60):
        try:urllib.request.build_opener(urllib.request.ProxyHandler({})).open('http://127.0.0.1:8798/');break
        except urllib.error.HTTPError:break
        except Exception:time.sleep(.5)
    else:print(open(D+'/log').read());sys.exit('the server did not start')
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_context(viewport=dict(width=1360,height=860),reduced_motion='reduce').new_page();L=[];R=[];g.on('pageerror',lambda e:L.append(str(e)));g.on('request',lambda q:R.append(q.post_data or '') if '/ask' in q.url and q.method=='POST' else 0);g.goto('http://127.0.0.1:8797/');g.wait_for_function('window.ASK')
        N=g.evaluate("['What about South Africa and Niger?','Is the US like Britain?','Compare South Sudan with Turkiye','korea?','How about the DR Congo','tell us why'].map(q=>ASK.named(q).join())");print(N);ok('country names are recognized',N[0]=='ZAF,NER' and set(N[1].split(','))=={'USA','GBR'} and 'SSD' in N[2] and 'SDN' not in N[2] and N[3]=='KOR' and N[5]=='',N)
        N=g.evaluate("['Why are Swedes having fewer babies?','Are the Dutch and the Danes alike?','South Africans or Nigerians?','Do Nigeriens have big families?','Can you polish this up?','Are Native Americans included?','Do the Swiss marry late?'].map(q=>ASK.named(q).join())");ok('names for people are recognized',N==['SWE','DNK,NLD','NGA,ZAF','NER','','USA','CHE'] or [set(x.split(',')) for x in N]==[{'SWE'},{'DNK','NLD'},{'NGA','ZAF'},{'NER'},{''},{'USA'},{'CHE'}],N)
        X=g.evaluate("Object.keys(ASK.ALIAS).filter(k=>!D.C[k])");ok('every alias is a country on the page',not X,X)
        size=g.evaluate("Math.max(...['South Africa United States Niger','Bosnia and Herzegovina, Central African Republic, Dominican Republic'].map(q=>JSON.stringify({q,d:ASK.pack(q)}).length))");ok(f'the largest request fits ({size} characters)',size<22000,size)
        g.locator('#what .askb').click();ask=lambda q:(g.fill('#askQ',q),g.keyboard.press('Enter'));T=lambda:g.inner_text('#askB')
        s0=g.evaluate('JSON.stringify(st)');g.locator('#askB .qs button').first.click();g.wait_for_selector('#askGo');ok('a suggested question sends nothing',not R)
        ask('How many babies were born in Niger?');g.wait_for_selector('text=Written by AI');t=T();ok('a typed question comes back through the server','Niger had 1.1 million births' in t,t);ok('AI text is shown as text','<b>not bold</b>' in t and g.locator('#askB p b').count()==0);ok('asking changes no settings',g.evaluate('JSON.stringify(st)')==s0);SH and g.screenshot(path=SH+'/live-answer.png')
        g.click('#askGo');g.wait_for_timeout(200);ok('the chart shows the country the answer is about',g.evaluate('st.c')=='NER');g.click('#askU');g.wait_for_timeout(200);ok('Undo',g.evaluate('JSON.stringify(st)')==s0)
        ask('is this wrong?');g.wait_for_selector('text=37.4, which');ok('a number that is not on the page is flagged',True)
        ask('try a trick');g.wait_for_selector('#askGo');g.click('#askGo');ok('an unknown country falls back to the chosen one',g.evaluate('st.c')=='KOR');g.click('#askU')
        n=len(R);ask('a slow one');g.wait_for_timeout(300);g.click('text=Cancel');g.wait_for_timeout(3200);ok('Cancel stops it and nothing appears later','Try one of these' in T() and len(R)==n+1,T())
        ask('budget please');g.wait_for_timeout(700);ok('five questions a minute, then a pause',"used up its budget" in T() or 'Wait a minute' in T(),T());print('  ',T().split('\n')[2])
        ask('one more');g.wait_for_timeout(500);ok('the limit holds','Wait a minute' in T(),T());g.locator('#askB .qs button').first.click();g.wait_for_timeout(200);ok('suggested questions still work after the limit','Mainly because' in T())
        ok('no page errors',not L,L)
finally:w.terminate();fake.terminate()
print('failures:',bad);sys.exit(bad>0)
