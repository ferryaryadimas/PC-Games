/* Point Coffee — Service Worker (PWA: bisa dipasang ke layar utama HP)
   Strategi:
   • Halaman utama (index.html) → JARINGAN DULU: setiap buka selalu versi
     terbaru dari server; kalau offline / jaringan gagal → pakai cache.
   • Aset lain (foto menu, ikon, dll) → cache dulu biar cepat, diam-diam
     diperbarui di latar (stale-while-revalidate).
   • Tombol "🔄 Periksa" di Pengaturan membersihkan cache + reload
     bila ada versi baru; kalau tidak ada, muncul keterangan. */
const CACHE = 'point-coffee-v12';
const CORE = ['./', 'index.html', 'manifest.webmanifest',
  'assets/logo-point-coffee.png',
  'assets/fonts/fredoka-latin-500-normal.woff2',
  'assets/fonts/fredoka-latin-600-normal.woff2',
  'assets/fonts/fredoka-latin-700-normal.woff2',
  'assets/fonts/plus-jakarta-sans-latin-500-normal.woff2',
  'assets/fonts/plus-jakarta-sans-latin-600-normal.woff2',
  'assets/fonts/plus-jakarta-sans-latin-700-normal.woff2',
  'assets/fonts/plus-jakarta-sans-latin-800-normal.woff2',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-180.png'];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => c.addAll(CORE))
      .then(() => self.skipWaiting())
      .catch(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// Dipanggil tombol "Periksa Update": langsung ambil alih versi baru
self.addEventListener('message', (e) => {
  if (e.data && e.data.type === 'SKIP_WAITING') self.skipWaiting();
});

function isDocumentRequest(req) {
  return req.mode === 'navigate' ||
    (req.headers.get('accept') || '').indexOf('text/html') !== -1;
}

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || !req.url.startsWith('http')) return;

  // ---------- Halaman utama: JARINGAN DULU (selalu update) ----------
  if (isDocumentRequest(req)) {
    e.respondWith((async () => {
      try {
        const fresh = await fetch(req);
        if (fresh && fresh.status === 200) {
          const copyIndex = fresh.clone();
          const copyPath = fresh.clone();
          const pathKey = new URL(req.url);
          pathKey.search = '';
          caches.open(CACHE).then((c) => Promise.all([
            c.put('index.html', copyIndex),
            c.put(pathKey.pathname, copyPath)
          ])).catch(() => {});
          return fresh;
        }
        throw new Error('status tidak OK');
      } catch (err) {
        const hit = await caches.match('index.html');
        if (hit) return hit;
        const hit2 = await caches.match(req);
        return hit2 || Response.error();
      }
    })());
    return;
  }

  // ---------- Aset lain: cache dulu + perbarui diam-diam di latar ----------
  e.respondWith((async () => {
    const hit = await caches.match(req);
    if (hit) {
      e.waitUntil(fetch(req).then((res) => {
        if (res && res.status === 200 && res.type === 'basic') {
          return caches.open(CACHE).then((c) => c.put(req, res.clone()));
        }
      }).catch(() => {}));
      return hit;
    }
    try {
      const res = await fetch(req);
      if (res && res.status === 200 && res.type === 'basic') {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(req, copy)).catch(() => {});
      }
      return res;
    } catch (err) {
      const fallback = await caches.match(req);
      return fallback || Response.error();
    }
  })());
});
