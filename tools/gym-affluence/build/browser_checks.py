"""Interface checks in a real browser. Serve the tool folder first:  python3 -m http.server 8765  (needs playwright)."""
from playwright.sync_api import sync_playwright
import re,sys,csv,io
U='http://localhost:8765/index.html';n=0
def ok(c,m):
    global n;assert c,m;n+=1
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in(375,1280):
        g=b.new_page(viewport=dict(width=w,height=900),accept_downloads=True);er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto(U);g.wait_for_selector('#ctab table')
        g.eval_on_selector_all('details','d=>d.forEach(x=>x.open=true)');g.wait_for_timeout(300);ok(g.evaluate('document.documentElement.scrollWidth')<=w,f'no sideways scroll at {w}')
        cnt=lambda:sum(int(x) for x in g.eval_on_selector_all('#key b','e=>e.map(x=>x.textContent)'))
        for d in('pay','inc'):
            g.click(f'#dir [data-v={d}]')
            for h in('all','one'):
                g.click(f'#hhs [data-v={h}]')
                for i in range(g.locator('.plate').count()): g.locator('.plate').nth(i).click();ok(cnt()==100,'lockers sum to 100');ok('NaN' not in g.inner_text('#say') and 'undefined' not in g.inner_text('#say'),'sentence')
        # direction change keeps the cell; keyboard moves the selection
        g.goto(U);g.wait_for_selector('#ctab table');g.locator('.plate').nth(4).click();g.click('#dir [data-v=inc]');ok('60 to $99' in g.inner_text('#say'),'cell kept: '+g.inner_text('#say'));g.locator('.plate[aria-checked=true]').focus();g.keyboard.press('ArrowUp');ok('300,000 or more' in g.inner_text('#say'),'arrow keys')
        ok('dir=inc' in g.url and 'j=4' in g.url,'state in URL');g2=b.new_page(viewport=dict(width=w,height=900));g2.goto(g.url);g2.wait_for_selector('#ctab table');ok(g2.inner_text('#say')==g.inner_text('#say'),'link restores the view');g2.close()
        # market with neither default chain keeps the choice and says so
        g.fill('#mk','St. Louis, MO-IL');g.keyboard.press('Tab');g.wait_for_function("document.getElementById('msay').textContent.startsWith('St. Louis')");g.select_option('#mA','Equinox');ok('No Equinox locations in this market' in g.inner_text('#msay') and g.input_value('#mA')=='Equinox','missing chain is kept and named')
        g.fill('#q','planet');rows=g.locator('#ctab tbody tr').count()
        with g.expect_download() as dl: g.click('#dlb')
        t=open(dl.value.path()).read();ok(len(list(csv.reader(io.StringIO(t))))-1==rows,'download follows the filter')
        g.locator('#ctab tbody tr').first.focus();g.keyboard.press('Enter');ok(g.locator('#ctab tr[aria-selected=true]').count()==1,'row selection by keyboard')
        for pp in range(6):
            for k in('1','3','5'):
                g.select_option('#pp',str(pp));g.select_option('#pk',k);x=g.inner_text('#psay');ok('NaN' not in x and 'undefined' not in x,'pair text')
        g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)");g.select_option('#d0','3');g.select_option('#d1','8');ok('$75–100K' in g.inner_text('#splitsay'),'split text updates');g.select_option('#d1','3');ok('don’t overlap' in g.inner_text('#splitsay'),'same group handled')
        g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)");body=g.inner_text('main');ok(not re.search(r'NaN|undefined|null|\[\[',body),'no stray values');ok(not er,er)
        ok(g.evaluate("[...document.querySelectorAll('input,select')].every(e=>e.labels.length)"),'every control has a label')
        g.close()
    g=b.new_page();g.route('**/data/markets/*',lambda r:r.abort());g.goto(U);g.wait_for_function("document.getElementById('msay').textContent.includes('didn’t load')");ok(True,'map fallback')
    r=b.new_page();r.goto(U)
    for h in r.eval_on_selector_all('a[download]','a=>a.map(x=>x.href)'): ok(r.request.get(h).ok,h)
print(n,'browser checks passed')
