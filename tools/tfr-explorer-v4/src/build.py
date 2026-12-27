"""Assembles index.html. Usage: python3 build.py OUTPUT"""
import base64,sys,os
from paths import OUT
H=os.path.dirname(os.path.abspath(__file__));F=H+'/fonts';B=OUT+'blob.js';b=lambda f:base64.b64encode(open(f,'rb').read()).decode();r=lambda f:open(os.path.join(H,f)).read()
js='\n'.join(r(f).split("if(typeof module")[0] if f in('engine.js','stats.js','panel.js') else r(f) for f in('engine.js','stats.js','panel.js','base.js','act1.js','act2.js','act2b.js','act3.js','steps.js','main.js'))
s=r('page.html')
for k,v in dict(__ANY__=b(F+'/any.woff2'),__ATK__=b(F+'/atk.woff2'),__BLOB__=open(B).read(),__JS__=js).items():s=s.replace(k,v)
open(sys.argv[1],'w').write(s);print(len(s)//1024,'KB')
