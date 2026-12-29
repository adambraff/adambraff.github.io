"""Adds the question box to the published page.
  python3 ask/build_demo.py --live                   put the current box in index.html, replacing any older copy of it
  python3 ask/build_demo.py OUTPUT.html [SERVER_URL]  make a separate test page; without a server address it is the offline demo
Run --live after changing ask.js or ask.css, and after rebuilding index.html with src/build.py, which leaves the box out.
It needs none of the raw data downloads."""
import os,re,sys,json
H=os.path.dirname(os.path.abspath(__file__));r=lambda f:open(os.path.join(H,f),encoding='utf-8').read()
PAGE=os.path.abspath(os.path.join(H,'../index.html'));SERVER='https://braff-ask.braff.workers.dev/ask';live=sys.argv[1]=='--live'
A,Z='<!-- question box, from ask/ -->','<!-- end of question box -->'
s=re.sub(re.escape(A)+'.*?'+re.escape(Z),'',r(PAGE),flags=re.S);out=PAGE if live else os.path.abspath(sys.argv[1]);url=SERVER if live else sys.argv[2] if len(sys.argv)>2 else ''
if out==PAGE and not live:sys.exit('Choose another file, or use --live to change the published page.')
for tag in('</head>','</body>'):assert s.count(tag)==1,tag
if not live:s=s.replace('<title>','<meta name="robots" content="noindex"><title>Test page: ',1)
s=s.replace('</head>',A+'<style>'+r('ask.css')+'</style>'+Z+'</head>')
# The explorer unpacks its data first and then sets READY.
s=s.replace('</body>',A+'<script>'+(f'window.ASK_URL={json.dumps(url)};' if url else '')+'(function go(){if(!window.READY)return setTimeout(go,50);\n'+r('ask.js')+'\n})()</script>'+Z+'</body>')
open(out,'w',encoding='utf-8').write(s);print(len(s)//1024,'KB')
