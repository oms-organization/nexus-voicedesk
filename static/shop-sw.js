// Keep a network-only transactional experience; never cache or replay ledger writes.
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',event=>event.waitUntil(self.clients.claim()));
self.addEventListener('fetch',event=>{
  if(event.request.mode==='navigate'&&new URL(event.request.url).pathname==='/shop'){
    event.respondWith(fetch(event.request).catch(()=>new Response('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><h1>ShopMate offline</h1><p>ইন্টারনেট সংযোগ প্রয়োজন। কোনো বিক্রি বা লেনদেন অফলাইনে রেকর্ড করা হয়নি।</p>',{headers:{'Content-Type':'text/html; charset=utf-8'}})));
  }
});
