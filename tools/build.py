"""Build Setlog: src/app_src.html + src/lib.json -> index.html (PWA), sw.js, manifest, plus dist/artifact.html (Claude artifact build).
Run from the repo root: python3 tools/build.py"""
import json, hashlib, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
src = open(R + 'src/app_src.html').read()
app = src.replace('/*__LIB__*/[]', open(R + 'src/lib.json').read())
os.makedirs(R + 'dist', exist_ok=True)
open(R + 'dist/artifact.html', 'w').write(app)
def rep(old, new):
    global app
    assert app.count(old) == 1, old[:80]
    app = app.replace(old, new)
rep("function dbSet(path, data) {", "function dbSet(path, data) { if (!window.claude) return;")
rep("function dbDel(path) {", "function dbDel(path) { if (!window.claude) return;")
rep("var qs = {}, PK = 'saetlog.pending', pend = {};", "var qs = {}, PK = 'saetlog.pending', pend = {}; if (!window.claude) { try { localStorage.removeItem('saetlog.pending'); } catch (e) {} }")
rep('<meta name="claude:viewport-fit-sides" content="cover">', '')
head = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Setlog">
<meta name="theme-color" content="#1B1B1D">
<meta name="setlog-version" content="%%VER%%">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="manifest" href="manifest.webmanifest">
<style>html,body{margin:0;height:100%;background:#1B1B1D}@media (display-mode: standalone),(display-mode: fullscreen){html:root,html:root body{height:100vh}
/* iOS 26 starts home screen apps one status bar short and clips position:fixed at that edge. So nothing here is fixed: the app lies in the page, 100vh tall. --gap is what iOS still withholds, it keeps the controls above the short edge */
html body{position:relative}
html body #app{position:relative;height:100vh;box-sizing:border-box;padding-top:env(safe-area-inset-top)}
html body #sheet{position:absolute;inset:0 0 var(--gap,0px) 0}
html body #sheet .shbg{bottom:calc(-1 * var(--gap,0px))}
html body #ctx{position:absolute;inset:0}
html body #toast{position:absolute!important}
html:root[data-glass] body #tabs{bottom:calc(max(10px,calc(env(safe-area-inset-bottom,0px) - 14px)) + var(--gap,0px));touch-action:none}
html body #screen{overscroll-behavior:contain}
html body #screen>.scr{min-height:calc(100% + 1px)}}</style>
"""
tail = """
<script>(function () {
  var mq = window.matchMedia('(display-mode: standalone),(display-mode: fullscreen)'), de = document.documentElement, last = 0;
  function typing() { var a = document.activeElement; return a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName); }
  function gap() {
    if (!mq.matches || typing()) return;
    var g = Math.round(document.body.offsetHeight - window.innerHeight); g = g > 0 && g <= 100 && window.innerHeight > window.innerWidth ? g : 0;
    if (g === last) return; last = g; de.style.setProperty('--gap', g + 'px'); window.dispatchEvent(new Event('resize'));
  }
  gap(); window.addEventListener('resize', gap); window.addEventListener('pageshow', gap); [300, 800, 1600].forEach(function (t) { setTimeout(gap, t); });
  window.addEventListener('scroll', function () { if (mq.matches && !typing() && window.scrollY) window.scrollTo(0, 0); }, { passive: true });
  document.addEventListener('focusout', function () { setTimeout(function () { if (mq.matches && !typing()) { window.scrollTo(0, 0); gap(); } }, 80); });
})();</script>
<script>if ('serviceWorker' in navigator) window.addEventListener('load', function () { navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(function (r) { document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') r.update().catch(function () {}); }); }).catch(function () {}); });</script>
"""
ver = hashlib.sha1((head + app + tail + open(__file__).read()).encode()).hexdigest()[:10]  # any change to app, shell or this file is a new version
open(R + 'index.html', 'w').write(head.replace('%%VER%%', ver) + app + tail)
json.dump({"name": "Setlog", "short_name": "Setlog", "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#1B1B1D", "theme_color": "#1B1B1D",
           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]},
          open(R + 'manifest.webmanifest', 'w'), indent=2)
open(R + 'sw.js', 'w').write("""// Setlog VER: opens from the phone at once. A new version downloads in the background and shows on the next launch
var V = 'VER', C = 'setlog-' + V, FILES = ['manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', function (e) {
  self.skipWaiting();
  e.waitUntil(fetch('index.html?v=' + V, { cache: 'reload' }).then(function (r) {
    if (!r.ok) throw new Error('index');
    return r.text();
  }).then(function (t) {
    if (t.indexOf('content="' + V + '"') < 0) throw new Error('old index'); // Pages has not caught up yet: keep the old version and retry later
    return caches.open(C).then(function (c) {
      return c.addAll(FILES.map(function (f) { return new Request(f, { cache: 'reload' }); })).then(function () {
        return c.put('index.html', new Response(t, { headers: { 'content-type': 'text/html; charset=utf-8' } }));
      });
    });
  }));
});
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return k !== C; }).map(function (k) { return caches.delete(k); })); }).then(function () { return self.clients.claim(); })); });
self.addEventListener('fetch', function (e) {
  var u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  var key = e.request.mode === 'navigate' ? 'index.html' : e.request;
  e.respondWith(caches.open(C).then(function (c) { return c.match(key, { ignoreSearch: true }); }).then(function (m) { return m || fetch(e.request); }));
});
""".replace('VER', ver))
print('built', ver)
