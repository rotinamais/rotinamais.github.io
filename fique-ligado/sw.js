const C='fique-ligado-3',I='fique-ligado-img',SH=['./','manifest.json','icon-192.png','icon-512.png','apple.png','inter.woff2','merri4.woff2','merri7.woff2'];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(SH.map(x=>new Request(x,{cache:'reload'})))).then(()=>self.skipWaiting())));
// O endereço é dividido com outros apps: só mexe nos caches deste
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('fique-ligado-')&&x!==C&&x!==I).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
const rede=(q,chave)=>Promise.race([fetch(q,{cache:'no-cache'}).then(r=>{if(!r.ok)throw 0;const k=r.clone();caches.open(C).then(c=>c.put(chave,k));return r}),new Promise((_,n)=>setTimeout(n,5000))]).catch(()=>caches.open(C).then(c=>c.match(chave)).then(r=>r||Response.error()));
async function foto(q){const c=await caches.open(I),g=await c.match(q);if(g)return g;const r=await fetch(q);if(r.ok||r.type==='opaque'){await c.put(q,r.clone()).catch(()=>{});const k=await c.keys();for(const x of k.slice(0,Math.max(0,k.length-60)))await c.delete(x)}return r}
self.addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url);if(q.method!=='GET')return;
if(u.href.includes('/fique-ligado-noticias/noticias.json'))return e.respondWith(rede(u.href,'noticias.json'));
if(u.origin!==location.origin){if(q.destination==='image')e.respondWith(foto(q));return}
if(u.pathname.endsWith('.apk'))return;
if(q.mode==='navigate')return e.respondWith(rede(u.origin+u.pathname,'./'));
e.respondWith(caches.open(C).then(c=>c.match(q)).then(r=>r||fetch(q)))});
