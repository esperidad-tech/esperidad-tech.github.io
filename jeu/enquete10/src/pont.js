/* pont.js — chargé en tout premier dans chaque page de combat de l'enquête 10 (jeu/enquete10/assembler.py l'ajoute au début de <head>).
   Il fait le lien entre la page (un combat, fait par sa propre conversation) et la coquille (index.html : le choix du héros, les
   chargements, les cinématiques). La page n'est pas changée : un « adaptateur » (ponts/<page>.js) sait où sont son bouton de départ,
   son chargement et sa victoire.
   - E10P.adaptateur = { progres() → 0..1, etat() → 'charge' | 'toucher' | 'pret', preparer() (dans un toucher), armer() (lancer le jeu
     derrière l'écran GO, retenu), arme() → vrai quand c'est fait, partir() (dans le toucher de GO), finie() → 'bouton' | 'seul' | false,
     patience (ms sans nouvelles avant que la coquille s'inquiète), diag() }
   - la coquille appelle E10P.montrerGo() quand la page est prête : l'écran « Attends tes amis ! » et le bouton jaune GO, DANS la page
     (le toucher sur GO est un vrai toucher de la page : la tablette y permet le son et les films) ;
   - quand le combat est gagné : E10P.fini = true (tout de suite, ou après le bouton jaune ▶ en phase 1 : chacun a peut-être un code à
     crier au Sage) ; la coquille enchaîne avec sa cinématique ;
   - E10P.fondu(s) : baisse tous les sons de la page en fondu (Romain : « jamais net, toujours en fondu »).
   La page ne passe jamais en plein écran elle-même (c'est la coquille qui le fait), sinon elle cacherait la coquille.

   9 décembre, 18 h 47 (Romain) — trois choses de plus ici :
   1. « ça bloque au chargement […] il faut que tu règles vraiment ce souci » : chaque fichier que la page lit (fetch) vient droit de la
      boîte de la tablette, sans détour, et un fichier qui n'avance plus est relu tout seul (lireSolide) ; une image qui ne vient pas est
      redemandée (suivreImage) ; les polices sont dans la boîte (plus rien n'est demandé à Google).
   2. « quand j'appuie sur Go, c'est pas instantané […] déjà lancer le jeu et ensuite tu viens coller ce message dessus » : quand la page
      est prête, son combat est LANCÉ derrière l'écran « 3, 2, 1… GO ! », retenu (adaptateur.armer) ; le son reste fermé jusqu'au GO ; le
      toucher de GO ne fait plus que lâcher (adaptateur.partir).
   3. « que tu dises qu'il faut tourner le téléphone en mode paysage avant que le jeu se lance. Que ça soit dans un menu » : avant GO,
      si le téléphone n'est pas dans le bon sens pour ce jeu, un écran le dit (un téléphone qui tourne, deux phrases, 🔊) ; il s'en va
      tout seul dès qu'on a tourné (ou avec le bouton jaune, si l'écran est verrouillé). */
