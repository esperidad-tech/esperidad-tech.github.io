/* appli.js — l'enquête 10 DANS L'APPLI (jeu/appli, 9 décembre 2026, 23 h 22 : Romain, « Ok, vas-y, crée-moi l'application »).
   Ce fichier n'existe que dans l'appli : preparer.py le met en tête de la coquille (index.html) et de chaque page de combat (après le
   pont). Le site, lui, ne change pas.
   Dans l'appli, tous les fichiers du jeu sont DANS le téléphone (installés avec l'appli) : la coquille ne télécharge plus rien (la
   retouche de demarrer() dans preparer.py), et la phase 3 lit ses films directement depuis le téléphone au lieu de les garder en
   mémoire (la retouche de son video()).
   Ici :
   - partout : fetch() — l'appli rend certains fichiers (sons, films) sans « statut » ; le jeu croirait à une erreur : on met 200 ;
   - partout : au retour d'une pause (on quitte l'appli et on revient), le son est relancé (iOS l'« interrompt »), ainsi que les films
     qui jouaient ; au premier toucher après le retour, on réessaie ;
   - dans la coquille seulement : l'écran est tourné tout seul dans le sens du jeu en cours (couché ou debout), et libre à l'accueil. */
(function () {
  'use strict';
  window.E10_APPLI = true;
  var haut = false; try { haut = window.top === window; } catch (e) {}
  var note = function (m) { try { (window.E10_APPLI_JOURNAL = window.E10_APPLI_JOURNAL || []).push(Math.round(performance.now()) + ' ' + m); } catch (e) {} };

  /* ---- fetch : un fichier rendu par l'appli sans statut (0) est un fichier bien reçu ---- */
  var f0 = window.fetch;
  if (f0) {
    window.fetch = function () {
      return f0.apply(this, arguments).then(function (r) {
        if (r && r.status === 0 && r.type !== 'opaque' && r.type !== 'error') {
          try { return new Response(r.body, { status: 200, statusText: 'OK', headers: r.headers }); } catch (e) {}
        }
        return r;
      });
    };
  }

  /* ---- les moteurs de son de la page (et de la coquille) ---- */
  var sons = [];
  ['AudioContext', 'webkitAudioContext'].forEach(function (n) {
    var Vrai = window[n]; if (!Vrai || Vrai.__e10) return;
    var Garde = function (o) { var c = o === undefined ? new Vrai() : new Vrai(o); sons.push(c); return c; };
    Garde.prototype = Vrai.prototype; Garde.__e10 = true;
    try { window[n] = Garde; } catch (e) {}
  });
  function tousLesSons() {
    var l = sons.slice();
    try { (window.E10P && window.E10P.gains || []).forEach(function (g) { if (g && g.context && l.indexOf(g.context) < 0) l.push(g.context); }); } catch (e) {}
    return l;
  }
  function films() {
    var l = [].slice.call(document.querySelectorAll('video'));
    try { (window.E10P && window.E10P.medias || []).forEach(function (m) { if (m && m.tagName === 'VIDEO' && l.indexOf(m) < 0) l.push(m); }); } catch (e) {}
    return l;
  }

  /* ---- la pause : ce qui marchait au moment de partir (écouté APRÈS ceux de la page : si la page met elle-même son jeu en pause
     quand on part, ses sons et ses films sont déjà arrêtés ici, et on ne les relance pas) ---- */
  var revenu = false;
  function partir() {
    tousLesSons().forEach(function (c) { try { c.__e10marche = c.state === 'running'; } catch (e) {} });
    films().forEach(function (v) { try { v.__e10jouait = !v.paused && !v.ended; } catch (e) {} });
    note('pause');
  }
  function relancer(pourquoi) {
    var n = 0, m = 0;
    tousLesSons().forEach(function (c) {
      try { if (c.state === 'interrupted' || (c.state === 'suspended' && c.__e10marche)) { n++; var p = c.resume(); if (p && p.catch) p.catch(function () {}); } } catch (e) {}
    });
    films().forEach(function (v) {
      try { if (v.__e10jouait && v.paused && !v.ended) { m++; var p = v.play(); if (p && p.catch) p.catch(function () {}); } } catch (e) {}
    });
    note(pourquoi + ' : ' + n + ' son(s), ' + m + ' film(s) relancés');
  }
  function ecouter() {
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) { partir(); revenu = false; return; }
      revenu = true;
      relancer('retour');
      setTimeout(function () { relancer('retour + 1 s'); }, 1000);
    });
    window.addEventListener('pageshow', function (e) { if (e.persisted) relancer('page reprise'); });
  }
  if (document.readyState === 'complete') ecouter(); else window.addEventListener('load', ecouter);
  document.addEventListener('pointerdown', function () { if (revenu) { revenu = false; relancer('toucher après le retour'); } }, true);

  if (!haut) return;

  /* ---- la coquille : le sens de l'écran ---- */
  /* (le sens de chaque jeu, comme sur la branche brumeval-e10-chargement : couché = paysage ; debout = portrait, sur téléphone seulement —
     sur tablette, le Barde et l'Alchimiste de la phase 1 se jouent couchés, posés à côté du jeu ; le Sage et la toute fin : libres) */
  var SENS = { 'p1-pisteur': 'couche', 'p1-barde': 'debout', 'p1-alchimiste': 'debout', 'p2': 'couche', 'p2-pisteur': 'couche', 'p3': 'couche' };
  function telephone() { return Math.min(screen.width, screen.height) < 600; }
  function voulu() {
    var E = window.E, c = E && E.cadre;
    if (!c || c.fini || !c.page) return 'libre';
    var s = SENS[c.page];
    if (s === 'debout' && !telephone()) s = 'couche';
    return s || 'libre';
  }
  var actuel = null, enCours = false;
  function orientation() {
    var C = window.Capacitor, S = C && C.Plugins && C.Plugins.ScreenOrientation;
    if (!S || enCours) return;
    var v = voulu(); if (v === actuel) return;
    enCours = true;
    var fin = function () { enCours = false; };
    if (v === 'libre') { S.unlock().then(function () { actuel = v; note('écran libre'); }, function (e) { note('écran libre : ' + e); }).then(fin); return; }
    if (v === 'debout') { S.lock({ orientation: 'portrait' }).then(function () { actuel = v; note('écran debout'); }, function (e) { note('debout : ' + e); }).then(fin); return; }
    /* couché : du côté où le téléphone est déjà tenu, s'il l'est (sinon le côté habituel) */
    S.orientation().then(function (o) { return o && /landscape-secondary/.test(o.type) ? 'landscape-secondary' : 'landscape-primary'; }, function () { return 'landscape-primary'; })
      .then(function (cote) { return S.lock({ orientation: cote }).then(function () { actuel = v; note('écran couché (' + cote + ')'); }); })
      .catch(function (e) { note('couché : ' + e); }).then(fin);
  }
  setInterval(orientation, 300);
})();
