/* The China book used to live at this address and installed an offline worker for the whole site.
   This file replaces that worker with one that removes itself.
   don't touch / without it, returning readers can get the old China page here instead of the comics list */
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith('rcb-v2')).map((k) => caches.delete(k))))
      .then(() => self.registration.unregister())
  );
});
