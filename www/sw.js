// Lưu app và dữ liệu vào máy để xem được khi mất mạng.
const KHO = "tft-9";
const VO = ["./", "app.css", "app.js", "manifest.webmanifest", "icon-192.png", "du_lieu/meta.json"];

self.addEventListener("install", e => e.waitUntil((async () => {
  const k = await caches.open(KHO);
  await k.addAll(VO.map(u => new Request(u, { cache: "reload" })));
  const d = await (await k.match("du_lieu/meta.json")).json();
  const anh = [...Object.keys(d.tuong).map(u => `anh/champions_${u}.webp`), ...Object.keys(d.do).map(m => `anh/items_${m}.webp`),
    ...(d.bang_hang || []).map(b => `anh/ngang_${b.tuong}.webp`)];
  await Promise.allSettled(anh.map(u => k.add(u)));
  self.skipWaiting();
})()));

self.addEventListener("activate", e => e.waitUntil((async () => {
  for (const t of await caches.keys()) if (t !== KHO) await caches.delete(t);
  await self.clients.claim();
})()));

self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin) return;
  e.respondWith((async () => {
    const k = await caches.open(KHO);
    const san = await k.match(e.request, { ignoreSearch: true });
    const mang = fetch(e.request).then(async r => { if (r.ok) await k.put(e.request, r.clone()); return r; });
    if (!san) return mang;
    if (u.pathname.includes("/anh/")) { mang.catch(() => {}); return san; }
    // Ưu tiên bản mới; mạng chậm quá 4 giây hoặc mất mạng thì dùng bản đã lưu
    return Promise.race([mang.catch(() => san), new Promise(x => setTimeout(x, 4000, san))]);
  })());
});
