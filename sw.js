/* 설치한 앱이 인터넷 없이도 열리게 한다.
   인터넷이 되면 늘 새 버전을 받고, 안 되거나 4초 넘게 걸리면 저장해 둔 게임을 연다. */
const BOX = 'fruit-bubble-v1', FILES = ['./', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png'];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(BOX).then(c => c.addAll(FILES))); });
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('fruit-bubble-') && k !== BOX).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const q = e.request; if (q.method !== 'GET' || !q.url.startsWith(self.registration.scope)) return;
  const key = q.mode === 'navigate' ? './' : q;
  const fresh = fetch(q, { cache: 'no-cache' }).then(async r => { if (r.ok && !r.redirected) await (await caches.open(BOX)).put(key, r.clone()); return r; });
  const saved = () => caches.match(key, { cacheName: BOX });
  e.waitUntil(fresh.catch(() => {}));
  e.respondWith(Promise.race([fresh, new Promise(ok => setTimeout(ok, 4000))]).catch(() => {}).then(async r => (r && r.status < 500 ? r : null) || await saved() || fresh));
});
