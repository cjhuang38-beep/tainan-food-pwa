/* sw.js — 2026 台南美食地圖 Service Worker */

const CACHE_VERSION = "v1.0.0";
const APP_SHELL_CACHE = `tainan-food-shell-${CACHE_VERSION}`;
const RUNTIME_CACHE = `tainan-food-runtime-${CACHE_VERSION}`;

// 需要在安装阶段預先快取的「應用程式外殼」
// (相對路徑，確保部署在子路徑下也能正常運作)
const APP_SHELL_FILES = [
  "./",
  "./index.html",
  "./manifest.json",
  "./icons/icon-72.png",
  "./icons/icon-96.png",
  "./icons/icon-128.png",
  "./icons/icon-144.png",
  "./icons/icon-152.png",
  "./icons/icon-180.png",
  "./icons/icon-192.png",
  "./icons/icon-384.png",
  "./icons/icon-512.png",
  "./icons/icon-maskable-192.png",
  "./icons/icon-maskable-512.png",
  "./icons/favicon.png"
];

// ---- 安裝: 預先快取 App Shell ----
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(APP_SHELL_CACHE)
      .then((cache) => cache.addAll(APP_SHELL_FILES))
      .then(() => self.skipWaiting())
  );
});

// ---- 啟用: 清除舊版本快取 ----
self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter(
              (key) => key !== APP_SHELL_CACHE && key !== RUNTIME_CACHE
            )
            .map((key) => caches.delete(key))
        )
      )
      .then(() => self.clients.claim())
  );
});

// ---- 攔截請求 ----
self.addEventListener("fetch", (event) => {
  const { request } = event;

  // 只處理 GET 請求
  if (request.method !== "GET") return;

  const url = new URL(request.url);

  // 1) 同源的 App Shell 檔案 → Cache First
  if (url.origin === self.location.origin) {
    event.respondWith(cacheFirst(request));
    return;
  }

  // 2) 跨網域的 CDN 資源 (React / Tailwind / FontAwesome / Google Fonts / Unsplash 圖片等)
  //    → Stale-While-Revalidate：先回快取加速，同時背景更新
  event.respondWith(staleWhileRevalidate(request));
});

// Cache First 策略
async function cacheFirst(request) {
  const cached = await caches.match(request);
  if (cached) return cached;

  try {
    const response = await fetch(request);
    if (response && response.status === 200) {
      const cache = await caches.open(APP_SHELL_CACHE);
      cache.put(request, response.clone());
    }
    return response;
  } catch (err) {
    // 離線且無快取時，若是導覽請求則回傳首頁作為離線備援
    if (request.mode === "navigate") {
      const fallback = await caches.match("./index.html");
      if (fallback) return fallback;
    }
    throw err;
  }
}

// Stale-While-Revalidate 策略
async function staleWhileRevalidate(request) {
  const cache = await caches.open(RUNTIME_CACHE);
  const cached = await cache.match(request);

  const networkFetch = fetch(request)
    .then((response) => {
      if (response && response.status === 200) {
        cache.put(request, response.clone());
      }
      return response;
    })
    .catch(() => cached);

  return cached || networkFetch;
}

// ---- 允許網頁端透過訊息立即啟用新版 Service Worker ----
self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "SKIP_WAITING") {
    self.skipWaiting();
  }
});
