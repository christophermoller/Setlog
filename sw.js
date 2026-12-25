// Setlog 47e749dd37: opens from the phone at once. A new version downloads in the background and shows on the next launch
var V = '47e749dd37', C = 'setlog-' + V, FILES = ['manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'];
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
