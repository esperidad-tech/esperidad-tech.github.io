/* sw.js — l'enquête 10 : tout le combat gardé dans la tablette (Romain, 8 déc., 16 h 41 : « que tous les fichiers soient bien chargés pour
   que le démarrage il soit pile poil au même moment. Et qu'il n'y ait pas, après le Go, encore des chargements »).
   La coquille (index.html) télécharge d'avance chaque fichier des pages du héros choisi et le range dans la boîte « e10-fichiers »
   (avec son empreinte, x-e10-h). Ici, chaque demande d'une page de combat est servie depuis cette boîte, sans le réseau ; un film demandé
   par morceaux (Safari) reçoit le morceau voulu. Ce qui manquerait encore est demandé au réseau et gardé pour la fois suivante.
   La coquille elle-même (index.html, le manifeste, le pont) est toujours redemandée au serveur : une mise en ligne arrive tout de suite.
   Ce dossier a son propre « service worker » : celui du jeu (/brumeval/sw.js) ne touche pas à /brumeval/enquete10/ (le plus précis gagne). */
var BOITE = 'e10-fichiers';
var BASE = new URL('./', self.registration.scope).pathname;
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
function frais(rel) { return rel === '' || rel === 'index.html' || rel === 'sw.js' || rel === 'manifeste.json' || rel === 'pont.js' || rel.indexOf('ponts/') === 0; }
self.addEventListener('fetch', function (e) {
  var req = e.request; if (req.method !== 'GET') return;
  var u = new URL(req.url);
  if (u.origin !== self.location.origin || u.pathname.indexOf(BASE) !== 0) return;
  if (u.searchParams.has('e10dl')) return;   // (le téléchargement de la coquille : droit au réseau)
  var rel = u.pathname.slice(BASE.length), cle = u.origin + u.pathname;
  if (frais(rel)) {
    e.respondWith(fetch(req, { cache: 'no-cache' }).catch(function () {
      return caches.open(BOITE).then(function (c) { return c.match(cle).then(function (r) { return r || c.match(cle + 'index.html'); }); }).then(function (r) { return r || Response.error(); });
    }));
    return;
  }
  e.respondWith(depuisLaBoite(req, cle));
});
function depuisLaBoite(req, cle) {
  return caches.open(BOITE).then(function (c) {
    return c.match(cle).then(function (r) {
      if (!r) return fetch(req).then(function (net) {
        if (net && net.status === 200 && !req.headers.has('range')) { var copie = net.clone(); c.put(cle, copie).catch(function () {}); }
        return net;
      });
      var plage = req.headers.get('range');
      if (!plage) return r;
      return r.blob().then(function (b) {   // (un film lu par morceaux : on rend le morceau demandé)
        var T = b.size, m = /bytes=(\d*)-(\d*)/.exec(plage) || [], s, f;
        if (m[1] === '' && m[2]) { s = Math.max(0, T - +m[2]); f = T - 1; } else { s = m[1] ? +m[1] : 0; f = m[2] ? Math.min(+m[2], T - 1) : T - 1; }
        if (s >= T || s > f) return new Response(null, { status: 416, headers: { 'Content-Range': 'bytes */' + T } });
        return new Response(b.slice(s, f + 1), { status: 206, statusText: 'Partial Content', headers: {
          'Content-Type': r.headers.get('Content-Type') || 'application/octet-stream', 'Content-Range': 'bytes ' + s + '-' + f + '/' + T,
          'Content-Length': String(f - s + 1), 'Accept-Ranges': 'bytes' } });
      });
    });
  });
}
