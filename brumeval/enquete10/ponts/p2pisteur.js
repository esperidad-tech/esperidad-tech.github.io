/* Phase 2 — le Pisteur dans le temple (jeu/maquettes/phase2-pisteur) : le même départ que son combat de la phase 1 (#chargement, #btnGo) ;
   à quatre ou tout seul (PH2.aQuatre, gardé par la page sous « p2pisteur_aquatre ») ; la victoire : PH2.fini (Grosbec tombe), puis on laisse
   4,5 s à sa chute avant la cinématique. */
(function () {
  var P = window.E10P, $ = P.$, finT = 0, rafale = null, armeT = 0;
  try { localStorage.setItem('p2pisteur_aquatre', P.mode === 'seul' ? '0' : '1'); } catch (e) {}
  P.css('#regles,#p2mode,#p2reg,#pSalle,#pMesures,#fin{display:none!important}');

  /* (Romain, 8 déc., 21 h 08 : « quand on joue avec le Pisteur, à la fin de la phase 2, quand on a frappé Grosbec, j'aimerais bien qu'il y
     ait des explosions dans son dos. Que ça fasse plein d'explosions. ») Le dernier coup porté : une rafale d'explosions dans le dos de son
     armure (14 en 2,4 s, de plus en plus serrées, la dernière énorme) — une boule de feu et d'or, des étincelles qui volent, une lumière, un
     boum, l'écran qui tremble — puis la cinématique, qui commence elle aussi sur des explosions. Fait ici, par-dessus la page (son moteur
     3D : window.__moteur ; sa secousse : secousse() ; les boums : ses propres fichiers sons/*.mp3, joués dans son mélangeur à elle, qui
     tourne déjà), sans toucher à la page elle-même. */
  var RAFALE = [0, 0.32, 0.6, 0.85, 1.06, 1.25, 1.42, 1.57, 1.7, 1.82, 1.93, 2.03, 2.12, 2.3], FIN = 2.75;
  var BOUMS = ['coupBoum', 'coupBoum2', 'rocheImpact', 'rocheImpact2', 'rocheImpact3', 'eclateFeu'], brut = {}, dec = {};
  BOUMS.forEach(function (n) { fetch('sons/' + n + '.mp3').then(function (r) { return r.ok ? r.arrayBuffer() : null; }).then(function (b) { if (b) brut[n] = b; }).catch(function () {}); });
  function melangeur() { for (var i = 0; i < P.gains.length; i++) { var g = P.gains[i]; if (g.context && g.context.state === 'running') return g; } return null; }
  function preparerBoums() {
    var g = melangeur(); if (!g) return;
    BOUMS.forEach(function (n) { if (brut[n] && !dec[n]) { var b = brut[n]; brut[n] = null; try { g.context.decodeAudioData(b, function (a) { dec[n] = a; }, function () {}); } catch (e) {} } });
  }
  function boum(n, fort, vit) {
    var g = melangeur(); if (!g || !dec[n]) return;
    try { var c = g.context, s = c.createBufferSource(), v = c.createGain(); s.buffer = dec[n]; s.playbackRate.value = vit; v.gain.value = fort; s.connect(v); v.connect(g); s.start(); } catch (e) {}
  }
  function explosions() {
    var M = window.__moteur; if (!M || !M.THREE || !M.SJ || !M.SJ.temple) return null;
    var T3 = M.THREE, GB = M.SJ.temple.grosbec, bouts = [], lums = [], t0 = performance.now(), i = 0, av = t0;
    var tex = M.T_LUEUR || {};
    function lueur(tx, s) {
      var sp = new T3.Sprite(new T3.SpriteMaterial({ map: tx, transparent: true, depthWrite: false, depthTest: false, blending: T3.AdditiveBlending, toneMapped: false }));
      sp.renderOrder = 9; sp.scale.set(s, s, 1); M.monde.add(sp); return sp;
    }
    function une(k) {
      var grosse = k === RAFALE.length - 1, x = GB.x + (grosse ? 0 : (Math.random() - 0.5) * 2.6), y = GB.y + 0.4 + Math.random() * 0.7,
        z = grosse ? 2.8 : 0.9 + Math.random() * 2.9, f = grosse ? 2.4 : 0.8 + Math.random() * 0.5;   // (son dos et ses jambes : le haut de son armure sort souvent de l'écran)
      bouts.push({ sp: lueur(tex.or, 1), x: x, y: y, z: z, vx: 0, vy: 0, vz: 0, s0: 1.2 * f, s1: 4.2 * f, vie: 0.45 + 0.2 * f, t: 0 });
      bouts.push({ sp: lueur(tex.feu, 1), x: x, y: y, z: z, vx: 0, vy: 0, vz: 0.6, s0: 1.8 * f, s1: 6 * f, vie: 0.7 + 0.25 * f, t: 0 });
      for (var j = 0, n = grosse ? 60 : 16; j < n; j++) {
        var a = Math.random() * 6.283, v = (2.5 + Math.random() * 5) * (grosse ? 1.5 : 1);
        bouts.push({ sp: lueur(Math.random() < 0.5 ? tex.feu : tex.or, 0.3), x: x, y: y, z: z, vx: Math.cos(a) * v, vy: Math.sin(a) * v * 0.5 + 1.5, vz: (Math.random() - 0.15) * v,
          s0: grosse ? 0.45 : 0.3, s1: 0.05, vie: 0.5 + Math.random() * 0.6, t: 0, g: 1 });
      }
      var l = M.prendre ? M.prendre(0xffa040, grosse ? 160 : 70 + Math.random() * 40, grosse ? 34 : 18) : null;
      if (l) { l.position.set(x, -y, z); lums.push({ l: l, I: l.intensity, t: 0, vie: grosse ? 1.0 : 0.45 }); }
      boum(BOUMS[Math.floor(Math.random() * 5)], grosse ? 1 : 0.55 + Math.random() * 0.25, 0.8 + Math.random() * 0.3);
      if (grosse) { boum('eclateFeu', 0.9, 0.75); boum('coupBoum', 1, 0.6); }
      try { secousse(grosse ? 16 : 7 + Math.random() * 4); } catch (e) {}
      try { if (grosse && navigator.vibrate) navigator.vibrate(400); } catch (e) {}
    }
    function image(mtn) {
      var dt = Math.min(0.05, (mtn - av) / 1000), T = (mtn - t0) / 1000; av = mtn;
      while (i < RAFALE.length && T >= RAFALE[i]) une(i++);
      for (var b = bouts.length - 1; b >= 0; b--) {
        var o = bouts[b]; o.t += dt; var u = Math.min(1, o.t / o.vie);
        if (o.g) { o.vz -= 6 * dt; o.vx *= 0.97; o.vy *= 0.97; }
        o.x += o.vx * dt; o.y += o.vy * dt; o.z = Math.max(0.05, o.z + o.vz * dt);
        o.sp.position.set(o.x, -o.y, o.z); var s = o.s0 + (o.s1 - o.s0) * (o.g ? u : 1 - Math.pow(1 - u, 3)); o.sp.scale.set(s, s, 1);
        o.sp.material.opacity = o.g ? 1 - u : Math.pow(1 - u, 1.6);
        if (u >= 1) { M.monde.remove(o.sp); o.sp.material.dispose(); bouts.splice(b, 1); }
      }
      for (var q = lums.length - 1; q >= 0; q--) { var L = lums[q]; L.t += dt; L.l.intensity = L.I * Math.max(0, 1 - L.t / L.vie); if (L.t >= L.vie) { if (M.rendreL) M.rendreL(L.l); lums.splice(q, 1); } }
      if (i < RAFALE.length || bouts.length || lums.length) requestAnimationFrame(image);
    }
    requestAnimationFrame(image);
    return t0;
  }

  /* (Romain, 9 déc., 18 h 47 : « déjà lancer le jeu et ensuite tu viens coller ce message dessus […] dès qu'on appuie, il y ait 0 seconde
     d'attente ») Avant, le toucher de GO appuyait sur le bouton jaune de la page : le moteur de son fabriqué à ce moment-là (ses cordes,
     ses échos), le monde remis à neuf, le premier tiers posé — de quoi faire attendre. Maintenant, quand la page est prête, tout cela est
     fait DERRIÈRE l'écran GO (armer : ce que faisait son bouton jaune), puis la page est retenue par sa propre pause (enPause : elle se
     dessine à chaque image, rien n'avance, et elle en profite pour préparer ses golems). GO ne fait plus que lâcher la pause : l'heure
     commune (p2Go0) part de ce toucher, comme chez ceux de devant. Le son, fermé jusque-là par le pont, s'ouvre au même instant. */
  P.adaptateur = {
    patience: 30000,
    progres: function () { var b = $('btnGo'); if ((b && !b.disabled) || armeT) return 1; var c = $('chargement'), i = c && c.firstElementChild; return i ? Math.min(0.99, (parseFloat(i.style.width) || 0) / 100) : 0; },
    etat: function () { var b = $('btnGo'); return (b && !b.disabled) || armeT ? 'pret' : 'charge'; },
    diag: function () { var c = $('chargement'), i = c && c.firstElementChild; return 'barre ' + (i ? i.style.width || '0' : '?') + (window.PH2 ? '' : ' · le jeu ne démarre pas'); },
    armer: function () {
      if (window.PH2) PH2.aQuatre = P.mode !== 'seul';
      try { finExtrait(); } catch (e) {}
      demarrer(0, false);   // (le bouton jaune de la page : le son préparé, le monde neuf, le tiers 1)
      enPause = true;       // (retenu jusqu'au GO)
      armeT = performance.now();
    },
    arme: function () { return !!armeT && performance.now() - armeT > 500; },
    partir: function () {
      if (armeT) {
        try { initSon(); } catch (e) {}
        enPause = false; dernier = performance.now();
        try { p2Go0(); } catch (e) {}   // (l'heure commune part du GO)
        try { stats.debut = tReel; if (bandeau) bandeau.t = tReel; } catch (e) {}
      } else { if (window.PH2) PH2.aQuatre = P.mode !== 'seul'; $('btnGo').click(); }   // (pas lancé d'avance : comme avant)
      setTimeout(preparerBoums, 500); setTimeout(preparerBoums, 5000);
    },
    /* (Romain, 19 h 52) Grosbec vaincu : sa page le fait tomber (secousse, éclair) ; (21 h 08) la rafale d'explosions dans son dos ; à sa fin
       (2,75 s), on coupe sur la cinématique, qui commence sur les explosions de l'armure */
    finie: function () {
      if (!(window.PH2 && PH2.fini)) return false;
      if (!finT) { finT = performance.now(); preparerBoums(); try { rafale = explosions(); } catch (e) { rafale = null; } }
      return performance.now() - finT > (rafale ? FIN : 1.2) * 1000 ? 'coupe' : false;
    }
  };
  /* (tant que le jeu est retenu derrière l'écran GO, le clavier ne doit pas lâcher sa pause : Échap et P la basculent, dans la page) */
  addEventListener('keydown', function (e) { if (armeT && !P.parti) e.stopImmediatePropagation(); }, true);
})();