(function () {
  'use strict';
  var q = new URLSearchParams(location.search);
  var P = window.E10P = { heros: q.get('heros') || 'barde', mode: q.get('mode') === 'seul' ? 'seul' : 'quatre', essai: q.get('essai') === '1', phase: +q.get('phase') || 0,
    sens: /^(couche|debout)$/.test(q.get('sens') || '') ? q.get('sens') : null,   // (le sens du jeu : couché — en paysage — ou debout ; donné par la coquille)
    adaptateur: null, fini: false, parti: false, goVu: false, gains: [], medias: [], gl: [], ctx: [], journal: [], relus: 0 };
  P.note = function (m) { P.journal.push(Math.round(performance.now()) + ' ' + m); if (P.journal.length > 60) P.journal.shift(); };
  var maintenant = function () { return performance.now(); };
  try { document.documentElement.classList.add('e10-avant'); } catch (e) {}   // (jusqu'au GO : les adaptateurs s'en servent pour cacher ce qui dépasse)

  /* ---- jamais de plein écran depuis la page ---- */
  try {
    ['requestFullscreen', 'webkitRequestFullscreen', 'webkitRequestFullScreen', 'mozRequestFullScreen', 'msRequestFullscreen'].forEach(function (n) {
      if (Element.prototype[n]) Element.prototype[n] = function () { return Promise.resolve(); }; });
    ['exitFullscreen', 'webkitExitFullscreen', 'webkitCancelFullScreen', 'mozCancelFullScreen'].forEach(function (n) {
      if (Document.prototype[n]) Document.prototype[n] = function () { return Promise.resolve(); }; });
  } catch (e) {}

  /* ---- (9 déc.) lire un fichier : droit dans la boîte de la tablette, et jamais d'attente sans fin ----
     Avant, chaque fetch de la page passait par le « service worker », qui allait le chercher dans la boîte : deux étapes, et quand l'une
     ne répondait plus (un téléphone qui manque de mémoire coupe ce genre de service sans prévenir), la page attendait pour toujours.
     Maintenant : la page lit elle-même la boîte ; le fichier est lu en entier ici avant d'être donné à la page ; s'il ne vient plus rien
     pendant 8 s, on abandonne et on recommence — une fois par la boîte, puis par le réseau, quatre essais en tout. */
  var BOITE = 'e10-fichiers', RACINE = new URL('../', location.href).href, fetch0 = window.fetch ? window.fetch.bind(window) : null, boiteP = null;
  /* Le temps « vivant » : celui où la page a pu travailler. Pendant qu'elle se charge, elle reste parfois plusieurs secondes sur une seule
     tâche (un gros modèle à déplier) ; une montre ordinaire dirait alors « plus rien depuis 8 s » d'un fichier qui est là, prêt, et qui
     attend seulement son tour — et on le relirait pour rien. Cette montre-ci n'avance que par petits pas (0,3 s au plus par battement) :
     elle compte le temps passé à ATTENDRE, pas celui passé à travailler. */
  var VIE = { t: 0, d: performance.now() };
  setInterval(function () { var m = performance.now(); VIE.t += Math.min(m - VIE.d, 300); VIE.d = m; }, 100);
  function limite(p, ms, quoi) {
    return new Promise(function (ok, ko) {
      var v0 = VIE.t, iv = setInterval(function () { if (VIE.t - v0 >= ms) { clearInterval(iv); ko(new Error((quoi || 'attente') + ' : plus rien depuis ' + ms + ' ms')); } }, 250);
      p.then(function (v) { clearInterval(iv); ok(v); }, function (e) { clearInterval(iv); ko(e); });
    });
  }
  function boite() {
    if (!window.caches) return Promise.resolve(null);
    if (!boiteP) boiteP = limite(caches.open(BOITE), 4000, 'boîte').catch(function () { boiteP = null; return null; });
    return boiteP;
  }
  function toutLire(r, quoi) {   // (le corps en entier, avec une garde : 8 s sans un octet → abandon)
    var type = r.headers.get('Content-Type') || 'application/octet-stream';
    if (!r.body || !r.body.getReader) return limite(r.blob(), 20000, quoi).then(function (b) { return { b: b, type: type }; });
    var lec = r.body.getReader(), morceaux = [];
    return (function un() {
      return limite(lec.read(), 8000, quoi).then(function (x) { if (x.done) return { b: new Blob(morceaux, { type: type }), type: type }; morceaux.push(x.value); return un(); },
        function (e) { try { lec.cancel(); } catch (x) {} throw e; });
    })();
  }
  function lireSolide(url, input, init) {
    var cle = url.origin + url.pathname, k = 0;
    function essai() {
      var parBoite = k === 0 || k === 2, source;
      if (parBoite) source = boite().then(function (c) { return c ? limite(c.match(cle), 5000, 'lecture') : null; }).then(function (r) { return r || fetch0(input, init); });
      else source = limite(fetch0(url.href + (url.search ? '&' : '?') + 'e10dl=r' + k, { cache: 'no-store' }), 15000, 'réseau');   // (e10dl : sans passer par le service, droit au réseau)
      return source.then(function (r) {
        if (!r || r.status !== 200) return r;   // (un fichier qui n'existe pas, une réponse spéciale : telle quelle)
        return toutLire(r, url.pathname.split('/').pop()).then(function (o) {
          return new Response(o.b, { status: 200, headers: { 'Content-Type': o.type, 'Content-Length': String(o.b.size) } });
        });
      }).catch(function (e) {
        if (e && e.name === 'AbortError') throw e;
        if (++k >= 4) throw e;
        P.relus++; P.note('relu ' + url.pathname.split('/').pop() + ' (' + (e && e.message) + ')');
        return new Promise(function (ok) { setTimeout(ok, 300 * k); }).then(essai);
      });
    }
    return essai();
  }
  if (fetch0) window.fetch = function (input, init) {
    try {
      var meth = (init && init.method) || (input && input.method) || 'GET', url = new URL(typeof input === 'string' ? input : input.url, location.href);
      var plage = init && init.headers && (init.headers.Range || init.headers.range);
      if (meth === 'GET' && !plage && url.origin === location.origin && url.href.indexOf(RACINE) === 0 && !url.searchParams.has('e10dl') && !(init && init.signal && init.signal.aborted))
        return lireSolide(url, input, init);
    } catch (e) {}
    return fetch0.apply(null, arguments);
  };
  /* une image qui ne vient pas (ni arrivée, ni refusée) au bout de 10 s d'attente (le temps vivant) : on la redemande — trois fois au
     plus, la dernière droit au réseau. Seulement jusqu'au GO : pendant le jeu, on ne surveille plus rien. */
  try {
    var dSrc = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src'), attendues = [], guetImg = 0;
    var tourImages = function () {
      for (var i = attendues.length - 1; i >= 0; i--) {
        var o = attendues[i], img = o.img;
        if (img.complete || img.__e10v !== o.v || o.n >= 3 || P.parti) { attendues.splice(i, 1); continue; }
        if (VIE.t - o.v0 < 10000 + 3000 * o.n) continue;
        o.n++; o.v0 = VIE.t; P.relus++; P.note('image redemandée ' + o.v.split('/').pop());
        dSrc.set.call(img, o.v + (o.v.indexOf('?') < 0 ? '?' : '&') + (o.n === 3 ? 'e10dl=i' : 'e10r=' + o.n));
      }
      if (!attendues.length) { clearInterval(guetImg); guetImg = 0; }
    };
    var suivreImage = function (img, v) {
      if (P.parti || !v || /^(data|blob|about):/.test(v)) return;
      attendues.push({ img: img, v: v, n: 0, v0: VIE.t }); if (!guetImg) guetImg = setInterval(tourImages, 1000);
    };
    if (dSrc && dSrc.set) Object.defineProperty(HTMLImageElement.prototype, 'src', { configurable: true, enumerable: dSrc.enumerable, get: dSrc.get,
      set: function (v) { this.__e10v = String(v); dSrc.set.call(this, v); try { suivreImage(this, String(v)); } catch (e) {} } });
  } catch (e) {}
  /* les polices de la page (dans la boîte) : prêtes avant le jeu, pour ce qui s'écrit dans ses dessins */
  addEventListener('DOMContentLoaded', function () { try { if (document.fonts && document.fonts.forEach) document.fonts.forEach(function (f) { try { var p = f.load(); if (p && p.catch) p.catch(function () {}); } catch (e) {} }); } catch (e) {} });

  /* ---- les sons : chaque son de la page passe par un volume général (pour le fondu de la fin) ---- */
  /* (9 déc.) Le son reste FERMÉ jusqu'au GO (sauf en phase 1, où chacun part quand il veut) : le jeu est lancé derrière l'écran
     « 3, 2, 1… GO ! » — sa musique, la voix de Grosbec sont demandées à ce moment-là, mais rien ne sort : le moteur de son de la page attend,
     arrêté (un moteur arrêté garde ses sons en file, sans avancer). Au toucher de GO, il démarre : tout part ensemble, à l'heure du GO. */
  var sonFerme = P.phase !== 1, reprendre0 = null;
  try {
    ['AudioContext', 'webkitAudioContext'].forEach(function (n) {
      var C = window[n]; if (!C || C.__e10) return;
      if (!reprendre0 && C.prototype.resume) {
        reprendre0 = C.prototype.resume;
        C.prototype.resume = function () { if (sonFerme) { this.__e10veut = true; return Promise.resolve(); } return reprendre0.apply(this, arguments); };
      }
      var N = function (o) { var c = o === undefined ? new C() : new C(o); P.ctx.push(c); if (sonFerme) { try { var s = c.suspend(); if (s && s.catch) s.catch(function () {}); } catch (e) {} } return c; };
      N.prototype = C.prototype; N.__e10 = true; try { Object.setPrototypeOf(N, C); } catch (e) {}
      window[n] = N;
    });
  } catch (e) {}
  P.ouvrirSon = function () {   // (dans le toucher de GO)
    sonFerme = false;
    P.ctx.forEach(function (c) { try { if (c.state !== 'running' && c.state !== 'closed' && reprendre0) { var r = reprendre0.call(c); if (r && r.catch) r.catch(function () {}); } } catch (e) {} });
  };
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
  /* Chaque film ou son de la page qui n'a encore jamais joué est lancé et arrêté aussitôt : la tablette le note comme permis pour toute la
     partie. Ceux qui jouent déjà ne sont pas touchés. (9 déc.) On l'essaie d'abord SANS toucher, quand la page est prête : la plupart des
     appareils le permettent pour un film muet — le toucher de GO n'a alors plus rien à faire. Si l'appareil refuse (iPhone ou iPad en
     mode économie d'énergie), on le saura (le nombre de refus) : un premier écran avec un bouton jaune donne ce toucher AVANT le GO. */
  P.debloquer = function () {
    var L = P.medias.concat([].slice.call(document.querySelectorAll('video,audio'))), n = 0, refus = 0, att = [], lance = P._jouer;
    if (!lance) return Promise.resolve(0);
    L.forEach(function (el) {
      if (el.__e10ok || el.__e10d || !el.paused || !(el.src || el.currentSrc || el.querySelector && el.querySelector('source'))) return;
      el.__e10d = true; n++;
      try { var r = lance.call(el); el.pause();
        if (r && r.then) att.push(r.then(function () {}, function (x) { if (x && x.name === 'NotAllowedError') { el.__e10d = false; if (el.tagName === 'VIDEO') refus++; } }));
      } catch (x) { el.__e10d = false; }
    });
    return Promise.all(att).then(function () { if (n) P.note('débloqués : ' + n + (refus ? ', refusés : ' + refus : '')); return refus; });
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
    P.ctx.forEach(function (c) { try { if (c.state !== 'closed') c.close(); } catch (e) {} });
    P.gl.forEach(function (c) { try { var x = c.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); } catch (e) {} });
    P.medias = []; P.gains = []; P.gl = []; P.ctx = []; P.adaptateur = null;
  };

  /* ---- des petites aides pour les adaptateurs ---- */
  P.$ = function (id) { return document.getElementById(id); };
  P.css = function (t) { var s = document.createElement('style'); s.textContent = t; (document.head || document.documentElement).appendChild(s); };
  P.quand = function (f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f(); };
  P.garder = function (cle, maj) { try { var o = JSON.parse(localStorage.getItem(cle) || '{}'); for (var k in maj) o[k] = maj[k]; localStorage.setItem(cle, JSON.stringify(o)); } catch (e) {} };
  P.progres = function () { try { return P.adaptateur ? Math.max(0, Math.min(1, +P.adaptateur.progres() || 0)) : 0; } catch (e) { return 0; } };
  P.etat = function () { try { return P.adaptateur ? P.adaptateur.etat() : 'charge'; } catch (e) { return 'charge'; } };
  P.patience = function () { try { return (P.adaptateur && P.adaptateur.patience) || 20000; } catch (e) { return 20000; } };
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
  P.diag = function () {
    var d = ''; try { d = P.adaptateur && P.adaptateur.diag ? String(P.adaptateur.diag() || '') : ''; } catch (e) { d = 'diag : ' + e; }
    return d + (P.relus ? (d ? ' · ' : '') + 'relus ' + P.relus : '');
  };

  /* ---- l'écran d'avant le jeu (le même que celui de la coquille) : « tourne ton téléphone », puis « Attends tes amis ! » + GO ---- */
  P.css(
    '#e10go{position:fixed;inset:0;z-index:2147483600;display:none;flex-direction:column;align-items:center;justify-content:center;gap:16px;' +
    'background:radial-gradient(ellipse at 50% 40%,rgba(30,24,52,.82),rgba(4,4,10,.9));color:#f4ecd8;font-family:Nunito,system-ui,sans-serif;text-align:center;padding:20px;' +
    'touch-action:manipulation;-webkit-user-select:none;user-select:none;text-shadow:0 2px 10px rgba(0,0,0,.9)}' +
    '#e10go.e10plein{background:radial-gradient(ellipse at 50% 40%,#1e1834,#05050b 75%)}' +   // (« tourne ton téléphone » : rien derrière)
    '#e10go.on{display:flex}#e10go h1{margin:0;font:900 clamp(20px,5.4vw,46px)/1.1 Cinzel,Georgia,serif;letter-spacing:.02em;color:#ffe08a;text-shadow:0 3px 18px rgba(255,180,60,.35),0 2px 10px rgba(0,0,0,.9)}' +
    '#e10go p{margin:0;max-width:560px;font-size:clamp(16px,3.4vw,21px);line-height:1.35;opacity:.95}' +
    '#e10go .e10lig{display:flex;align-items:center;gap:10px;justify-content:center}' +
    '#e10go .e10lire{width:46px;height:46px;border-radius:50%;border:2px solid rgba(255,224,138,.6);background:rgba(255,255,255,.08);color:#fff;font-size:22px;flex:none}' +
    '#e10go .e10jaune{background:#ffd23a;color:#111;border:4px solid #1a1404;border-radius:22px;box-shadow:0 6px 0 #8a6b00,0 12px 28px rgba(0,0,0,.55);text-shadow:none;' +
    'font:900 clamp(30px,7vw,48px)/1 Nunito,system-ui,sans-serif;padding:14px 46px;min-width:200px;cursor:pointer;width:auto;height:auto;min-height:0;margin:0;opacity:1;position:static;animation:none;text-transform:none;letter-spacing:0}' +
    '#e10go .e10jaune:active{transform:translateY(4px);box-shadow:0 2px 0 #8a6b00}' +
    '#e10go .e10compte{font:900 clamp(34px,9vw,72px)/1 Nunito,system-ui,sans-serif;color:#fff;text-shadow:0 4px 26px rgba(255,200,80,.45),0 2px 10px rgba(0,0,0,.9);letter-spacing:.02em}' +
    '#e10go .e10jaune.e10petit{font-size:clamp(22px,5vw,32px)}#e10go .e10jaune:disabled{opacity:.7}' +
    '#e10go .e10att{display:inline-block;width:30px;height:30px;border-radius:50%;border:5px solid rgba(0,0,0,.2);border-top-color:#111;animation:e10tourne 0.9s linear infinite;vertical-align:middle}' +
    '#e10go .e10tel{width:56px;height:96px;border:5px solid #ffe08a;border-radius:13px;box-shadow:0 0 26px rgba(255,200,90,.35);position:relative;margin:26px 0 22px;animation:e10couche 2.4s ease-in-out infinite}' +
    '#e10go .e10tel:after{content:"";position:absolute;left:50%;bottom:6px;width:16px;height:4px;margin-left:-8px;border-radius:2px;background:#ffe08a}' +
    '#e10go .e10tel.debout{animation-name:e10debout}' +
    '@media (max-height:480px){#e10go{gap:8px}#e10go h1{font-size:26px}#e10go .e10compte{font-size:40px}#e10go .e10jaune{padding:10px 40px}#e10go .e10tel{width:40px;height:68px;margin:16px 0 12px;border-width:4px}}' +
    '@keyframes e10tourne{to{transform:rotate(360deg)}}' +
    '@keyframes e10couche{0%,20%{transform:rotate(0)}55%,100%{transform:rotate(-90deg)}}' +
    '@keyframes e10debout{0%,20%{transform:rotate(-90deg)}55%,100%{transform:rotate(0)}}' +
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
  /* le sens du téléphone : seulement sur un écran qu'on tient dans les mains ; un jeu « debout » ne le demande qu'à un téléphone (sur
     une tablette, ces jeux-là se jouent aussi couchés : ils ont leur « mode tablette ») */
  var TACTILE = false, PETIT = false;
  try { TACTILE = ('ontouchstart' in window) || (navigator.maxTouchPoints || 0) > 0 || matchMedia('(pointer: coarse)').matches; PETIT = Math.min(screen.width, screen.height) < 600; } catch (e) {}
  function mauvaisSens() {
    if (!P.sens || !TACTILE || window.__e10sansSens || P.sensVu) return false;   // (sensVu : on a touché le bouton jaune de « Tourne ton téléphone » — écran verrouillé, ou tant pis : on ne le redemande pas)
    if (P.sens === 'debout' && !PETIT) return false;
    return (innerWidth >= innerHeight ? 'couche' : 'debout') !== P.sens;
  }
  P.mauvaisSens = mauvaisSens;
  /* (Romain, 8 déc., 18 h 47 : « quand j'arrive en phase 2, il n'y a pas le 3, 2, 1, go ») Un seul écran, le même partout et à toutes
     les phases, à quatre comme tout seul : « Attends tes amis ! », en gros « 3, 2, 1… GO ! », le 🔊, et le bouton jaune.
     (9 déc.) Avant lui, seulement s'il le faut : « Tourne ton téléphone ! » (le jeu se joue dans l'autre sens), ou un simple ▶ si la
     tablette veut un toucher pour préparer ses films. Pendant que le jeu se lance derrière (une demi-seconde), le bouton GO tourne. */
  var TITRE = 'Attends tes amis !', TEXTE = 'Quand le Pisteur crie « 3, 2, 1… GO ! », touchez GO tous en même temps.';
  var objet = PETIT ? 'ton téléphone' : 'ta tablette';
  function texteSens() { return 'Le prochain jeu se joue ' + (PETIT ? 'téléphone ' : 'tablette ') + (P.sens === 'couche' ? (PETIT ? 'couché.' : 'couchée.') : 'debout.'); }
  var forme = '';
  function vue(quoi) {
    var e = construire(); e.classList.add('on'); P.vue = quoi;
    var seul1 = P.phase === 1;   // (Romain, 19 h 52 : « je veux pas qu'il y ait de go à la phase 1. La phase 1, chacun peut commencer quand il veut » : juste ▶)
    var tourne = quoi === 'tourne', mauvais = tourne && mauvaisSens(), f = tourne ? (mauvais ? 'sens' : 'toucher') : (seul1 ? 'un' : 'go');
    if (f !== forme) {
      forme = f;
      e.innerHTML = f === 'sens' ? '<div class="e10tel' + (P.sens === 'debout' ? ' debout' : '') + '"></div><h1>Tourne ' + objet + ' !</h1>' +
          '<div class="e10lig"><button class="e10lire" aria-label="Écouter">🔊</button><p>' + texteSens() + '</p></div><button class="e10jaune" id="e10gobt"></button>'
        : f === 'toucher' || f === 'un' ? '<button class="e10jaune" id="e10gobt"></button>'
        : '<h1>' + TITRE + '</h1><div class="e10compte">3, 2, 1… GO !</div>' +
          '<div class="e10lig"><button class="e10lire" aria-label="Écouter">🔊</button><p>' + TEXTE + '</p></div><button class="e10jaune" id="e10gobt"></button>';
      var lb = e.querySelector('.e10lire'); if (lb) lb.addEventListener('click', function () { lire(f === 'sens' ? 'Tourne ' + objet + ' ! ' + texteSens() : TITRE + ' ' + TEXTE); });
      e.querySelector('#e10gobt').addEventListener('click', toucher);
    }
    e.classList.toggle('e10plein', f === 'sens');
    var b = e.querySelector('#e10gobt');
    b.disabled = quoi === 'attente'; b.classList.toggle('e10petit', quoi === 'attente');
    b.innerHTML = quoi === 'attente' ? '<span class="e10att"></span>' : tourne || seul1 ? '▶' : 'GO !';
  }
  function go() {
    if (P.parti) return;
    P.parti = true; P.goT = maintenant(); P.note('GO');
    try { window.speechSynthesis && speechSynthesis.cancel(); } catch (x) {}
    ecran.classList.remove('on'); try { document.documentElement.classList.remove('e10-avant'); } catch (x) {}
    try { P.ouvrirSon(); } catch (x) {}
    try { P.adaptateur.partir(); } catch (x) { P.note('partir : ' + x); }
    try { P.debloquer(); } catch (x) {}   // (ce qui n'aurait encore jamais joué : en général, plus rien)
  }
  function toucher() {
    if (P.parti) return;
    if (P.vue === 'tourne') {   // (le premier écran : ce toucher prépare ce que la tablette refusait sans lui)
      P.touche = true; P.refus = false; P.sensVu = true; P.note('toucher');
      try { P.debloquer(); } catch (x) {}
      try { if (P.adaptateur.preparer) P.adaptateur.preparer(); } catch (x) { P.note('preparer : ' + x); }
      if (P.phase === 1) { go(); return; }   // (phase 1 : pas de GO commun — ce ▶ lance le jeu)
      P.attT = maintenant(); vue('attente'); return;
    }
    if (P.vue !== 'go') return;
    go();
  }
  /* cinq fois par seconde, tant que l'écran est là : le bon écran pour l'état de la page et le sens du téléphone */
  function suivre() {
    if (P.parti) { clearInterval(suivre.iv); return; }
    var A = P.adaptateur || {}, et = P.etat(), mtn = maintenant(), mauvais = mauvaisSens(), faut = (et === 'toucher' || P.refus) && !P.touche;
    if (!P.vue || P.vue === 'tourne' || P.vue === 'go') {
      if (mauvais || faut) { if (P.vue !== 'tourne' || (forme === 'sens') !== mauvais) vue('tourne'); return; }   // (le téléphone pas dans le bon sens, ou un toucher à donner)
      if (P.vue === 'go') return;
      if (P.phase === 1) { vue('go'); return; }
      if (!P.attT) P.attT = mtn;
    }
    /* la page finit de se préparer (ses films, après le premier toucher), puis son combat est LANCÉ derrière l'écran, retenu ; alors GO */
    if (et !== 'pret' && mtn - P.attT < 30000) { if (P.vue !== 'attente') vue('attente'); return; }
    if (!P.arme) { P.arme = true; P.armeT = mtn; if (A.armer) { try { A.armer(); P.note('lancé derrière'); } catch (x) { P.note('armer : ' + x); } } }
    var la = !A.armer || mtn - P.armeT > 4000 || (A.arme ? !!A.arme() : false) || (!A.arme && mtn - P.armeT > 450);
    if (!la) { if (P.vue !== 'attente') vue('attente'); return; }
    vue('go');
  }
  P.montrerGo = function () {
    if (P.goVu) return; P.goVu = true;
    var suite = function () { if (P.parti) return; suivre(); suivre.iv = setInterval(suivre, 200); };
    if (P.phase === 1) { suite(); return; }   // (phase 1 : son ▶ est le toucher)
    var fini = false, une = function (refus) { if (fini) return; fini = true; P.refus = refus > 0; suite(); };
    try { P.debloquer().then(une, function () { une(0); }); } catch (x) { une(0); }
    setTimeout(function () { une(0); }, 900);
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
  P.passer = function () { P.parti = true; try { if (ecran) ecran.classList.remove('on'); } catch (e) {} P.signalerFin(false); };
})();
