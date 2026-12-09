/* sw.js — l'enquête 10 : tout le combat gardé dans la tablette (Romain, 8 déc., 16 h 41 : « que tous les fichiers soient bien chargés pour
   que le démarrage il soit pile poil au même moment. Et qu'il n'y ait pas, après le Go, encore des chargements »).
   La coquille (index.html) télécharge d'avance chaque fichier des pages du héros choisi et le range dans la boîte « e10-fichiers »
   (avec son empreinte, x-e10-h). Ici, chaque demande d'une page de combat est servie depuis cette boîte, sans le réseau ; un film demandé
   par morceaux (Safari) reçoit le morceau voulu. Ce qui manquerait encore est demandé au réseau et gardé pour la fois suivante.
   Ce dossier a son propre « service worker » : celui du jeu (/brumeval/sw.js) ne touche pas à /brumeval/enquete10/ (le plus précis gagne).

   (9 déc., 18 h 47, Romain : « j'ai des problèmes dans le chargement. Ça bloque au chargement. Ça arrive assez souvent […] il faut que tu
   règles vraiment ce souci ») Ce qui a changé ici :
   - le pont (pont.js, ponts/*.js) et les polices sont maintenant DANS la boîte (le manifeste les compte) : avant, chaque page de combat
     redemandait son pont au réseau, avant tout le reste — un wifi qui hésite à ce moment-là, et la page restait blanche ;
   - seuls la coquille (index.html) et le manifeste sont redemandés au serveur (une mise en ligne arrive tout de suite), avec une limite
     de 5 s : passé ce délai, la copie gardée dans la boîte sert (le jeu s'ouvre même si le réseau traîne) ;
   - la boîte qui ne répond pas en 8 s : on demande au réseau ; le réseau qui ne répond pas : on n'attend pas pour toujours. */
var BOITE = 'e10-fichiers';
var BASE = new URL('./', self.registration.scope).pathname;
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
function frais(rel) { return rel === '' || rel === 'index.html' || rel === 'sw.js' || rel === 'manifeste.json'; }
function limite(p, ms, quoi) { return new Promise(function (ok, ko) { var t = setTimeout(function () { ko(new Error((quoi || 'attente') + ' : ' + ms + ' ms')); }, ms); p.then(function (v) { clearTimeout(t); ok(v); }, function (e) { clearTimeout(t); ko(e); }); }); }
function boite() { return limite(caches.open(BOITE), 8000, 'boîte'); }
self.addEventListener('fetch', function (e) {
  var req = e.request; if (req.method !== 'GET') return;
  var u = new URL(req.url);
  if (u.origin !== self.location.origin || u.pathname.indexOf(BASE) !== 0) return;
  if (u.searchParams.has('e10dl')) return;   // (le téléchargement de la coquille, ou une relance qui veut le réseau : droit au réseau)
  var rel = u.pathname.slice(BASE.length), cle = u.origin + u.pathname;
  if (frais(rel)) { e.respondWith(duReseauDabord(req, rel === '' ? cle + 'index.html' : cle)); return; }
  e.respondWith(depuisLaBoite(req, cle));
});
/* la coquille et le manifeste : le serveur d'abord (5 s au plus), sinon la copie de la boîte ; une bonne réponse est gardée pour la prochaine fois */
function duReseauDabord(req, cle) {
  var reseau = fetch(req, { cache: 'no-cache' }).then(function (r) {
    if (r && r.status === 200) { var copie = r.clone(); boite().then(function (c) { return c.put(cle, copie); }).catch(function () {}); }
    return r;
  });
  var gardee = function () { return boite().then(function (c) { return c.match(cle); }); };
  return limite(reseau, 5000, 'réseau').catch(function () {
    return gardee().then(function (r) { return r || reseau; }, function () { return reseau; });
  }).catch(function () { return Response.error(); });
}
function duReseau(req, cle, c) {
  return fetch(req).then(function (net) {
    if (c && net && net.status === 200 && !req.headers.has('range')) { var copie = net.clone(); c.put(cle, copie).catch(function () {}); }
    return net;
  });
}
function depuisLaBoite(req, cle) {
  return boite().then(function (c) {
    return limite(c.match(cle), 8000, 'lecture').then(function (r) {
      if (!r) return duReseau(req, cle, c);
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
  }).catch(function () { return duReseau(req, cle, null); })   // (la boîte ne répond pas, ou elle a lâché : le réseau)
    .catch(function () { return Response.error(); });
}
