const C='fique-ligado-11',I='fique-ligado-img',AV='fique-ligado-avisos',LISTA='https://raw.githubusercontent.com/rotinamais/rotinamais.github.io/fique-ligado-noticias/noticias.json',SH=['./','manifest.json','icon-192.png','icon-512.png','apple.png','inter.woff2','merri4.woff2','merri7.woff2'];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(SH.map(x=>new Request(x,{cache:'reload'})))).then(()=>self.skipWaiting())));
// O endereço é dividido com outros apps: só mexe nos caches deste
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('fique-ligado-')&&x!==C&&x!==I&&x!==AV).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
const rede=(q,chave)=>Promise.race([fetch(q,{cache:'no-cache'}).then(r=>{if(!r.ok)throw 0;const k=r.clone();caches.open(C).then(c=>c.put(chave,k));return r}),new Promise((_,n)=>setTimeout(n,5000))]).catch(()=>caches.open(C).then(c=>c.match(chave)).then(r=>r||Response.error()));
async function foto(q){const c=await caches.open(I),g=await c.match(q);if(g)return g;const r=await fetch(q);if(r.ok||r.type==='opaque'){await c.put(q,r.clone()).catch(()=>{});const k=await c.keys();for(const x of k.slice(0,Math.max(0,k.length-60)))await c.delete(x)}return r}
self.addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url);if(q.method!=='GET')return;
if(u.href.includes('/fique-ligado-noticias/noticias.json'))return e.respondWith(rede(u.href,'noticias.json'));
if(u.origin!==location.origin){if(q.destination==='image')e.respondWith(foto(q));return}
if(u.pathname.endsWith('.apk'))return;
if(q.mode==='navigate')return e.respondWith(rede(u.origin+u.pathname,'./'));
e.respondWith(caches.open(C).then(c=>c.match(q)).then(r=>r||fetch(q)))});

// Aviso a cada 3 h: o servidor só "toca a campainha"; aqui o app lê a lista e mostra o que é novo
async function novidades(){const c=await caches.open(AV),g=await c.match('vistos'),vistos=g?await g.json():[];
let it=[];try{it=(await(await fetch(LISTA,{cache:'no-cache'})).json()).itens}catch(e){}
const j=new Set(vistos),lim=Date.now()-36e5*(g?24*7:3),n=it.filter(x=>!j.has(x.id)&&x.data>lim);
if(it.length)await c.put('vistos',new Response(JSON.stringify(it.map(x=>x.id).concat(vistos).filter((x,i,a)=>a.indexOf(x)===i).slice(0,1200))));
const r=x=>(x.categoria==='Minha região'?2:0)+(x.destaque?1:0);n.sort((a,b)=>r(b)-r(a)||b.data-a.data);
const op={icon:'icon-192.png',badge:'aviso.png',tag:'fique-ligado',renotify:true,lang:'pt-BR',data:{abrir:'./'}};
if(!n.length)return self.registration.showNotification('Fique Ligado',{...op,body:it.length?'Avisos funcionando. Nenhuma notícia nova desde o último.':'Há novidades. Toque para abrir.'});
return self.registration.showNotification(n.length===1?'1 notícia nova':n.length+' notícias novas',{...op,body:n.slice(0,4).map(x=>'• '+x.titulo).join('\n')+(n.length>4?'\n…e mais '+(n.length-4):'')})}
self.addEventListener('push',e=>e.waitUntil(novidades()));
self.addEventListener('notificationclick',e=>{e.notification.close();e.waitUntil(self.clients.matchAll({type:'window'}).then(l=>{const j=l.find(x=>x.url.startsWith(self.registration.scope));return j?j.focus():self.clients.openWindow('./')}))});
