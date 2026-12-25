# Makes the Watrfall Play upload (a zip with index.html and play.js at the top) from the main game file.
# Watrfall's rules: no localStorage/sessionStorage/cookies (saves go through the Play SDK), no network calls,
# no alert/confirm/prompt, no popups or address changes, no ads, an on-screen mute button and the M key.
# Portal mode (window.__POKI) already hides the online extras; window.__WF turns on the Watrfall hooks in the game.
import re,zipfile,os,shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=open(os.path.join(ROOT,'index.html')).read()
out=src
for pat in [r'<meta name="apple-mobile-web-app-[^>]*>\n',r'<link rel="manifest"[^>]*>\n',r'<link rel="apple-touch-icon"[^>]*>\n',r'<link rel="icon"[^>]*>\n']:
    out,n=re.subn(pat,'',out);assert n>=1,pat
# browser storage -> an in-memory store that is saved through the Play SDK
out=out.replace('localStorage','__wfStore').replace('sessionStorage','__wfSess')
# no prompt() anywhere (those flows are hidden in portal builds anyway) and no outside addresses in the code
out,n=re.subn(r'\bprompt\(','__wfNo(',out);assert n>=1
out,n=re.subn(r'const LB_URL="[^"]*"','const LB_URL=""',out);assert n==1
out=out.replace('https://lester-dotcom.github.io/golf-classic/','./')
# the game script waits until the player's save has been loaded (first screen is drawn before that)
a='<script>\n(function(){'
assert out.count(a)==1
out=out.replace(a,'<script type="text/plain" id="wfGame">\n(function(){',1)
head='''<script src="play.js"></script>
<script>window.__POKI=true;window.__WF=true;
(function(){
  var M={},S={},ready=false,t=null,has=Object.prototype.hasOwnProperty;
  function mk(o,keep){return{getItem:function(k){return has.call(o,k)?o[k]:null;},setItem:function(k,v){o[k]=String(v);if(keep)later();},removeItem:function(k){delete o[k];if(keep)later();},
    clear:function(){for(var k in o)delete o[k];if(keep)later();},key:function(i){return Object.keys(o)[i]||null;},get length(){return Object.keys(o).length;}};}
  window.__wfStore=mk(M,true);window.__wfSess=mk(S,false);window.__wfNo=function(){return null;};
  function flush(){clearTimeout(t);t=null;if(!ready)return;var d={};for(var k in M)if(k!=="golf-last-err")d[k]=M[k];try{WatrfallPlay.save(JSON.stringify({v:1,d:d}));}catch(e){}}
  function later(){if(!ready)return;clearTimeout(t);t=setTimeout(flush,1200);}
  document.addEventListener("visibilitychange",function(){if(document.hidden&&t)flush();});
  window.addEventListener("pagehide",function(){if(t)flush();});
  window.fetch=function(){return Promise.reject(new Error("offline"));};
  try{Object.defineProperty(navigator,"share",{value:undefined,configurable:true});}catch(e){}
  function boot(raw,loaded){if(window.__wfBooted)return;window.__wfBooted=1;
    try{var o=raw&&JSON.parse(raw);if(o&&o.d)for(var k in o.d)M[k]=String(o.d[k]);}catch(e){}
    ready=!!loaded; // only save once Play has answered, so a slow start can never overwrite a real save with a blank one
    var g=document.getElementById("wfGame"),s=document.createElement("script");s.text=g.textContent;document.body.appendChild(s);
    var sp=document.getElementById("wfBoot");if(sp)sp.remove();}
  window.__wfStart=function(){var p;try{p=WatrfallPlay.load();}catch(e){p=Promise.resolve(null);}
    p.then(function(r){boot(r,true);},function(){boot(null,true);});setTimeout(function(){boot(null,false);},8000);};
})();
</script>
'''
out=out.replace('<meta charset="utf-8">','<meta charset="utf-8">\n'+head,1)
# a first screen straight away, then load the save
boot='''<div id="wfBoot" style="position:fixed;inset:0;z-index:99;display:flex;flex-direction:column;align-items:center;justify-content:center;background:#14182a;color:#f5cf4a;font:900 34px system-ui,-apple-system,sans-serif">Divot Days<span style="font-size:13px;letter-spacing:6px;color:#9fb0d0;margin-top:4px">GOLF</span><span style="font:600 13px system-ui,sans-serif;color:#8f98ae;margin-top:18px">Loading…</span></div>
<script>requestAnimationFrame(function(){setTimeout(__wfStart,30);});</script>
</body>'''
assert out.count('</body>')==1
out=out.replace('</body>',boot,1)
assert 'localStorage' not in out and 'sessionStorage' not in out and not re.search(r'\bprompt\(',out)
d=os.path.join(ROOT,'watrfall-build');os.makedirs(d,exist_ok=True)
open(os.path.join(d,'index.html'),'w').write(out)
shutil.copy(os.path.join(ROOT,'tools','watrfall','play.js'),os.path.join(d,'play.js'))
z=os.path.join(d,'divot-days-golf-watrfall.zip')
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
    f.write(os.path.join(d,'index.html'),'index.html');f.write(os.path.join(d,'play.js'),'play.js')
print(len(out),os.path.getsize(z))
