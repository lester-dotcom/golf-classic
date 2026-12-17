import asyncio,shutil,json
from playwright.async_api import async_playwright
from cap import Cap
async def main():
    async with async_playwright() as p:
        C=Cap();await C.open(p)
        for d in ['s3']:shutil.rmtree(d,ignore_errors=True)
        # S3 short putt and birdie
        await C.ev("CAMF=null;setCourse('parkland');beginRound('prac',0);closeCard();'ok'");await C.step(30)
        await C.ev("closeCard();phase='aim';WX.cond='sunny';WIND.mph=0;'ok'")
        setp="(()=>{const p=HOLE.pin;ball.x=p.x-1.2;ball.y=p.y-3.4;ball.h=0;lie='green';strokes=2;phase='aim';})(),'ok'"
        await C.ev(setp)
        g=json.loads(await C.ev("(()=>{const a0=Math.atan2(HOLE.pin.y-ball.y,HOLE.pin.x-ball.x);let best=null;for(let v=2;v<12;v+=0.05)for(let da=-0.3;da<=0.3;da+=0.004){const r=simPutt(ball.x,ball.y,a0+da,v);if(r.done==='holed'){best={v:v+0.25,a:a0+da};return JSON.stringify(best);}}return 'null'})()"))
        print('putt',g)
        await C.ev("CAMF=()=>{const p=HOLE.pin;window.__s3=window.__s3||{x:(ball.x+p.x)/2,y:(ball.y+p.y)/2};camT.s=H/9;camT.x=__s3.x-0.6;camT.y=__s3.y+0.4;},'ok'")
        await C.ev("camTarget();Object.assign(cam,camT);'ok'");await C.step(40);await C.rec('s3',10)
        await C.ev(f"takeShot({{putt:true,ang:{g['a']},v:{g['v']},power:0.3}}),'ok'")
        await C.ev('SPD=1.8,1');n=0
        while n<200:
            await C.rec('s3',1,10+n);n+=1
            if await C.ev("phase==='holed'"):break
        print('holed after',n);await C.ev('SPD=1,1')
        await C.rec('s3',75,10+n)
        print(await C.ev("JSON.stringify({phase,R:REACT&&REACT.k})"),C.errs)
        await C.b.close()
asyncio.run(main())
