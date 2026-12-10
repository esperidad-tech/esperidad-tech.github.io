/* pont.js — chargé en tout premier dans chaque page de combat de l'enquête 10 (jeu/enquete10/assembler.py l'ajoute au début de <head>).
   Il fait le lien entre la page (un combat, fait par sa propre conversation) et la coquille (index.html : le choix du héros, les
   chargements, les cinématiques). La page n'est pas changée : un « adaptateur » (ponts/<page>.js) sait où sont son bouton de départ,
   son chargement et sa victoire.
   - E10P.adaptateur = { progres() → 0..1, etat() → 'charge' | 'toucher' | 'pret', preparer() (dans un toucher), partir() (dans le toucher
     de GO), finie() → 'bouton' | 'seul' | false }
   - la coquille appelle E10P.montrerGo() quand la page est prête : l'écran « Attends tes amis ! » et le bouton jaune GO, DANS la page
     (le toucher sur GO est un vrai toucher de la page : la tablette y permet le son et les films) ;
   - quand le combat est gagné : E10P.fini = true (tout de suite, ou après le bouton jaune ▶ en phase 1 : chacun a peut-être un code à
     crier au Sage) ; la coquille enchaîne avec sa cinématique ;
   - E10P.fondu(s) : baisse tous les sons de la page en fondu (Romain : « jamais net, toujours en fondu »).
   La page ne passe jamais en plein écran elle-même (c'est la coquille qui le fait), sinon elle cacherait la coquille. */
