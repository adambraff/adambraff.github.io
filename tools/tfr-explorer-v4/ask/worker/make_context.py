"""Writes src/tfr-context.js from the explorer's findings file and page text. Run it after either one changes."""
import os,re,html,json
H=os.path.dirname(os.path.abspath(__file__));T=os.path.join(H,'../..');r=lambda f:open(os.path.join(T,f),encoding='utf-8').read()
p=re.sub(r'<(style|script|svg|select).*?</\1>',' ',r('src/page.html'),flags=re.S);out=[]
for i,b in re.findall(r'<section id="(\w+)"(.*?)</section>',p,flags=re.S):
    t=html.unescape(re.sub(r'<[^>]+>',' ','<x '+b));out.append(f'[{i}] '+re.sub(r'\s+',' ',t).strip())
open(os.path.join(H,'src/tfr-context.js'),'w',encoding='utf-8').write('// Made by make_context.py. Do not edit.\nexport default '+json.dumps('FINDINGS\n'+r('FINDINGS.md')+'\nPAGE TEXT BY STEP\n'+'\n'.join(out),ensure_ascii=False)+';\n')
