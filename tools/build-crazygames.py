# Makes the CrazyGames upload from the main game file.
# Uses the same portal mode as the Poki build (online extras hidden, no service worker, safe localStorage),
# but loads no ad SDK: ads are not allowed in a CrazyGames Basic Launch, and every ad button stays hidden
# because PK.on never turns on without an SDK.
import re,zipfile,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=open(os.path.join(ROOT,'index.html')).read()
head='''<script>window.__POKI=true;window.__CG=true;
try{localStorage.setItem("__pk","1");localStorage.removeItem("__pk");}catch(e){const m={};try{Object.defineProperty(window,"localStorage",{configurable:true,value:{getItem:k=>k in m?m[k]:null,setItem:(k,v)=>{m[k]=String(v);},removeItem:k=>{delete m[k];},clear:()=>{for(const k in m)delete m[k];},key:i=>Object.keys(m)[i]??null,get length(){return Object.keys(m).length;}}});}catch(e2){}}
</script>
'''
out=src
for pat in [r'<meta name="apple-mobile-web-app-[^>]*>\n',r'<link rel="manifest"[^>]*>\n',r'<link rel="apple-touch-icon"[^>]*>\n',r'<link rel="icon"[^>]*>\n']:
    out,n=re.subn(pat,'',out);assert n>=1,pat
out=out.replace('<meta charset="utf-8">','<meta charset="utf-8">\n'+head,1)
d=os.path.join(ROOT,'crazygames-build');os.makedirs(d,exist_ok=True)
open(os.path.join(d,'index.html'),'w').write(out)
z=os.path.join(d,'divot-days-golf-crazygames.zip')
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:f.write(os.path.join(d,'index.html'),'index.html')
print(len(out),os.path.getsize(z))
