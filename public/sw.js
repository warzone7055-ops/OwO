const CACHE_NAME = 'owo-guide-v7';
const APP_SHELL = [
  '/',
  '/index.html',
  '/css/styles.css?v=6',
  '/js/data.js?v=6',
  '/js/logic.js?v=6',
  '/js/app.js?v=6',
  '/js/official-emojis.json',
  '/manifest.webmanifest',
  '/pwa-192x192.png',
  '/pwa-512x512.png',
  '/apple-touch-icon.png',
  '/assets/official/owobot-icon.png',
  '/downloads/owo-bot-logo.png',
  '/downloads/owo-bot-banner.png',
  '/downloads/owo-bot-banner.gif',
  '/downloads/owo-bot-splash.png',
  '/assets/official/memes/communism.png',
  '/assets/official/memes/distracted.jpg',
  '/assets/official/memes/drake.jpg',
  '/assets/official/memes/isthisa.jpg',
  '/assets/official/memes/slap_car.jpg',
  '/assets/official/memes/slap_transparent.png',
  '/assets/official/memes/spongebob_chicken.jpg',
  '/assets/official/memes/tradeoffer.jpg',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(APP_SHELL)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key)))
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);
  if (url.pathname.startsWith('/api/')) return;

  // Network-first for HTML navigation so updates appear immediately
  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request)
        .then((response) => {
          const copy = response.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put('/index.html', copy));
          return response;
        })
        .catch(() => caches.match('/index.html'))
    );
    return;
  }

  // Network-first for same-origin code/data assets so updates apply immediately on reload
  const isSameOriginCode =
    url.origin === self.location.origin &&
    (url.pathname.endsWith('.js') ||
      url.pathname.endsWith('.css') ||
      url.pathname.endsWith('.json') ||
      url.pathname.endsWith('.webmanifest'));

  if (isSameOriginCode) {
    event.respondWith(
      fetch(request)
        .then((response) => {
          if (response && response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
          }
          return response;
        })
        .catch(() => caches.match(request))
    );
    return;
  }

  // Cache-first with background refresh for local images, fonts, and official Discord CDN emojis
  const cacheableOrigin =
    url.origin === self.location.origin ||
    url.hostname.includes('fonts.') ||
    url.hostname === 'cdn.discordapp.com';

  if (!cacheableOrigin) return;

  event.respondWith(
    caches.match(request).then((cached) => {
      const fetchPromise = fetch(request)
        .then((response) => {
          if (response && (response.ok || response.type === 'opaque')) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
          }
          return response;
        })
        .catch(() => cached);

      return cached || fetchPromise;
    })
  );
});
