# Makes the Poki upload from the main game file: same code, Poki switch on, no app/home-screen bits.
import re,sys,zipfile,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=open(os.path.join(ROOT,'index.html')).read()
head='''<script>window.__POKI=true;
try{localStorage.setItem("__pk","1");localStorage.removeItem("__pk");}catch(e){const m={};try{Object.defineProperty(window,"localStorage",{configurable:true,value:{getItem:k=>k in m?m[k]:null,setItem:(k,v)=>{m[k]=String(v);},removeItem:k=>{delete m[k];},clear:()=>{for(const k in m)delete m[k];},key:i=>Object.keys(m)[i]??null,get length(){return Object.keys(m).length;}}});}catch(e2){}}
</script>
<script src="https://game-cdn.poki.com/scripts/v2/poki-sdk.js"></script>
'''
out=src
for pat in [r'<meta name="apple-mobile-web-app-[^>]*>\n',r'<link rel="manifest"[^>]*>\n',r'<link rel="apple-touch-icon"[^>]*>\n',r'<link rel="icon"[^>]*>\n']:
    out,n=re.subn(pat,'',out);assert n>=1,pat
out=out.replace('<meta charset="utf-8">','<meta charset="utf-8">\n'+head,1)
os.makedirs(os.path.join(ROOT,'poki-build'),exist_ok=True)
open(os.path.join(ROOT,'poki-build','index.html'),'w').write(out)
z=os.path.join(ROOT,'poki-build','divot-days-golf-poki.zip')
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:f.write(os.path.join(ROOT,'poki-build','index.html'),'index.html')
print(len(out),os.path.getsize(z))
