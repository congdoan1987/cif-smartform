/* CIF Smartform — service worker (KBACDOAN)
   Mở app tức thì và chạy được khi mất mạng:
   - Trả ngay bản đã lưu trong máy, đồng thời tải bản mới ở nền.
   - Nếu bản mới khác bản cũ → báo trang hiện "Có bản cập nhật".
   Chỉ lưu các tệp của app; không lưu dữ liệu khách hàng và không chặn
   các yêu cầu tới máy chủ khác (vd. AI). */
const CACHE = "cif-smartform-v34";
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./apple-touch-icon.png", "./icon-192.png", "./icon-512.png", "./favicon.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

async function etagOf(res) {
  if (!res) return "";
  return res.headers.get("etag") || res.headers.get("last-modified") || "";
}

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  const isPage = req.mode === "navigate" || url.pathname.endsWith("/") || url.pathname.endsWith("/index.html");
  const key = isPage ? "./index.html" : req;

  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const cached = await cache.match(key);
    const fresh = fetch(req, { cache: "no-cache" }).then(async (res) => {
      if (res && res.ok && res.type === "basic") {
        const oldTag = await etagOf(cached);
        await cache.put(key, res.clone());
        const newTag = await etagOf(res);
        if (isPage && cached && oldTag && newTag && oldTag !== newTag) {
          const cs = await self.clients.matchAll({ type: "window" });
          cs.forEach((c) => c.postMessage({ type: "sw-updated" }));
        }
      }
      return res;
    }).catch(() => null);

    if (cached) { e.waitUntil(fresh); return cached; }
    const res = await fresh;
    return res || new Response("Không có mạng và chưa lưu bản offline. Hãy mở app khi có mạng một lần.", { status: 503, headers: { "content-type": "text/plain; charset=utf-8" } });
  })());
});
