import base64,sys
b=lambda f:base64.b64encode(open(f,'rb').read()).decode()
s=open('page.html').read()
eng=open('engine.js').read()
for k,v in dict(__ANY__=b('/home/claude/fonts/any.woff2'),__ATK__=b('/home/claude/fonts/atk.woff2'),__BLOB__=open('blob.js').read(),__ENGINE__=eng,__APP__=open('app.js').read()).items(): s=s.replace(k,v)
open(sys.argv[1],'w').write(s);print(len(s))
