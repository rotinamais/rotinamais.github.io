importScripts('fila.js');
const C='turno-vzt-2',SH=['./','fila.js','manifest.json','icon-192.png','icon-512.png','apple.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(SH.map(x=>new Request(x,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('turno-vzt-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url);if(q.method!=='GET'||u.origin!==location.origin||u.pathname.endsWith('.apk'))return;
if(q.mode==='navigate'){e.respondWith(Promise.race([fetch(u.href.split('#')[0],{cache:'no-store'}).then(r=>{if(!r.ok)throw 0;const k=r.clone();caches.open(C).then(c=>c.put('./',k));return r}),new Promise((_,n)=>setTimeout(n,4000))]).catch(()=>caches.match('./').then(r=>r||Response.error())));return}
e.respondWith(caches.open(C).then(c=>c.match(q).then(r=>r||fetch(q))))});
// O sinal voltou com o app fechado: envia o turno guardado
self.addEventListener('sync',e=>{if(e.tag==='turno')e.waitUntil(Fila.enviar().then(f=>self.clients.matchAll().then(l=>{l.forEach(c=>c.postMessage('fila'));if(f>0)throw new Error('ainda sem sinal')})))});
