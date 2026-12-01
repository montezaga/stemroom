"""Build the installable (PWA) version of Stemroom from stemroom.html.

Usage: python3 build_pwa.py <stemroom.html> <out_dir>
The out_dir must already contain icons/ and fonts/ (see make_icons.py).
"""
import sys, os, re, json, hashlib

src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()

# Split the artifact page into its head part (title/meta/style) and its body.
cut = html.index('<div class="app">')
head, body = html[:cut], html[cut:]
head = re.sub(r'<meta charset="utf-8">\s*', '', head)
head = re.sub(r'<meta name="claude:viewport-fit-sides"[^>]*>\s*', '', head)
head = re.sub(r'<link rel="preconnect"[^>]*>\s*', '', head)
head = re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis.com[^>]*>\s*', '', head)

pwa_css = """<style>
html{-webkit-text-size-adjust:100%}
:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}
body{margin:0;font-size:14px}
img{max-width:100%}
button,input,select,label{touch-action:manipulation;-webkit-tap-highlight-color:transparent}
#overlay,#timeline{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
@media (pointer:coarse){ .num,select{font-size:16px} .keys{display:none} }
.install{display:flex;align-items:center;gap:10px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 12px;font-size:13px}
.install p{margin:0;flex:1;min-width:0}
.install svg{flex:none;vertical-align:-3px}
</style>
"""

pwa_head = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#e9ecf1" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0e1116" media="(prefers-color-scheme: dark)">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="Stemroom">
<meta name="description" content="Split songs into vocals, drums, bass and other; change speed and key; loop and practise with a metronome.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" type="image/png" href="icons/favicon.png">
<link rel="stylesheet" href="fonts/fonts.css">
{pwa_css}{head.strip()}
</head>
<body>
"""

pwa_tail = """
<script>
window.STEMROOM_PWA=true;
(function(){
  // Offline support
  if('serviceWorker' in navigator && (location.protocol==='https:'||location.hostname==='localhost')){
    window.addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
  }
  // "Add to Home Screen" hint for Safari on iPhone/iPad
  const standalone = navigator.standalone || matchMedia('(display-mode: standalone)').matches || !!window.Capacitor;
  let dismissed=false; try{ dismissed=localStorage.getItem('stemroom-install-dismissed')==='1'; }catch(e){}
  if(typeof IS_IOS!=='undefined' && IS_IOS && !standalone && !dismissed){
    const box=document.createElement('div'); box.className='install';
    box.innerHTML='<p><b>Install Stemroom:</b> tap <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-label="Share"><path d="M12 3v13M7 8l5-5 5 5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg> Share, then <b>Add to Home Screen</b>. It then opens full screen and works offline.</p>';
    const x=document.createElement('button'); x.className='btn'; x.textContent='Got it';
    x.onclick=()=>{ box.remove(); try{ localStorage.setItem('stemroom-install-dismissed','1'); }catch(e){} };
    box.append(x);
    document.querySelector('.app').insertBefore(box, document.querySelector('.timeline'));
  }
})();
</script>
</body>
</html>
"""

page = pwa_head + body.strip() + pwa_tail
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)

manifest = {
    "name": "Stemroom",
    "short_name": "Stemroom",
    "description": "Split songs into stems, change speed and key, loop sections and practise with a metronome.",
    "id": "./",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "orientation": "any",
    "background_color": "#0e1116",
    "theme_color": "#0e1116",
    "categories": ["music", "education", "productivity"],
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
    ]
}
open(os.path.join(out, 'manifest.webmanifest'), 'w').write(json.dumps(manifest, indent=2))

# Service worker: precache every file in the app; version = content hash.
assets = ['./']
h = hashlib.sha256()
# Only the app itself: the page, manifest, icons and fonts (the repo may hold other folders).
app_files = ['index.html', 'manifest.webmanifest']
for d in ('icons', 'fonts'):
    for f in sorted(os.listdir(os.path.join(out, d))):
        app_files.append(d + '/' + f)
for rel in app_files:
    assets.append('./' + rel)
    h.update(open(os.path.join(out, rel), 'rb').read())
version = h.hexdigest()[:10]
sw = f"""// Stemroom service worker: offline app shell.
const CACHE='stemroom-{version}';
const ASSETS={json.dumps(sorted(set(assets)))};
self.addEventListener('install',e=>{{ e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting())); }});
self.addEventListener('activate',e=>{{ e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())); }});
self.addEventListener('fetch',e=>{{
  const r=e.request; if(r.method!=='GET') return;
  const u=new URL(r.url); if(u.origin!==location.origin) return;
  // Cached copy first (works offline); refresh it in the background.
  e.respondWith(caches.open(CACHE).then(async c=>{{
    const hit=await c.match(r,{{ignoreSearch:true}});
    const net=fetch(r).then(res=>{{ if(res&&res.ok) c.put(r,res.clone()); return res; }}).catch(()=>null);
    return hit || (await net) || (r.mode==='navigate'? c.match('./index.html') : Response.error());
  }}));
}});
"""
open(os.path.join(out, 'sw.js'), 'w').write(sw)
print('built', out, 'cache', version, len(assets), 'assets')
