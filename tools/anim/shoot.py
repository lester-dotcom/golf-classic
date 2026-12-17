import asyncio,shutil,json
from playwright.async_api import async_playwright
from cap import Cap
async def main():
    async with async_playwright() as p:
        C=Cap();await C.open(p)
        for d in ['s1','s2','s3']:shutil.rmtree(d,ignore_errors=True)
        # S1 tee shot
        await C.ev("setCourse('parkland');beginRound('prac',0);closeCard();'ok'");await C.step(30)
        await C.ev("closeCard();phase='aim';WX.cond='sunny';WIND.mph=2;'ok'")
        await C.ev("CAMF=()=>{const fly=phase!=='aim';camT.s=H/(fly?100:45);camT.x=ball.x;camT.y=ball.y+(fly?28:5);},'ok'")
        await C.step(90);await C.rec('s1',14)
        await C.ev("takeShot({ang:Math.atan2(HOLE.pin.y-ball.y,HOLE.pin.x-ball.x),power:0.85,carry:235}),'ok'")
        await C.rec('s1',10,14);await C.ev("SPD=1.5,1");await C.rec('s1',80,24);await C.ev("SPD=1,1")
        # S2 volcano approach
        await C.ev("CAMF=null;setCourse('volcano');beginRound('prac',0);closeCard();'ok'");await C.step(30)
        await C.ev("closeCard();phase='aim';WX.cond='sunny';WIND.mph=2;(()=>{const p=HOLE.pin,dx=p.x-ball.x,dy=p.y-ball.y,L=Math.hypot(dx,dy),k=(L-115)/L;ball.x+=dx*k;ball.y+=dy*k;lie='fairway';})();'ok'")
        await C.ev("CAMF=()=>{const p=HOLE.pin;camT.s=H/105;camT.x=(ball.x*0.6+p.x*0.4);camT.y=(ball.y*0.6+p.y*0.4)+6;},'ok'")
        await C.step(90);await C.rec('s2',8)
        await C.ev("takeShot({ang:Math.atan2(HOLE.pin.y-ball.y,HOLE.pin.x-ball.x),power:0.7,carry:110}),'ok'")
        await C.ev("SPD=1.6,1");await C.rec('s2',70,8);await C.ev("SPD=1,1")
        print('s2 dist',await C.ev("Math.hypot(HOLE.pin.x-ball.x,HOLE.pin.y-ball.y).toFixed(1)+' '+phase"))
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
        n=0
        while n<200:
            await C.rec('s3',1,10+n);n+=1
            if await C.ev("phase==='holed'"):break
        print('holed after',n)
        await C.rec('s3',80,10+n)
        print(await C.ev("JSON.stringify({phase,R:REACT&&REACT.k})"),C.errs)
        await C.b.close()
asyncio.run(main())
