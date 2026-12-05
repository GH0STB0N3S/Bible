/* ProtoBible service worker: keeps the app shell available offline.
   The page itself is fetched from the network first so an update shows on
   the next open; the cache is only its offline fallback. Other same-origin
   GET requests are served from the cache and refreshed in the background
   (stale-while-revalidate). The Bible text and fonts are inside
   index.html, so one cached page is the whole app. */
const CACHE_NAME = 'protobible-shell-v1';
const SHELL = ['./', './index.html', './manifest.webmanifest', './icon.svg', './icon-192.png', './icon-512.png'];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(caches.keys()
    .then(names => Promise.all(names.filter(name => name !== CACHE_NAME).map(name => caches.delete(name))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET' || new URL(request.url).origin !== self.location.origin) return;
  if (request.mode === 'navigate') { event.respondWith(networkFirst(request)); return; }
  event.respondWith(caches.open(CACHE_NAME).then(async (cache) => {
    const cached = await cache.match(request, { ignoreSearch: true });
    const refresh = fetch(request).then((response) => {
      if (response.ok) cache.put(request, response.clone());
      return response;
    }).catch((err) => {
      console.warn('[sw] Network unavailable:', err.message);
      return cached;
    });
    return cached || refresh;
  }));
});

async function networkFirst(request) {
  const cache = await caches.open(CACHE_NAME);
  try {
    const response = await fetch(request);
    if (response.ok) cache.put(request, response.clone());
    return response;
  } catch (err) {
    console.warn('[sw] Offline, using the saved page:', err.message);
    return (await cache.match(request, { ignoreSearch: true })) || cache.match('./index.html');
  }
}