(function () {
  'use strict';
  var q = new URLSearchParams(location.search);
  var P = window.E10P = { heros: q.get('heros') || 'barde', mode: q.get('mode') === 'seul' ? 'seul' : 'quatre', essai: q.get('essai') === '1', phase: +q.get('phase') || 0,
    adaptateur: null, fini: false, parti: false, goVu: false, gains: [], medias: [], gl: [], journal: [] };
  P.note = function (m) { P.journal.push(Math.round(performance.now()) + ' ' + m); if (P.journal.length > 60) P.journal.shift(); };

  /* ---- jamais de plein écran depuis la page ---- */
  try {
    ['requestFullscreen', 'webkitRequestFullscreen', 'webkitRequestFullScreen', 'mozRequestFullScreen', 'msRequestFullscreen'].forEach(function (n) {
      if (Element.prototype[n]) Element.prototype[n] = function () { return Promise.resolve(); }; });
    ['exitFullscreen', 'webkitExitFullscreen', 'webkitCancelFullScreen', 'mozCancelFullScreen'].forEach(function (n) {
      if (Document.prototype[n]) Document.prototype[n] = function () { return Promise.resolve(); }; });
  } catch (e) {}

  /* ---- les sons : chaque son de la page passe par un volume général (pour le fondu de la fin) ---- */
  try {
    var brancher = AudioNode.prototype.connect;
    AudioNode.prototype.connect = function (dest) {
      if (window.AudioDestinationNode && dest instanceof AudioDestinationNode) {
        var ctx = dest.context;
        if (!ctx.__e10g) { ctx.__e10g = ctx.createGain(); brancher.call(ctx.__e10g, dest); P.gains.push(ctx.__e10g); }
        arguments[0] = ctx.__e10g;
      }
      return brancher.apply(this, arguments);
    };
    var jouer = P._jouer = HTMLMediaElement.prototype.play;
    HTMLMediaElement.prototype.play = function () {
      var el = this; if (P.medias.indexOf(el) < 0) P.medias.push(el);
      var r = jouer.apply(el, arguments); if (r && r.then) r.then(function () { el.__e10ok = true; }, function () {}); return r;
    };
    var dessin = HTMLCanvasElement.prototype.getContext;   // (les dessins 3D de la page : on les rend tout de suite à la fin, voir liberer)
    HTMLCanvasElement.prototype.getContext = function (t) { var c = dessin.apply(this, arguments); if (c && /webgl/i.test(t) && P.gl.indexOf(c) < 0) P.gl.push(c); return c; };
    var creer = Document.prototype.createElement;   // (les films que la page fabrique sans les mettre dans la page : ses textures 3D)
    Document.prototype.createElement = function (n) { var el = creer.apply(this, arguments); if (/^(video|audio)$/i.test(n) && P.medias.indexOf(el) < 0) P.medias.push(el); return el; };
  } catch (e) {}
  /* Dans un toucher (« Je suis prêt ! », GO) : chaque film ou son de la page qui n'a encore jamais joué est lancé et arrêté aussitôt —
     l'iPad (Safari, mode économie d'énergie) le note comme permis pour toute la partie. Ceux qui jouent déjà ne sont pas touchés. */
  P.debloquer = function () {
    var L = P.medias.concat([].slice.call(document.querySelectorAll('video,audio'))), n = 0, jouer = P._jouer;
    if (!jouer) return;
    L.forEach(function (el) {
      if (el.__e10ok || el.__e10d || !el.paused || !(el.src || el.currentSrc || el.querySelector && el.querySelector('source'))) return;
      el.__e10d = true; n++;
      try { var r = jouer.call(el); el.pause(); if (r && r.catch) r.catch(function (x) { if (x && x.name === 'NotAllowedError') el.__e10d = false; }); } catch (x) { el.__e10d = false; }
    });
    P.note('débloqués : ' + n);
  };
  P.fondu = function (s) {
    s = s || 1;
    P.gains.forEach(function (g) { try { var t = g.context.currentTime; g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(g.gain.value, t); g.gain.linearRampToValueAtTime(0, t + s); } catch (e) {} });
    var t0 = performance.now(), v0 = P.medias.map(function (m) { return m.volume; });
    (function pas() { var k = Math.min(1, (performance.now() - t0) / (s * 1000));
      P.medias.forEach(function (m, i) { try { m.volume = Math.max(0, v0[i] * (1 - k)); } catch (e) {} });
      if (k < 1) requestAnimationFrame(pas); })();
  };

  /* ---- la page s'en va : tout rendre au téléphone TOUT DE SUITE (Romain, 8 déc., 18 h 47 : « ça fait bugger tout le téléphone ») ----
     Ses dessins 3D (la carte graphique), ses films, ses sons ; plus aucune image redessinée. La coquille enlève la page juste après. */
  P.liberer = function () {
    window.requestAnimationFrame = function () { return 0; };
    P.medias.concat([].slice.call(document.querySelectorAll('video,audio'))).forEach(function (m) {
      try { m.pause(); m.removeAttribute('src'); while (m.firstChild) m.removeChild(m.firstChild); m.load(); } catch (e) {} });
    P.gains.forEach(function (g) { try { if (g.context.state !== 'closed') g.context.close(); } catch (e) {} });
    P.gl.forEach(function (c) { try { var x = c.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); } catch (e) {} });
    P.medias = []; P.gains = []; P.gl = []; P.adaptateur = null;
  };

  /* ---- (10 déc., 0 h 11 — la mesure de Romain sur son iPhone) LE RETOUR D'UNE PAUSE ----
     Quand on quitte le jeu quelques secondes (l'écran d'accueil, un appel, Claude…), l'iPhone met le son en « interrupted » et arrête
     tous les films, et RIEN NE REPART SEUL ; relancés par le code, même sans toucher, tout repart (le son, les films, l'image dans la
     3D). Romain, 9 déc., 21 h 49 : « dès qu'on quitte 2 secondes l'application et qu'on revient, il n'y a plus rien qui marche ».
     Alors, au retour : chaque moteur de son qui tournait (et que la page n'a pas mis en pause elle-même : suspend) est relancé, puis
     chaque film ou son que la page faisait jouer (et qu'elle n'a pas arrêté elle-même : pause) ; tout de suite, puis 0,4 / 1,2 / 2,5 /
     5 s après (au tout début du retour, l'iPhone peut encore refuser), et au premier toucher, en secours. Rien n'attend la réponse : une
     relance qui ne répond jamais ne bloque rien. Les pages qui se mettent en pause d'elles-mêmes (le Barde, le Sage, Raban tout seul)
     gardent leur pause : leur son, arrêté par elles, n'est pas relancé ; c'est leur bouton « Reprendre » qui le fait.
     ESSAI (Romain, 10 déc., 0 h 17 : « Ok, vas-y, lance ») : seulement sur un téléphone où « e10-reprise » vaut 1 (le 🔧 de l'accueil
     → 🧪). Ailleurs, rien de tout ceci n'est branché. */
  (function () {
    var oui = false; try { oui = localStorage.getItem('e10-reprise') === '1'; } catch (e) {}
    if (!oui) return;
    var R = P.reprise = { n: 0, cache: 0 }, lire, minuteurs = [], secours = false;
    try {
      [window.AudioContext, window.webkitAudioContext].forEach(function (A) {
        var pr = A && A.prototype; if (!pr || pr.__e10r) return; pr.__e10r = true;
        var susp = pr.suspend, rep = pr.resume, fer = pr.close;   // (ce que la page décide elle-même : pause de son son, ou reprise)
        if (susp) pr.suspend = function () { this.__e10susp = true; return susp.apply(this, arguments); };
        if (rep) pr.resume = function () { this.__e10susp = false; return rep.apply(this, arguments); };
        if (fer) pr.close = function () { this.__e10susp = true; return fer.apply(this, arguments); };
      });
      /* Un film n'est relancé que si le TÉLÉPHONE l'a arrêté au moment où on quittait (pas la page, pas un film qui attendait son tour) :
         chaque arrêt qui ne vient pas de la page (pause) est daté ; au retour, seuls ceux arrêtés autour du départ, ou qui jouaient au
         moment du départ, repartent. */
      lire = HTMLMediaElement.prototype.play; var arreter = HTMLMediaElement.prototype.pause;
      var surArret = function () { if (this.__e10js && Date.now() - this.__e10js < 1500) { this.__e10js = 0; return; } this.__e10sys = Date.now(); };
      HTMLMediaElement.prototype.play = function () {
        var m = this; m.__e10veut = true;
        if (!m.__e10ecoute) { m.__e10ecoute = true; try { m.addEventListener('pause', surArret); m.addEventListener('error', surErreur); } catch (e) {} }
        /* (10 déc., 1 h 56 — la boîte noire de Romain : « corbeau-lanterne2.mp4 t=0 rs=1 img=0 ERREUR 3 ») un film que l'iPhone n'a pas su
           décoder (erreur 3 : il manquait de place pour décoder, le fichier est bon) reste cassé tant qu'on ne le recharge pas : la page
           le croit en train de jouer, et la place reste noire. Alors, au moment où la page le lance, on le recharge d'abord. */
        if (m.error && m.tagName === 'VIDEO' && (m.currentSrc || m.src)) {
          var ct = m.currentTime || 0; P.note('film en erreur ' + m.error.code + ' au départ : ' + nomDe(m) + ' → rechargé'); BN.erreurs++;
          try { m.load(); m.__e10rv = false; if (ct) m.currentTime = ct; } catch (e) {}
          garder(true);
        }
        m.__e10playT = Date.now(); m.__e10play0 = m.currentTime || 0;   // (où le film devait en être : pour le recharger au bon endroit)
        return lire.apply(m, arguments);
      };
      HTMLMediaElement.prototype.pause = function () {
        this.__e10veut = false; if (!this.paused) this.__e10js = Date.now();   // (son évènement « pause » arrive juste après : il vient de la page)
        return arreter.apply(this, arguments);
      };
    } catch (e) { P.note('reprise : ' + e); return; }
    var liberer = P.liberer; P.liberer = function () { P.libere = true; return liberer.apply(this, arguments); };
    function horsLigne(c) { return (window.OfflineAudioContext && c instanceof OfflineAudioContext) || (window.webkitOfflineAudioContext && c instanceof webkitOfflineAudioContext); }
    function sons() { var L = []; P.gains.forEach(function (g) { var c = g.context; if (c && L.indexOf(c) < 0 && !horsLigne(c)) L.push(c); }); return L; }
    function medias() { var L = P.medias.slice(); [].forEach.call(document.querySelectorAll('video,audio'), function (m) { if (L.indexOf(m) < 0) L.push(m); }); return L; }
    function vus() { sons().forEach(function (c) { if (c.state === 'running') c.__e10tourne = true; }); }
    setInterval(vus, 1000);   // (quels moteurs de son ont tourné : quelques-uns, une fois par seconde, rien de plus)
    function cacher() {   // (on quitte : ce qui joue en ce moment est à relancer au retour)
      R.cache++; R.cacheT = Date.now(); vus();
      medias().forEach(function (m) { m.__e10jouait = !m.paused && !m.ended; if (m.__e10jouait) m.__e10veut = true; });
    }
    function aRelancer(m) {
      if (!m.__e10veut || !m.paused || m.ended || !(m.currentSrc || m.src)) return false;
      return m.__e10jouait || (R.cacheT && m.__e10sys && m.__e10sys >= R.cacheT - 2000);   // (il jouait au départ, ou le téléphone l'a arrêté à ce moment-là)
    }
    function relancer(pourquoi) {
      if (P.libere || document.hidden) return;
      var s = 0, f = 0;
      sons().forEach(function (c) {
        if (c.__e10susp || !(c.state === 'interrupted' || (c.state === 'suspended' && c.__e10tourne))) return;
        s++; try { var r = c.resume(); if (r && r.catch) r.catch(function () {}); } catch (e) {}
      });
      medias().forEach(function (m) {
        if (!aRelancer(m)) return;
        f++; try { var r = lire.call(m); if (r && r.catch) r.catch(function () {}); } catch (e) {}
      });
      if (s || f) { R.n++; P.note('reprise (' + pourquoi + ') : sons ' + s + ' · films ' + f); }
    }
    R.relancer = relancer;
    R.retour = function (pourquoi) {   // (aussi appelé par la coquille, à son propre retour)
      minuteurs.forEach(clearTimeout); minuteurs = []; secours = true;
      relancer(pourquoi);
      [400, 1200, 2500, 5000].forEach(function (t) { minuteurs.push(setTimeout(function () { relancer(pourquoi + ' +' + t); }, t)); });
    };
    document.addEventListener('visibilitychange', function () { if (document.hidden) cacher(); else R.retour('retour'); });
    addEventListener('pagehide', cacher);
    addEventListener('pageshow', function (e) { if (e.persisted) R.retour('pageshow'); });
    ['touchend', 'pointerup', 'click', 'keydown'].forEach(function (ev) {   // (le premier toucher après un retour : en secours, dans le toucher)
      addEventListener(ev, function () { if (!secours) return; secours = false; relancer('toucher'); }, { capture: true, passive: true });
    });
    P.note('reprise : branchée');

    /* ---- (10 déc., 1 h 21 — Romain, photo : en phase 3, pendant une attaque de Raban, toute la place devient NOIRE et le reste, sans
       qu'il ait quitté le jeu) LES FILMS FIGÉS, ET LA BOÎTE NOIRE ----
       Les films d'attaque de la phase 3 (les zones, le corbeau) couvrent toute la place, calés sur la peinture : la page les montre tant
       qu'ils « jouent ». Un film qui dit jouer mais n'avance plus (ou ne montre plus d'image) laisse la place noire. Pas encore prouvé sur
       l'iPhone (pas d'iPhone ici) : alors (1) chaque film qui joue est surveillé deux fois par seconde ; figé depuis 1,2 s → relancé là où
       il est ; encore figé → rechargé (le téléphone lui redonne un décodeur) ; encore figé → arrêté : la page remontre la peinture au lieu
       du noir. (2) La BOÎTE NOIRE : ce que faisaient les films et le journal du pont sont gardés sur le téléphone (« e10-boite-noire ») ;
       la page de mesure (le 🔧) les recopie dans son texte. Seulement avec l'essai 🧪 allumé, comme le reste. */
    var NOMS = {};
    try { var objet = URL.createObjectURL; URL.createObjectURL = function (o) { var u = objet.apply(URL, arguments); try { if (o && o.size) NOMS[u] = o.size; } catch (e) {} return u; }; } catch (e) {}
    function nomDe(m) {   // (un film de la phase 3 est un « blob » : on le retrouve par sa taille, dans window.TAILLES de la page)
      var s = m.currentSrc || m.src || '';
      if (s.indexOf('blob:') === 0) { var n = NOMS[s], T = window.TAILLES; if (n && T) for (var k in T) if (T[k] === n) return k; return 'blob' + (n ? ' ' + Math.round(n / 1024) + ' ko' : ''); }
      return s.split('/').pop().split('?')[0].slice(0, 40) || '(sans fichier)';
    }
    function images(m) {   // (combien d'images ce film a montrées : compté par le téléphone lui-même, à chaque image affichée)
      if (!m.__e10rv && m.requestVideoFrameCallback && !m.paused) {
        var gen = m.__e10gen = (m.__e10gen || 0) + 1; m.__e10rv = true;   // (une seule chaîne à la fois : l'ancienne s'arrête d'elle-même)
        var cb = function () { if (m.__e10gen !== gen) return; m.__e10img = (m.__e10img || 0) + 1; m.__e10imgOk = true; if (!m.paused && !m.ended) m.requestVideoFrameCallback(cb); else m.__e10rv = false; };
        try { m.requestVideoFrameCallback(cb); } catch (e) { m.__e10rv = false; }
      }
      return m.__e10img || 0;
    }
    function etatFilm(m) { return nomDe(m) + ' t=' + (Math.round(m.currentTime * 10) / 10) + ' rs=' + m.readyState + ' img=' + (m.__e10img || 0) + (m.error ? ' ERREUR ' + m.error.code : ''); }
    var BN = P.boiteNoire = { figes: 0, erreurs: 0 };
    /* recharger un film cassé ou figé, et le reprendre LÀ OÙ IL DEVRAIT EN ÊTRE (le temps a continué pendant qu'il était cassé : le
       corbeau qui se pose doit rester à l'heure du combat) ; s'il devrait déjà être fini, on l'arrête (la peinture revient). Trois
       rechargements en 20 s pour le même film : on l'arrête aussi (mieux vaut la peinture que du noir qui clignote). */
    function recharger(m, pourquoi) {
      var mtn = Date.now(), d = m.duration;
      if (m.__e10rech && mtn - m.__e10rech < 1500) return;
      var L = m.__e10rechs = (m.__e10rechs || []).filter(function (x) { return mtn - x < 20000; }); L.push(mtn); m.__e10rech = mtn;
      var cible = (m.__e10play0 || 0) + (m.__e10playT ? (mtn - m.__e10playT) / 1000 * (m.playbackRate || 1) : 0);
      if (d && isFinite(d)) { if (m.loop) cible = cible % d; else if (cible >= d - 0.15) { P.note(pourquoi + ' : ' + etatFilm(m) + ' → arrêté (il serait déjà fini)'); try { m.pause(); } catch (e) {} garder(true); return; } }
      if (L.length > 3) { P.note(pourquoi + ' : ' + etatFilm(m) + ' → arrêté (3 rechargements : la peinture plutôt que le noir)'); try { m.pause(); } catch (e) {} garder(true); return; }
      P.note(pourquoi + ' : ' + etatFilm(m) + ' → rechargé à ' + (Math.round(cible * 10) / 10) + ' s');
      try {
        m.load(); m.__e10rv = false; m.__e10f = null;
        try { m.currentTime = cible; } catch (e) {}
        var meta = function () { m.removeEventListener('loadedmetadata', meta); try { if (Math.abs(m.currentTime - cible) > 0.2) m.currentTime = cible; } catch (e) {} };
        m.addEventListener('loadedmetadata', meta);
        var r = lire.call(m); if (r && r.catch) r.catch(function () {});
      } catch (e) {}
      garder(true);
    }
    function surErreur() {   // (le téléphone dit qu'un film est cassé pendant que la page le fait jouer : rechargé tout de suite)
      var m = this; if (m.tagName !== 'VIDEO' || !m.__e10veut) return;
      BN.erreurs++; recharger(m, 'film en erreur ' + (m.error ? m.error.code : '?'));
    }
    function garder(force) {
      if (!force && BN.t && Date.now() - BN.t < 2000) return; BN.t = Date.now();
      try {
        var joue = medias().filter(function (m) { return m.tagName === 'VIDEO' && !m.paused && !m.ended; }).slice(0, 8).map(etatFilm);
        var d = new Date(), h = ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2) + ':' + ('0' + d.getSeconds()).slice(-2);
        localStorage.setItem('e10-boite-noire', JSON.stringify({ h: h, page: location.pathname.split('/').slice(-2, -1)[0], heros: P.heros, mode: P.mode,
          films: medias().filter(function (m) { return m.tagName === 'VIDEO'; }).length, joue: joue, figes: BN.figes, erreurs: BN.erreurs,
          enErreur: medias().filter(function (m) { return m.tagName === 'VIDEO' && m.error; }).length, journal: P.journal.slice(-25) }));
      } catch (e) {}
    }
    setInterval(function () {
      if (document.hidden || P.libere) return;
      var mtn = Date.now();
      medias().forEach(function (m) {
        if (m.tagName !== 'VIDEO') return;
        if (m.paused || m.ended || !(m.currentSrc || m.src)) { m.__e10f = null; m.__e10rv = false; return; }
        if (m.error) { recharger(m, 'film cassé (erreur ' + m.error.code + ')'); return; }   // (cassé : pas besoin d'attendre)
        var t = m.currentTime, i = images(m), f = m.__e10f;
        // il avance : de nouvelles images montrées (ou, sans compteur d'images, le temps du film qui bouge) — rien à faire
        // (le compteur d'images ne sert que pour un film où on l'a déjà vu compter : sinon, si le téléphone ne le donnait pas, tous les
        //  films seraient pris pour figés)
        var bouge = !f || (m.__e10rv && m.__e10imgOk ? f.i !== i : f.t !== t);
        // (ce qu'on a déjà tenté sur ce film : oublié seulement s'il avance de nouveau 5 s d'affilée — une relance lui fait souvent montrer
        //  UNE image, puis il se refige : ce n'est pas reparti)
        if (bouge) { m.__e10f = { t: t, i: i, d: mtn }; if (m.__e10a && mtn - m.__e10a.d > 5000) m.__e10a = null; return; }
        if (mtn - f.d < 1200) return;
        var a = m.__e10a = m.__e10a || { n: 0 }; a.n++; a.d = mtn; f.d = mtn; BN.figes++;
        if (a.n === 1) { P.note('film figé : ' + etatFilm(m) + ' → relancé'); try { m.currentTime = t; var r = lire.call(m); if (r && r.catch) r.catch(function () {}); } catch (e) {} }
        else if (a.n === 2) recharger(m, 'film encore figé');
        else { P.note('film toujours figé : ' + etatFilm(m) + ' → arrêté (la peinture plutôt que le noir)'); try { m.pause(); } catch (e) {} m.__e10f = null; m.__e10a = null; }
        garder(true);
      });
      garder(false);
    }, 500);
  })();

  /* ---- des petites aides pour les adaptateurs ---- */
  P.$ = function (id) { return document.getElementById(id); };
  P.css = function (t) { var s = document.createElement('style'); s.textContent = t; (document.head || document.documentElement).appendChild(s); };
  P.quand = function (f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f(); };
  P.garder = function (cle, maj) { try { var o = JSON.parse(localStorage.getItem(cle) || '{}'); for (var k in maj) o[k] = maj[k]; localStorage.setItem(cle, JSON.stringify(o)); } catch (e) {} };
  P.progres = function () { try { return P.adaptateur ? Math.max(0, Math.min(1, +P.adaptateur.progres() || 0)) : 0; } catch (e) { return 0; } };
  P.etat = function () { try { return P.adaptateur ? P.adaptateur.etat() : 'charge'; } catch (e) { return 'charge'; } };
  /* ---- (Romain, 8 déc., 23 h 45 : « quand je mets sur plein écran et que je tourne l'écran en mode paysage […] j'ai pas le jeu en plein
     écran […] Ils sont comme en 16/9. Et les boutons, ils sont pas bien sur les côtés du téléphone ») les bords du téléphone ----
     Avant, la coquille posait la page DANS la zone sûre (sans l'encoche, les coins ronds, la barre du bas) : en paysage, deux bandes noires
     sur les côtés. Maintenant la page prend tout l'écran ; mais dans un cadre, le téléphone ne lui dit pas où sont ses bords
     (env(safe-area-inset-*) y vaut 0). Alors on recopie ceux de la coquille (E10_marges, mesurés chez elle) : chaque
     env(safe-area-inset-…) des styles de la page devient sa vraie valeur en pixels — ses feuilles de style, les styles posés sur ses
     éléments, ceux qu'elle ajoute plus tard ; et de nouveau quand on tourne le téléphone. Ses boutons se placent donc comme s'ils
     étaient seuls, contre les bords, sans passer sous l'encoche. */
  var ORIG = typeof WeakMap === 'function' ? new WeakMap() : null, M0 = null;
  function marges() { try { return window.parent !== window && window.parent.E10_marges ? window.parent.E10_marges() : null; } catch (e) { return null; } }
  function remplacer(t, m) { return t.replace(/env\(\s*safe-area-inset-(top|right|bottom|left)\s*(,[^()]*(\([^()]*\))*[^()]*)?\)/g, function (_, c) { return (m[c] || 0) + 'px'; }); }
  function regles(liste, m) {
    for (var i = 0; i < liste.length; i++) {
      var r = liste[i];
      if (r.cssRules && !r.style) { try { regles(r.cssRules, m); } catch (e) {} continue; }
      if (!r.style) continue;
      var o = ORIG.get(r); if (o === undefined) { o = r.style.cssText.indexOf('safe-area-inset') >= 0 ? r.style.cssText : null; ORIG.set(r, o); }
      if (o) r.style.cssText = remplacer(o, m);
    }
  }
  function element(el, m) {
    if (!el.getAttribute) return;
    var s = el.getAttribute('style') || '', o = ORIG.get(el);
    if (s.indexOf('safe-area-inset') >= 0) { o = { orig: s, ecrit: null }; ORIG.set(el, o); }   // (un style neuf, posé par la page)
    else if (o && s !== o.ecrit) { ORIG.delete(el); return; }   // (la page a changé ce style elle-même depuis : on la laisse faire)
    if (o) { var n = remplacer(o.orig, m); o.ecrit = n; if (n !== s) el.setAttribute('style', n); }
  }
  var cleBords = '';
  P.bords = function () {
    if (!ORIG) return; var m = marges(); if (!m) return; M0 = m;
    var f = document.styleSheets;
    for (var i = 0; i < f.length; i++) { try { regles(f[i].cssRules, m); } catch (e) {} }   // (une feuille d'ailleurs : illisible, on passe)
    var els = document.querySelectorAll('[style]'); for (var j = 0; j < els.length; j++) element(els[j], m);
    // les bords ont changé : la page se remet en place (certaines mesurent les bords en JavaScript, à chaque « resize »)
    var cle = [m.top, m.right, m.bottom, m.left].join(',');
    if (cle !== cleBords) { cleBords = cle; P.recalage = true; try { window.dispatchEvent(new Event('resize')); } catch (e) {} P.recalage = false; }
  };
  (function () {
    if (!ORIG || window.parent === window) return;
    var prevu = 0, plusTard = function () { if (!prevu) prevu = setTimeout(function () { prevu = 0; P.bords(); }, 60); };
    try {
      // (le combat parti depuis 6 s, on ne regarde plus : rien ne doit coûter pendant qu'on joue ; tourner le téléphone recale quand même, plus bas)
      var guet = setInterval(function () { if (P.parti && performance.now() - (P.goT || 0) > 6000) { clearInterval(guet); try { obs.disconnect(); } catch (e) {} } }, 1000);
      var obs = new MutationObserver(function (l) {
        for (var i = 0; i < l.length; i++) {
          var x = l[i];
          if (x.type === 'attributes') { var s = x.target.getAttribute && x.target.getAttribute('style'); if (s && s.indexOf('safe-area-inset') >= 0) { if (M0) element(x.target, M0); else plusTard(); } }
          else for (var k = 0; k < x.addedNodes.length; k++) {   // (seulement ce qui compte : une feuille de style, ou un élément qui parle des bords)
            var n = x.addedNodes[k]; if (n.nodeType !== 1) continue;
            if (n.tagName === 'STYLE' || n.tagName === 'LINK') { plusTard(); continue; }
            if (!M0) continue;
            element(n, M0);
            if (n.firstElementChild) { var d = n.querySelectorAll('[style*="safe-area-inset"]'); for (var z = 0; z < d.length; z++) element(d[z], M0); }
          }
        }
      }); obs.observe(document.documentElement, { attributes: true, attributeFilter: ['style'], childList: true, subtree: true });
    } catch (e) {}
    P.quand(P.bords); addEventListener('load', P.bords);
    [400, 1500, 4000].forEach(function (t) { setTimeout(P.bords, t); });
    addEventListener('resize', function () { if (P.recalage) return; setTimeout(P.bords, 50); setTimeout(P.bords, 400); });   // (on a tourné le téléphone : les bords changent)
  })();

  /* (8 déc., 21 h 08) ce qui manque encore, en une ligne (montré par la coquille quand le chargement ne bouge plus) */
  P.diag = function () { try { return P.adaptateur && P.adaptateur.diag ? String(P.adaptateur.diag() || '') : ''; } catch (e) { return 'diag : ' + e; } };

  /* ---- l'écran « Attends tes amis ! » + GO (le même que celui de la coquille) ---- */
  P.css(
    '#e10go{position:fixed;inset:0;z-index:2147483600;display:none;flex-direction:column;align-items:center;justify-content:center;gap:16px;' +
    'background:radial-gradient(ellipse at 50% 40%,rgba(30,24,52,.96),rgba(4,4,10,.98));color:#f4ecd8;font-family:Nunito,system-ui,sans-serif;text-align:center;padding:20px;' +
    'touch-action:manipulation;-webkit-user-select:none;user-select:none}' +
    '#e10go.on{display:flex}#e10go h1{margin:0;font:900 clamp(26px,6vw,46px)/1.1 Cinzel,Georgia,serif;letter-spacing:.02em;color:#ffe08a;text-shadow:0 3px 18px rgba(255,180,60,.35)}' +
    '#e10go p{margin:0;max-width:560px;font-size:clamp(16px,3.4vw,21px);line-height:1.35;opacity:.92}' +
    '#e10go .lig{display:flex;align-items:center;gap:10px;justify-content:center}' +
    '#e10go .lire{width:46px;height:46px;border-radius:50%;border:2px solid rgba(255,224,138,.6);background:rgba(255,255,255,.08);color:#fff;font-size:22px;flex:none}' +
    '#e10go .jaune{background:#ffd23a;color:#111;border:4px solid #1a1404;border-radius:22px;box-shadow:0 6px 0 #8a6b00,0 12px 28px rgba(0,0,0,.55);' +
    'font:900 clamp(30px,7vw,48px)/1 Nunito,system-ui,sans-serif;padding:14px 46px;min-width:200px;cursor:pointer}' +
    '#e10go .jaune:active{transform:translateY(4px);box-shadow:0 2px 0 #8a6b00}' +
    '#e10go .compte{font:900 clamp(34px,9vw,72px)/1 Nunito,system-ui,sans-serif;color:#fff;text-shadow:0 4px 26px rgba(255,200,80,.45);letter-spacing:.02em}' +
    '#e10go .jaune.petit{font-size:clamp(22px,5vw,32px)}#e10go .jaune:disabled{opacity:.7}' +
    '#e10go .attente{display:inline-block;width:30px;height:30px;border-radius:50%;border:5px solid rgba(0,0,0,.2);border-top-color:#111;animation:e10tourne 0.9s linear infinite;vertical-align:middle}' +
    '@media (max-height:480px){#e10go{gap:8px}#e10go h1{font-size:26px}#e10go .compte{font-size:40px}#e10go .jaune{padding:10px 40px}}' +
    '@keyframes e10tourne{to{transform:rotate(360deg)}}' +
    '#e10suite{position:fixed;z-index:2147483601;left:50%;bottom:max(18px,env(safe-area-inset-bottom));transform:translateX(-50%);display:none;' +
    'background:#ffd23a;color:#111;border:4px solid #1a1404;border-radius:22px;box-shadow:0 6px 0 #8a6b00,0 12px 28px rgba(0,0,0,.55);' +
    'font:900 40px/1 Nunito,system-ui,sans-serif;padding:10px 44px;cursor:pointer;animation:e10bat 1.4s ease-in-out infinite}' +
    '#e10suite.on{display:block}@keyframes e10bat{50%{transform:translateX(-50%) scale(1.07)}}');

  function lire(t) { try { var s = window.speechSynthesis; if (!s) return; s.cancel(); var u = new SpeechSynthesisUtterance(t); u.lang = 'fr-FR'; u.rate = 0.95; s.speak(u); } catch (e) {} }
  var ecran = null;
  function construire() {
    if (ecran) return ecran;
    ecran = document.createElement('div'); ecran.id = 'e10go';
    document.body.appendChild(ecran);
    ['pointerdown', 'touchstart', 'mousedown', 'click', 'keydown'].forEach(function (ev) { ecran.addEventListener(ev, function (e) { e.stopPropagation(); }, false); });
    return ecran;
  }
  /* (Romain, 8 déc., 18 h 47 : « quand j'arrive en phase 2, il n'y a pas le 3, 2, 1, go ») Un seul écran, le même partout et à toutes
     les phases, à quatre comme tout seul : « Attends tes amis ! », en gros « 3, 2, 1… GO ! », le 🔊, et le bouton jaune. Si la tablette
     doit d'abord préparer ses films (iPad), le bouton dit « Je suis prêt ! » ; touché, il attend une seconde, puis devient GO. */
  var TITRE = 'Attends tes amis !', TEXTE = 'Quand le Pisteur crie « 3, 2, 1… GO ! », touchez GO tous en même temps.';
  function vue(quoi) {
    var e = construire(); e.classList.add('on'); P.vue = quoi;
    var seul1 = P.phase === 1;   // (Romain, 19 h 52 : « je veux pas qu'il y ait de go à la phase 1. La phase 1, chacun peut commencer quand il veut » : juste ▶)
    if (!e.querySelector('#e10gobt')) {
      e.innerHTML = seul1 ? '<button class="jaune" id="e10gobt"></button>' : '<h1>' + TITRE + '</h1><div class="compte">3, 2, 1… GO !</div>' +
        '<div class="lig"><button class="lire" aria-label="Écouter">🔊</button><p>' + TEXTE + '</p></div><button class="jaune" id="e10gobt"></button>';
      var lb = e.querySelector('.lire'); if (lb) lb.addEventListener('click', function () { lire(TITRE + ' ' + TEXTE); });
      e.querySelector('#e10gobt').addEventListener('click', function () {
        if (P.vue === 'toucher') {
          P.note('toucher'); try { P.debloquer(); } catch (x) {} try { if (P.adaptateur.preparer) P.adaptateur.preparer(); } catch (x) { P.note('preparer : ' + x); }
          vue('attente'); return;
        }
        if (P.vue !== 'go' || P.parti) return;
        P.parti = true; P.goT = performance.now(); P.note('GO');
        try { window.speechSynthesis && speechSynthesis.cancel(); } catch (x) {}
        e.classList.remove('on');
        try { P.debloquer(); } catch (x) {}
        try { P.adaptateur.partir(); } catch (x) { P.note('partir : ' + x); }
      });
    }
    var b = e.querySelector('#e10gobt');
    b.disabled = quoi === 'attente'; b.classList.toggle('petit', quoi !== 'go');
    b.innerHTML = quoi === 'toucher' ? 'Je suis prêt !' : quoi === 'attente' ? '<span class="attente"></span>' : seul1 ? '▶' : 'GO !';
  }
  P.montrerGo = function () {
    if (P.goVu) return; P.goVu = true;
    var t0 = performance.now();
    var e = P.etat(); vue(e === 'toucher' ? 'toucher' : 'go');
    if (P.vue !== 'go') {
      var iv = setInterval(function () {   // (après « Je suis prêt ! » : la page finit de préparer ses films, puis GO)
        var et = P.etat();
        if (P.vue === 'attente' && (et === 'pret' || performance.now() - t0 > 60000)) { clearInterval(iv); vue('go'); }
      }, 150);
    }
  };

  /* ---- la fin du combat ---- */
  var suite = null;
  P.signalerFin = function (mode) {   // ('bouton' : la victoire reste, puis ▶ ; 'coupe' : la coquille coupe AUSSITÔT sur sa cinématique ; sinon : la suite vient seule)
    var bouton = mode === 'bouton' || mode === true;
    if (P.finVue) return; P.finVue = true; P.note('fin ' + (mode || 'seul'));
    document.documentElement.classList.add('e10-fini');
    if (mode === 'coupe') P.coupe = true;
    if (!bouton) { P.fini = true; try { if (window.parent !== window && window.parent.E10_finPage) window.parent.E10_finPage(); } catch (e) {} return; }   // (22 h 35 : la coquille le sait tout de suite, sans attendre son tour de 200 ms)
    setTimeout(function () {
      suite = document.createElement('button'); suite.id = 'e10suite'; suite.textContent = '▶'; suite.setAttribute('aria-label', 'La suite');
      document.body.appendChild(suite); suite.classList.add('on');
      suite.addEventListener('click', function (e) { e.stopPropagation(); suite.classList.remove('on'); P.fini = true; });
    }, 1800);
  };
  /* la fin, vue par l'adaptateur : on regarde dix fois par seconde (une coupe doit tomber pile sur l'explosion) */
  setInterval(function () {
    if (!P.parti || P.finVue || !P.adaptateur || !P.adaptateur.finie) return;
    var f = false; try { f = P.adaptateur.finie(); } catch (e) {}
    if (f) P.signalerFin(f);
  }, 100);
  /* pour essayer (adresse avec ?essai=1) : passer le combat */
  P.passer = function () { P.parti = true; P.signalerFin(false); };
})();
