// Divot Days Golf offline cache.
// The game page is fetched network-first (with a short timeout) so a new build shows on the next launch;
// everything else is served from cache and refreshed in the background. Fetches skip the browser's HTTP cache,
// which otherwise kept handing back the previous build for up to 10 minutes after an update.
const CACHE="golf-classic-v68";
const FILES=["./","index.html","manifest.webmanifest","icon-180.png","icon-192.png","icon-512.png"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:"reload"})))));self.skipWaiting();});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))));self.clients.claim();});
self.addEventListener("fetch",e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=="GET"||u.origin!==self.location.origin)return; // leaderboards and other sites always go to the network
  const page=e.request.mode==="navigate"||u.pathname.endsWith("/")||u.pathname.endsWith("index.html");
  e.respondWith(caches.open(CACHE).then(async c=>{
    const hit=await c.match(e.request,{ignoreSearch:page});
    const net=fetch(e.request,{cache:"no-cache"}).then(r=>{if(r&&r.ok)c.put(e.request,r.clone());return r;});
    if(page){
      // network first, but don't leave the player staring at a blank screen on a bad signal
      const timeout=new Promise(res=>setTimeout(()=>res(null),3500));
      try{const r=await Promise.race([net,timeout]);if(r&&r.ok)return r;}catch(_){}
      return hit||net;
    }
    net.catch(()=>{});
    return hit||net;
  }));
});
