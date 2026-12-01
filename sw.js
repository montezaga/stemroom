// Stemroom service worker: offline app shell.
const CACHE='stemroom-21342fe2a9';
const ASSETS=["./", "./fonts/Archivo-400-800-latin-ext.woff2", "./fonts/Archivo-400-800-latin.woff2", "./fonts/JetBrainsMono-400-latin-ext.woff2", "./fonts/JetBrainsMono-400-latin.woff2", "./fonts/JetBrainsMono-600-latin-ext.woff2", "./fonts/JetBrainsMono-600-latin.woff2", "./fonts/fonts.css", "./icons/apple-touch-icon.png", "./icons/favicon.png", "./icons/icon-1024.png", "./icons/icon-192.png", "./icons/icon-512.png", "./icons/icon-maskable-512.png", "./index.html", "./manifest.webmanifest"];
self.addEventListener('install',e=>{ e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting())); });
self.addEventListener('activate',e=>{ e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())); });
self.addEventListener('fetch',e=>{
  const r=e.request; if(r.method!=='GET') return;
  const u=new URL(r.url); if(u.origin!==location.origin) return;
  // Cached copy first (works offline); refresh it in the background.
  e.respondWith(caches.open(CACHE).then(async c=>{
    const hit=await c.match(r,{ignoreSearch:true});
    const net=fetch(r).then(res=>{ if(res&&res.ok) c.put(r,res.clone()); return res; }).catch(()=>null);
    return hit || (await net) || (r.mode==='navigate'? c.match('./index.html') : Response.error());
  }));
});
