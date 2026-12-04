/* HUMESS · офлайн-кеш (service worker). Файл sw.js збирає tools/build.py — правити цей шаблон.
 *
 * Навіщо: під час відключень світла мобільний інтернет повільний або зникає.
 * - Сторінки: спершу мережа, але якщо вона не відповіла за 3 с — показуємо збережену копію
 *   (і тихо оновлюємо її, коли мережа дотягне). Немає ні мережі, ні копії — offline.html.
 * - Стилі, скрипти, шрифти, картинки: одразу з кешу, оновлення у фоні.
 * - Нова збірка = нова VERSION: старий кеш видаляється, базові файли завантажуються наново.
 */
const VERSION = '2aecd247be';
const CACHE = 'humess-' + VERSION;
const PRECACHE = ["./", "index.html", "offline.html", "wellness.html", "disease.html", "complex.html", "contacts.html", "assets/site.css", "assets/site.js", "assets/fonts/montserrat-cyrillic.woff2", "assets/fonts/montserrat-latin.woff2", "assets/humess-logo-brand.webp", "assets/humess-logo-white.webp", "assets/b/wellness.webp", "assets/b/wellness-s.webp", "assets/b/disease.webp", "assets/b/disease-s.webp", "assets/b/complex.webp", "assets/b/complex-s.webp"];
const NET_TIMEOUT = 3000;
const MAX_ENTRIES = 80;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE)
    .then(c => c.addAll(PRECACHE)) // з HTTP-кешу браузера, якщо файли щойно завантажені — без зайвого трафіку
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith('humess-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// ключ без ?параметрів, щоб blog.html?cat=food і blog.html були однією копією
const keyOf = req => { const u = new URL(req.url); u.search = ''; u.hash = ''; return u.href; };

async function trim(cache){
  const keys = await cache.keys();
  for (let i = 0; i < keys.length - MAX_ENTRIES; i++) await cache.delete(keys[i]);
}

async function put(key, res){
  if (!res || !res.ok || res.type === 'opaque') return;
  const cache = await caches.open(CACHE);
  await cache.put(key, res);
  trim(cache);
}

async function page(e){
  const key = keyOf(e.request);
  const net = fetch(e.request).then(res => { put(key, res.clone()); return res; });
  e.waitUntil(net.catch(() => {}));
  const cached = await caches.match(key);
  if (!cached){
    try { return await net; }
    catch (_) { return (await caches.match(new URL('offline.html', self.registration.scope).href)) || Response.error(); }
  }
  const timeout = new Promise(r => setTimeout(() => r(cached), NET_TIMEOUT));
  return Promise.race([net.catch(() => cached), timeout]);
}

async function asset(e){
  const key = keyOf(e.request);
  const cached = await caches.match(key);
  const net = fetch(e.request).then(res => { put(key, res.clone()); return res; });
  if (cached){ e.waitUntil(net.catch(() => {})); return cached; }
  return net;
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin || !url.pathname.startsWith(new URL(self.registration.scope).pathname)) return;
  if (url.pathname.endsWith('/sw.js')) return;
  if (req.mode === 'navigate') e.respondWith(page(e));
  else e.respondWith(asset(e));
});
