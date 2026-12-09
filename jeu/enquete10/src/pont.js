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
