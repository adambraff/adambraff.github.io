"""Adds the question box to a copy of the published page. Usage: python3 ask/build_demo.py OUTPUT.html [SERVER_URL]
With a server address, typed questions go to it. Without one, the page is the offline demo.
It never changes index.html, and it needs none of the raw data downloads."""
import os,sys,json
H=os.path.dirname(os.path.abspath(__file__));r=lambda f:open(os.path.join(H,f),encoding='utf-8').read()
s=r('../index.html');out=os.path.abspath(sys.argv[1])
if out==os.path.abspath(os.path.join(H,'../index.html')):sys.exit('Choose another file: this script does not overwrite the published page.')
for tag in('</head>','</body>'):assert s.count(tag)==1,tag
if len(sys.argv)>2:s=s.replace('<title>','<meta name="robots" content="noindex"><title>Test page: ',1)
s=s.replace('</head>','<meta name="claude:search" content="Demo of an ask-a-question box on Fewer babies, a fertility rate explorer. Readers pick a question about a chart, read a short answer with numbers from the page, and show it on the chart. Answers are canned and no AI runs."><style>'+r('ask.css')+'</style></head>')
# The explorer unpacks its data first and then sets READY.
s=s.replace('</body>','<script>'+(f'window.ASK_URL={json.dumps(sys.argv[2])};' if len(sys.argv)>2 else '')+'(function go(){if(!window.READY)return setTimeout(go,50);\n'+r('ask.js')+'\n})()</script></body>')
open(out,'w',encoding='utf-8').write(s);print(len(s)//1024,'KB')
