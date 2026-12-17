import asyncio,re,base64,os,sys,json
from playwright.async_api import async_playwright
HIDE="body *:not(#c){visibility:hidden!important}"
SETUP="""courseUnlocked=()=>true;PF.tut=1;PF.name='Lester';PF.level=12;savePF();CAMM='off';
drawMini=()=>{};shotPanel=()=>{};pill=()=>{};label=()=>{};drawAim=()=>{};drawTiming=()=>{};drawCloseUp=()=>{};toast=()=>{};
window.CAMF=null;const _ct=camTarget;camTarget=function(){if(window.CAMF){window.CAMF();return;}_ct();};window.__T=last||performance.now();window.SPD=1;window.STEP=n=>{for(let i=0;i<n;i++){window.__T+=1000/60*window.SPD;frame(window.__T);}};'ok'"""
class Cap:
    async def open(self,p):
        self.b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        c=await self.b.new_context(viewport={'width':540,'height':540},device_scale_factor=2,service_workers='block')
        self.pg=pg=await c.new_page();self.errs=[];pg.on('pageerror',lambda e:self.errs.append(str(e)[:200]))
        await pg.route(re.compile('railway'),lambda r:r.abort())
        await pg.goto('file:///home/claude/golf-classic/index.html');await pg.wait_for_timeout(1500)
        await pg.add_style_tag(content=HIDE)
        await self.ev("$('top').style.display='none';resize();'ok'")
        await pg.evaluate("()=>{window.requestAnimationFrame=()=>0}");await pg.wait_for_timeout(200)
        await self.ev(SETUP)
    async def ev(self,s):return await self.pg.evaluate("(s)=>window.__golf.ev(s)",s)
    async def step(self,n=1):await self.ev(f"STEP({n}),1")
    async def grab(self,path):
        d=await self.pg.evaluate("()=>document.getElementById('c').toDataURL('image/jpeg',0.93)")
        open(path,'wb').write(base64.b64decode(d.split(',')[1]))
    async def rec(self,folder,n,start=0):
        os.makedirs(folder,exist_ok=True)
        for i in range(n):
            await self.step(1);await self.grab(f"{folder}/{start+i:04d}.jpg")
