/* Atelier des sons : jeu/donjon/essai/sons/moteur.js */
/* Atelier des sons de Brumeval — le moteur.
   Tout est fabriqué avec Web Audio, sans aucun fichier : oscillateurs, bruits filtrés, cordes pincées
   (Karplus-Strong calculé en JavaScript), craquements et crépitements calculés en JavaScript,
   réverbération par convolution d'une réponse fabriquée.
   Le même moteur marche en direct (AudioContext) et hors ligne (OfflineAudioContext), pour vérifier les sons. */
(function(G){
'use strict';
function hasard(a, b){ return a + Math.random() * (b - a); }
function choix(l){ return l[Math.floor(Math.random() * l.length)]; }
function midi(m){ return 440 * Math.pow(2, (m - 69) / 12); }

/* les bruits de base et les réponses de salle, fabriqués une seule fois par fréquence d'échantillonnage :
   un tampon sert à tous les contextes (le jeu, et chaque pré-calcul hors ligne n'a plus à les refaire) */
var DEJA = {};
/* Moteur.oublier(sr) : libère ces tampons pour une fréquence (après un pré-calcul hors ligne, ils ne servent plus) */
function oublier(sr){ delete DEJA[sr]; }
function Moteur(ctx, opt){
  opt = opt || {};
  var sr = ctx.sampleRate, horsLigne = !!opt.horsLigne;
  var A = {ctx:ctx, sr:sr, hasard:hasard, choix:choix, midi:midi, horsLigne:horsLigne};
  var deja = DEJA[sr] = DEJA[sr] || {};

  /* ---------- les bruits de base (2 à 4 secondes, joués en boucle à partir d'un endroit au hasard) ----------
     (9 novembre, mémoire de l'iPhone : le bruit brun et le bruit lent, presque sans aigus, sont fabriqués à une fréquence
     plus basse — 12 000 et 3 000 Hz — : le navigateur les remet à la bonne fréquence en les jouant, le son est le même) */
  function tampon(sec, ncan, fn, nom, srb){
    if(nom && deja[nom]) return deja[nom];
    srb = srb || sr;
    var n = Math.floor(srb * sec), b = ctx.createBuffer(ncan || 1, n, srb);
    for(var c = 0; c < (ncan || 1); c++) fn(b.getChannelData(c), n, c, srb);
    if(nom) deja[nom] = b;
    return b;
  }
  function normaliseRms(d, n, cible){
    var s = 0, i; for(i = 0; i < n; i++) s += d[i] * d[i];
    var k = cible / Math.sqrt(s / n || 1); for(i = 0; i < n; i++) d[i] *= k;
  }
  A.blanc = tampon(2, 1, function(d, n){ for(var i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; }, 'blanc');
  A.rose = tampon(2, 1, function(d, n){
    var b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
    for(var i = 0; i < n; i++){
      var w = Math.random() * 2 - 1;
      b0 = .99886 * b0 + w * .0555179; b1 = .99332 * b1 + w * .0750759; b2 = .969 * b2 + w * .153852;
      b3 = .8665 * b3 + w * .3104856; b4 = .55 * b4 + w * .5329522; b5 = -.7616 * b5 - w * .016898;
      d[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * .5362) * .11; b6 = w * .115926;
    }
    normaliseRms(d, n, .3);
  }, 'rose');
  A.brun = tampon(3, 1, function(d, n, c, srb){
    var l = 0, i, k = .02 * 44100 / srb;                       /* la même pente qu'à 44 100 Hz */
    for(i = 0; i < n; i++){ l = (l + k * (Math.random() * 2 - 1)) / (1 + k); d[i] = l; }
    var pente = (d[n - 1] - d[0]) / n;                         /* pour que la boucle ne claque pas */
    for(i = 0; i < n; i++) d[i] -= pente * i;
    normaliseRms(d, n, .3);
  }, 'brun', Math.min(sr, 12000));
  /* un bruit très lent (sous 90 Hz) : sert à faire trembler une hauteur ou un volume, comme un vrai gosier */
  A.lent = tampon(4, 1, function(d, n, c, srb){
    var a = 1 - Math.exp(-2 * Math.PI * 90 / srb), l1 = 0, l2 = 0, i;
    for(i = 0; i < n; i++){ l1 += (Math.random() * 2 - 1 - l1) * a; l2 += (l1 - l2) * a; d[i] = l2; }
    var pente = (d[n - 1] - d[0]) / n; for(i = 0; i < n; i++) d[i] -= pente * i;
    normaliseRms(d, n, .5);
  }, 'lent', Math.min(sr, 3000));

  /* ---------- la réverbération : une réponse fabriquée (premiers échos sur la pierre, puis une queue qui s'assombrit) ---------- */
  function reponse(duree, o, nom){
    return tampon(duree, 2, function(d, n, c){
      /* (la même formule qu'avant, calculée pas à pas : la décroissance multipliée à chaque échantillon,
         la couleur recalculée tous les 32 échantillons — beaucoup moins de calcul au chargement, le même son) */
      var pre = Math.floor(sr * (o.pre || .012)), lp = 0, i, k = o.clair, env = 1, pas = Math.pow(10, -3 / (sr * duree));
      for(i = 0; i < n; i++){
        if((i & 31) === 0) k = o.clair - (o.clair - o.sombre) * Math.pow(i / n, .6);
        lp += (Math.random() * 2 - 1 - lp) * k;
        var mont = i < pre ? 0 : Math.min(1, (i - pre) / (sr * .006));
        d[i] = lp * env * mont;
        env *= pas;
      }
      for(var e = 0; e < (o.echos || 0); e++){                /* les premiers rebonds, différents à gauche et à droite */
        var p = Math.floor(sr * hasard(.006, o.ecart || .07)), amp = hasard(.25, .7) * (1 - e / (o.echos + 2)), sg = Math.random() < .5 ? -1 : 1;
        for(var j = 0; j < 24 && p + j < n; j++) d[p + j] += sg * amp * Math.exp(-j / 4) * (j % 2 ? -.4 : 1);
      }
    }, nom);
  }

  /* ---------- la sortie : bruitages, musique, deux salles de réverbération, volume, compresseur ---------- */
  A.volume = ctx.createGain(); A.volume.gain.value = opt.volume == null ? .8 : opt.volume;
  if(opt.sortie) A.volume.connect(opt.sortie);            /* branché dans la chaîne d'un autre (le jeu) */
  else if(opt.brut) A.volume.connect(ctx.destination);
  else {
    var comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -14; comp.knee.value = 8; comp.ratio.value = 5; comp.attack.value = .003; comp.release.value = .18;
    /* après le compresseur, un écrêtage tout doux : jamais de craquement, même tout fort */
    var doux = ctx.createWaveShaper(), nc = 4096, cc = new Float32Array(nc);
    for(var ic = 0; ic < nc; ic++){ var xc = ic / (nc - 1) * 2 - 1, ax = Math.abs(xc); cc[ic] = ax < .7 ? xc : Math.sign(xc) * (.7 + .3 * Math.tanh((ax - .7) / .3)); }
    doux.curve = cc;
    A.volume.connect(comp); comp.connect(doux); doux.connect(ctx.destination);
  }
  A.sfx = ctx.createGain(); A.sfx.connect(A.volume);
  A.mus = ctx.createGain(); A.mus.connect(A.volume);
  /* LES DEUX RÉVERBÉRATIONS, FABRIQUÉES SEULEMENT QUAND UN SON EN A BESOIN, ET LIBÉRÉES APRÈS UN RENDU À L'AVANCE (24 novembre au
     soir — Romain : « ça redémarre presque à toutes les salles », et au combat de Léo à chaque fois). Une réverbération est une
     « convolution » : pour 2,4 et 4,5 s de queue en stéréo, le navigateur fabrique des dizaines de Mo de tables. Chaque petit son
     fabriqué à l'avance (un moteur par son : les vingt-six bruitages de Léo à l'ouverture de son combat) avait les deux, même s'il
     ne s'en servait pas, et elles restaient en mémoire jusqu'au prochain grand ménage : mesuré, la page montait à 1,5 Go à
     l'ouverture du combat de Léo (0,75 Go sans les sons fabriqués à l'avance). Maintenant : A.besoinCave() / A.besoinGrotte()
     (appelés par A.bus et A.lointain, au premier son qui y envoie quelque chose), et A.liberer() quand le rendu est fini (son.js). */
  A.caveIn = ctx.createGain(); A.grotteIn = ctx.createGain();
  var cave = null, grotte = null, retours = [];
  A.besoinCave = function(){
    if(cave) return;
    cave = ctx.createConvolver(); cave.buffer = reponse(2.4, {clair:.55, sombre:.06, echos:7, ecart:.06, pre:.01}, 'cave');
    var caveRet = ctx.createGain(); caveRet.gain.value = .7; cave.connect(caveRet); caveRet.connect(A.volume);
    A.caveIn.connect(cave); retours.push(caveRet);
  };
  A.besoinGrotte = function(){
    if(grotte) return;
    grotte = ctx.createConvolver(); grotte.buffer = reponse(4.5, {clair:.35, sombre:.025, echos:9, ecart:.12, pre:.03}, 'grotte');
    var grotteRet = ctx.createGain(); grotteRet.gain.value = .8; grotte.connect(grotteRet); grotteRet.connect(A.volume);
    A.grotteIn.connect(grotte); retours.push(grotteRet);
  };
  /* (après un rendu à l'avance : les tables des réverbérations rendues tout de suite, sans attendre le ménage du navigateur) */
  A.liberer = function(){
    [cave, grotte].forEach(function(c){ if(!c) return; try{ c.disconnect(); }catch(e){} try{ c.buffer = null; }catch(e){} });
    retours.forEach(function(r){ try{ r.disconnect(); }catch(e){} });
    try{ A.caveIn.disconnect(); A.grotteIn.disconnect(); }catch(e){}
    cave = grotte = null; retours = [];
  };
  /* (en direct, comme avant : les deux tout de suite — fabriquée en plein jeu, la première ferait un petit à-coup) */
  if(!horsLigne){ A.besoinCave(); A.besoinGrotte(); }

  /* plus tard (seulement en direct : hors ligne, rien ne traîne) */
  A.plusTard = function(sec, fn){ if(!horsLigne) setTimeout(fn, Math.max(0, sec) * 1000); };
  function g(v){ var x = ctx.createGain(); x.gain.value = v == null ? 1 : v; return x; }
  A.gain = g;
  /* quand une source a fini, on débranche sa sortie : la tablette n'a plus à calculer ses filtres */
  function nettoie(src, sortie){ src.onended = function(){ try{ sortie.disconnect(); }catch(e){} }; }
  A.nettoie = nettoie;

  /* une « prise » : l'endroit où un son se branche, avec son niveau, sa part sèche et ses parts de réverbération */
  A.prise = function(t, niveau, vers){
    niveau = niveau == null ? 1 : niveau;
    var P = {t:t, niveau:niveau};
    P.sec = g(niveau); P.sec.connect(vers === 'mus' ? A.mus : A.sfx);
    P.cave = g(niveau); P.cave.connect(A.caveIn);
    P.grotte = g(niveau); P.grotte.connect(A.grotteIn);
    P.couper = function(t2, tau){ [P.sec, P.cave, P.grotte].forEach(function(x){ x.gain.cancelScheduledValues(t2); x.gain.setValueAtTime(x.gain.value, t2); x.gain.setTargetAtTime(0, t2, tau || .05); }); };
    P.monter = function(t2, tau){ [P.sec, P.cave, P.grotte].forEach(function(x){ x.gain.cancelScheduledValues(t2); x.gain.setValueAtTime(x.gain.value, t2); x.gain.setTargetAtTime(niveau, t2, tau || .05); }); };
    P.lacher = function(){ [P.sec, P.cave, P.grotte].forEach(function(x){ try{ x.disconnect(); }catch(e){} }); };
    return P;
  };
  /* une entrée de son : sèche vers la prise, un peu dans la cave (rev) ou dans la grande grotte (grotte), placée à gauche ou à droite */
  A.bus = function(P, o){
    o = o || {};
    var e = g(o.g == null ? 1 : o.g), s = e;
    if(o.hp){ var f = ctx.createBiquadFilter(); f.type = 'highpass'; f.frequency.value = o.hp; f.Q.value = .6; s.connect(f); s = f; }   /* enlève le très grave que la tablette ne rend pas */
    if(o.pan != null && ctx.createStereoPanner){
      var p = ctx.createStereoPanner(); p.pan.setValueAtTime(o.pan, P.t);
      if(o.pan2 != null) p.pan.linearRampToValueAtTime(o.pan2, P.t + (o.pant || 1));
      s.connect(p); s = p;
    }
    s.connect(P.sec);
    if(o.rev){ A.besoinCave(); var r = g(o.rev); s.connect(r); r.connect(P.cave); e.envoiCave = r; }
    if(o.grotte){ A.besoinGrotte(); var r2 = g(o.grotte); s.connect(r2); r2.connect(P.grotte); e.envoiGrotte = r2; }
    return e;
  };
  /* un bus « qui s'éloigne » : le son baisse, s'assourdit, part sur le côté et sonne de plus en plus dans la salle */
  A.lointain = function(P, t, duree, o){
    o = o || {};
    var e = g(1), lp = ctx.createBiquadFilter(), v = g(1);
    lp.type = 'lowpass'; lp.Q.value = .5;
    lp.frequency.setValueAtTime(o.lp1 || 9000, t); lp.frequency.exponentialRampToValueAtTime(o.lp2 || 1400, t + duree);
    v.gain.setValueAtTime(1, t); v.gain.exponentialRampToValueAtTime(o.fin || .12, t + duree);
    e.connect(lp); lp.connect(v);
    var s = v;
    if(ctx.createStereoPanner){ var p = ctx.createStereoPanner(); p.pan.setValueAtTime(o.pan1 == null ? .1 : o.pan1, t); p.pan.linearRampToValueAtTime(o.pan2 == null ? .95 : o.pan2, t + duree); v.connect(p); s = p; }
    s.connect(P.sec);
    var r = g(0); r.gain.setValueAtTime(o.rev1 == null ? .15 : o.rev1, t); r.gain.linearRampToValueAtTime(o.rev2 == null ? .9 : o.rev2, t + duree);
    if(o.grotte) A.besoinGrotte(); else A.besoinCave();
    lp.connect(r); r.connect(o.grotte ? P.grotte : P.cave);
    return e;
  };

  /* ---------- enveloppes ---------- */
  /* pts : [[instant, valeur], ...] ; les montées sont droites, les descentes en courbe (comme un vrai son qui s'éteint) */
  A.env = function(param, t, pts, gain){
    gain = gain == null ? 1 : gain;
    var prev = Math.max(pts[0][1] * gain, 1e-4);
    param.setValueAtTime(prev, t + pts[0][0]);
    for(var i = 1; i < pts.length; i++){
      var v = Math.max(pts[i][1] * gain, 1e-4), tt = t + pts[i][0];
      if(pts[i][2] === 'lin' || v > prev) param.linearRampToValueAtTime(v, tt);
      else param.exponentialRampToValueAtTime(v, tt);
      prev = v;
    }
    return t + pts[pts.length - 1][0];
  };
  A.perc = function(a, d){ return [[0, 0], [a, 1], [a + d, 0]]; };
  A.ahd = function(a, h, d, s){ return [[0, 0], [a, 1], [a + h, s == null ? 1 : s], [a + h + d, 0]]; };
  function enveloppeDe(o){
    if(o.env) return o.env;
    var a = o.a == null ? .005 : o.a;
    return [[0, 0], [a, 1], [a + (o.tenue || 0), 1], [a + (o.tenue || 0) + o.d, 0]];
  }
  /* une courbe de hauteur douce qui passe par des points [fraction du temps, hauteur] */
  A.courbe = function(pts, duree, mult){
    mult = mult || 1;
    var N = Math.max(16, Math.ceil(duree * 400)), c = new Float32Array(N), k = 0;
    for(var i = 0; i < N; i++){
      var u = i / (N - 1);
      while(k < pts.length - 2 && u > pts[k + 1][0]) k++;
      var a = pts[k], b = pts[k + 1], s = (u - a[0]) / Math.max(1e-6, b[0] - a[0]);
      s = Math.max(0, Math.min(1, s)); s = (1 - Math.cos(Math.PI * s)) / 2;
      c[i] = a[1] * Math.pow(b[1] / a[1], s) * mult;
    }
    return c;
  };

  /* ---------- filtres, saturation ---------- */
  A.filtre = function(t, src, f){
    var b = ctx.createBiquadFilter();
    b.type = f.type || 'lowpass';
    b.frequency.setValueAtTime(f.f, t);
    if(f.pts){ f.pts.forEach(function(p){ b.frequency.exponentialRampToValueAtTime(p[1], t + p[0]); }); }
    else if(f.f2) b.frequency.exponentialRampToValueAtTime(f.f2, t + (f.t2 || .1));
    if(f.q != null) b.Q.value = f.q;
    if(f.gain != null) b.gain.value = f.gain;
    src.connect(b);
    return b;
  };
  A.chaine = function(t, src, liste){ var n = src; (liste || []).forEach(function(f){ n = A.filtre(t, n, f); }); return n; };
  var courbesSat = {};
  A.sature = function(drive){
    var k = Math.round(drive * 10) / 10;
    if(!courbesSat[k]){
      var n = 2048, c = new Float32Array(n), norm = Math.tanh(k);
      for(var i = 0; i < n; i++){ var x = i / (n - 1) * 2 - 1; c[i] = Math.tanh(k * x) / norm; }
      courbesSat[k] = c;
    }
    var w = ctx.createWaveShaper(); w.curve = courbesSat[k]; w.oversample = 'none';
    return w;
  };
  function filtresRaccourcis(o){
    var l = o.filtres ? o.filtres.slice() : [];
    if(o.hp) l.push({type:'highpass', f:o.hp, q:o.hpq == null ? .7 : o.hpq});
    if(o.lp) l.push({type:'lowpass', f:o.lp, f2:o.lp2, t2:o.lpt, q:o.lq == null ? .7 : o.lq});
    if(o.bp) l.push({type:'bandpass', f:o.bp, f2:o.bp2, t2:o.bpt, q:o.bq == null ? 1 : o.bq});
    return l;
  }

  /* ---------- un oscillateur ----------
     o.f (o.f2, o.gl : glissando) ou o.courbe (Float32Array de hauteurs) ; o.type ou o.vague ;
     o.vib [vitesse, ampleur en Hz] ; o.gigue (tremblement de hauteur en Hz) ; o.trem [vitesse, profondeur 0..1] ;
     enveloppe : o.env, ou o.a / o.tenue / o.d ; o.g : le volume ; o.sat : saturation ; filtres : o.lp, o.hp, o.bp, o.filtres */
  A.ton = function(t, o, dest){
    var x = ctx.createOscillator(), amp = g(0), env = enveloppeDe(o);
    var fin = t + env[env.length - 1][0], dur = fin - t;
    if(o.vague) x.setPeriodicWave(o.vague); else x.type = o.type || 'sine';
    if(o.courbe) x.frequency.setValueCurveAtTime(o.courbe, t, o.cd || dur);
    /* (15 novembre : un son fabriqué à l'avance l'est à 32 000 échantillons par seconde — une note au-dessus de la moitié n'y existe pas) */
    else { x.frequency.setValueAtTime(Math.min(o.f, ctx.sampleRate / 2 - 60), t); if(o.pts) o.pts.forEach(function(p){ x.frequency.exponentialRampToValueAtTime(p[1], t + p[0]); }); if(o.f2) x.frequency.exponentialRampToValueAtTime(o.f2, t + (o.gl || dur)); }
    if(o.det) x.detune.value = o.det;
    if(o.vib){
      var v = ctx.createOscillator(), vg = g(0); v.frequency.value = o.vib[0];
      vg.gain.setValueAtTime(o.vibRetard ? 0 : o.vib[1], t); if(o.vibRetard) vg.gain.linearRampToValueAtTime(o.vib[1], t + o.vibRetard);
      v.connect(vg); vg.connect(x.frequency); v.start(t); v.stop(fin + .05);
    }
    if(o.gigue){ var j = ctx.createBufferSource(); j.buffer = A.lent; j.loop = true; var jg = g(o.gigue); j.connect(jg); jg.connect(x.frequency); j.start(t, hasard(0, 3)); j.stop(fin + .05); }
    A.env(amp.gain, t, env, o.g == null ? .3 : o.g);
    var n = x;
    if(o.sat){ var pre = g(1); n.connect(pre); var w = A.sature(o.sat); pre.connect(w); n = w; }
    n = A.chaine(t, n, filtresRaccourcis(o));
    if(o.trem){
      var tr = g(1 - o.trem[1] / 2), lfo = ctx.createOscillator(), lg = g(o.trem[1] / 2);
      lfo.frequency.value = o.trem[0]; lfo.connect(lg); lg.connect(tr.gain); lfo.start(t); lfo.stop(fin + .05);
      n.connect(tr); n = tr;
    }
    n.connect(amp); amp.connect(dest);
    x.start(t); x.stop(fin + .05); nettoie(x, amp);
    return {osc:x, gain:amp, fin:fin};
  };

  /* ---------- un bruit filtré ----------
     o.coul : 'blanc' (défaut), 'rose', 'brun' ; o.vit : vitesse de lecture (plus lent = plus sourd) ;
     filtres : o.bp / o.lp / o.hp (+ o.bp2, o.bpt : balayage), ou o.filtres ; enveloppe comme A.ton ; o.trem ; o.rugueux (0..1) */
  A.bruit = function(t, o, dest){
    var s = ctx.createBufferSource(), amp = g(0), env = enveloppeDe(o);
    var fin = t + env[env.length - 1][0];
    s.buffer = A[o.coul || 'blanc']; s.loop = true;
    if(o.vit) s.playbackRate.value = o.vit;
    A.env(amp.gain, t, env, o.g == null ? .3 : o.g);
    var n0 = s;
    if(o.sat){ var w0 = A.sature(o.sat), pg0 = g(o.pre || 1); s.connect(pg0); pg0.connect(w0); n0 = w0; }
    var n = A.chaine(t, n0, filtresRaccourcis(o));
    if(o.trem){
      var tr = g(1 - o.trem[1] / 2), lfo = ctx.createOscillator(), lg = g(o.trem[1] / 2);
      lfo.frequency.value = o.trem[0]; lfo.connect(lg); lg.connect(tr.gain); lfo.start(t); lfo.stop(fin + .05);
      n.connect(tr); n = tr;
    }
    if(o.rugueux){                                            /* un grain qui gratte : le volume tremble vite et au hasard */
      var rg = g(1 - o.rugueux * .5), j = ctx.createBufferSource(); j.buffer = A.lent; j.loop = true; j.playbackRate.value = o.rugVit || 3;
      var jg = g(o.rugueux * .9); j.connect(jg); jg.connect(rg.gain); j.start(t, hasard(0, 3)); j.stop(fin + .05);
      n.connect(rg); n = rg;
    }
    n.connect(amp); amp.connect(dest);
    s.start(t, hasard(0, s.buffer.duration * .9)); s.stop(fin + .05); nettoie(s, amp);
    return {src:s, gain:amp, fin:fin};
  };

  /* ---------- une corde pincée (Karplus-Strong, calculée en JavaScript, juste et sans limite de hauteur) ----------
     o.t60 : temps pour s'éteindre ; o.eclat (0..1) : brillance du pincement ; o.pos (0..0.5) : où l'on pince */
  var cachePince = {};
  A.pince = function(f, o){
    o = o || {};
    var t60 = o.t60 || 1.5, duree = Math.min(o.duree || t60 * 1.1, 6), eclat = o.eclat == null ? .6 : o.eclat, pos = o.pos == null ? .18 : o.pos;
    var cle = [Math.round(f * 10), t60, duree, eclat, pos, o.var || 0].join('|');
    if(cachePince[cle]) return cachePince[cle];
    var n = Math.floor(sr * duree), b = ctx.createBuffer(1, n, sr), d = b.getChannelData(0);
    var L = sr / f, N = Math.max(2, Math.floor(L - .5 - .1)), frac = L - N - .5, C = (1 - frac) / (1 + frac);
    var ring = new Float32Array(N), lp = 0, i;
    for(i = 0; i < N; i++){ lp += (Math.random() * 2 - 1 - lp) * eclat; ring[i] = lp; }
    var dp = Math.max(1, Math.floor(N * pos)), copie = ring.slice();
    for(i = 0; i < N; i++) ring[i] = copie[i] - copie[(i - dp + N) % N];       /* le point de pincement */
    var perte = Math.pow(10, -3 / (t60 * f)), p = 0, prev = 0, apx = 0, apy = 0, mx = 0;
    for(i = 0; i < n; i++){
      var x = ring[p]; d[i] = x;
      var moy = perte * .5 * (x + prev); prev = x;
      var ap = C * moy + apx - C * apy; apx = moy; apy = ap;
      ring[p] = ap; p++; if(p >= N) p = 0;
      var ax = x < 0 ? -x : x; if(ax > mx) mx = ax;
    }
    var k = .9 / (mx || 1), fondu = Math.floor(sr * .02);
    for(i = 0; i < n; i++) d[i] *= k * (i > n - fondu ? (n - i) / fondu : 1);
    cachePince[cle] = b;
    return b;
  };
  /* jouer un tampon (corde, craquement...) avec volume, vitesse, filtres et enveloppe */
  A.joue = function(t, buf, o, dest){
    o = o || {};
    var s = ctx.createBufferSource(), amp = g(0);
    s.buffer = buf; if(o.vit) s.playbackRate.value = o.vit;
    var dur = o.d || buf.duration / (o.vit || 1);
    if(o.vit2){ s.playbackRate.setValueAtTime(o.vit || 1, t); s.playbackRate.linearRampToValueAtTime(o.vit2, t + dur); }
    A.env(amp.gain, t, o.env || [[0, 1], [Math.max(.01, dur - .03), 1], [dur, 0]], o.g == null ? .5 : o.g);
    var n = s;
    if(o.sat){ var w = A.sature(o.sat); n.connect(w); n = w; }
    n = A.chaine(t, n, filtresRaccourcis(o));
    if(o.trem){
      var tr = g(1 - o.trem[1] / 2), lfo = ctx.createOscillator(), lg = g(o.trem[1] / 2);
      lfo.frequency.value = o.trem[0]; lfo.connect(lg); lg.connect(tr.gain); lfo.start(t); lfo.stop(t + dur + .05);
      n.connect(tr); n = tr;
    }
    n.connect(amp); amp.connect(dest);
    s.start(t); s.stop(t + dur + .02); nettoie(s, amp);
    return {src:s, gain:amp, fin:t + dur};
  };

  /* ---------- des résonances (métal, bois) : des sinus qui s'éteignent chacun à leur vitesse ----------
     liste : [[rapport, volume, t60, (désaccord en Hz)], ...] */
  A.modes = function(t, f, liste, o, dest){
    o = o || {};
    liste.forEach(function(m){
      var fr = f * m[0];
      if(fr > sr * .45) return;
      var att = o.a || .0015;
      A.ton(t, {f:fr, f2:o.chute ? fr * o.chute : null, gl:m[2], env:[[0, 0], [att, 1], [m[2], .001]], g:(o.g || .3) * m[1]}, dest);
      if(m[3]) A.ton(t, {f:fr + m[3], env:[[0, 0], [att, 1], [m[2] * .9, .001]], g:(o.g || .3) * m[1] * .6}, dest);
    });
  };

  /* ---------- un choc sourd (un corps qui tombe, un coup) : audible même sur un petit haut-parleur grâce à la saturation ---------- */
  A.choc = function(t, o, dest){
    o = o || {};
    var d = o.d || .14;
    A.ton(t, {f:o.f || 170, f2:o.f2 || 52, gl:d * .8, env:[[0, 0], [.004, 1], [d * .35, .5], [d, 0]], g:o.g == null ? .5 : o.g, sat:o.sat == null ? 2.5 : o.sat, lp:o.lp || 1200}, dest);
    if(o.bruit !== 0) A.bruit(t, {coul:'rose', lp:o.blp || 900, lq:.9, env:[[0, 0], [.002, 1], [d * .5, 0]], g:(o.g == null ? .5 : o.g) * (o.bruit == null ? .6 : o.bruit)}, dest);
    if(o.corps !== 0) A.bruit(t, {coul:'rose', bp:o.corpsF || 480, bq:1.3, env:[[0, 0], [.002, 1], [d * .45, 0]], g:(o.g == null ? .5 : o.g) * (o.corps == null ? 1.6 : o.corps)}, dest);
  };

  /* ---------- un cri d'animal (le rat) ----------
     Une voix aiguë qui glisse vite (o.pts : [fraction, hauteur relative]), avec un gosier qui tremble (o.grain),
     du souffle (o.souffle), un trille rapide (o.trille [vitesse, ampleur]) et, pour la douleur ou la rage, une voix éraillée (o.rauque). */
  var vagueCri = (function(){
    var im = new Float32Array([0, 1, .45, .22, .11, .055, .028, .014]);
    return ctx.createPeriodicWave(new Float32Array(im.length), im);
  })();
  A.FORMES = {
    iik:      [[0, .68], [.1, 1.18], [.3, 1.08], [.55, 1.0], [1, .7]],
    aie:      [[0, .78], [.08, 1.22], [.25, 1.15], [.45, 1.18], [.75, .9], [1, .62]],
    plainte:  [[0, .95], [.15, 1.06], [.4, .96], [.7, .82], [1, .58]],
    question: [[0, .72], [.5, .8], [.85, 1.12], [1, 1.16]],
    cri:      [[0, .66], [.06, 1.24], [.2, 1.12], [.38, 1.26], [.6, 1.1], [.82, .98], [1, .7]],
    peur:     [[0, .88], [.15, 1.34], [.45, 1.18], [.7, 1.25], [1, .88]],
    effort:   [[0, .84], [.25, 1.0], [.7, 1.08], [1, .78]],
    toux:     [[0, 1], [.3, .8], [1, .6]]
  };
  A.cri = function(t, o, dest){
    var V = A.voix || {};
    var d = (o.d || .15) * (V.long || 1), f0 = (o.f || 2300) * (o.h || 1) * (V.h || 1), pts = typeof o.forme === 'string' ? A.FORMES[o.forme] : (o.forme || A.FORMES.iik);
    pts = pts.map(function(p, i){ return [p[0], p[1] * (i && !o.fixe ? hasard(.95, 1.05) : 1)]; });   /* jamais deux fois tout à fait le même */
    var c = A.courbe(pts, d, f0), fm = f0 * .95, grain = Math.min(1, (o.grain == null ? .5 : o.grain) + (V.grain || 0)), rauque = Math.min(1, (o.rauque || 0) + (V.rauque || 0)), gv = o.g == null ? .3 : o.g;
    var a = o.a || .012, fin = t + d;
    var env = o.env || [[0, 0], [a, 1], [d * .55, .78], [d, 0]];
    var x = ctx.createOscillator(); x.setPeriodicWave(vagueCri);
    x.frequency.setValueCurveAtTime(c, t, d);
    var j = ctx.createBufferSource(); j.buffer = A.lent; j.loop = true; j.playbackRate.value = o.gVit || 1.4;
    var jg = g(fm * .07 * grain); j.connect(jg); jg.connect(x.frequency);
    if(o.trille){ var lt = ctx.createOscillator(), ltg = g(fm * o.trille[1]); lt.frequency.value = o.trille[0]; lt.connect(ltg); ltg.connect(x.frequency); lt.start(t); lt.stop(fin + .05); }
    var amp = g(0), shim = g(1 - grain * .4), sg = g(grain * .55);
    j.connect(sg); sg.connect(shim.gain);
    var n = x;
    if(rauque){
      var sub = ctx.createOscillator(); sub.type = 'sawtooth';
      sub.frequency.setValueCurveAtTime(A.courbe(pts, d, f0 * .5), t, d);
      var subg = g(rauque * .45); sub.connect(subg);
      var m = g(1); x.connect(m); subg.connect(m);
      var pre = g(1 + rauque * 2.5); m.connect(pre);
      var w = A.sature(1 + rauque * 3.5); pre.connect(w); n = w;
      sub.start(t); sub.stop(fin + .05);
    }
    n = A.chaine(t, n, [{type:'highpass', f:o.hp || 800, q:.7}, {type:'peaking', f:f0 * 1.05, q:1.2, gain:4}, {type:'lowpass', f:o.lp || 9500, q:.5}]);
    n.connect(shim); shim.connect(amp); amp.connect(dest);
    A.env(amp.gain, t, env, gv * (rauque ? 1 / (1 + rauque * .9) : 1));
    j.start(t, hasard(0, 3)); j.stop(fin + .05);
    x.start(t); x.stop(fin + .05); nettoie(x, amp);
    /* le souffle du petit gosier, et l'attaque */
    var sf = o.souffle == null ? .18 : o.souffle;
    if(sf > 0){
      A.bruit(t, {bp:fm * 1.05, bq:2.2, env:env, g:gv * sf * 1.6}, dest);
      A.bruit(t, {hp:3500, env:[[0, 0], [.002, 1], [.018, 0]], g:gv * sf * .9}, dest);
    }
    if(rauque) A.bruit(t, {bp:fm * .9, bq:3, env:env, g:gv * rauque * .5, rugueux:.9, rugVit:6}, dest);
    return fin;
  };

  /* ---------- des tampons calculés : craquement de bois, crépitement, griffes ---------- */
  /* un grincement : des petits accrocs de plus en plus serrés (le bois qui frotte et qui accroche) */
  A.grincement = function(duree, o){
    o = o || {};
    var n = Math.floor(sr * duree), b = ctx.createBuffer(1, n, sr), d = b.getChannelData(0);
    var t = 0, i0 = o.i0 || .03, i1 = o.i1 || .009, irr = o.irr == null ? .35 : o.irr;
    while(t < duree - .005){
      var u = t / duree, iv = i0 * Math.pow(i1 / i0, u);
      var amp = (o.forme ? o.forme(u) : Math.sin(Math.PI * Math.min(1, u * 1.2)) * .6 + .4) * hasard(.55, 1);
      var p = Math.floor(t * sr);
      for(var k = 0; k < 90 && p + k < n; k++) d[p + k] += amp * (Math.random() * 2 - 1) * Math.exp(-k / 9) * (k < 3 ? 2 : 1);
      t += iv * (1 + hasard(-irr, irr));
    }
    return b;
  };
  /* un crépitement : des petits « pops » au hasard, plus nombreux au début (densite : par seconde) */
  A.crepitement = function(duree, densite, o){
    o = o || {};
    var n = Math.floor(sr * duree), b = ctx.createBuffer(1, n, sr), d = b.getChannelData(0), t = 0;
    while(t < duree){
      var u = t / duree, dens = densite * (o.forme ? o.forme(u) : 1 - u * .6);
      t += -Math.log(1 - Math.random()) / Math.max(.5, dens);
      var p = Math.floor(t * sr), gros = Math.random() < .12, amp = (gros ? hasard(.7, 1) : hasard(.08, .4)) * (o.forme ? o.forme(u) : 1 - u * .5), len = gros ? hasard(60, 220) : hasard(10, 60);
      for(var k = 0; k < len * 3 && p + k < n; k++) d[p + k] += amp * (Math.random() * 2 - 1) * Math.exp(-k / len);
    }
    return b;
  };
  /* de l'eau qui coule : des centaines de petites bulles qui « plic » en montant (modèle de bulle de van den Doel) */
  A.eau = function(duree, densite, o){
    o = o || {};
    var n = Math.floor(sr * duree), b = ctx.createBuffer(1, n, sr), d = b.getChannelData(0);
    var nb = Math.floor(duree * densite), fmin = o.fmin || 450, fmax = o.fmax || 2600;
    for(var k = 0; k < nb; k++){
      var f0 = fmin * Math.pow(fmax / fmin, Math.pow(Math.random(), .7));
      var dec = .13 * f0 + .0072 * Math.pow(f0, 1.5), amp = hasard(.2, 1) * Math.pow(fmin / f0, .5);
      var p0 = Math.floor(Math.random() * n), len = Math.min(Math.floor(sr * 5 / dec), 4000), ph = 0;
      for(var i = 0; i < len; i++){
        var tt = i / sr, f = f0 * (1 + .1 * dec * tt);
        ph += 2 * Math.PI * f / sr;
        d[(p0 + i) % n] += amp * Math.exp(-dec * tt) * Math.sin(ph) * Math.min(1, i / 8);
      }
    }
    var mx = 0, i2; for(i2 = 0; i2 < n; i2++){ var ax = Math.abs(d[i2]); if(ax > mx) mx = ax; }
    for(i2 = 0; i2 < n; i2++) d[i2] *= .9 / (mx || 1);
    return b;
  };
  /* des griffes qui trottinent vite sur la pierre */
  A.griffes = function(duree, vitesse){
    var n = Math.floor(sr * duree), b = ctx.createBuffer(1, n, sr), d = b.getChannelData(0), t = 0, k2 = 0;
    while(t < duree){
      var p = Math.floor(t * sr), amp = hasard(.3, 1) * (k2 % 4 === 0 ? 1 : .6);
      for(var k = 0; k < 120 && p + k < n; k++) d[p + k] += amp * (Math.random() * 2 - 1) * Math.exp(-k / 14);
      t += (1 / (vitesse || 22)) * hasard(.55, 1.35); k2++;
    }
    return b;
  };

  /* ---------- un écho (retard qui revient en s'assourdissant), gauche et droite décalés ---------- */
  A.echo = function(dest, o){
    o = o || {};
    var e = g(1), dl = ctx.createDelay(3), dr = ctx.createDelay(3), fb = g(o.retour == null ? .38 : o.retour), lp = ctx.createBiquadFilter();
    dl.delayTime.value = o.temps || .36; dr.delayTime.value = (o.temps || .36) * (o.decal || 1.5);
    lp.type = 'lowpass'; lp.frequency.value = o.lp || 2600;
    e.connect(dl); dl.connect(lp); lp.connect(fb); fb.connect(dl);
    lp.connect(dr);
    var s = o.sortie == null ? .7 : o.sortie;
    if(ctx.createStereoPanner){
      var pl = ctx.createStereoPanner(), pr = ctx.createStereoPanner(); pl.pan.value = -.6; pr.pan.value = .6;
      var gl = g(s), gr = g(s * .8); lp.connect(gl); gl.connect(pl); pl.connect(dest); dr.connect(gr); gr.connect(pr); pr.connect(dest);
    } else { var gs = g(s); lp.connect(gs); gs.connect(dest); }
    e.couper = function(){ try{ fb.gain.value = 0; e.disconnect(); }catch(x){} };
    return e;
  };

  /* ---------- des instruments (musiques, fanfares) ---------- */
  /* une cloche douce (modulation de fréquence) : o.rapport 3.5 = cloche, 2.76 = métal, 4 = boîte à musique */
  A.cloche = function(t, f, o, dest){
    o = o || {};
    var d = o.d || 2.5, r = o.rapport || 3.5, idx = o.indice == null ? 1.4 : o.indice, gg = o.g == null ? .1 : o.g;
    var car = ctx.createOscillator(), mod = ctx.createOscillator(), mg = g(0), amp = g(0);
    car.frequency.value = f; mod.frequency.value = f * r;
    mg.gain.setValueAtTime(f * idx, t); mg.gain.exponentialRampToValueAtTime(f * idx * .04 + .01, t + d * .5);
    mod.connect(mg); mg.connect(car.frequency);
    A.env(amp.gain, t, [[0, 0], [o.a || .003, 1], [d * .22, .42], [d, 0]], gg);
    car.connect(amp); amp.connect(dest);
    car.start(t); mod.start(t); car.stop(t + d + .05); mod.stop(t + d + .05); nettoie(car, amp);
  };
  /* une harpe (corde pincée) */
  A.harpe = function(t, f, o, dest){
    o = o || {};
    var b = A.pince(f, {t60:o.t60 || 2.2, eclat:o.eclat == null ? .45 : o.eclat, pos:o.pos == null ? .2 : o.pos});
    return A.joue(t, b, {g:o.g == null ? .3 : o.g, lp:o.lp || 4500}, dest);
  };
  /* une goutte qui tombe dans l'eau : une petite note qui monte très vite */
  A.goutte = function(t, o, dest){
    o = o || {};
    var f = o.f || hasard(900, 1800);
    A.ton(t, {f:f, f2:f * (o.monte || 2.3), gl:o.gl || .022, env:[[0, 0], [.0015, 1], [.05, .3], [.11, 0]], g:o.g == null ? .08 : o.g}, dest);
  };
  /* un tambour grave et lointain */
  A.tambour = function(t, o, dest){
    o = o || {};
    var d = o.d || .6, gg = o.g == null ? .5 : o.g, f = o.f || 95;
    A.ton(t, {f:f, f2:f * .5, gl:d * .6, env:[[0, 0], [.004, 1], [d * .3, .4], [d, 0]], g:gg, sat:2, lp:700}, dest);
    A.bruit(t, {coul:'rose', lp:500, env:A.perc(.002, .12), g:gg * .5}, dest);
  };
  /* une corde frottée (violoncelle, alto) : deux dents de scie, la caisse, et le crin sur la corde */
  A.archet = function(t, f, d, o, dest){
    o = o || {};
    var a = o.a || .25, gg = o.g == null ? .06 : o.g, r = o.r || .3;
    var caisse = g(1), sortie = A.chaine(t, caisse, [{type:'peaking', f:290, q:1.6, gain:5}, {type:'peaking', f:1100, q:1.5, gain:3}, {type:'lowpass', f:o.lp || 2400, q:.6}]);
    sortie.connect(dest); A.plusTard(t - ctx.currentTime + d + .6, function(){ try{ sortie.disconnect(); }catch(e){} });
    [-5, 5].forEach(function(det){ A.ton(t, {type:'sawtooth', f:f, det:det, env:[[0, 0], [a, 1], [Math.max(a + .01, d - r), .85], [d, 0]], g:gg, vib:[5.2, f * .008], vibRetard:a + .2}, caisse); });
    A.bruit(t, {bp:Math.min(f * 3, 8000), bq:4, env:[[0, 0], [a, 1], [Math.max(a + .01, d - r), .7], [d, 0]], g:gg * 2}, caisse);
  };
  /* des voix lointaines sans paroles (des « ou », des « o », des « a ») : dents de scie et formants */
  A.FORMANTS = {ou:[[320, 1, 9], [800, .35, 10], [2500, .08, 12]], o:[[450, 1, 9], [800, .5, 10], [2830, .1, 12]], a:[[730, 1, 8], [1090, .5, 9], [2440, .15, 12]]};
  A.choeur = function(t, freqs, d, o, dest){
    o = o || {};
    var src = g(1), sortie = g(1), F = A.FORMANTS[o.voyelle || 'ou'];
    F.forEach(function(fm){
      var b = ctx.createBiquadFilter(); b.type = 'bandpass'; b.frequency.value = fm[0]; b.Q.value = fm[2];
      var gk = g(fm[1] * 3); src.connect(b); b.connect(gk); gk.connect(sortie);
    });
    sortie.connect(dest); A.plusTard(t - ctx.currentTime + d + .6, function(){ try{ sortie.disconnect(); }catch(e){} });
    var a = o.a || 2.5, r = o.r || 3;
    freqs.forEach(function(f){
      [-7, 6].forEach(function(det){
        A.ton(t, {type:'sawtooth', f:f, det:det + hasard(-3, 3), env:[[0, 0], [a, 1], [Math.max(a + .01, d - r), .9], [d, 0]], g:o.g == null ? .05 : o.g, vib:[hasard(4.5, 5.5), f * .006], vibRetard:1}, src);
      });
    });
  };
  /* une nappe douce (des cordes très lointaines) : le filtre s'ouvre puis se referme */
  A.nappe = function(t, freqs, d, o, dest){
    o = o || {};
    var lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.Q.value = .6;
    lp.frequency.setValueAtTime(o.lp1 || 350, t); lp.frequency.linearRampToValueAtTime(o.lp || 1000, t + d * .45); lp.frequency.linearRampToValueAtTime(o.lp1 || 350, t + d);
    lp.connect(dest); A.plusTard(t - ctx.currentTime + d + .6, function(){ try{ lp.disconnect(); }catch(e){} });
    var a = o.a || 3, r = o.r || 3, gg = o.g == null ? .04 : o.g;
    freqs.forEach(function(f){
      A.ton(t, {type:o.type || 'sawtooth', f:f, det:-6, env:[[0, 0], [a, 1], [d - r, .9], [d, 0]], g:gg}, lp);
      A.ton(t, {type:'triangle', f:f, det:7, env:[[0, 0], [a, 1], [d - r, .9], [d, 0]], g:gg * 1.2}, lp);
    });
  };
  /* un pas de botte sur la pierre */
  A.pas = function(t, o, dest){
    o = o || {};
    var gg = o.g == null ? 1 : o.g;
    A.choc(t, {f:o.f || 115, f2:50, d:.075, g:.35 * gg, sat:2, bruit:.4}, dest);
    A.bruit(t, {bp:o.bp || 1800, bq:.9, env:A.perc(.001, .045), g:.22 * gg}, dest);
    A.bruit(t + .01, {hp:4500, env:A.perc(.001, .02), g:.05 * gg}, dest);
  };

  return A;
}

G.Moteur = Moteur; G.Moteur.oublier = oublier;
G.Moteur.hasard = hasard; G.Moteur.choix = choix; G.Moteur.midi = midi;
})(window);

{
/* ===== base ===== */
/* ======================= les mesures ======================= */
const $=id=>document.getElementById(id);
const TAU=Math.PI*2;
const clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,rnd=(a,b)=>a+Math.random()*(b-a);
const ang=a=>{a=(a+Math.PI)%TAU;if(a<0)a+=TAU;return a-Math.PI;};
const hyp=Math.hypot;
function graine(s){s=(s%2147483646)+1;return()=>(s=(s*16807)%2147483647)/2147483647;}
/* La salle vue de haut, en biais : 1 pas = T points de large ; la profondeur est tassée (K) ; les hauteurs restent entières (ZH),
   parce que les personnages sont dessinés debout. */
const T=46,K=0.66,ZH=46,RW=37.8,RD=22.6,Y0=0.25,OX=64,OY=262;
const SW=OX*2+RW*T,SH=Math.round(OY+RD*T*K+44);
const px=x=>OX+x*T,py=(y,z)=>OY+y*T*K-(z||0)*ZH;
let tReel=0;

/* ===== son ===== */
/* ======================= le son et la musique (version 10, 26 novembre) =======================
   Romain, 26 novembre, 10 h 55 : « je veux pas que ça soit des gros sons » ; pas de cor pour les renforts : « le son sur le jeu de
   l'alchimiste, à chaque fois qu'il grogne et qu'il est pas content » ; des sons « qui font un peu peur », « à moitié humain, à moitié
   machine », « un peu sourds, un peu métalliques », « pas trop aigus », « un petit peu de résonance, on est dans une grande pièce » ;
   « plus on s'approche d'eux, plus il y a du volume » ; « pas des bruits en permanence », « pas un gros brouillard de bruit » ;
   « chacun a son bruit » ; et les sons qui comptent : « quand ils nous ont repérés », « quand ils sont en enrage », « un son pour
   chaque zone rouge », « à chaque fois qu'ils nous cherchent ». La musique : « une ambiance », « beaucoup de basses », « qui évolue
   un petit peu », « plus énergique » quand le colosse arrive.

   Tout est fabriqué par le moteur de l'Atelier des sons du jeu (jeu/donjon/essai/sons/moteur.js : window.Moteur), sans aucun fichier.
   La voix des golems est celle de Grosbec dans le combat de l'Alchimiste (grave, éraillée, étouffée), à la hauteur de chacun.
   - son(nom)            : au milieu, plein volume (les gestes du Pisteur) ;
   - son(nom, golem)     : là où est ce golem, avec sa voix ; son(nom, x, y) : à cet endroit de la salle ;
   - dans majGolems, sonSrc est le golem dont c'est le tour : son(nom) part de lui tout seul.
   Le volume d'un son baisse avec la distance au Pisteur (rayon selon la sorte de son), il part à gauche ou à droite, et il résonne.
   tests/sons.py fabrique chaque son hors ligne et mesure sa force et sa hauteur. */
let sonOn=true,sonSrc=null;
/* (tout le reste est enfermé : ses petits noms — S, A, vx… — ne gênent pas ceux du jeu) */
const SON=(()=>{
let AC=null,A=null,PR=null;
const VOL=0.8;
function initSon(){
  if(AC){if(AC.state==='suspended')AC.resume();return;}
  if(!window.Moteur)return;
  try{
    AC=new (window.AudioContext||window.webkitAudioContext)();
    A=window.Moteur(AC,{volume:sonOn?VOL:0});PR=prise(A,0,null,EQ_SONS);
  }catch(e){AC=null;A=null;}
}
/* Tout passe par là. Mesuré (tests/sons.py) : sans ça, neuf dixièmes de l'énergie des sons étaient sous 150 Hz, ce qu'un téléphone
   ne rend pas (on n'aurait presque rien entendu) et qui écrase le reste dans un casque. Donc : moins de très grave, un peu plus de
   corps (autour de 650 Hz), et rien d'aigu (coupé au-dessus de 3 600 Hz : « pas des bruits trop aigus »). */
function prise(E,t,vers,o){
  const B=E.prise(t,1,vers),c=E.ctx,Q={t:t,base:B};
  for(const k of ['sec','cave','grotte']){
    const hp=c.createBiquadFilter(),sh=c.createBiquadFilter(),pk=c.createBiquadFilter(),lp=c.createBiquadFilter();
    hp.type='highpass';hp.frequency.value=o.hp;hp.Q.value=0.7;sh.type='lowshelf';sh.frequency.value=o.shf;sh.gain.value=o.sh;
    pk.type='peaking';pk.frequency.value=o.pkf;pk.Q.value=0.6;pk.gain.value=o.pk;lp.type='lowpass';lp.frequency.value=o.lp;lp.Q.value=0.5;
    hp.connect(sh);sh.connect(pk);pk.connect(lp);lp.connect(B[k]);Q[k]=hp;(Q.lps||(Q.lps=[])).push(lp);
  }
  return Q;
}
/* (version 11 : coupé plus haut, à 5 000 Hz, pour que la dague du donjon reste claire ; dans l'ombre, tout passe sous 1 300 Hz : assourdi) */
const EQ_SONS={hp:60,shf:180,sh:-10,pkf:650,pk:4,lp:5000},LP_OMBRE=1300,EQ_MUS={hp:42,shf:110,sh:-5,pkf:420,pk:3,lp:4000};
function couperSon(){if(A)A.volume.gain.setTargetAtTime(sonOn?VOL:0,AC.currentTime,0.05);}

/* ---------- les briques ---------- */
const m2f=m=>440*Math.pow(2,(m-69)/12);
/* la voix : grave, éraillée, étouffée (celle de Grosbec dans son casque, sons-combat.js de l'Alchimiste) */
function vx(t,o,d){
  return A.cri(t,{f:o.f||125,forme:o.forme||'effort',d:o.d||0.45,rauque:o.r==null?0.6:o.r,grain:o.gr==null?0.7:o.gr,gVit:o.gv,hp:o.hp||90,lp:o.lp||950,souffle:o.s==null?0.25:o.s,g:o.g||0.3,a:o.a||0.03,trille:o.tr},d);
}
const br=(t,o,d)=>A.bruit(t,o,d),tn=(t,o,d)=>A.ton(t,o,d);
/* du métal sourd : une cloche grave, désaccordée */
const metal=(t,f,dur,g,d,idx)=>A.cloche(t,f,{d:dur,rapport:2.76,indice:idx==null?1.5:idx,g:g},d);
/* un choc sourd */
const coup=(t,f,dur,g,d,o)=>A.choc(t,Object.assign({f:f*1.7,f2:f*0.75,d:dur,g:g*0.8,corps:2.2,corpsF:520,blp:1300},o||{}),d);
/* la part de machine : un grondement qui tremble vite, comme un moteur */
const moteur=(t,f,dur,g,d,vit,lp)=>tn(t,{type:'sawtooth',f:f,env:[[0,0],[Math.min(0.05,dur*0.2),1],[dur*0.7,0.8],[dur,0]],g:g,trem:[vit||26,0.9],lp:lp||480},d);
/* des tampons calculés (grincements, cliquetis), gardés une fois par moteur */
function tampon(nom,fn){const c=A._tp||(A._tp={});return c[nom]||(c[nom]=fn());}
const grince=(t,nom,dur,o,jo,d)=>A.joue(t,tampon(nom,()=>A.grincement(dur,o)),jo,d);
const cliquetis=(t,nom,dur,vit,jo,d)=>A.joue(t,tampon(nom,()=>A.griffes(dur,vit)),jo,d);
/* la hauteur de la voix de chaque golem */
const VOIX={chien:165,javelot:150,dalle:105,faucheur:118,mortier:88,belier:96,cuirasse:84,colosse:60,repare:190};
const vde=o=>(o&&VOIX[o.type])||125,kv=o=>clamp(Math.pow(125/vde(o),0.75),0.75,1.8);

/* ---- les morceaux du donjon (jeu/donjon/essai/sons/bruitages.js : la dague, la lame dans la chair, les gros coups), recopiés tels quels ---- */
const O={
  clic:(t,f,g,d)=>br(t,{bp:f,bq:1.4,env:[[0,0],[0.0006,1],[0.008,0]],g:g},d),
  swish:(t,dd,o,d)=>{const env=[[0,0],[dd*0.62,1],[dd,0]];br(t,{filtres:[{type:'bandpass',f:o.f1||700,pts:[[dd*0.62,o.f2||3400],[dd,o.f3||1500]],q:o.q||2.5}],env:env,g:o.g||1.1},d);br(t,{hp:5000,env:env,g:(o.g||1.1)*0.12},d);},
  chantLame:(t,o,d)=>A.modes(t,o.f||2900,[[1,1,0.7,2],[1.47,0.6,0.55,3],[2.09,0.45,0.45],[2.56,0.3,0.35],[3.21,0.2,0.25]],{g:o.g||0.06,a:0.02},d),
  tchac:(t,o,d)=>{const g=o.g||1;br(t,{bp:1100,bq:1,env:A.perc(0.001,0.03),g:0.8*g},d);A.choc(t,{f:170,f2:70,d:0.11,g:0.5*g},d);
    br(t+0.01,{filtres:[{type:'lowpass',f:2000,pts:[[0.07,400]],q:5}],env:A.perc(0.003,0.07),g:0.5*g*(o.mouille==null?1:o.mouille)},d);},
  chuteGrave:(t,dd,g,d)=>{tn(t,{f:120,f2:26,gl:dd,env:[[0,0],[0.006,1],[dd*0.4,0.55],[dd,0]],g:0.85*g,sat:4,lp:900},d);tn(t,{type:'triangle',f:60,f2:24,gl:dd,env:[[0,0],[0.006,1],[dd*0.5,0.5],[dd,0]],g:0.5*g},d);},
  craque:(t,dd,g,d)=>A.joue(t,A.crepitement(dd,220,{forme:u=>Math.pow(1-u,1.6)}),{g:1.2*g,sat:6,filtres:[{type:'highpass',f:350},{type:'lowpass',f:5000}],env:[[0,1],[dd*0.8,1],[dd,0]]},d)
};
/* la lame dans le métal : un coup qui ENTRE (pas un « ting » qui rebondit) — un choc mat, une plaque qui vibre à peine, étouffée tout de suite */
const plaque=(t,f,g,d)=>{A.choc(t,{f:f*0.5,f2:f*0.2,d:0.09,g:0.5*g,sat:2.5},d);A.modes(t,f,[[1,1,0.09,4],[1.62,0.6,0.07,5],[2.31,0.4,0.05],[3.1,0.25,0.04]],{g:0.16*g},d);
  br(t,{bp:f*3,bq:1.3,env:A.perc(0.001,0.04),g:0.35*g},d);};
const S={};
/* ================= le Pisteur ================= */
S.refus=(t,d)=>{coup(t,115,0.07,0.16,d,{sat:1.5,bruit:0.3,corps:0.6});};
S.ombre=(t,d)=>{br(t,{coul:'rose',bp:520,bp2:170,bpt:0.5,bq:1.2,env:[[0,0],[0.08,1],[0.6,0]],g:0.24},d);tn(t,{f:110,f2:60,gl:0.5,env:[[0,0],[0.06,1],[0.65,0]],g:0.16,sat:1.5},d);};
S.saut=(t,d)=>{br(t,{coul:'rose',bp:420,bp2:880,bpt:0.16,bq:1,env:[[0,0],[0.03,1],[0.22,0]],g:0.17},d);};
/* (version 11) la dague du donjon : le swish part quand on appuie, son sommet tombe sur la lame (0,08 seconde après) ; puis la lame
   dans la chair du donjon (« chairD », version C, celle que Romain a choisie) et la plaque qu'elle traverse. Trois coups, trois sons ;
   le troisième (20 points) est nettement plus fort. */
S.swish1=(t,d)=>{O.swish(t,0.13,{},d);};
S.swish2=(t,d)=>{O.swish(t,0.13,{f1:600,f2:3600,f3:1400},d);};
S.swish3=(t,d)=>{br(t,{bp:4500,bq:5,env:[[0,0],[0.01,1],[0.06,0.6],[0.09,0]],g:0.4},d);O.swish(t+0.01,0.13,{f1:500,f2:3000,f3:1200,g:1.3},d);};
S.dague1=(t,d)=>{br(t,{filtres:[{type:'bandpass',f:3000,pts:[[0.05,1200]],q:2}],env:A.perc(0.002,0.05),g:0.7},d);O.tchac(t+0.01,{mouille:1.4},d);plaque(t,620,1,d);};
S.dague2=(t,d)=>{br(t,{filtres:[{type:'bandpass',f:2600,pts:[[0.05,1000]],q:2}],env:A.perc(0.002,0.05),g:0.7},d);O.tchac(t+0.01,{mouille:1.2,g:1.1},d);plaque(t,470,1.15,d);
  br(t+0.02,{bp:1800,bp2:900,bpt:0.12,bq:3,env:A.perc(0.005,0.12),g:0.18,rugueux:0.6},d);};
S.dague3=(t,d)=>{A.choc(t,{f:150,f2:45,d:0.3,g:0.8,sat:4},d);br(t,{filtres:[{type:'bandpass',f:2400,pts:[[0.06,800]],q:1.6}],env:A.perc(0.001,0.07),g:0.9},d);
  O.tchac(t+0.01,{mouille:1.5,g:1.4},d);plaque(t,330,1.6,d);O.craque(t+0.02,0.12,0.25,d);O.chuteGrave(t,0.5,0.45,d);O.chantLame(t+0.06,{f:2600,g:0.05},d);};
/* un golem touché par autre chose que la dague (le rouge d'un autre golem…) : la plaque, plus sourde */
S.frappe=(t,d)=>{coup(t,150,0.09,0.3,d);plaque(t,400,0.9,d);};
/* l'embuscade : la dague du donjon, au plus fort */
S.assassin=(t,d)=>{O.swish(t-0.02,0.1,{f1:500,f2:2800,f3:1100,g:1.2},d);O.tchac(t,{mouille:1.6,g:1.5},d);plaque(t,300,1.7,d);O.chuteGrave(t,0.6,0.5,d);coup(t,125,0.17,0.46,d,{sat:3});br(t,{bp:1200,bp2:500,bpt:0.12,bq:1.2,env:A.perc(0.002,0.12),g:0.14},d);metal(t,98,0.6,0.07,d);};
S.bong=(t,d)=>{coup(t,105,0.15,0.42,d);metal(t,110,0.9,0.09,d,1.2);};
S.ting=(t,d)=>{metal(t,330,0.5,0.1,d,1.2);coup(t,190,0.05,0.14,d,{bruit:0.3,corps:0.5});};
S.aie=(t,d)=>{vx(t,{f:205,forme:'aie',d:0.2,r:0.3,lp:1500,hp:140,g:0.22,a:0.01},d);coup(t,130,0.08,0.2,d);};
S.chute=(t,d)=>{vx(t,{f:185,forme:'plainte',d:0.5,r:0.3,lp:1300,hp:130,g:0.2},d);coup(t+0.18,95,0.24,0.5,d,{sat:3});br(t+0.18,{coul:'brun',lp:400,env:A.perc(0.01,0.6),g:0.3},d);};
S.perdu=(t,d)=>{tn(t,{f:205,f2:118,gl:0.3,env:[[0,0],[0.02,1],[0.34,0]],g:0.12,lp:900},d);};
S.ramasse=(t,d)=>{br(t,{coul:'rose',bp:850,bq:0.8,env:[[0,0],[0.12,1],[0.3,0.5],[0.5,0]],g:0.09,rugueux:0.7,rugVit:5},d);};
S.choix=(t,d)=>{A.cloche(t,m2f(62),{d:1.3,rapport:2,indice:0.6,g:0.06},d);A.cloche(t+0.14,m2f(69),{d:1.2,rapport:2,indice:0.5,g:0.045},d);};
S.or=(t,d)=>{A.cloche(t,m2f(57),{d:1.6,rapport:3.5,indice:0.8,g:0.05},d);A.cloche(t+0.09,m2f(64),{d:1.4,rapport:3.5,indice:0.7,g:0.04},d);br(t,{coul:'rose',bp:600,bp2:1200,bpt:0.5,bq:2,env:[[0,0],[0.3,1],[0.7,0]],g:0.06},d);};
S.tirVise=(t,d)=>{tn(t,{f:185,f2:92,gl:0.18,env:A.perc(0.004,0.22),g:0.16,lp:900},d);br(t+0.02,{coul:'rose',bp:700,bp2:320,bpt:0.25,bq:1.4,env:A.perc(0.01,0.28),g:0.14},d);};
S.sifflet=(t,d)=>{tn(t,{f:760,f2:700,gl:0.45,env:[[0,0],[0.05,1],[0.35,0.8],[0.5,0]],g:0.07,vib:[6,10],lp:1600},d);br(t,{bp:760,bq:8,env:[[0,0],[0.05,1],[0.5,0]],g:0.09},d);};
S.victoire=(t,d)=>{A.nappe(t,[m2f(50),m2f(57),m2f(62),m2f(66)],3.6,{lp1:300,lp:1100,a:0.8,r:2,g:0.035},d);A.cloche(t+0.1,m2f(62),{d:2.5,rapport:2,indice:0.6,g:0.06},d);};

/* ================= les coups des golems ================= */
S.swishG=(t,d)=>{br(t,{coul:'rose',bp:300,bp2:680,bpt:0.14,bq:1.1,env:[[0,0],[0.04,1],[0.2,0]],g:0.2},d);};
S.bang=(t,d)=>{coup(t,118,0.17,0.5,d,{sat:2.5});br(t,{coul:'brun',lp:410,env:A.perc(0.01,0.4),g:0.3},d);};
S.impact=(t,d)=>{coup(t,98,0.22,0.55,d,{sat:3});br(t,{coul:'brun',lp:360,env:A.perc(0.01,0.7),g:0.4},d);br(t+0.03,{coul:'rose',lp:900,env:A.perc(0.01,0.25),g:0.14,rugueux:0.8},d);};
S.casse=(t,d)=>{coup(t,140,0.12,0.4,d);br(t,{coul:'rose',bp:700,bq:0.7,env:A.perc(0.004,0.24),g:0.26,rugueux:0.9,rugVit:8},d);};
/* (version 11) le golem tué éclate : le métal qui casse, puis les morceaux qui tombent au sol et rebondissent (plus gros, plus graves,
   plus nombreux pour les gros golems) */
S.acheve=(t,d,o)=>{const f=vde(o),gros=clamp(125/f,0.7,2.1),n=Math.round(5+gros*4);
  A.choc(t,{f:140/gros,f2:50/gros,d:0.25,g:0.6,sat:3},d);O.craque(t,0.18*gros,0.35,d);br(t,{coul:'rose',bp:900,bq:0.8,env:A.perc(0.003,0.18),g:0.3},d);
  for(let k=0;k<n;k++){const u=t+0.12+Math.pow(Math.random(),0.8)*0.75*gros,fm=rnd(320,900)/Math.sqrt(gros),g=rnd(0.5,1)/(1+k*0.08);
    A.modes(u,fm,[[1,1,rnd(0.1,0.25),3],[2.4,0.5,0.12,4],[3.9,0.25,0.06]],{g:0.07*g},d);A.choc(u,{f:fm*0.4,f2:fm*0.2,d:0.05,g:0.18*g,bruit:0.4},d);
    if(Math.random()<0.5){const v=u+rnd(0.07,0.14);A.modes(v,fm*1.03,[[1,1,0.08,3],[2.4,0.4,0.05]],{g:0.035*g},d);}}
  br(t+0.1,{coul:'rose',bp:650,bq:0.9,rugueux:1,rugVit:14,env:[[0,0],[0.1,1],[0.6*gros,0.4],[0.9*gros,0]],g:0.16},d);
  if(gros>1.4)O.chuteGrave(t+0.05,0.9,0.5,d);
  vx(t,{f:f*0.9,forme:'plainte',d:0.4,r:0.8,lp:900,g:0.12*kv(o)},d);};
S.jav=(t,d)=>{vx(t,{f:150,forme:'cri',d:0.22,r:0.9,lp:1300,g:0.26,a:0.01},d);br(t,{coul:'rose',bp:300,bp2:900,bpt:0.2,bq:1.3,env:[[0,0],[0.03,1],[0.3,0]],g:0.28},d);tn(t,{f:180,f2:90,gl:0.25,env:A.perc(0.01,0.25),g:0.1,lp:700},d);};
/* le mortier tire : le coup sourd du tube ; S.obus : l'obus qui retombe (un sifflement grave qui descend, là où il va tomber) */
S.mortier=(t,d)=>{coup(t,88,0.2,0.5,d,{sat:3});br(t,{coul:'brun',lp:450,env:A.perc(0.01,0.35),g:0.3},d);};
S.obus=(t,d,o)=>{const dur=(o&&o.dur)||1.4;tn(t,{f:560,f2:230,gl:dur,env:[[0,0],[dur*0.25,0.5],[dur*0.9,1],[dur,0]],g:0.075,lp:1100,vib:[9,6]},d);br(t,{bp:520,bp2:240,bpt:dur,bq:5,env:[[0,0],[dur*0.3,0.5],[dur*0.9,1],[dur,0]],g:0.1},d);};
S.onde=(t,d)=>{coup(t,68,0.36,0.7,d,{sat:3});br(t,{coul:'brun',lp:290,env:A.perc(0.01,1.2),g:0.5},d);metal(t,55,1.6,0.09,d);};
/* (version 11) l'énorme portail de bois des renforts : il s'ouvre (deux battants qui grincent, très grave, le loquet de fer), puis il se
   referme (un grincement plus court) et claque (un coup énorme et sourd, les ferrures qui tremblent) */
S.porteOuvre=(t,d)=>{A.choc(t,{f:140,f2:70,d:0.12,g:0.12},d);metal(t,196,0.5,0.025,d,1.0);
  grince(t+0.08,'portail',1.5,{i0:0.07,i1:0.03},{g:0.3,lp:800,hp:70,vit:0.42},d);grince(t+0.3,'portail2',1.3,{i0:0.06,i1:0.028},{g:0.22,lp:700,hp:70,vit:0.38},d);
  br(t+0.1,{coul:'rose',bp:170,bq:1.2,rugueux:0.8,rugVit:3,env:[[0,0],[0.4,1],[1.5,0.5],[1.9,0]],g:0.3},d);br(t+0.6,{coul:'brun',lp:220,env:[[0,0],[0.6,1],[1.6,0]],g:0.25},d);};
S.porteFerme=(t,d)=>{grince(t,'portailF',0.8,{i0:0.06,i1:0.03},{g:0.24,lp:750,hp:70,vit:0.45},d);br(t,{coul:'rose',bp:180,bq:1.2,rugueux:0.7,rugVit:3,env:[[0,0],[0.3,1],[0.8,0]],g:0.22},d);};
S.porteClaque=(t,d)=>{A.choc(t,{f:82,f2:34,d:0.5,g:0.9,sat:3.5},d);O.chuteGrave(t,0.9,0.7,d);br(t,{coul:'brun',lp:300,env:[[0,0],[0.01,1],[1.4,0]],g:0.6},d);
  br(t,{bp:420,bq:1,env:A.perc(0.002,0.12),g:0.5},d);[0.05,0.12,0.2].forEach((k,i)=>metal(t+k,rnd(180,240),0.35,0.04/(1+i),d,1.1));};
S.fantome=(t,d)=>{br(t,{coul:'rose',bp:300,bp2:850,bpt:0.5,bq:2,env:[[0,0],[0.5,1],[0.62,0]],g:0.17},d);vx(t,{f:135,forme:'plainte',d:0.7,r:0.2,s:0.7,lp:800,g:0.1},d);};
/* un golem bondit (le plaquage du rôdeur, le recul du javelot, la volte du faucheur) ; le réparateur recolle un blessé */
S.bond=(t,d)=>{br(t,{coul:'rose',bp:360,bp2:760,bpt:0.18,bq:1.1,env:[[0,0],[0.04,1],[0.24,0]],g:0.2},d);coup(t,120,0.05,0.12,d,{bruit:0.3});};
S.soin=(t,d)=>{cliquetis(t,'outil',0.3,34,{g:0.1,lp:1800,hp:400},d);metal(t+0.28,147,0.7,0.07,d,1.1);metal(t+0.4,196,0.6,0.05,d,1.0);};
S.chaine=(t,d)=>{cliquetis(t,'chaine',0.5,26,{g:0.2,lp:1500,hp:220},d);[0,0.1,0.22].forEach(k=>metal(t+k,rnd(190,240),0.28,0.04,d));br(t,{coul:'rose',bp:350,bp2:800,bpt:0.3,bq:1.2,env:[[0,0],[0.08,1],[0.4,0]],g:0.16},d);};

/* ================= les sons qui font comprendre ================= */
/* repéré : un « HA ! » rauque, un coup de métal sourd, et un frisson grave qui reste une demi-seconde */
S.repere=(t,d,o)=>{const f=vde(o);vx(t,{f:f*1.15,forme:'cri',d:0.3,r:0.85,lp:1300,g:0.36*kv(o),a:0.01},d);metal(t,147,1.0,0.1,d);coup(t,92,0.12,0.3,d);moteur(t+0.05,73,0.6,0.11,d,14,420);};
/* il l'a perdu, il cherche : un « hmm ? » qui monte, et un grincement lent */
S.cherche=(t,d,o)=>{const f=vde(o);vx(t,{f:f*0.85,forme:'question',d:0.5,r:0.45,lp:900,g:0.22*kv(o)},d);grince(t+0.15,'cherche',0.6,{i0:0.05,i1:0.02},{vit:0.5,lp:900,hp:120,g:0.13},d);};
/* un golem blessé crie : ceux d'à côté rappliquent */
S.cri=(t,d,o)=>{const f=vde(o);vx(t,{f:f*1.3,forme:'aie',d:0.32,r:0.85,lp:1400,g:0.3*kv(o),a:0.01},d);moteur(t,f*0.5,0.3,0.08,d,38,600);};
/* la colère (l'enrage) : la même signature pour tous — un grondement qui enfle, la ferraille qui grince, un coup de métal ; puis la voix de celui qui s'énerve */
S.colere=(t,d,o)=>{const f=vde(o);
  br(t,{coul:'rose',bp:260,bq:2,rugueux:1,rugVit:9,env:[[0,0],[0.35,1],[1.25,0]],g:0.24},d);moteur(t,49,1.25,0.17,d,22,340);metal(t+0.3,110,1.5,0.09,d);
  vx(t+0.05,{f:f*0.8,forme:'effort',d:0.85,r:0.95,lp:1000,g:0.34*kv(o)},d);vx(t+0.5,{f:f,forme:'cri',d:0.7,r:1,lp:1200,g:0.3*kv(o)},d);};
/* le mortier se déchaîne : un rugissement creux, deux coups dans le tube */
S.dechaine=(t,d)=>{br(t,{coul:'rose',bp:150,bq:4,env:[[0,0],[0.3,1],[1.0,0]],g:0.4},d);vx(t,{f:86,forme:'effort',d:0.85,r:0.9,lp:700,g:0.3},d);coup(t+0.5,90,0.14,0.36,d);coup(t+0.72,84,0.14,0.36,d);};
/* les renforts : Grosbec grogne derrière la porte (sa voix du combat de l'Alchimiste, étouffée par le bois), deux fois */
S.renfort=(t,d)=>{vx(t,{f:125,forme:'effort',d:0.5,g:0.34,lp:760},d);vx(t+0.58,{f:108,forme:'effort',d:0.8,r:0.8,g:0.36,lp:760},d);br(t,{coul:'brun',lp:250,env:[[0,0],[0.4,1],[1.5,0]],g:0.22},d);};

/* ================= une zone rouge = un son (il prévient, pendant que le rouge se dessine) ================= */
const MONTE=[[0,0.7],[0.6,1],[1,1.28]];
S.zChien=(t,d)=>{vx(t,{f:150,forme:MONTE,d:0.55,r:0.95,gr:0.9,lp:1300,g:0.32},d);cliquetis(t+0.1,'crocs',0.4,30,{g:0.12,lp:1600,hp:300},d);};
/* (version 11 : « pas assez prenants ») le javelot arme : il gronde en montant, la pointe racle, le bras se tend comme un ressort */
S.zJavelot=(t,d)=>{vx(t,{f:120,forme:MONTE,d:0.85,r:0.9,gr:0.9,lp:1100,g:0.3},d);grince(t,'bande',0.75,{i0:0.06,i1:0.012},{g:0.2,lp:1700,hp:240,vit:0.8},d);
  br(t+0.05,{bp:1500,bp2:800,bpt:0.7,bq:3,rugueux:0.8,rugVit:11,env:[[0,0],[0.15,0.6],[0.7,1],[0.8,0]],g:0.12},d);
  tn(t,{type:'sawtooth',f:73,f2:110,gl:0.8,env:[[0,0],[0.1,0.6],[0.75,1],[0.85,0]],g:0.12,trem:[14,0.6],lp:520},d);};
/* le porte-dalle lève sa dalle : la pierre qui racle, la ferraille qui force, un grand effort qui monte */
S.zDalle=(t,d)=>{br(t,{coul:'rose',bp:280,bq:1.5,rugueux:0.9,rugVit:5,env:[[0,0],[0.15,1],[0.9,0.6],[1.1,0]],g:0.3},d);grince(t+0.1,'force',0.9,{i0:0.07,i1:0.02},{vit:0.5,lp:900,hp:100,g:0.16},d);
  vx(t+0.05,{f:96,forme:'effort',d:1.0,r:0.95,gr:0.9,lp:900,g:0.34},d);moteur(t,49,1.1,0.12,d,18,380);};
S.chargeDalle=(t,d)=>{[0,0.14,0.28].forEach(k=>coup(t+k,86,0.1,0.32,d));vx(t,{f:105,forme:'cri',d:0.5,r:0.95,lp:1000,g:0.3},d);br(t,{coul:'brun',lp:450,env:[[0,0],[0.25,1],[0.5,0]],g:0.25},d);metal(t+0.3,130,0.5,0.05,d);};
S.zFaux=(t,d)=>{br(t,{bp:900,bp2:1450,bpt:0.6,bq:6,env:[[0,0],[0.5,1],[0.78,0]],g:0.13},d);br(t,{coul:'rose',bp:450,bq:2,rugueux:0.7,env:[[0,0],[0.4,1],[0.8,0]],g:0.16},d);metal(t+0.05,196,1.0,0.06,d);vx(t,{f:110,forme:MONTE,d:0.6,r:0.7,s:0.5,lp:900,g:0.14},d);};
S.zMortier=(t,d)=>{coup(t,140,0.08,0.26,d);br(t+0.05,{coul:'rose',bp:180,bq:6,env:[[0,0],[0.3,1],[0.8,0]],g:0.34},d);tn(t+0.05,{f:80,f2:140,gl:0.7,env:[[0,0],[0.5,1],[0.75,0]],g:0.12,sat:2,lp:420},d);};
S.zBelier=(t,d)=>{[0,0.3].forEach(k=>br(t+k,{coul:'rose',bp:380,bq:1.2,rugueux:1,rugVit:7,env:A.perc(0.03,0.2),g:0.3},d));br(t+0.58,{coul:'rose',bp:220,bq:2,env:A.perc(0.05,0.3),g:0.28},d);vx(t+0.58,{f:82,forme:'effort',d:0.36,r:0.8,lp:620,g:0.22},d);};
S.chargeBelier=(t,d)=>{[0,0.12,0.24,0.36].forEach(k=>coup(t+k,80,0.09,0.28,d));vx(t,{f:100,forme:'cri',d:0.5,r:0.9,lp:900,g:0.24},d);};
S.zBoule=(t,d)=>{[185,152,128,108].forEach((f,i)=>{metal(t+i*0.18,f,0.36,0.075,d);coup(t+i*0.18,150,0.05,0.16,d,{bruit:0.3});});br(t,{coul:'rose',bp:300,bq:1.6,rugueux:1,rugVit:8,env:[[0,0],[0.5,0.7],[0.9,1],[1.0,0]],g:0.17},d);};
S.zCuirasse=(t,d)=>{tn(t,{type:'sawtooth',f:62,f2:92,gl:0.7,env:[[0,0],[0.15,0.7],[0.65,1],[0.78,0]],g:0.16,trem:[18,0.7],lp:400},d);grince(t,'bras',0.6,{i0:0.05,i1:0.015},{vit:0.55,lp:1000,hp:140,g:0.16},d);};
/* les quatre zones du colosse : la même grosse voix qui inspire, et un dessin de son pour chacune */
const souffleColosse=(t,d,dur)=>{vx(t,{f:66,forme:'effort',d:dur,r:0.8,lp:600,g:0.3},d);br(t,{coul:'brun',lp:270,env:[[0,0],[dur*0.8,1],[dur,0]],g:0.36},d);};
S.zonde=(t,d)=>{souffleColosse(t,d,1.3);tn(t,{f:42,f2:66,gl:1.3,env:[[0,0],[1.1,1],[1.3,0]],g:0.2,sat:2.5,lp:300},d);};
S.zpilon=(t,d)=>{souffleColosse(t,d,1.0);coup(t,76,0.15,0.42,d);coup(t+0.3,76,0.15,0.42,d);};
S.zanneau=(t,d)=>{souffleColosse(t,d,1.1);br(t,{coul:'rose',bp:200,bp2:520,bpt:1.1,bq:2.5,trem:[6,0.8],env:[[0,0],[0.9,1],[1.2,0]],g:0.26},d);};
S.zcroix=(t,d)=>{souffleColosse(t,d,1.1);metal(t,82,1.2,0.11,d);metal(t+0.26,110,1.1,0.1,d);};

/* ================= les bruits de patrouille (rares, un seul à la fois) : chacun le sien ================= */
/* le rôdeur renifle ; parfois sa mâchoire claque */
S.iChien=(t,d)=>{const n=Math.random()<0.5?2:3;for(let k=0;k<n;k++)br(t+k*0.17,{coul:'rose',bp:1050,bp2:600,bpt:0.09,bq:2.5,env:[[0,0],[0.03,1],[0.11,0]],g:0.14},d);
  if(Math.random()<0.4){coup(t+n*0.17+0.1,230,0.04,0.11,d,{bruit:0.3,corps:0.5});metal(t+n*0.17+0.1,262,0.16,0.03,d);}};
/* le rôdeur sur la piste : la gorge qui racle */
S.iChienGrogne=(t,d)=>{vx(t,{f:86,forme:'effort',d:0.75,r:0.7,gr:1,gv:3,lp:650,g:0.17},d);moteur(t,43,0.75,0.06,d,31,360);};
/* le rôdeur qui poursuit : un aboiement de monstre, rauque, avec de la ferraille dedans */
const ABOI=[[0,0.75],[0.12,1.25],[0.45,1.0],[1,0.62]];
S.aboie=(t,d)=>{const f=rnd(150,185),un=(u,k)=>{vx(u,{f:f*k,forme:ABOI,d:0.2,r:0.95,gr:0.8,lp:1500,hp:110,g:0.34,a:0.008},d);tn(u,{type:'sawtooth',f:f*k*0.5,env:A.perc(0.005,0.18),g:0.1,trem:[45,0.9],lp:700},d);};
  un(t,1);if(Math.random()<0.45)un(t+0.26,0.92);};
S.iJavelot=(t,d)=>{vx(t,{f:118,forme:'effort',d:0.45,r:0.85,s:0.4,lp:800,g:0.16},d);coup(t+0.5,180,0.05,0.14,d,{bruit:0.3,corps:0.8});coup(t+0.75,170,0.05,0.12,d,{bruit:0.3,corps:0.8});grince(t+0.85,'jav',0.35,{i0:0.04,i1:0.02},{vit:0.6,lp:1200,hp:200,g:0.1},d);};
S.iDalle=(t,d)=>{br(t,{coul:'rose',bp:240,bq:1.3,rugueux:0.9,rugVit:4,env:[[0,0],[0.25,1],[0.9,0]],g:0.22},d);vx(t+0.2,{f:88,forme:'effort',d:0.6,r:0.75,lp:700,g:0.15},d);metal(t+0.95,110,0.5,0.05,d);coup(t+0.95,120,0.06,0.14,d);};
S.iFaux=(t,d)=>{const e=[[0,0],[0.3,1],[1.2,0.7],[1.5,0]];br(t,{bp:700,bq:5,rugueux:0.6,rugVit:4,env:e,g:0.085},d);br(t,{coul:'rose',bp:380,bq:2,rugueux:0.5,env:e,g:0.11},d);};
S.iMortier=(t,d)=>{br(t,{coul:'rose',bp:150,bq:5,env:[[0,0],[0.5,1],[1.3,0]],g:0.26},d);coup(t+1.3,200,0.03,0.08,d,{bruit:0.3,corps:0.4});};
S.iBelier=(t,d)=>{[0,0.35].forEach(k=>br(t+k,{coul:'rose',bp:240,bq:2.2,env:A.perc(0.04,0.25),g:0.24},d));coup(t+0.85,130,0.06,0.14,d);};
S.iCuirasse=(t,d)=>{const n=Math.random()<0.5?2:3;for(let k=0;k<n;k++)metal(t+k*rnd(0.13,0.2),rnd(120,170),0.42,0.055,d);coup(t,95,0.07,0.13,d);};
/* (version 11) le colosse : « un bruit menaçant, vraiment un gros bruit », « un peu comme Grosbec, plusieurs bruits différents ».
   La voix de Grosbec du combat de l'Alchimiste (grave, éraillée, étouffée), plus grave encore, avec la machine dessous. */
const vColosse=(t,o,d)=>{vx(t,Object.assign({f:92,forme:'effort',d:0.6,r:0.75,gr:0.8,lp:900,g:0.34},o),d);};
S.colosseArrive=(t,d)=>{[0,0.42,0.84].forEach(k=>{O.chuteGrave(t+k,0.6,0.5,d);A.choc(t+k,{f:75,f2:38,d:0.25,g:0.42,sat:3},d);});
  vColosse(t+1.1,{f:84,forme:'cri',d:1.2,r:0.95,lp:1100,g:0.42},d);moteur(t+1.1,41,1.3,0.16,d,20,330);metal(t+1.15,55,2.2,0.08,d);br(t+1.1,{coul:'brun',lp:200,env:[[0,0],[0.3,1],[1.6,0]],g:0.4},d);};
S.gColosse1=(t,d)=>{vColosse(t,{d:0.8},d);br(t,{coul:'brun',lp:180,env:[[0,0],[0.4,1],[1.2,0]],g:0.35},d);};                       /* il grogne */
S.gColosse2=(t,d)=>{vColosse(t,{f:86,d:0.45,r:0.85},d);vColosse(t+0.5,{f:100,forme:'cri',d:0.9,r:0.95,lp:1100,g:0.38},d);};         /* il s'énerve */
S.gColosse3=(t,d)=>{moteur(t,44,1.6,0.14,d,24,380);vColosse(t+0.15,{f:78,d:1.3,r:0.55,s:0.45,g:0.28},d);};                         /* il souffle, la machine gronde */
S.gColosse4=(t,d)=>{[0,0.24,0.48].forEach((k,i)=>vColosse(t+k,{f:96-i*4,d:0.2,r:0.9,g:0.3},d));br(t,{coul:'brun',lp:200,env:[[0,0],[0.2,1],[0.9,0]],g:0.25},d);}; /* il rit, très grave */
S.gColosse5=(t,d)=>{vColosse(t,{f:110,forme:'cri',d:0.5,r:0.6,lp:1200,g:0.36},d);vColosse(t+0.6,{f:118,forme:'cri',d:0.45,r:0.6,lp:1200,g:0.32},d);A.tambour(t,{f:70,d:0.5,g:0.1},d);}; /* il hurle un ordre */
S.pasColosse=(t,d)=>{O.chuteGrave(t,0.5,0.4,d);A.choc(t,{f:72,f2:34,d:0.28,g:0.5,sat:3},d);br(t,{coul:'brun',lp:300,env:A.perc(0.01,0.4),g:0.3},d);};
S.iRepare=(t,d)=>{cliquetis(t,'outil',0.3,34,{g:0.08,lp:1800,hp:400},d);tn(t+0.32,{type:'square',f:196,env:A.perc(0.004,0.08),g:0.03,lp:900},d);};
S.iFantome=(t,d)=>{br(t,{coul:'rose',bp:600,bp2:300,bpt:1.2,bq:3,rugueux:0.5,env:[[0,0],[0.6,1],[1.4,0]],g:0.11},d);vx(t+0.1,{f:140,forme:'plainte',d:1.0,r:0.2,s:0.6,lp:800,g:0.08},d);};
const IDLE={chien:'iChien',javelot:'iJavelot',dalle:'iDalle',faucheur:'iFaux',mortier:'iMortier',belier:'iBelier',cuirasse:'iCuirasse',colosse:'iColosse',repare:'iRepare'};

/* ================= jouer un son : où, à quel volume, et pas trop à la fois ================= */
const ALIAS={alerte:'repere',grogne:'zChien',vise:'zJavelot',gratte:'zBelier',rouge:'chargeBelier',ordre:'colere',cor:'renfort',roule:'zBoule'};
/* r : jusqu'où on l'entend (en pas) ; p : le volume qu'il garde même loin (les sons qui font comprendre) ; pri : 3 ne se coupe jamais,
   1 se tait dès qu'il y a du monde ; min : pas deux fois le même en moins de … secondes ; rev, gr : la résonance de la salle */
const SORTE={
  patrouille:{r:9.5,p:0,pri:1,min:0.6,rev:0.3,gr:0.22},
  coup:{r:13,p:0,pri:2,min:0.06,rev:0.2,gr:0.1},
  zone:{r:14,p:0,pri:3,min:0.22,rev:0.24,gr:0.14},
  signal:{r:14,p:0.55,pri:3,min:0.9,rev:0.26,gr:0.2},
  moi:{r:0,p:1,pri:2,min:0.045,rev:0.14,gr:0.05}
};
const SIGNAUX={repere:1,cherche:1,colere:1,dechaine:1,renfort:1,cri:1},MOI={swish1:1,swish2:1,swish3:1,dague1:1,dague2:1,dague3:1,refus:1,ombre:1,saut:1,aie:1,chute:1,perdu:1,ramasse:1,choix:1,or:1,tirVise:1,sifflet:1,victoire:1,assassin:1,bong:1};
/* (ce qu'un signal garde de volume même loin : être repéré, la colère et les renforts s'entendent toujours ; chercher et crier, de près) */
const PLANCHER={repere:0.6,colere:0.6,renfort:0.7,dechaine:0.5,cherche:0.15,cri:0.2,porteOuvre:0.45,porteFerme:0.35,porteClaque:0.45,colosseArrive:0.6};
/* (version 11) ceux qu'on entend de plus loin que les autres de leur sorte : le colosse, le portail */
const RAYON={colosseArrive:30,gColosse1:22,gColosse2:22,gColosse3:22,gColosse4:22,gColosse5:22,pasColosse:20,porteOuvre:26,porteFerme:26,porteClaque:26};
const MINI={porteOuvre:0.8,porteFerme:0.8,porteClaque:0.6,pasColosse:0.3,gColosse1:2,gColosse2:2,gColosse3:2,gColosse4:2,gColosse5:2,cherche:1.6,colere:1.2,renfort:1.5,cri:0.5,aboie:0.5,bang:0.1,swishG:0.12,obus:0.15};
function sorteDe(n){return n==='boule'?'patrouille':SIGNAUX[n]?'signal':MOI[n]?'moi':n[0]==='z'||n==='obus'||n.slice(0,6)==='charge'?'zone':/^i[A-Z]/.test(n)||n==='aboie'?'patrouille':'coup';}
/* le volume selon la distance au Pisteur (0 à 1) et le côté (-1 à gauche, 1 à droite) */
function ecoute(x,y,r,p){
  const d=hyp(x-P.x,(y-P.y)*1.15),a=d<=2.5?1:Math.pow(clamp(1-(d-2.5)/(r-2.5),0,1),1.5);
  return [Math.max(p,a),clamp((x-P.x)/8,-0.8,0.8)];
}
/* le niveau de chaque son, réglé par la mesure (tests/sons.py regler) pour que chaque sorte ait sa place : ne pas toucher à la main */
const NIV=/*NIV*/{"refus":3.4,"ombre":1.8,"saut":2.91,"swish1":0.39,"swish2":0.39,"swish3":0.45,"dague1":0.42,"dague2":0.58,"dague3":0.36,"frappe":0.68,"assassin":0.3,"bong":1.39,"ting":0.83,"aie":0.49,"chute":0.71,"perdu":3.44,"ramasse":2.26,"choix":0.82,"or":1.03,"tirVise":4.5,"sifflet":0.51,"victoire":0.67,"swishG":2.84,"bang":1.02,"impact":0.81,"casse":0.99,"acheve":0.58,"jav":0.84,"mortier":1.1,"obus":0.84,"onde":0.84,"porteOuvre":2.47,"porteFerme":3.42,"porteClaque":0.43,"fantome":1.8,"bond":2.21,"soin":3.19,"chaine":3.11,"repere":0.83,"cherche":1.11,"cri":0.63,"colere":0.88,"dechaine":1.27,"renfort":1.15,"zChien":0.97,"zJavelot":1.07,"zDalle":1.02,"chargeDalle":0.99,"zFaux":2.32,"zMortier":2.0,"zBelier":1.62,"chargeBelier":1.08,"zBoule":1.91,"zCuirasse":2.68,"zonde":1.41,"zpilon":1.16,"zanneau":1.4,"zcroix":1.39,"iChien":5.63,"iChienGrogne":0.88,"aboie":0.89,"iJavelot":0.98,"iDalle":1.04,"iFaux":2.42,"iMortier":2.4,"iBelier":1.93,"iCuirasse":3.16,"colosseArrive":0.68,"gColosse1":1.37,"gColosse2":0.86,"gColosse3":1.49,"gColosse4":1.88,"gColosse5":0.67,"pasColosse":0.74,"iRepare":5.85,"iFantome":1.14,"boule":0.59,"musique":0.35,"musAction":0.29}/*FIN*/;
const dernierSon={},JOUES={},ERR=[];let recents=[];       /* (JOUES, ERR : pour les essais — ce qui a sonné, ce qui a raté) */
function son(n,a,b){
  if(!A||!sonOn||demo)return;                       /* l'extrait d'avant le jeu est muet */
  n=ALIAS[n]||n;const f=S[n];if(!f)return;
  const now=AC.currentTime,so=SORTE[sorteDe(n)],min=MINI[n]||so.min;
  if(dernierSon[n]&&now-dernierSon[n]<min)return;
  /* pas un brouillard : s'il y a déjà beaucoup de sons, les moins importants se taisent */
  recents=recents.filter(u=>now-u<0.8);const serre=recents.filter(u=>now-u<0.4).length;
  if(so.pri===1&&recents.length>=2||so.pri===2&&serre>=5)return;
  let src=null,x=null,y=null;
  if(typeof a==='number'){x=a;y=b;}else{src=a||sonSrc;if(src&&so!==SORTE.moi){x=src.x;y=src.y;}}
  let att=1,pan=0;
  if(x!==null&&so.r>0){[att,pan]=ecoute(x,y,RAYON[n]||so.r,PLANCHER[n]==null?so.p:PLANCHER[n]);if(att<0.02)return;}
  dernierSon[n]=now;recents.push(now);
  JOUES[n]=(JOUES[n]||0)+1;
  try{PR.t=now;f(now+0.01,A.bus(PR,{g:att*(NIV[n]||1),pan:pan,rev:so.rev,grotte:so.gr}),src||b);}catch(e){if(ERR.length<20)ERR.push(n+' : '+e.message);}
}
/* la colère d'un groupe : la signature, là où est le groupe, avec la voix du plus gros */
const GROS=['colosse','cuirasse','belier','mortier','dalle','faucheur','javelot','chien','repare'];
function sonColere(grp){
  let m=null;for(const g of G)if(g.grp===grp&&vivant(g)&&(!m||GROS.indexOf(g.type)<GROS.indexOf(m.type)))m=g;
  if(m)son('colere',m);
}

/* ---------- la boule du cuirassé : un énorme caillou qui roule ; on ne l'entend que de près ---------- */
let BOULE=null;const BOULE_R={lp:260,bp:360,g1:0.7,g2:0.45};
function majBoule(now,actif){
  let pres=null,dm=99;
  if(actif&&phase==='vague'&&sonOn&&!demo)for(const g of G)if(g.etat==='roule'&&vivant(g)){const d=hyp(g.x-P.x,g.y-P.y);if(d<dm){dm=d;pres=g;}}
  if(!pres||dm>12){if(BOULE){BOULE.v.gain.setTargetAtTime(0,now,0.12);if(now-BOULE.vu>1.2){BOULE.arret();BOULE=null;}}return;}
  if(!BOULE){
    const c=AC,v=c.createGain(),pn=c.createStereoPanner?c.createStereoPanner():null,s1=c.createBufferSource(),s2=c.createBufferSource(),lp=c.createBiquadFilter(),bp=c.createBiquadFilter(),g1=c.createGain(),g2=c.createGain(),tr=c.createGain(),lfo=c.createOscillator(),lg=c.createGain(),rv=c.createGain();
    v.gain.value=0;s1.buffer=A.brun;s1.loop=true;s2.buffer=A.rose;s2.loop=true;s2.playbackRate.value=0.6;
    lp.type='lowpass';lp.frequency.value=BOULE_R.lp;bp.type='bandpass';bp.frequency.value=BOULE_R.bp;bp.Q.value=1.4;g1.gain.value=BOULE_R.g1;g2.gain.value=BOULE_R.g2;
    tr.gain.value=0.6;lfo.frequency.value=11;lg.gain.value=0.4;lfo.connect(lg);lg.connect(tr.gain);
    s1.connect(lp);lp.connect(g1);g1.connect(tr);s2.connect(bp);bp.connect(g2);g2.connect(tr);tr.connect(v);
    if(pn){v.connect(pn);pn.connect(PR.sec);}else v.connect(PR.sec);
    rv.gain.value=0.3;v.connect(rv);rv.connect(PR.cave);
    s1.start();s2.start();lfo.start();
    BOULE={v,pn,vu:now,arret(){try{s1.stop();s2.stop();lfo.stop();v.disconnect();rv.disconnect();}catch(e){}}};
  }
  const [att,pan]=ecoute(pres.x,pres.y,11,0);
  BOULE.vu=now;BOULE.v.gain.setTargetAtTime(att*(NIV.boule||1),now,0.08);if(BOULE.pn)BOULE.pn.pan.setTargetAtTime(pan,now,0.1);
}

/* ---------- les bruits qui viennent tout seuls : la patrouille, le flair, les aboiements, les pas du colosse ----------
   (au rythme de l'horloge du son, pas de celle du jeu : quand un essai fait défiler le jeu en accéléré, rien ne s'empile) */
const amb={idle:0,aboi:0,flair:0,soin:0},PORTES_V=[0,0],COL={vus:new WeakSet(),voix:0,der:0};let ASSOURDI=false;
function procheDe(l,rayon){
  let tot=0;const w=l.map(g=>{const d=hyp(g.x-P.x,g.y-P.y),k=d<rayon?1/(1+d):0;tot+=k;return k;});
  if(tot<=0)return null;let u=Math.random()*tot;for(let i=0;i<l.length;i++){u-=w[i];if(u<=0)return l[i];}return l[l.length-1];
}
function majSon(actif){
  if(!A)return;
  const now=AC.currentTime;majBoule(now,actif);
  /* dans l'ombre, tous les bruits sont assourdis ; à découvert, ils redeviennent clairs */
  const sourd=!!(actif&&phase==='vague'&&P.ombre&&!demo);
  if(sourd!==ASSOURDI&&PR&&PR.lps){ASSOURDI=sourd;for(const f of PR.lps)f.frequency.setTargetAtTime(sourd?LP_OMBRE:EQ_SONS.lp,now,sourd?0.25:0.1);}
  if(!actif||!sonOn||demo||phase!=='vague'){amb.idle=Math.max(amb.idle,now+1.5);PORTES_V[0]=porte[0];PORTES_V[1]=porte[1];return;}
  /* le portail des renforts : il s'ouvre ; quand ses battants commencent à se refermer, il grince ; fermé, il claque */
  for(let i=0;i<2;i++){const v=porte[i],a=PORTES_V[i],x=i?18:8;
    if(v>0.9&&a<0.42)son('porteOuvre',x,0.6);else if(a>0.41&&v<=0.41)son('porteFerme',x,0.6);else if(a>0.03&&v<=0.03)son('porteClaque',x,0.6);
    PORTES_V[i]=v;}
  /* le colosse : il arrive en grondant, il gronde toutes les quatre à sept secondes (jamais deux fois le même), et chacun de ses pas sonne */
  for(const g of G){if(g.type!=='colosse'||!vivant(g))continue;
    if(!COL.vus.has(g)){COL.vus.add(g);son('colosseArrive',g);COL.voix=now+rnd(4,6);}
    const ph=Math.floor((g.marche||0)/g.T.pas*2);if(g.bouge&&g._ph!=null&&ph!==g._ph)son('pasColosse',g);g._ph=ph;
    if(now>=COL.voix&&!(g.sonne>0)){let k;do k=1+Math.floor(Math.random()*5);while(k===COL.der);COL.der=k;son('gColosse'+k,g);COL.voix=now+rnd(4,7);}}
  const libres=G.filter(g=>vivant(g)&&g.etat!=='entre'&&!(g.sonne>0)&&!g.dort);
  /* les rôdeurs qui poursuivent aboient */
  if(now>=amb.aboi){const c=procheDe(libres.filter(g=>g.type==='chien'&&g.voit&&g.etat==='normal'),12);if(c){son('aboie',c);amb.aboi=now+rnd(0.8,1.7);}else amb.aboi=now+0.2;}
  /* la meute en colère qui remonte la piste : elle renifle, la gorge racle */
  if(now>=amb.flair){const c=procheDe(libres.filter(g=>g.type==='chien'&&g.colere&&!g.voit),10);if(c){son(Math.random()<0.6?'iChien':'iChienGrogne',c);amb.flair=now+rnd(1.5,3);}else amb.flair=now+0.4;}
  /* le réparateur penché sur un blessé */
  if(now>=amb.soin){const c=libres.find(g=>g.type==='repare'&&g.penche);if(c)son('iRepare',c);amb.soin=now+1.1;}
  /* la patrouille : un seul bruit à la fois, près du Pisteur, puis du silence */
  if(now>=amb.idle){
    const c=procheDe(libres.filter(g=>!g.voit&&g.etat==='normal'&&g.type!=='colosse'&&!(g.type==='chien'&&g.colere)),9.5);
    if(c)son(c.fantome?'iFantome':IDLE[c.type],c);
    amb.idle=now+rnd(2.4,5.2)+(Math.random()<0.3?rnd(2,4.5):0);
  }
}

/* ======================= la musique (version 11) : deux visages qui se fondent l'un dans l'autre =======================
   (Version 12, Romain, 15 h 05 : le combat ne se lance que si on est repéré par un groupe en colère, hors de l'ombre ; « vraiment
   musique d'action », « pas forte », « rythmée avec un peu de tension ».)
   Romain, 26 novembre, 14 h : « trop forte : tu peux la réduire de moitié » ; « quand on est dans l'ombre, la musique, hop, elle se
   remet doucement en version mystérieuse […] dès qu'on est visible, hop, elle engage une transition vers une musique un peu
   entraînante, mais qui fait peur, une musique de combat » ; « tu restes au même volume ».
   - toujours : un bourdon très grave (ré) dont le timbre respire lentement ;
   - le MYSTÈRE (dans l'ombre) : des nappes de cordes lointaines qui changent d'accord toutes les dix-huit secondes, un cœur qui se
     serre de vague en vague, une voix lointaine, du métal très loin, un souffle ;
   - le COMBAT (à découvert) : une basse qui martèle des croches (100 à la minute), des tambours graves, deux cordes qui tremblent à
     un demi-ton l'une de l'autre, un cuivre qui gronde ; plus dense de vague en vague ;
   - le colosse : le combat au plus fort (108 à la minute, tambours de guerre) ; dans l'ombre, le mystère avec un cœur qui bat vite.
   Les deux visages suivent la même mesure ; on passe de l'un à l'autre en fondu (une seconde et demie vers le combat, avec un roulement
   de tambour grave ; trois à quatre secondes vers le mystère). Ils sont réglés au même niveau (NIV.musique, NIV.musAction). */
const ACC=[[38,45,50,53],[38,45,50,52],[34,41,46,50],[43,50,55,58],[45,52,55,58],[38,44,50,51]];
const SUITES=[[0,1,0,2],[0,2,3,1],[0,3,4,2],[0,5,3,4]];
let MUS=null,musInt=null;
function musNiveau(){return vague>=6?3:vague>=4?2:vague>=2?1:0;}
function couche(E,P0,g){return {loin:E.bus(P0,{rev:0.32,grotte:0.3,g:g}),pres:E.bus(P0,{rev:0.1,g:g}),fond:E.bus(P0,{rev:0.2,grotte:0.5,g:0.9*g})};}
function fondu(L,v,t,tc){for(const k of ['loin','pres','fond']){const n=L[k].gain;n.cancelScheduledValues(t);n.setTargetAtTime(v*(k==='fond'?0.9:1),t,tc);}}
/* (ctx, moteur, prise : pour pouvoir fabriquer la musique hors ligne dans les essais) ; nm, na : le niveau du mystère, du combat */
function musDebut(E,P0,t,nm,na){
  const c=E.ctx,M={E:E,t0:t,n:0,tAcc:t+0.2,tCoeur:t+6,tVoix:t+rnd(18,30),tLoin:t+rnd(8,16),tVent:t+rnd(14,26),tMes:t+0.4,mes:0,mode:'calme',niv:0,
    cible:'mys',tBascule:t-99,dernNappe:t,nm:nm,na:na};
  P0.t=t;M.mys=couche(E,P0,nm);M.act=couche(E,P0,0);M.base=E.bus(P0,{rev:0.1,g:nm});
  /* le bourdon : deux dents de scie sur le ré le plus grave, une à l'octave ; un filtre qui s'ouvre et se referme en quarante secondes ;
     un peu de saturation pour qu'on l'entende même sur un petit haut-parleur */
  const lp=c.createBiquadFilter(),sat=E.sature(2.2),v=c.createGain(),lfo=c.createOscillator(),lg=c.createGain(),src=[];
  lp.type='lowpass';lp.Q.value=1.1;lp.frequency.value=300;lfo.frequency.value=0.026;lg.gain.value=130;lfo.connect(lg);lg.connect(lp.frequency);
  [[36.71,-6,0.5],[36.71,7,0.5],[73.42,0,0.32],[55,3,0.14]].forEach(q=>{const o=c.createOscillator(),g=c.createGain();o.type='sawtooth';o.frequency.value=q[0];o.detune.value=q[1];g.gain.value=q[2];o.connect(g);g.connect(lp);o.start(t);src.push(o);});
  v.gain.setValueAtTime(0,t);v.gain.linearRampToValueAtTime(0.085,t+5);lp.connect(sat);sat.connect(v);v.connect(M.base);lfo.start(t);src.push(lfo);
  /* (le combat) deux cordes graves à un demi-ton l'une de l'autre, qui tremblent sans arrêt */
  const dl=c.createBiquadFilter(),dt=c.createGain(),df=c.createOscillator(),dg=c.createGain(),dv=c.createGain();
  dl.type='lowpass';dl.frequency.value=620;dt.gain.value=0.6;df.frequency.value=7;dg.gain.value=0.4;dv.gain.value=0.2;df.connect(dg);dg.connect(dt.gain);
  [146.83,155.56,73.42].forEach((f,i)=>{const o=c.createOscillator(),g=c.createGain();o.type='sawtooth';o.frequency.value=f;o.detune.value=i*4-4;g.gain.value=i===2?0.5:0.35;o.connect(g);g.connect(dl);o.start(t);src.push(o);});
  dl.connect(dt);dt.connect(dv);dv.connect(M.act.loin);df.start(t);src.push(df);
  M.bourdon=v;M.src=src;
  return M;
}
/* passer d'un visage à l'autre ('mys' ou 'act') */
function musBascule(M,cible,t){
  if(cible===M.cible)return;
  const vers=cible==='act';
  fondu(M.act,vers?M.na:0,t,vers?0.3:1.1);fondu(M.mys,vers?0:M.nm,t,vers?0.4:1.1);
  M.base.gain.cancelScheduledValues(t);M.base.gain.setTargetAtTime(M.nm*(vers?0.35:1),t,vers?0.4:1.1);   /* (le bourdon s'efface sous le combat : c'est le rythme qu'on doit entendre) */
  if(vers&&t-M.tBascule>4){                                  /* le combat revient : un roulement de tambour grave qui enfle */
    for(let k=0;k<7;k++)M.E.tambour(t+k*0.085,{f:k%2?92:78,d:0.3,g:0.06+k*0.03},M.act.pres);
    M.E.ton(t,{type:'sawtooth',f:m2f(38),env:[[0,0],[0.6,1],[1.0,0]],g:0.06,sat:1.3,lp:500},M.act.loin);
  }
  if(!vers&&t-M.dernNappe>12)M.tAcc=Math.min(M.tAcc,t+0.1);  /* le mystère revient : une nappe tout de suite */
  M.cible=cible;M.tBascule=t;
}
/* tout ce qui doit sonner d'ici « jusqua » (en secondes de l'horloge du son) ; maintenant : pour ne fabriquer que le visage qu'on entend */
function musPlanifier(M,jusqua,maintenant){
  const E=M.E,niv=M.niv,col=M.mode==='colosse',L=M.mys,K=M.act;
  const mysOn=M.cible==='mys'||maintenant-M.tBascule<4,actOn=M.cible==='act'||maintenant-M.tBascule<2.5;
  /* ---- le mystère ---- */
  while(M.tAcc<jusqua){
    if(mysOn){const s=SUITES[col?3:niv],a=ACC[s[M.n%s.length]].map(m2f),d=24;
      E.nappe(M.tAcc,a,d,{lp1:260,lp:620+niv*130,a:6,r:7,g:0.04},L.loin);
      E.ton(M.tAcc,{f:a[0]*0.5,env:[[0,0],[4,1],[d-5,0.8],[d,0]],g:0.07,sat:2,lp:240},L.pres);M.dernNappe=M.tAcc;}
    M.n++;M.tAcc+=18;
  }
  while(M.tCoeur<jusqua){
    if(mysOn&&(niv>=1||col)){const g=col?0.3:0.15+niv*0.035;E.tambour(M.tCoeur,{f:78,d:0.5,g:g},L.pres);E.tambour(M.tCoeur+0.3,{f:66,d:0.55,g:g*0.75},L.pres);}
    M.tCoeur+=col?1.15:niv>=3?1.9:niv===2?2.3:2.8;
  }
  while(M.tVoix<jusqua){
    if(mysOn&&(niv>=2||col)){const n=niv>=3&&Math.random()<0.5?[m2f(62),m2f(63)]:[m2f(Math.random()<0.5?62:57)];E.choeur(M.tVoix,n,9,{voyelle:'ou',a:3.5,r:4,g:0.011},L.fond);}
    M.tVoix+=rnd(20,34);
  }
  while(M.tLoin<jusqua){if(mysOn)E.cloche(M.tLoin,m2f([38,45,50,41][Math.floor(Math.random()*4)]),{d:5.5,rapport:2.76,indice:1.8,g:0.03,a:0.01},L.fond);M.tLoin+=rnd(13,28)-niv*2;}
  while(M.tVent<jusqua){if(mysOn)E.bruit(M.tVent,{coul:'brun',bp:170,bq:1,env:[[0,0],[3,1],[7,0]],g:0.16},L.fond);M.tVent+=rnd(22,38);}
  /* ---- le combat (version 14 : Romain, 15 h 37 : « plus rythmé, plus d'action […] pas de la techno quand même, mais pas loin »).
     De l'électro-orchestral sombre, 140 à la minute (le colosse : 146). La mesure tourne toujours ; on ne la remplit que quand on
     l'entend. Quatre accords qui tournent (ré mineur, si bémol, do, la majeur). Une grosse caisse sur chaque temps, une caisse claire
     sur 2 et 4, un frottement en doubles-croches qui fait avancer ; une basse de synthé qui pulse en doubles-croches et qui « pompe »
     (elle se creuse sur chaque coup de grosse caisse) ; un arpège de synthé qui court sur l'accord ; des cuivres qui frappent à chaque
     accord ; toutes les huit mesures, une montée (la caisse claire en rafale, un souffle qui monte) et un grand coup sourd à la
     reprise. Rien au-dessus de 3 000 Hz, sauf le frottement, très bas. ---- */
  const tps=60/(col?146:140),q=tps/4,fort=col?1:[0.8,0.87,0.94,1][niv];
  const GR=[{b:38,a:[62,65,69,74]},{b:34,a:[58,62,65,70]},{b:36,a:[60,64,67,72]},{b:33,a:[57,61,64,69]}];
  const ARP=[0,1,2,3,2,1,0,1,2,3,2,1,0,2,1,3],POMPE=[0.3,0.6,0.85,1];
  while(M.tMes<jusqua){
    const t=M.tMes,c=GR[M.mes%4],monte=M.mes%8===7,reprise=M.mes%8===0&&M.mes>0;
    if(actOn){
      /* la grosse caisse : chaque temps (et un coup en plus avant le 4) */
      [[0,1],[1,0.85],[2,1],[2.75,0.45],[3,0.9]].forEach(b=>E.choc(t+b[0]*tps,{f:150,f2:46,d:0.22,g:0.42*b[1]*fort,sat:2.2},K.pres));
      /* la caisse claire sur 2 et 4 (un claquement mat, deux fois serré) ; dans la montée, une rafale qui grossit */
      if(!monte)[1,3].forEach(b=>{E.tambour(t+b*tps,{f:190,d:0.13,g:0.16*fort},K.pres);[0,0.012,0.024].forEach(u=>E.bruit(t+b*tps+u,{bp:1700,bq:0.8,env:E.perc(0.001,0.09),g:0.085*fort},K.pres));});
      else for(let k=0;k<16;k++){const u=t+k*q,g=(0.03+0.11*k/15)*fort;E.tambour(u,{f:180+k*4,d:0.09,g:g*1.2},K.pres);E.bruit(u,{bp:1500+k*60,bq:0.8,env:E.perc(0.001,0.07),g:g},K.pres);}
      /* le frottement en doubles-croches (filtré, très bas) */
      for(let k=0;k<16;k++)E.bruit(t+k*q,{bp:2700,bq:1.4,env:E.perc(0.001,k%2?0.025:0.045),g:(k%4===2?0.05:0.028)*fort},K.pres);
      /* la basse de synthé qui pulse et qui pompe */
      for(let k=0;k<16;k++){const n=c.b+12+(k%8===6?12:0),g=0.085*POMPE[k%4]*fort;
        E.ton(t+k*q,{type:'sawtooth',f:m2f(n),det:-7,env:[[0,0],[0.004,1],[q*0.85,0.4],[q,0]],g:g,lp:monte?420+k*40:520,lq:3,sat:1.6},K.pres);
        E.ton(t+k*q,{type:'square',f:m2f(n-12),env:[[0,0],[0.004,1],[q*0.9,0]],g:g*0.55,lp:260},K.pres);}
      /* l'arpège qui court sur l'accord */
      for(let k=0;k<16;k++)E.ton(t+k*q,{type:'square',f:m2f(c.a[ARP[k]]),env:[[0,0],[0.003,1],[q*0.8,0.2],[q,0]],g:0.024*(k%4===0?1:0.75)*fort,lp:monte?1200+k*80:1500,lq:4},K.loin);
      /* les cuivres qui frappent à chaque accord (deux coups : le temps, et le « et » du 2) */
      [[0,0.5],[1.5,0.32]].forEach(b=>[c.b+12,c.b+19,c.b+24].forEach((m,k)=>E.ton(t+b[0]*tps,{type:'sawtooth',f:m2f(m),det:k*6-6,env:[[0,0],[0.01,1],[0.18,0.35],[0.35,0]],g:0.06*b[1]*fort,sat:1.4,filtres:[{type:'lowpass',f:500,pts:[[0.03,1600],[0.3,500]],q:1.3}]},K.loin)));
      /* la montée : un souffle qui monte toute la mesure */
      if(monte)E.bruit(t,{coul:'rose',filtres:[{type:'bandpass',f:300,pts:[[4*tps,2400]],q:1.2}],env:[[0,0],[4*tps*0.95,1],[4*tps,0]],g:0.12*fort},K.loin);
      /* la reprise : un grand coup sourd */
      if(reprise){E.choc(t,{f:90,f2:30,d:0.6,g:0.55*fort,sat:3},K.pres);E.bruit(t,{coul:'brun',lp:300,env:[[0,0],[0.01,1],[1.4,0]],g:0.3*fort},K.loin);}
    }
    M.mes++;M.tMes+=4*tps;
  }
}
/* en direct : démarrer, suivre le jeu (la vague, le colosse, dans l'ombre ou à découvert), arrêter */
function musique(on){
  if(!A)return;
  if(!on){
    if(!MUS)return;const M=MUS,t=AC.currentTime;MUS=null;clearInterval(musInt);musInt=null;
    /* (chaque musique a sa prise à elle : on la baisse, puis on la débranche ; la suivante peut démarrer tout de suite) */
    M.prise.couper(t,0.5);
    setTimeout(()=>{M.src.forEach(o=>{try{o.stop();}catch(e){}});M.prise.lacher();},3000);return;
  }
  if(MUS)return;
  const t=AC.currentTime,pm=prise(A,t,'mus',EQ_MUS);
  MUS=musDebut(A,pm,t+0.05,NIV.musique||1,NIV.musAction||1);MUS.prise=pm.base;
  const tic=()=>{
    if(!MUS||AC.state!=='running')return;
    const M=MUS,now=AC.currentTime,jeu=etatJeu==='jeu'&&phase==='vague';
    M.mode=jeu&&G.some(g=>g.type==='colosse'&&vivant(g))?'colosse':'calme';
    M.niv=musNiveau();
    /* (version 12, Romain, 15 h 05) le combat seulement quand on s'est fait repérer par un groupe en colère (ou le colosse enragé) et
       qu'on n'est pas dans l'ombre ; une embuscade réussie ne change rien. Il tient cinq secondes après le dernier regard ; l'ombre le
       coupe tout de suite (le mystère revient doucement). */
    /* (version 13 : Romain a essayé, les chiens lui couraient après et la musique ne changeait pas : ils n'étaient pas « en colère ».
       Maintenant : dès qu'un golem le voit, hors de l'ombre.) */
    if(jeu&&!P.ombre&&(nVoient>0||G.some(g=>g.type==='colosse'&&g.enrage&&vivant(g))))M.tChaud=now;
    if(!enPause)musBascule(M,jeu&&!P.ombre&&now-(M.tChaud||-99)<5?'act':'mys',now);
    musPlanifier(M,now+1.2,now);
  };
  musInt=setInterval(tic,300);tic();
}

/* pour les essais (tests/sons.py) : fabriquer un son ou une minute de musique hors ligne, et rendre les échantillons */
window.__son={joues:JOUES,erreurs:ERR,etat:()=>({ac:AC?AC.state:null,musique:MUS?{mode:MUS.mode,niv:MUS.niv,visage:MUS.cible}:null,assourdi:ASSOURDI,boule:!!BOULE}),noms:()=>Object.keys(S).concat(['boule']),sorte:sorteDe,
  rendre(nom,dur,type,sansNiv){
    const sr=32000,c=new OfflineAudioContext(1,Math.ceil(sr*dur),sr),A0=A,P0=PR;
    A=window.Moteur(c,{volume:VOL,horsLigne:true});PR=prise(A,0,null,EQ_SONS);
    try{
      const gn=typeof sansNiv==='number'?sansNiv:sansNiv?1:(NIV[nom]||1);     /* (un nombre : ce niveau-là, pour le réglage en plusieurs passes) */
      if(nom==='boule'){const s1=c.createBufferSource(),s2=c.createBufferSource(),lp=c.createBiquadFilter(),bp=c.createBiquadFilter(),g1=c.createGain(),g2=c.createGain(),v=c.createGain();
        s1.buffer=A.brun;s1.loop=true;s2.buffer=A.rose;s2.loop=true;s2.playbackRate.value=0.6;lp.type='lowpass';lp.frequency.value=BOULE_R.lp;bp.type='bandpass';bp.frequency.value=BOULE_R.bp;bp.Q.value=1.4;
        g1.gain.value=BOULE_R.g1;g2.gain.value=BOULE_R.g2;v.gain.value=gn;s1.connect(lp);lp.connect(g1);g1.connect(v);s2.connect(bp);bp.connect(g2);g2.connect(v);v.connect(PR.sec);s1.start();s2.start();}
      else{const so=SORTE[sorteDe(nom)];S[nom](0.05,A.bus(PR,{g:gn,rev:so.rev,grotte:so.gr}),type?{type:type}:null);}
    }finally{A=A0;PR=P0;}
    return c.startRendering().then(b=>Array.from(b.getChannelData(0)));
  },
  /* mode : 'calme' (le mystère), 'action' (le combat), 'colosse' (le combat du colosse), 'colosseOmbre' (le colosse, dans l'ombre) */
  musique(mode,niv,dur,sansNiv){
    const sr=32000,c=new OfflineAudioContext(1,Math.ceil(sr*dur),sr),E=window.Moteur(c,{volume:VOL,horsLigne:true}),
      M=musDebut(E,prise(E,0,'mus',EQ_MUS),0.05,sansNiv?1:(NIV.musique||1),sansNiv?1:(NIV.musAction||1));
    const act=mode==='action'||mode==='colosse';M.mode=mode.slice(0,7)==='colosse'?'colosse':'calme';M.niv=niv;
    if(act){fondu(M.act,M.na,0,0.01);fondu(M.mys,0,0,0.01);M.base.gain.setTargetAtTime(M.nm*0.35,0,0.01);M.cible='act';}
    musPlanifier(M,dur,-99);
    return c.startRendering().then(b=>Array.from(b.getChannelData(0)));
  }};
return {initSon,son,sonColere,majSon,musique,couperSon};
})();
const initSon=SON.initSon,son=SON.son,sonColere=SON.sonColere,majSon=SON.majSon,musique=SON.musique,couperSon=SON.couperSon;

/* ===== monde3d ===== */
const MONDE_DATA={"dx":2.0,"cpas":0.1,"cnx":380,"cny":240,"x0":0.0,"y0":-1.0,"mur":"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtNzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Ny0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUE3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX1zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5uRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5GbpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6Wvubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubmvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3NzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fXr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX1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w8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8O5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6Wvubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubmvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+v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fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX1zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXNzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3NpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9paWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUE3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3NzctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA","dobs":"//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////37+ff29fX19fX19fX29/n7/f/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9+/n39vX19fX19fX19vf5+/3//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////fr39PHv7uzr6+vr6+vr6+zu7/H09/r9//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////369/Tx7+7s6+vr6+vr6+vs7u/x9Pf6/f///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////fj08e3q6OXk4uHh4eHh4eHh4uTl6Ort8fT4/f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////349PHt6ujl5OLh4eHh4eHh4eLk5ejq7fH0+P3//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////vn07+vn5OHe3NrY2NfX19fX19jY2tze4eTn6+/0+f7///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////759O/r5+Th3tza2NjX19fX19fY2Nrc3uHk5+vv9Pn+//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////v18Ovm4t7a19TS0M/Ozc3Nzc3Nzs/Q0tTX2t7i5uvw9fv////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////79fDr5uLe2tfU0tDPzs3Nzc3Nzc7P0NLU19re4ubr8PX7///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////58+3o4t3Z1dHOy8jGxcTDw8PDw8PExcbIy87R1dnd4ujt8/n/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////+fPt6OLd2dXRzsvIxsXEw8PDw8PDxMXGyMvO0dXZ3eLo7fP5////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////+PHr5d/a1dDMyMTBvry7urm5ubm5ubq7vL7BxMjM0NXa3+Xr8fj///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////jx6+Xf2tXQzMjEwb68u7q5ubm5ubm6u7y+wcTIzNDV2t/l6/H4//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////fx6uPd19HMx8O+u7e1srGwr6+vr6+vsLGytbe7vsPHzNHX3ePq8ff////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////38erj3dfRzMfDvru3tbKxsK+vr6+vr7CxsrW3u77Dx8zR193j6vH3///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////38Oni3NXPycS+urWxrqupp6alpaWlpaWmp6mrrrG1ur7Eyc/V3OLp8Pf/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9/Dp4tzVz8nEvrq1sa6rqaempaWlpaWlpqepq66xtbq+xMnP1dzi6fD3//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////37+ff29fX19fX19fX19fX19fX19fX19fX29/n7/f//////////////////////////////////////////9/Dp4tvUzsfBu7axrKikoZ+dnJubm5ubm5ydn6GkqKyxtrvBx87U2+Lp8Pf///////////////////////////////////////////////////////////////////////////////////////////////////////////////////fw6eLb1M7Hwbu2sayopKGfnZybm5ubm5ucnZ+hpKissba7wcfO1Nvi6fD3///////////////////////////////////////////9+/n39vX19fX19fX19fX19fX19fX19fX19vf5+/3//////////////////////////////////////////////////////////////////////////////////////////////////////////fr39PHv7uzr6+vr6+vr6+vr6+vr6+vr6+vr6+zu7/H09/r9//////////////////////////////////////jx6eLb1M3Gv7mzraijn5uYlZOSkZGRkZGRkpOVmJufo6its7m/xs3U2+Lp8fj////////////////////////////////////////////////////////////////////////////////////////////////////////////////48eni29TNxr+5s62oo5+bmJWTkpGRkZGRkZKTlZibn6OorbO5v8bN1Nvi6fH4//////////////////////////////////////369/Tx7+7s6+vr6+vr6+vr6+vr6+vr6+vr6+vs7u/x9Pf6/f///////////////////////////////////////////////////////////////////////////////////////////////////fj08e3q6OXk4uHh4eHh4eHh4eHh4eHh4eHh4eHh4uTl6Ort8fT4/f/////////////////////////////////58eri29TNxr+4sauloJqWko6LiYiHh4eHh4eIiYuOkpaaoKWrsbi/xs3U2+Lq8fn/////////////////////////////////////////////////////////////////////////////////////////////////////////////+fHq4tvUzca/uLGrpaCalpKOi4mIh4eHh4eHiImLjpKWmqClq7G4v8bN1Nvi6vH5//////////////////////////////////349PHt6ujl5OLh4eHh4eHh4eHh4eHh4eHh4eHh4eLk5ejq7fH0+P3//////////////////////////////////////////////////////////////////////////////////////////////vn07+vn5OHe3NrY2NfX19fX19fX19fX19fX19fX19jY2tze4eTn6+/0+f7/////////////////////////////+/Pr49zUzca/uLGqo52Xko2JhYJ/fn19fX19fX5/goWJjZKXnaOqsbi/xs3U3OPr8/v///////////////////////////////////////////////////////////////////////////////////////////////////////////vz6+Pc1M3Gv7ixqqOdl5KNiYWCf359fX19fX1+f4KFiY2Sl52jqrG4v8bN1Nzj6/P7//////////////////////////////759O/r5+Th3tza2NjX19fX19fX19fX19fX19fX19fY2Nrc3uHk5+vv9Pn+//////////////////////////////////////////////////////////////////////////////////////////v18Ovm4t7a19TS0M/Ozc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzs/Q0tTX2t7i5uvw9fv///////////////////////////717eXd1c7Gv7ixqqOclY+JhH97eHZ0c3Nzc3NzdHZ4e3+EiY+VnKOqsbi/xs7V3eXt9f7////////////////////////////////////////////////////////////////////////////////////////////////////////+9e3l3dXOxr+4saqjnJWPiYR/e3h2dHNzc3Nzc3R2eHt/hImPlZyjqrG4v8bO1d3l7fX+///////////////////////////79fDr5uLe2tfU0tDPzs3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc7P0NLU19re4ubr8PX7///////////////////////////////////////////////////////////////////////////////////////58+3o4t3Z1dHOy8jGxcTDw8PDw8PDw8PDw8PDw8PDw8PExcbIy87R1dnd4ujt8/n/////////////////////////+fDo39fPx7+4saqjnJSOh4F7d3JvbGppaWlpaWlqbG9yd3uBh46UnKOqsbi/x8/X3+jw+f////////////////////////////////////////////////////////////////////////////////////////////////////////nw6N/Xz8e/uLGqo5yUjoeBe3dyb2xqaWlpaWlpamxvcnd7gYeOlJyjqrG4v8fP19/o8Pn/////////////////////////+fPt6OLd2dXRzsvIxsXEw8PDw8PDw8PDw8PDw8PDw8PDxMXGyMvO0dXZ3eLo7fP5////////////////////////////////////////////////////////////////////////////////////+PHr5d/a1dDMyMTBvry7urm5ubm5ubm5ubm5ubm5ubm5ubq7vL7BxMjM0NXa3+Xr8fj///////////////////////306+La0cnBubGqo5yUjYZ/eXNuaWViYF9fX19fX2BiZWluc3l/ho2UnKOqsbnBydHa4uv0/f/////////////////////////////////////////////////////////////////////////////////////////////////////99Ovi2tHJwbmxqqOclI2Gf3lzbmllYmBfX19fX19gYmVpbnN5f4aNlJyjqrG5wcnR2uLr9P3///////////////////////jx6+Xf2tXQzMjEwb68u7q5ubm5ubm5ubm5ubm5ubm5ubm6u7y+wcTIzNDV2t/l6/H4//////////////////////////////////////////////////////////////////////////////////fx6uPd19HMx8O+u7e1srGwr6+vr6+vr6+vr6+vr6+vr6+vsLGytbe7vsPHzNHX3ePq8ff/////////////////////+O/m3dXMxLuzq6OclI2Gf3hxa2VgXFlWVVVVVVVVVllcYGVrcXh/ho2UnKOrs7vEzNXd5u/4//////////////////////////////////////////////////////////////////////////////////////////////////////jv5t3VzMS7s6ujnJSNhn94cWtlYFxZVlVVVVVVVVZZXGBla3F4f4aNlJyjq7O7xMzV3ebv+P/////////////////////38erj3dfRzMfDvru3tbKxsK+vr6+vr6+vr6+vr6+vr6+vr7CxsrW3u77Dx8zR193j6vH3///////////////////////////////////////////////////////////////////////////////48eni3NXPycS+urWxrqupp6alpaWlpaWlpaWlpaWlpaWlpaWmp6mrrrG1ur7Eyc/V3OLp8fj///////////////////306+LZ0Me+tq2lnZWOhn94cWpjXVdTT0xLS0tLS0tMT1NXXWNqcXh/ho6VnaWttr7H0Nni6/T9///////////////////////////////////////////////////////////////////////////////////////////////////99Ovi2dDHvratpZ2VjoZ/eHFqY11XU09MS0tLS0tLTE9TV11janF4f4aOlZ2lrba+x9DZ4uv0/f//////////////////+PHp4tzVz8nEvrq1sa6rqaempaWlpaWlpaWlpaWlpaWlpaWlpqepq66xtbq+xMnP1dzi6fH4////////////////////////////////////////////////////////////////////////////+fHq4tvUzsfBu7axrKikoZ+dnJubm5ubm5ubm5ubm5ubm5ubm5ydn6GkqKyxtrvBx87U2+Lq8fn/////////////////+vHn3tXMw7qxqKCXj4d/eHFqY1xVT0pGQ0FBQUFBQUNGSk9VXGNqcXh/h4+XoKixusPM1d7n8fr///////////////////////////////////////////////////////////////////////////////////////////////////rx597VzMO6saigl4+Hf3hxamNcVU9KRkNBQUFBQUFDRkpPVVxjanF4f4ePl6CosbrDzNXe5/H6//////////////////nx6uLb1M7Hwbu2sayopKGfnZybm5ubm5ubm5ubm5ubm5ubm5ucnZ+hpKissba7wcfO1Nvi6vH5//////////////////////////////////////////////////////////////////////////vz6+Pc1M3Gv7mzraijn5uYlZOSkZGRkZGRkZGRkZGRkZGRkZGRkpOVmJufo6its7m/xs3U3OPr8/v////////////////37eTa0ci+tayjmpKJgXlxamNcVU5HQTw5Nzc3Nzc3OTxBR05VXGNqcXmBiZKao6y1vsjR2uTt9///////////////////////////////////////////////////////////////////////////////////////////////////9+3k2tHIvrWso5qSiYF5cWpjXFVOR0E8OTc3Nzc3Nzk8QUdOVVxjanF5gYmSmqOstb7I0drk7ff////////////////78+vj3NTNxr+5s62oo5+bmJWTkpGRkZGRkZGRkZGRkZGRkZGRkZKTlZibn6OorbO5v8bN1Nzj6/P7///////////////////////////////////////////////////////////////////////+9e3l3dXOxr+4sauloJqWko6LiYiHh4eHh4eHh4eHh4eHh4eHh4eIiYuOkpaaoKWrsbi/xs7V3eXt9f7//////////////fTq4dfOxLuxqJ+WjYR7c2tjXFVOR0A5My8tLS0tLS0vMzlAR05VXGNrc3uEjZafqLG7xM7X4er0/f////////////////////////////////////////////////////////////////////////////////////////////////306uHXzsS7saiflo2Ee3NrY1xVTkdAOTMvLS0tLS0tLzM5QEdOVVxja3N7hI2Wn6ixu8TO1+Hq9P3//////////////vXt5d3Vzsa/uLGrpaCalpKOi4mIh4eHh4eHh4eHh4eHh4eHh4eHiImLjpKWmqClq7G4v8bO1d3l7fX+//////////////////////////////////////////////////////////////////////nw6N/Xz8e/uLGqo52Xko2JhYJ/fn19fX19fX19fX19fX19fX19fX5/goWJjZKXnaOqsbi/x8/X3+jw+f/////////////78eje1MvBt66km5KJf3duZV1VTkdAOTErJiMjIyMjIyYrMTlAR05VXWVud3+JkpukrrfBy9Te6PH7////////////////////////////////////////////////////////////////////////////////////////////////+/Ho3tTLwbeupJuSiX93bmVdVU5HQDkxKyYjIyMjIyMmKzE5QEdOVV1lbnd/iZKbpK63wcvU3ujx+//////////////58Ojf18/Hv7ixqqOdl5KNiYWCf359fX19fX19fX19fX19fX19fX1+f4KFiY2Sl52jqrG4v8fP19/o8Pn////////////////////////////////////////////////////////////////////99Ovi2tHJwbmxqqOclY+JhH97eHZ0c3Nzc3Nzc3Nzc3Nzc3Nzc3NzdHZ4e3+EiY+VnKOqsbnBydHa4uv0/f////////////nv5dzSyL61q6GYjoV7cmlgV09HQDkxKiMdGRkZGRkZHSMqMTlAR09XYGlye4WOmKGrtb7I0tzl7/n////////////////////////////////////////////////////////////////////////////////////////////////57+Xc0si+tauhmI6Fe3JpYFdPR0A5MSojHRkZGRkZGR0jKjE5QEdPV2BpcnuFjpihq7W+yNLc5e/5/////////////fTr4trRycG5saqjnJWPiYR/e3h2dHNzc3Nzc3Nzc3Nzc3Nzc3Nzc3R2eHt/hImPlZyjqrG5wcnR2uLr9P3///////////////////////////////////////////////////////////////////jv5t3VzMS7s6ujnJSOh4F7d3JvbGppaWlpaWlpaWlpaWlpaWlpaWlqbG9yd3uBh46UnKOrs7vEzNXd5u/4////////////9+7k2tDGvLKpn5WLgnhvZVxTSkE5MSojHBUQDw8PDxAVHCMqMTlBSlNcZW94gouVn6myvMbQ2uTu9/////////////////////////////////////////////////////////////////////////////////////////////////fu5NrQxryyqZ+Vi4J4b2VcU0pBOTEqIxwVEA8PDw8QFRwjKjE5QUpTXGVveIKLlZ+psrzG0Nrk7vf////////////47+bd1czEu7Oro5yUjoeBe3dyb2xqaWlpaWlpaWlpaWlpaWlpaWlpamxvcnd7gYeOlJyjq7O7xMzV3ebv+P/////////////////////////////////////////////////////////////////99Ovi2dDHvratpZ2VjoZ/eXNuaWViYF9fX19fX19fX19fX19fX19fX2BiZWluc3l/ho6VnaWttr7H0Nni6/T9///8+vj39vX17OLYz8W7saedk4l/dmxiWU9GPDMrIxwVDgcFBQUFBw4VHCMrMzxGT1libHZ/iZOdp7G7xc/Y4uz2////////////////////////////////////////////////////////////////////////////////////////////////9uzi2M/Fu7GnnZOJf3ZsYllPRjwzKyMcFQ4HBQUFBQcOFRwjKzM8Rk9ZYmx2f4mTnaexu8XP2OLs9fX29/j6/P///fTr4tnQx762raWdlY6Gf3lzbmllYmBfX19fX19fX19fX19fX19fX19gYmVpbnN5f4aOlZ2lrba+x9DZ4uv0/f////////////////////////////////////////////////////////////////rx597VzMO6saigl4+Hf3hxa2VgXFlWVVVVVVVVVVVVVVVVVVVVVVVVVllcYGVrcXh/h4+XoKixusPM1d7n8fr49fPw7u3s6+vr4djOxLqwppySiH50amBWTEM5LyYdFQ4HAAAAAAAABw4VHSYvOUNMVmBqdH6IkpymsLrEztjh6/X////////////////////////////////////////////////////////////////////////////////////////////////16+HYzsS6sKackoh+dGpgVkxDOS8mHRUOBwAAAAAAAAcOFR0mLzlDTFZganR+iJKcprC6xM7Y4evr6+zt7vDz9fj68efe1czDurGooJePh394cWtlYFxZVlVVVVVVVVVVVVVVVVVVVVVVVVZZXGBla3F4f4ePl6CosbrDzNXe5/H6////////////////////////////////////////////////////////////////9+3k2tHIvrWso5qSiYF5cWpjXVdTT0xLS0tLS0tLS0tLS0tLS0tLS0tMT1NXXWNqcXmBiZKao6y1vsjR2uTt8u/s6ebl4+Lh4eHh183Dua+lm5GHfXNpX1VLQTctIxkQBwAAAAAAAAAABxAZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZEAcAAAAAAAAAAAcQGSMtN0FLVV9pc32HkZulr7nDzdfh4eHh4uPl5uns7/Lt5NrRyL61rKOakomBeXFqY11XU09MS0tLS0tLS0tLS0tLS0tLS0tLTE9TV11janF5gYmSmqOstb7I0drk7ff///////////////////////////////////////////////////////////////306uHXzsS7saiflo2Ee3NrY1xVT0pGQ0FBQUFBQUFBQUFBQUFBQUFBQUNGSk9VXGNrc3uEjZafqLG7xM7X4erp5eLf3dvZ2NfX19fXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN19fX19fY2dvd3+Ll6erh187Eu7Gon5aNhHtza2NcVU9KRkNBQUFBQUFBQUFBQUFBQUFBQUFDRkpPVVxja3N7hI2Wn6ixu8TO1+Hq9P3/////////////////////////////////////////////////////////////+/Ho3tTLwbeupJuSiX93bmVdVU5HQTw5Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3OTxBR05VXWVud3+JkpukrrfBy9Te5ODc2dbT0c/Ozc3Nzc3Nw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83Nzc3Nzc7P0dPW2dzg5N7Uy8G3rqSbkol/d25lXVVOR0E8OTc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzk8QUdOVV1lbnd/iZKbpK63wcvU3ujx+//////////////////////////////////////////////////////////////57+Xc0si+tauhmI6Fe3JpYFdPR0A5My8tLS0tLS0tLS0tLS0tLS0tLS0vMzlAR09XYGlye4WOmKGrtb7I0tzb19PPzMnHxcTDw8PDw8PDua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDw8PDw8PDxMXHyczP09fb3NLIvrWroZiOhXtyaWBXT0dAOTMvLS0tLS0tLS0tLS0tLS0tLS0tLzM5QEdPV2BpcnuFjpihq7W+yNLc5e/5//////////////////////////////////////////////////////////////fu5NrQxryyqZ+Vi4J4b2VcU0pBOTErJiMjIyMjIyMjIyMjIyMjIyMjIyYrMTlBSlNcZW94gouVn6myvMbQ19LOysbCwL27urm5ubm5ubm5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6Wvubm5ubm5ubm6u73AwsbKztLX0Ma8sqmflYuCeG9lXFNKQTkxKyYjIyMjIyMjIyMjIyMjIyMjIyMmKzE5QUpTXGVveIKLlZ+psrzG0Nrk7vf/////////////////////////////////////////////////////////////9uzi2M/Fu7GnnZOJf3ZsYllPRjwzKyMdGRkZGRkZGRkZGRkZGRkZGRkZHSMrMzxGT1libHZ/iZOdp7G7xc/OycXAvLm2tLKwr6+vr6+vr6+vpZuRh31zaV9VS0E3LSMZEAcAAAAAAAAAAAcQGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGRAHAAAAAAAAAAAHEBkjLTdBS1VfaXN9h5Gbpa+vr6+vr6+vr7CytLa5vMDFyc7Pxbuxp52TiX92bGJZT0Y8MysjHRkZGRkZGRkZGRkZGRkZGRkZGR0jKzM8Rk9ZYmx2f4mTnaexu8XP2OLs9v/////////////////////////////////////////////////////////////16+HYzsS6sKackoh+dGpgVkxDOS8mHRUQDw8PDw8PDw8PDw8PDw8PDxAVHSYvOUNMVmBqdH6IkpymsLrEysXAvLezsKyqqKalpaWlpaWlpaamnJKIfnRqYFZMQzkvJh0VDgcAAAAAAAAHDhUdJi85Q0xWYGp0foiSnKawusTO2OHr9f////////////////////////////////////////////////////////////////////////////////////////////////Xr4djOxLqwppySiH50amBWTEM5LyYdFQ4HAAAAAAAABw4VHSYvOUNMVmBqdH6IkpympqWlpaWlpaWlpqiqrLCzt7zAxcrEurCmnJKIfnRqYFZMQzkvJh0VEA8PDw8PDw8PDw8PDw8PDw8QFR0mLzlDTFZganR+iJKcprC6xM7Y4ev1//////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZEAcFBQUFBQUFBQUFBQUFBQUFBxAZIy03QUtVX2lzfYeRm6WvucPCvbizrqqmo6CenJubm5ubm5ubnJ6dk4l/dmxiWU9GPDMrIxwVDgcFBQUFBw4VHCMrMzxGT1libHZ/iZOdp7G7xc/Y4uz2////////////////////////////////////////////////////////////////////////////////////////////////9uzi2M/Fu7GnnZOJf3ZsYllPRjwzKyMcFQ4HBQUFBQcOFRwjKzM8Rk9ZYmx2f4mTnZ6cm5ubm5ubm5ucnqCjpqqus7i9wsO5r6WbkYd9c2lfVUtBNy0jGRAHBQUFBQUFBQUFBQUFBQUFBQcQGSMtN0FLVV9pc32HkZulr7nDzdfh6/X/////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5wLq0r6qmoZ2ZlpSSkZGRkZGRkZGSlJaVi4J4b2VcU0pBOTEqIxwVEA8PDw8QFRwjKjE5QUpTXGVveIKLlZ+psrzG0Nrk7vf////////////////////////////////////////////////////////////////////////////////////////////////37uTa0Ma8sqmflYuCeG9lXFNKQTkxKiMcFRAPDw8PEBUcIyoxOUFKU1xlb3iCi5WWlJKRkZGRkZGRkZKUlpmdoaaqr7S6wLmvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7m4sqymoZ2YlJCNioiHh4eHh4eHh4iKjZCOhXtyaWBXT0dAOTEqIx0ZGRkZGRkdIyoxOUBHT1dgaXJ7hY6Yoau1vsjS3OXv+f////////////////////////////////////////////////////////////////////////////////////////////////nv5dzSyL61q6GYjoV7cmlgV09HQDkxKiMdGRkZGRkZHSMqMTlAR09XYGlye4WOkI2KiIeHh4eHh4eHiIqNkJSYnaGmrLK4ua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1//////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvuLGqpJ6ZlI+Lh4OBf319fX19fX19f4GDh4uJf3duZV1VTkdAOTErJiMjIyMjIyYrMTlAR05VXWVud3+JkpukrrfBy9Te6PH7////////////////////////////////////////////////////////////////////////////////////////////////+/Ho3tTLwbeupJuSiX93bmVdVU5HQDkxKyYjIyMjIyMmKzE5QEdOVV1lbnd/iYuHg4F/fX19fX19fX1/gYOHi4+UmZ6kqrG4r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X/////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+xqqOclpCLhoJ9end1c3Nzc3Nzc3N1d3p9goaEe3NrY1xVTkdAOTMvLS0tLS0tLzM5QEdOVVxja3N7hI2Wn6ixu8TO1+Hq9Pj8//////////////////////////////////////////////////////////////////////////////////////////////z49Orh187Eu7Gon5aNhHtza2NcVU5HQDkzLy0tLS0tLS8zOUBHTlVcY2tze4SGgn16d3Vzc3Nzc3Nzc3V3en2ChouQlpyjqrGvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr6qjnJWOiIJ9eXRwbWtpaWlpaWlpaWttcHR5fYKBeXFqY1xVTkdBPDk3Nzc3Nzc5PEFHTlVcY2pxeYGJkpqjrLW+yNHa5Ons7/L2+v////////////////////////////////////////////////////////////////////////////////////////r28u/s6eTa0ci+tayjmpKJgXlxamNcVU5HQTw5Nzc3Nzc3OTxBR05VXGNqcXmBgn15dHBta2lpaWlpaWlpa21wdHl9goiOlZyjqq+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1//////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6Wqo5yUjYeAenVwa2dkYWBfX19fX19gYWRna3B1eoB/eHFqY1xVT0pGQ0FBQUFBQUNGSk9VXGNqcXh/h4+XoKixusPM1dvd3+Ll6e3y9vv///////////////////////////////////////////////////////////////////////////////////v28u3p5eLf3dvVzMO6saigl4+Hf3hxamNcVU9KRkNBQUFBQUFDRkpPVVxjanF4f4B6dXBrZ2RhYF9fX19fX2BhZGdrcHV6gIeNlJyjqqWbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X/////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5GbpaOclI2Gf3hybGdiXlpXVlVVVVVVVVZXWl5iZ2xyeH9/eHFqY11XU09MS0tLS0tLTE9TV11janF4f4aOlZ2lrba+x87P0dPW2dzg5Ont8vf8//////////////////////////////////////////////////////////////////////////////z38u3p5ODc2dbT0c/Ox762raWdlY6Gf3hxamNdV1NPTEtLS0tLS0xPU1ddY2pxeH9/eHJsZ2JeWldWVVVVVVVVVldaXmJnbHJ4f4aNlJyjpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZuknJWNhn94cWpkXllVUU5MS0tLS0tLTE5RVVleZGpxeH9/eHFrZWBcWVZVVVVVVVVWWVxgZWtxeH+GjZSco6uzu8PDxMXHyczP09fb4OTp7/T6///////////////////////////////////////////////////////////////////////////69O/p5ODb19PPzMnHxcTDw7uzq6OclI2Gf3hxa2VgXFlWVVVVVVVVVllcYGVrcXh/f3hxamReWVVRTkxLS0tLS0tMTlFVWV5kanF4f4aNlZykm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1//////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm56Wjod/eHFqY1xWUUxIREJBQUFBQUFCREhMUVZcY2pxeH9/eXNuaWViYF9fX19fX2BiZWluc3l/ho2UnKOqsbm5ubm6u73AwsbKztLX3OHm7PL4////////////////////////////////////////////////////////////////////////+PLs5uHc19LOysbCwL27urm5ubmxqqOclI2Gf3lzbmllYmBfX19fX19gYmVpbnN5f394cWpjXFZRTEhEQkFBQUFBQUJESExRVlxjanF4f4eOlp6bkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X/////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5GbmZCIgHhxamNcVU5IQz87ODc3Nzc3Nzg7P0NITlVcY2pxeICBe3dyb2xqaWlpaWlpamxvcnd7gYeOlJyjqq+vr6+vr7CytLa5vMDFyc7T2N7k6vH4//////////////////////////////////////////////////////////////////////jx6uTe2NPOycXAvLm2tLKwr6+vr6+vqqOclI6HgXt3cm9samlpaWlpaWpsb3J3e4GAeHFqY1xVTkhDPzs4Nzc3Nzc3ODs/Q0hOVVxjanF4gIiQmZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZuUi4J6cmpjXFVOR0A6NjEuLS0tLS0tLjE2OkBHTlVcY2pyeoKEf3t4dnRzc3Nzc3N0dnh7f4SJj5Wco6WlpaWlpaWlpqiqrLCzt7zAxcrQ1tzj6fD3///////////////////////////////////////////////////////////////////38Onj3NbQysXAvLezsKyqqKalpaWlpaWlpaOclY+JhH97eHZ0c3Nzc3NzdHZ4e3+EgnpyamNcVU5HQDo2MS4tLS0tLS0uMTY6QEdOVVxjanJ6gouUm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1//////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRmI+GfXVsZFxVTkdAOTItKCQjIyMjIyMkKC0yOUBHTlVcZGx1fYaJhYJ/fn19fX19fX5/goWJjZKXnZ6cm5ubm5ubm5ucnqCjpqqus7i9wsjO1dvi6fD3////////////////////////////////////////////////////////////////9/Dp4tvVzsjCvbizrqqmo6CenJubm5ubm5ubnJ6dl5KNiYWCf359fX19fX1+f4KFiYZ9dWxkXFVOR0A5Mi0oJCMjIyMjIyQoLTI5QEdOVVxkbHV9ho+YkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X/////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5GUi4J5cGdeVk5HQDkxKiQgGxkZGRkZGRsgJCoxOUBHTlZeZ3B5gouOi4mIh4eHh4eHiImLjpKWmpmWlJKRkZGRkZGRkZKUlpmdoaaqr7S6wMbN1Nvi6fD4//////////////////////////////////////////////////////////////jw6eLb1M3GwLq0r6qmoZ2ZlpSSkZGRkZGRkZGSlJaZmpaSjouJiIeHh4eHh4iJi46LgnlwZ15WTkdAOTEqJCAbGRkZGRkZGyAkKjE5QEdOVl5ncHmCi5SRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZCHfXRrYllRSEA5MSojHBYSDw8PDw8PEhYcIyoxOUBIUVlia3R9h5CVk5KRkZGRkZGSk5WYm5iUkI2KiIeHh4eHh4eHiIqNkJSYnaGmrLK4v8bN1Nvi6fH4///////////////////////////////////////////////////////////48eni29TNxr+4sqymoZ2YlJCNioiHh4eHh4eHh4iKjZCUmJuYlZOSkZGRkZGRkpOVkId9dGtiWVFIQDkxKiMcFhIPDw8PDw8SFhwjKjE5QEhRWWJrdH2HkJGHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1//////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRjYN6cGdeVUxDOjIqIxwVDgoFBQUFBQUKDhUcIyoyOkNMVV5ncHqDjZadnJubm5ubm5ydnpmUj4uHg4F/fX19fX19fX1/gYOHi4+UmZ6kqrG4v8bN1Nvj6vL6////////////////////////////////////////////////////////+vLq49vUzca/uLGqpJ6ZlI+Lh4OBf319fX19fX19f4GDh4uPlJmenZybm5ubm5ucnZaNg3pwZ15VTEM6MiojHBUOCgUFBQUFBQoOFRwjKjI6Q0xVXmdweoONkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X/////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5GKgXdtZFpRSD82LSQcFQ4HAAAAAAAAAAAHDhUcJC02P0hRWmRtd4GKlJ6mpaWlpaWlo5yWkIuGgn16d3Vzc3Nzc3Nzc3V3en2ChouQlpyjqrG4v8bN1dzk7PT8//////////////////////////////////////////////////////z07OTc1c3Gv7ixqqOclpCLhoJ9end1c3Nzc3Nzc3N1d3p9goaLkJaco6WlpaWlpaaelIqBd21kWlFIPzYtJBwVDgcAAAAAAAAAAAcOFRwkLTY/SFFaZG13gYqRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGRAHBQUFBQUFBQUFBQUFBQUFBQcQGSMtN0FLVV9pc32HkYh/dWthV05EOzEoIBYOBwAAAAAAAAAAAAAHDhYgKDE7RE5XYWt1f4iSnKavr6+vqqOclY6Ign15dHBta2lpaWlpaWlpa21wdHl9goiOlZyjqrG4v8bO1t7m7/f/////////////////////////////////////////////////////9+/m3tbOxr+4saqjnJWOiIJ9eXRwbWtpaWlpaWlpaWttcHR5fYKIjpWco6qvr6+vppySiH91a2FXTkQ7MSggFg4HAAAAAAAAAAAAAAcOFiAoMTtETldha3V/iJGHfXNpX1VLQTctIxkQBwUFBQUFBQUFBQUFBQUFBQUHEBkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1//////////////////////////////////////////////////////////////Xr4djOxLqwppySiH50amBWTEM5LyYdFRAPDw8PDw8PDw8PDw8PDw8PEBUdJi85Q0xWYGp0foiRh31zaWBWTEI4LiQbEgoAAAAAAAAAAAAAAAAKEhskLjhCTFZgaXN9h5Gbpa+4saqjnJSNh4B6dXBrZ2RhYF9fX19fX2BhZGdrcHV6gIeNlJyjqrG4wMjQ2OHp8vv///////////////////////////////////////////////////vy6eHY0MjAuLGqo5yUjYeAenVwa2dkYWBfX19fX19gYWRna3B1eoCHjZSco6qxuK+lm5GHfXNpYFZMQjguJBsSCgAAAAAAAAAAAAAAAAoSGyQuOEJMVmBpc32HkYh+dGpgVkxDOS8mHRUQDw8PDw8PDw8PDw8PDw8PDxAVHSYvOUNMVmBqdH6IkpymsLrEztjh6/X/////////////////////////////////////////////////////////////9uzi2M/Fu7GnnZOJf3ZsYllPRjwzKyMdGRkZGRkZGRkZGRkZGRkZGRkZHSMrMzxGT1libHZ/iZGHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7Kqo5yUjYZ/eHJsZ2JeWldWVVVVVVVVVldaXmJnbHJ4f4aNlJyjqrK6wsrT3OTt9v//////////////////////////////////////////////////9u3k3NPKwrqyqqOclI2Gf3hybGdiXlpXVlVVVVVVVVZXWl5iZ2xyeH+GjZSco6qyr6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRiX92bGJZT0Y8MysjHRkZGRkZGRkZGRkZGRkZGRkZGR0jKzM8Rk9ZYmx2f4mTnaexu8XP2OLs9v/////////////////////////////////////////////////////////////37uTa0Ma8sqmflYuCeG9lXFNKQTkxKyYjIyMjIyMjIyMjIyMjIyMjIyMmKzE5QUpTXGVveIKLkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvrKSclY2Gf3hxamReWVVRTkxLS0tLS0tMTlFVWV5kanF4f4aNlZykrLS9xc7X4Ony+v////////////////////////////////////////////////ry6eDXzsW9tKyknJWNhn94cWpkXllVUU5MS0tLS0tLTE5RVVleZGpxeH+GjZWcpKyvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5GLgnhvZVxTSkE5MSsmIyMjIyMjIyMjIyMjIyMjIyMjJisxOUFKU1xlb3iCi5WfqbK8xtDa5O73//////////////////////////////////////////////////////////////nv5dzSyL61q6GYjoV7cmlgV09HQDkzLy0tLS0tLS0tLS0tLS0tLS0tLS8zOUBHT1dgaXJ7hY6Rh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+mnpaOh394cWpjXFZRTEhEQkFBQUFBQUJESExRVlxjanF4f4eOlp6mr7jAydLb5O32////////////////////////////////////////////////9u3k29LJwLivpp6Wjod/eHFqY1xWUUxIREJBQUFBQUFCREhMUVZcY2pxeH+Hjpaepq+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkY6Fe3JpYFdPR0A5My8tLS0tLS0tLS0tLS0tLS0tLS0vMzlAR09XYGlye4WOmKGrtb7I0tzl7/n/////////////////////////////////////////////////////////////+/Ho3tTLwbeupJuSiX93bmVdVU5HQTw5Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3OTxBR05VXWVud3+JkpGHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulqqGZkIiAeHFqY1xVTkhDPzs4Nzc3Nzc3ODs/Q0hOVVxjanF4gIiQmaGqs7zFztfg6fL8//////////////////////////////////////////////zy6eDXzsW8s6qhmZCIgHhxamNcVU5IQz87ODc3Nzc3Nzg7P0NITlVcY2pxeICIkJmhqqWbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRkol/d25lXVVOR0E8OTc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzk8QUdOVV1lbnd/iZKbpK63wcvU3ujx+//////////////////////////////////////////////////////////////99Orh187Eu7Gon5aNhHtza2NcVU9KRkNBQUFBQUFBQUFBQUFBQUFBQUFDRkpPVVxja3N7hI2WkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WmnZSLgnpyamNcVU5HQDo2MS4tLS0tLS0uMTY6QEdOVVxjanJ6gouUnaaut8DK09zl7/j/////////////////////////////////////////////+O/l3NPKwLeupp2Ui4J6cmpjXFVOR0A6NjEuLS0tLS0tLjE2OkBHTlVcY2pyeoKLlJ2mpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5GWjYR7c2tjXFVPSkZDQUFBQUFBQUFBQUFBQUFBQUFBQ0ZKT1VcY2tze4SNlp+osbvEztfh6vT9///////////////////////////////////////////////////////////////37eTa0ci+tayjmpKJgXlxamNdV1NPTEtLS0tLS0tLS0tLS0tLS0tLS0xPU1ddY2pxeYGJkpqRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5GbpaGYj4Z9dWxkXFVOR0A5Mi0oJCMjIyMjIyQoLTI5QEdOVVxkbHV9ho+YoaqzvMbP2eLs9f/////////////////////////////////////////////17OLZz8a8s6qhmI+GfXVsZFxVTkdAOTItKCQjIyMjIyMkKC0yOUBHTlVcZGx1fYaPmKGlm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZqSiYF5cWpjXVdTT0xLS0tLS0tLS0tLS0tLS0tLS0tMT1NXXWNqcXmBiZKao6y1vsjR2uTt9/////////////////////////////////////////////////////////////////rx597VzMO6saigl4+Hf3hxa2VgXFlWVVVVVVVVVVVVVVVVVVVVVVVVVllcYGVrcXh/h4+Xm5GHfXNpYFZMQjguJBsSCgAAAAAAAAAAAAAAAAoSGyQuOEJMVmBpc32HkZulnZSLgnlwZ15WTkdAOTEqJCAbGRkZGRkZGyAkKjE5QEdOVl5ncHmCi5SdprC5wszW3+nz/P///////////////////////////////////////////PPp39bMwrmwpp2Ui4J5cGdeVk5HQDkxKiQgGxkZGRkZGRsgJCoxOUBHTlZeZ3B5gouUnaWbkYd9c2lgVkxCOC4kGxIKAAAAAAAAAAAAAAAAChIbJC44QkxWYGlzfYeRm5ePh394cWtlYFxZVlVVVVVVVVVVVVVVVVVVVVVVVVZZXGBla3F4f4ePl6CosbrDzNXe5/H6/////////////////////////////////////////////////////////////////fTr4tnQx762raWdlY6Gf3lzbmllYmBfX19fX19fX19fX19fX19fX19gYmVpbnN5f4aOlZ2ckoh/dWthV05EOzEoIBYOBwAAAAAAAAAAAAAHDhYgKDE7RE5XYWt1f4iSnKOZkId9dGtiWVFIQDkxKiMcFhIPDw8PDw8SFhwjKjE5QEhRWWJrdH2HkJmjrLbAydPd5vD6///////////////////////////////////////////68Obd08nAtqyjmZCHfXRrYllRSEA5MSojHBYSDw8PDw8PEhYcIyoxOUBIUVlia3R9h5CZo5ySiH91a2FXTkQ7MSggFg4HAAAAAAAAAAAAAAcOFiAoMTtETldha3V/iJKcnZWOhn95c25pZWJgX19fX19fX19fX19fX19fX19fYGJlaW5zeX+GjpWdpa22vsfQ2eLr9P3/////////////////////////////////////////////////////////////////+O/m3dXMxLuzq6OclI6HgXt3cm9samlpaWlpaWlpaWlpaWlpaWlpaWpsb3J3e4GHjpSco56UioF3bWRaUUg/Ni0kHBUOBwAAAAAAAAAABw4VHCQtNj9IUVpkbXeBipSeoJaNg3pwZ15VTEM6MiojHBUOCgUFBQUFBQoOFRwjKjI6Q0xVXmdweoONlqCqtL3H0dvl7vj///////////////////////////////////////////ju5dvRx720qqCWjYN6cGdeVUxDOjIqIxwVDgoFBQUFBQUKDhUcIyoyOkNMVV5ncHqDjZagnpSKgXdtZFpRSD82LSQcFQ4HAAAAAAAAAAAHDhUcJC02P0hRWmRtd4GKlJ6jnJSOh4F7d3JvbGppaWlpaWlpaWlpaWlpaWlpaWlqbG9yd3uBh46UnKOrs7vEzNXd5u/4///////////////////////////////////////////////////////////////////99Ovi2tHJwbmxqqOclY+JhH97eHZ0c3Nzc3Nzc3Nzc3Nzc3Nzc3NzdHZ4e3+EiY+VnKOqoJaNg3pwZ15VTEM6MiojHBUOCgUFBQUFBQoOFRwjKjI6Q0xVXmdweoONlqCelIqBd21kWlFIPzYtJBwVDgcAAAAAAAAAAAcOFRwkLTY/SFFaZG13gYqUnqiyu8XP2ePt9///////////////////////////////////////////9+3j2c/Fu7KonpSKgXdtZFpRSD82LSQcFQ4HAAAAAAAAAAAHDhUcJC02P0hRWmRtd4GKlJ6glo2DenBnXlVMQzoyKiMcFQ4KBQUFBQUFCg4VHCMqMjpDTFVeZ3B6g42WoKqjnJWPiYR/e3h2dHNzc3Nzc3Nzc3Nzc3Nzc3Nzc3R2eHt/hImPlZyjqrG5wcnR2uLr9P3////////////////////////////////////////////////////////////////////58Ojf18/Hv7ixqqOdl5KNiYWCf359fX19fX19fX19fX19fX19fX1+f4KFiY2Sl52jqqyjmZCHfXRrYllRSEA5MSojHBYSDw8PDw8PEhYcIyoxOUBIUVlia3R9h5CZo5ySiH91a2FXTkQ7MSggFg4HAAAAAAAAAAAAAAcOFiAoMTtETldha3V/iJKcprC6xM7Y4uz2///////////////////////////////////////////27OLYzsS6sKackoh/dWthV05EOzEoIBYOBwAAAAAAAAAAAAAHDhYgKDE7RE5XYWt1f4iSnKOZkId9dGtiWVFIQDkxKiMcFhIPDw8PDw8SFhwjKjE5QEhRWWJrdH2HkJmjrKqjnZeSjYmFgn9+fX19fX19fX19fX19fX19fX19fn+ChYmNkpedo6qxuL/Hz9ff6PD5//////////////////////////////////////////////////v59/b19fX19fX19fX19fX17eXd1c7Gv7ixq6WgmpaSjouJiIeHh4eHh4eHh4eHh4eHh4eHh4iJi46SlpqgpauxsKadlIuCeXBnXlZOR0A5MSokIBsZGRkZGRkbICQqMTlAR05WXmdweYKLlJ2lm5GHfXNpYFZMQjguJBsSCgAAAAAAAAAAAAAAAAoSGyQuOEJMVmBpc32HkZulr7nDzdfh6/X///////////////////////////////////////////Xr4dfNw7mvpZuRh31zaWBWTEI4LiQbEgoAAAAAAAAAAAAAAAAKEhskLjhCTFZgaXN9h5GbpZ2Ui4J5cGdeVk5HQDkxKiQgGxkZGRkZGRsgJCoxOUBHTlZeZ3B5gouUnaawsauloJqWko6LiYiHh4eHh4eHh4eHh4eHh4eHh4eIiYuOkpaaoKWrsbi/xs7V3eXt9f7/////////////////////////////////////////////////8e/u7Ovr6+vr6+vr6+vr6+vr6+Pc1M3Gv7mzraijn5uYlZOSkZGRkZGRkZGRkZGRkZGRkZGRkpOVmJufo6its7mzqqGYj4Z9dWxkXFVOR0A5Mi0oJCMjIyMjIyQoLTI5QEdOVVxkbHV9ho+YoaWbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f//////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZuloZiPhn11bGRcVU5HQDkyLSgkIyMjIyMjJCgtMjlAR05VXGRsdX2Gj5ihqrO5s62oo5+bmJWTkpGRkZGRkZGRkZGRkZGRkZGRkZKTlZibn6OorbO5v8bN1Nzj6/P7///////////////////////////////////////////////////o5eTi4eHh4eHh4eHh4eHh4eHh4eHb1M7Hwbu2sayopKGfnZybm5ubm5ubm5ubm5ubm5ubm5ucnZ+hpKissba7wLeupp2Ui4J6cmpjXFVOR0A6NjEuLS0tLS0tLjE2OkBHTlVcY2pyeoKLlJ2mpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1///////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WmnZSLgnpyamNcVU5HQDo2MS4tLS0tLS0uMTY6QEdOVVxjanJ6gouUnaaut8C7trGsqKShn52cm5ubm5ubm5ubm5ubm5ubm5ubnJ2foaSorLG2u8HHztTb4urx+f///////////////////////////////////////////////////97c2tjY19fX19fX19fX19fX19fX19jZ1c/JxL66tbGuq6mnpqWlpaWlpaWlpaWlpaWlpaWlpaanqauusbW6vsTFvLOqoZmQiIB4cWpjXFVOSEM/Ozg3Nzc3Nzc4Oz9DSE5VXGNqcXiAiJCZoaqlm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X///////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5GbpaqhmZCIgHhxamNcVU5IQz87ODc3Nzc3Nzg7P0NITlVcY2pxeICIkJmhqrO8xcS+urWxrqupp6alpaWlpaWlpaWlpaWlpaWlpaWmp6mrrrG1ur7Eyc/V3OLp8fj/////////////////////////////////////////////////////1NLQz87Nzc3Nzc3Nzc3Nzc3Nzc3Nzs/R09HMx8O+u7e1srGwr6+vr6+vr6+vr6+vr6+vr6+vsLGytbe7vsPHzMnAuK+mnpaOh394cWpjXFZRTEhEQkFBQUFBQUJESExRVlxjanF4f4eOlp6mr6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f//////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr6aelo6Hf3hxamNcVlFMSERCQUFBQUFBQkRITFFWXGNqcXh/h46WnqavuMDJzMfDvru3tbKxsK+vr6+vr6+vr6+vr6+vr6+vr7CxsrW3u77Dx8zR193j6vH3///////////////////////////////////////////////////////LyMbFxMPDw8PDw8PDw8PDw8PDw8PExcfJzM/QzMjEwb68u7q5ubm5ubm5ubm5ubm5ubm5ubm6u7y+wcTIzNDVzsW9tKyknJWNhn94cWpkXllVUU5MS0tLS0tLTE5RVVleZGpxeH+GjZWcpKyvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1///////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvrKSclY2Gf3hxamReWVVRTkxLS0tLS0tMTlFVWV5kanF4f4aNlZykrLS9xc7V0MzIxMG+vLu6ubm5ubm5ubm5ubm5ubm5ubm5uru8vsHEyMzQ1drf5evx+P///////////////////////////////////////////////////////8G+vLu6ubm5ubm5ubm5ubm5ubm5ubq7vcDCxsrO0c7LyMbFxMPDw8PDw8PDw8PDw8PDw8PDw8TFxsjLztHV2dzTysK6sqqjnJSNhn94cmxnYl5aV1ZVVVVVVVVWV1peYmdscnh/ho2UnKOqsq+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X///////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+yqqOclI2Gf3hybGdiXlpXVlVVVVVVVVZXWl5iZ2xyeH+GjZSco6qyusLK09zZ1dHOy8jGxcTDw8PDw8PDw8PDw8PDw8PDw8PExcbIy87R1dnd4ujt8/n/////////////////////////////////////////////////////////t7WysbCvr6+vr6+vr6+vr6+vr6+vsLK0trm8wMXKz9TS0M/Ozc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzs/Q0tTX2t7i4djQyMC4saqjnJSNh4B6dXBrZ2RhYF9fX19fX2BhZGdrcHV6gIeNlJyjqrG4r6WbkYd9c2lgVkxCOC4kGxIKAAAAAAAAAAAAAAAAChIbJC44QkxWYGlzfYeRm6WvucPN1+Hr9f//////////////////////////////////////////9evh183Dua+lm5GHfXNpYFZMQjguJBsSCgAAAAAAAAAAAAAAAAoSGyQuOEJMVmBpc32HkZulr7ixqqOclI2HgHp1cGtnZGFgX19fX19fYGFkZ2twdXqAh42UnKOqsbjAyNDY4eLe2tfU0tDPzs3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc7P0NLU19re4ubr8PX7//////////////////////////////////////////////////////////+uq6mnpqWlpaWlpaWlpaWlpaWlpaWmqKqssLO3vMHGzNLY2NjX19fX19fX19fX19fX19fX19fY2Nrc3uHk5+vm3tbOxr+4saqjnJWOiIJ9eXRwbWtpaWlpaWlpaWttcHR5fYKIjpWco6qxuLqwppySiH91a2FXTkQ7MSggFg4HAAAAAAAAAAAAAAcOFiAoMTtETldha3V/iJKcprC6xM7Y4uz2///////////////////////////////////////////27OLYzsS6sKackoh/dWthV05EOzEoIBYOBwAAAAAAAAAAAAAHDhYgKDE7RE5XYWt1f4iSnKawurixqqOclY6Ign15dHBta2lpaWlpaWlpa21wdHl9goiOlZyjqrG4v8bO1t7m6+fk4d7c2tjY19fX19fX19fX19fX19fX19fX2Nja3N7h5Ofr7/T5/v///////////////////////////////////////////////////////////6Shn52cm5ubm5ubm5ubm5ubm5ubm5yeoKOmqq6zuL7EytHY3+Hh4eHh4eHh4eHh4eHh4eHh4eHi5OXo6u3x9Ozk3NXNxr+4saqjnJaQi4aCfXp3dXNzc3Nzc3NzdXd6fYKGi5CWnKOqsbi/u7KonpSKgXdtZFpRSD82LSQcFQ4HAAAAAAAAAAAHDhUcJC02P0hRWmRtd4GKlJ6osrvFz9nj7ff///////////////////////////////////////////ft49nPxbuyqJ6UioF3bWRaUUg/Ni0kHBUOBwAAAAAAAAAABw4VHCQtNj9IUVpkbXeBipSeqLK7v7ixqqOclpCLhoJ9end1c3Nzc3Nzc3N1d3p9goaLkJaco6qxuL/GzdXc5Oz08e3q6OXk4uHh4eHh4eHh4eHh4eHh4eHh4eHh4uTl6Ort8fT4/f//////////////////////////////////////////////////////////////m5iVk5KRkZGRkZGRkZGRkZGRkZGRkpSWmZ2hpquwtrzDytHY3+fr6+vr6+vr6+vr6+vr6+vr6+zu7/H09/r68urj29TNxr+4saqknpmUj4uHg4F/fX19fX19fX1/gYOHi4+UmZ6kqrG4v8a9tKqglo2DenBnXlVMQzoyKiMcFQ4KBQUFBQUFCg4VHCMqMjpDTFVeZ3B6g42WoKq0vcfR2+Xu+P//////////////////////////////////////////+O7l29HHvbSqoJaNg3pwZ15VTEM6MiojHBUOCgUFBQUFBQoOFRwjKjI6Q0xVXmdweoONlqCqtL3Gv7ixqqSemZSPi4eDgX99fX19fX19fX+Bg4eLj5SZnqSqsbi/xs3U2+Pq8vr69/Tx7+7s6+vr6+vr6+vr6+vr6+vr6+vr6+vs7u/x9Pf6/f////////////////////////////////////////////////////////////////+SjouJiIeHh4eHh4eHh4eHh4eHh4eIio2QlJidoqiutbvCytHZ4enx9fX19fX19fX19fX19fX19vf5+/3////48eni29TNxr+4sqymoZ2YlJCNioiHh4eHh4eHh4iKjZCUmJ2hpqyyuL/GycC2rKOZkId9dGtiWVFIQDkxKiMcFhIPDw8PDw8SFhwjKjE5QEhRWWJrdH2HkJmjrLbAydPd5vD6///////////////////////////////////////////68Obd08nAtqyjmZCHfXRrYllRSEA5MSojHBYSDw8PDw8PEhYcIyoxOUBIUVlia3R9h5CZo6y2wMnGv7iyrKahnZiUkI2KiIeHh4eHh4eHiIqNkJSYnaGmrLK4v8bN1Nvi6fH4/////fv59/b19fX19fX19fX19fX19fX19fX19fb3+fv9/////////////////////////////////////////////////////////////////////4mFgn9+fX19fX19fX19fX19fX19fX+Bg4eLj5SaoKettLzDy9Pb4+z0/f/////////////////////////////48Oni29TNxsC6tK+qpqGdmZaUkpGRkZGRkZGRkpSWmZ2hpqqvtLrAxs3Mwrmwpp2Ui4J5cGdeVk5HQDkxKiQgGxkZGRkZGRsgJCoxOUBHTlZeZ3B5gouUnaawucLM1t/p8/z///////////////////////////////////////////zz6d/WzMK5sKadlIuCeXBnXlZOR0A5MSokIBsZGRkZGRkbICQqMTlAR05WXmdweYKLlJ2msLnCzM3GwLq0r6qmoZ2ZlpSSkZGRkZGRkZGSlJaZnaGmqq+0usDGzdTb4unw+P//////////////////////////////////////////////////////////////////////////////////////////////////////////////////f3t4dnRzc3Nzc3Nzc3Nzc3Nzc3NzdXd6fYKHjJKYn6autb3Fzdbe5+/4///////////////////////////////38Oni29XOyMK9uLOuqqajoJ6cm5ubm5ubm5ucnqCjpqqus7i9wsjO1c/GvLOqoZiPhn11bGRcVU5HQDkyLSgkIyMjIyMjJCgtMjlAR05VXGRsdX2Gj5ihqrO8xs/Z4uz1//////////////////////////////////////////////Xs4tnPxryzqqGYj4Z9dWxkXFVOR0A5Mi0oJCMjIyMjIyQoLTI5QEdOVVxkbHV9ho+YoaqzvMbP1c7Iwr24s66qpqOgnpybm5ubm5ubm5yeoKOmqq6zuL3CyM7V2+Lp8Pf///////////////////////////////////////////////////////////////////////////////////////////////////////////////////93cm9samlpaWlpaWlpaWlpaWlpaWlrbXB0eX6EipGYn6evt7/I0Nni6/T9///////////////////////////////38Onj3NbQysXAvLezsKyqqKalpaWlpaWlpaaoqqyws7e8wMXK0Nbc08rAt66mnZSLgnpyamNcVU5HQDo2MS4tLS0tLS0uMTY6QEdOVVxjanJ6gouUnaaut8DK09zl7/j/////////////////////////////////////////////+O/l3NPKwLeupp2Ui4J6cmpjXFVOR0A6NjEuLS0tLS0tLjE2OkBHTlVcY2pyeoKLlJ2mrrfAytPc1tDKxcC8t7OwrKqopqWlpaWlpaWlpqiqrLCzt7zAxcrQ1tzj6fD3/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////25pZWJgX19fX19fX19fX19fX19fYGFkZ2twdnyDipGZoamyusPM1N3m8Pn////////////////////////////////48erk3tjTzsnFwLy5trSysK+vr6+vr6+vsLK0trm8wMXJztPY3uDXzsW8s6qhmZCIgHhxamNcVU5IQz87ODc3Nzc3Nzg7P0NITlVcY2pxeICIkJmhqrO8xc7X4Ony/P/////////////////////////////////////////////88ung187FvLOqoZmQiIB4cWpjXFVOSEM/Ozg3Nzc3Nzc4Oz9DSE5VXGNqcXiAiJCZoaqzvMXO1+De2NPOycXAvLm2tLKwr6+vr6+vr6+wsrS2ubzAxcnO09je5Orx+P//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////ZWBcWVZVVVVVVVVVVVVVVVVVVVVWV1peY2hudXyDi5ObpKy1vsfQ2ePs9f/////////////////////////////////48uzm4dzX0s7KxsLAvbu6ubm5ubm5ubm6u73AwsbKztLX3OHm5NvSycC4r6aelo6Hf3hxamNcVlFMSERCQUFBQUFBQkRITFFWXGNqcXh/h46WnqavuMDJ0tvk7fb////////////////////////////////////////////////27eTb0snAuK+mnpaOh394cWpjXFZRTEhEQkFBQUFBQUJESExRVlxjanF4f4eOlp6mr7jAydLb5Obh3NfSzsrGwsC9u7q5ubm5ubm5ubq7vcDCxsrO0tfc4ebs8vj///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9dV1NPTEtLS0tLS0tLS0tLS0tLS0xOUVVaYGdudX2FjpafqLG6w8zW3+jy+//////////////////////////////////69O/p5ODb19PPzMnHxcTDw8PDw8PDw8TFx8nMz9PX2+Dk6e/p4NfOxb20rKSclY2Gf3hxamReWVVRTkxLS0tLS0tMTlFVWV5kanF4f4aNlZykrLS9xc7X4Ony+v////////////////////////////////////////////////ry6eDXzsW9tKyknJWNhn94cWpkXllVUU5MS0tLS0tLTE5RVVleZGpxeH+GjZWcpKy0vcXO1+Dp7+nk4NvX08/MycfFxMPDw8PDw8PDxMXHyczP09fb4OTp7/T6/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////1VPSkZDQUFBQUFBQUFBQUFBQUFBQkRITFJYYGdvd4CIkZqjrba/ydLc5e/5///////////////////////////////////89/Lt6eTg3NnW09HPzs3Nzc3Nzc3Nzs/R09bZ3ODk6e3y9u3k3NPKwrqyqqOclI2Gf3hybGdiXlpXVlVVVVVVVVZXWl5iZ2xyeH+GjZSco6qyusLK09zk7fb///////////////////////////////////////////////////bt5NzTysK6sqqjnJSNhn94cmxnYl5aV1ZVVVVVVVVWV1peYmdscnh/ho2UnKOqsrrCytPc5O328u3p5ODc2dbT0c/Ozc3Nzc3Nzc3Oz9HT1tnc4OTp7fL3/P//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////TkdBPDk3Nzc3Nzc3Nzc3Nzc3Nzc4Oz9ESlFZYWlye4SNlqCps7zGz9nj7Pb/////////////////////////////////////+/by7enl4t/d29nY19fX19fX19fY2dvd3+Ll6e3y9vv78unh2NDIwLixqqOclI2HgHp1cGtnZGFgX19fX19fYGFkZ2twdXqAh42UnKOqsbjAyNDY4eny+///////////////////////////////////////////////////+/Lp4djQyMC4saqjnJSNh4B6dXBrZ2RhYF9fX19fX2BhZGdrcHV6gIeNlJyjqrG4wMjQ2OHp8vv79vLt6eXi393b2djX19fX19fX19jZ293f4uXp7fL2+/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9HQDkzLy0tLS0tLS0tLS0tLS0tLS4xNjxDS1NcZW53gIqTnaawusPN1+Hq9P7///////////////////////////////////////r28u/s6ebl4+Lh4eHh4eHh4eLj5ebp7O/y9vr////37+be1s7Gv7ixqqOclY6Ign15dHBta2lpaWlpaWlpa21wdHl9goiOlZyjqrG4v8bO1t7m7/f/////////////////////////////////////////////////////9+/m3tbOxr+4saqjnJWOiIJ9eXRwbWtpaWlpaWlpaWttcHR5fYKIjpWco6qxuL/Gztbe5u/3////+vby7+zp5uXj4uHh4eHh4eHh4uPl5uns7/L2+v///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////0E5MSsmIyMjIyMjIyMjIyMjIyMjJCguNT1FTldhanN9h5CapK63wcvV3+nz/P/////////////////////////////////////////8+PXz8O7t7Ovr6+vr6+vr7O3u8PP1+Pz///////z07OTc1c3Gv7ixqqOclpCLhoJ9end1c3Nzc3Nzc3N1d3p9goaLkJaco6qxuL/GzdXc5Oz0/P/////////////////////////////////////////////////////89Ozk3NXNxr+4saqjnJaQi4aCfXp3dXNzc3Nzc3NzdXd6fYKGi5CWnKOqsbi/xs3V3OTs9Pz///////z49fPw7u3s6+vr6+vr6+vs7e7w8/X4/P//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////PDMrIx0ZGRkZGRkZGRkZGRkZGRkbICcvOEFKVF1ncXuEjpiirLbAytPd5/H7//////////////////////////////////////////z49fPw7u3s6+vr6+vr6+vs7e7w8/X4/P////////ry6uPb1M3Gv7ixqqSemZSPi4eDgX99fX19fX19fX+Bg4eLj5SZnqSqsbi/xs3U2+Pq8vr////////////////////////////////////////////////////////68urj29TNxr+4saqknpmUj4uHg4F/fX19fX19fX1/gYOHi4+UmZ6kqrG4v8bN1Nvj6vL6/////////Pj18/Du7ezr6+vr6+vr6+zt7vDz9fj8//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////85LyYdFRAPDw8PDw8PDw8PDw8PDxIZIis0PkhRW2VveYONl6Grtb/J093m8Pr///////////////////////////////////////r28u/s6ebl4+Lh4eHh4eHh4eLj5ebp7O/y9vr///////jx6eLb1M3Gv7iyrKahnZiUkI2KiIeHh4eHh4eHiIqNkJSYnaGmrLK4v8bN1Nvi6fH4///////////////////////////////////////////////////////////48eni29TNxr+4sqymoZ2YlJCNioiHh4eHh4eHh4iKjZCUmJ2hpqyyuL/GzdTb4unx+P//////+vby7+zp5uXj4uHh4eHh4eHh4uPl5uns7/L2+v///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////zctIxkQBwUFBQUFBQUFBQUFBQUFCxUeKDI8RlBaZG54goyWoKq0vsjS3Obw+v////////////////////////////////////v28u3p5eLf3dvZ2NfX19fX19fX2Nnb3d/i5ent8vb7//////jw6eLb1M3GwLq0r6qmoZ2ZlpSSkZGRkZGRkZGSlJaZnaGmqq+0usDGzdTb4unw+P/////////////////////////////////////////////////////////////48Oni29TNxsC6tK+qpqGdmZaUkpGRkZGRkZGRkpSWmZ2hpqqvtLrAxs3U2+Lp8Pj/////+/by7enl4t/d29nY19fX19fX19fY2dvd3+Ll6e3y9vv/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Ny0jGQ8FAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yNLc5vD6//////////////////////////////////z38u3p5ODc2dbT0c/Ozc3Nzc3Nzc3Oz9HT1tnc4OTp7fL3/P////fw6eLb1c7Iwr24s66qpqOgnpybm5ubm5ubm5yeoKOmqq6zuL3CyM7V2+Lp8Pf////////////////////////////////////////////////////////////////38Oni29XOyMK9uLOuqqajoJ6cm5ubm5ubm5ucnqCjpqqus7i9wsjO1dvi6fD3/////Pfy7enk4NzZ1tPRz87Nzc3Nzc3Nzc7P0dPW2dzg5Ont8vf8//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////83LSMZDwUAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7I0tzm8Pr////////////////////////////////69O/p5ODb19PPzMnHxcTDw8PDw8PDw8TFx8nMz9PX2+Dk6e/0+v////fw6ePc1tDKxcC8t7OwrKqopqWlpaWlpaWlpqiqrLCzt7zAxcrQ1tzj6fD3///////////////////////////////////////////////////////////////////38Onj3NbQysXAvLezsKyqqKalpaWlpaWlpaaoqqyws7e8wMXK0Nbc4+nw9/////r07+nk4NvX08/MycfFxMPDw8PDw8PDxMXHyczP09fb4OTp7/T6/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////zctIxkPBQAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjS3Obw+v//////////////////////////////+PLs5uHc19LOysbCwL27urm5ubm5ubm5uru9wMLGys7S19zh5uzy+P////jx6uTe2NPOycXAvLm2tLKwr6+vr6+vr6+wsrS2ubzAxcnO09je5Orx+P/////////////////////////////////////////////////////////////////////48erk3tjTzsnFwLy5trSysK+vr6+vr6+vsLK0trm8wMXJztPY3uTq8fj////48uzm4dzX0s7KxsLAvbu6ubm5ubm5ubm6u73AwsbKztLX3OHm7PL4////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Ny0jGQ8FAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yNLc5vD6//////////////////////////////jx6uTe2NPOycXAvLm2tLKwr6+vr6+vr6+wsrS2ubzAxcnO09je5Orx+P////jy7Obh3NfSzsrGwsC9u7q5ubm5ubm5ubq7vcDCxsrO0tfc4ebs8vj//////////////////////fv59/b19fX19fX19fX19fX29/n7/f/////////////////////48uzm4dzX0s7KxsLAvbu6ubm5ubm5ubm6u73AwsbKztLX3OHm7PL4////+PHq5N7Y087JxcC8uba0srCvr6+vr6+vr7CytLa5vMDFyc7T2N7k6vH4//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////83LSMZDwUAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7I0tzm8Pr////////////////////////////38Onj3NbQysXAvLezsKyqqKalpaWlpaWlpaaoqqyws7e8wMXK0Nbc4+nw9/////r07+nk4NvX08/MycfFxMPDw8PDw8PDxMXHyczP09fb4OTp7/T6///////////////////9+vf08e/u7Ovr6+vr6+vr6+vr6+zu7/H09/r9///////////////////69O/p5ODb19PPzMnHxcTDw8PDw8PDw8TFx8nMz9PX2+Dk6e/0+v////fw6ePc1tDKxcC8t7OwrKqopqWlpaWlpaWlpqiqrLCzt7zAxcrQ1tzj6fD3/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////zctIxkPBQAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjS3Obw+v//////////////////////////9/Dp4tvVzsjCvbizrqqmo6CenJubm5ubm5ubnJ6go6aqrrO4vcLIztXb4unw9/////z38u3p5ODc2dbT0c/Ozc3Nzc3Nzc3Oz9HT1tnc4OTp7fL3/P////////////////369/Tw7ero5eTi4eHh4eHh4eHh4eHh4uTl6Ort8PT3+v3////////////////89/Lt6eTg3NnW09HPzs3Nzc3Nzc3Nzs/R09bZ3ODk6e3y9/z////38Oni29XOyMK9uLOuqqajoJ6cm5ubm5ubm5ucnqCjpqqus7i9wsjO1dvi6fD3////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Ny0jGQ8FAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yNLc5vD6//////////////////////////jw6eLb1M3GwLq0r6qmoZ2ZlpSSkZGRkZGRkZGSlJaZnaGmqq+0usDGzdTb4unw+P/////79vLt6eXi393b2djX19fX19fX19jZ293f4uXp7fL2+/////////////////349PHt6ufk4d7c2tjY19fX19fX19fX19jY2tze4eTn6u3x9Pj9////////////////+/by7enl4t/d29nY19fX19fX19fY2dvd3+Ll6e3y9vv/////+PDp4tvUzcbAurSvqqahnZmWlJKRkZGRkZGRkZKUlpmdoaaqr7S6wMbN1Nvi6fD4//////////////////////////////////////////////////////////////////////////////////////////////////////////////////83LSMZDwUAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7I0tzm8Pr////////////////////////48eni29TNxr+4sqymoZ2YlJCNioiHh4eHh4eHh4iKjZCUmJ2hpqyyuL/GzdTb4unx+P//////+vby7+zp5uXj4uHh4eHh4eHh4uPl5uns7/L2+v////////////////349O/r5+Th3drX1NLQz87Nzc3Nzc3Nzc3Nzs/Q0tTX2t3h5Ofr7/T4/f////////////////r28u/s6ebl4+Lh4eHh4eHh4eLj5ebp7O/y9vr///////jx6eLb1M3Gv7iyrKahnZiUkI2KiIeHh4eHh4eHiIqNkJSYnaGmrLK4v8bN1Nvi6fH4/////////////////////////////////////////////////////////////////////////////////////////////////////////////////zctIxkPBQAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjS3Obw+v//////////////////////+vLq49vUzca/uLGqpJ6ZlI+Lh4OBf319fX19fX19f4GDh4uPlJmepKqxuL/GzdTb4+ry+v////////z49fPw7u3s6+vr6+vr6+vs7e7w8/X4/P////////////////759O/r5uLe2tfU0c7LyMbFxMPDw8PDw8PDw8PExcbIy87R1Nfa3uLm6+/0+f7////////////////8+PXz8O7t7Ovr6+vr6+vr7O3u8PP1+Pz////////68urj29TNxr+4saqknpmUj4uHg4F/fX19fX19fX1/gYOHi4+UmZ6kqrG4v8bN1Nvj6vL6////////////////////////////////////////////////////////////////////////////////////////////////////////////////Ny0jGQ8FAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yNLc5vD6//////////////////////z07OTc1c3Gv7ixqqOclpCLhoJ9end1c3Nzc3Nzc3N1d3p9goaLkJaco6qxuL/GzdXc5Oz0/P///////////Pr49/b19fX19fX19fb3+Pr8///////////////////79fDr5uLd2dXRzsrHxMG+vLu6ubm5ubm5ubm5ubq7vL7BxMfKztHV2d3i5uvw9fv///////////////////z6+Pf29fX19fX19fX29/j6/P///////////PTs5NzVzca/uLGqo5yWkIuGgn16d3Vzc3Nzc3Nzc3V3en2ChouQlpyjqrG4v8bN1dzk7PT8//////////////////////////////////////////////////////////////////////////////////////////////////////////////83LSMZDwUAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7I0tzm8Pr/////////////////////9+/m3tbOxr+4saqjnJWOiIJ9eXRwbWtpaWlpaWlpaWttcHR5fYKIjpWco6qxuL/Gztbe5u/3///////////////////////////////////////////////////++PPt6OLd2dTQzMjEwb67t7WysbCvr6+vr6+vr6+vsLGytbe7vsHEyMzQ1Nnd4ujt8/j+///////////////////////////////////////////////////37+be1s7Gv7ixqqOclY6Ign15dHBta2lpaWlpaWlpa21wdHl9goiOlZyjqrG4v8bO1t7m7/f//////////////////////////////////////////////////////////////////////////////////////////////////////////////zctIxkPBQAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjS3Obw+v////////////////////vy6eHY0MjAuLGqo5yUjYeAenVwa2dkYWBfX19fX19gYWRna3B1eoCHjZSco6qxuMDI0Njh6fL7/////////////////////////////////////////////////Pbw6uXf2tXQzMfDvru3tLGuq6mnpqWlpaWlpaWlpaWmp6mrrrG0t7u+w8fM0NXa3+Xq8Pb8////////////////////////////////////////////////+/Lp4djQyMC4saqjnJSNh4B6dXBrZ2RhYF9fX19fX2BhZGdrcHV6gIeNlJyjqrG4wMjQ2OHp8vv/////////////////////////////////////////////////////////////////////////////////////////////////////////////Ny0jGQ8FAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yNLc5vD6////////////////////9u3k3NPKwrqyqqOclI2Gf3hybGdiXlpXVlVVVVVVVVZXWl5iZ2xyeH+GjZSco6qyusLK09zk7fb///////////////////////////////////////////////v17uji3dfRzMfDvrq1sa6rqKShn52cm5ubm5ubm5ubm5ydn6GkqKuusbW6vsPHzNHX3eLo7vX7///////////////////////////////////////////////27eTc08rCurKqo5yUjYZ/eHJsZ2JeWldWVVVVVVVVVldaXmJnbHJ4f4aNlJyjqrK6wsrT3OTt9v////////////////////////////////////////////////////////////////////////////////////////////////////////////83LSMZDwUAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7I0tzm8Pr///////////////////ry6eDXzsW9tKyknJWNhn94cWpkXllVUU5MS0tLS0tLTE5RVVleZGpxeH+GjZWcpKy0vcXO1+Dp8vr////////////////////////////////////////////79O3m4NrUz8nEvrq1sayopKGem5iVk5KRkZGRkZGRkZGRkpOVmJueoaSorLG1ur7Eyc/U2uDm7fT7////////////////////////////////////////////+vLp4NfOxb20rKSclY2Gf3hxamReWVVRTkxLS0tLS0tMTlFVWV5kanF4f4aNlZykrLS9xc7X4Ony+v///////////////////////////////////////////////////////////////////////////////////////////////////////////zctIxkPBQAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjS3Obw+v//////////////////9u3k29LJwLivpp6Wjod/eHFqY1xWUUxIREJBQUFBQUFCREhMUVZcY2pxeH+Hjpaepq+4wMnS2+Tt9v//////////////////////////////////////////+/Tt5t/Y0szGwbu2sayoo5+bmJWSjouJiIeHh4eHh4eHh4eIiYuOkpWYm5+jqKyxtrvBxszS2N/m7fT7/v/////////////////////////////////////////27eTb0snAuK+mnpaOh394cWpjXFZRTEhEQkFBQUFBQUJESExRVlxjanF4f4eOlp6mr7jAydLb5O32////////////////////////////////////////////////////////////////////////////////////////////////////////////Ny0jGQ8FAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yNLc5vD6//////////////////zy6eDXzsW8s6qhmZCIgHhxamNcVU5IQz87ODc3Nzc3Nzg7P0NITlVcY2pxeICIkJmhqrO8xc7X4Ony/P////////////////////////////////////////v07ebf2NHKxL64s62oo5+alpKOi4iFgn9+fX19fX19fX19fX5/goWIi46Slpqfo6its7i+xMrR2N/m7fP09vn7/////////////////////////////////////PLp4NfOxbyzqqGZkIiAeHFqY1xVTkhDPzs4Nzc3Nzc3ODs/Q0hOVVxjanF4gIiQmaGqs7zFztfg6fL8//////////////////////////////////////////////////////////////////////////////////////////////////////////83LSMZDwUAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7I0tzm8Pr/////////////////+O/l3NPKwLeupp2Ui4J6cmpjXFVOR0A6NjEuLS0tLS0tLjE2OkBHTlVcY2pyeoKLlJ2mrrfAytPc5e/4///////////////////////////////////////79O3m39jRysO8trCrpaCalpGNiYWCfnt4dnRzc3Nzc3Nzc3NzdHZ4e36ChYmNkZaaoKWrsLa8w8rR2N/m6ers7/L1+Pz////////////////////////////////47+Xc08rAt66mnZSLgnpyamNcVU5HQDo2MS4tLS0tLS0uMTY6QEdOVVxjanJ6gouUnaaut8DK09zl7/j//////////////////////////////////////////////////////////////////////////////////////////////////////////zctIxkPBQAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjS3Obw+v/////////////////17OLZz8a8s6qhmI+GfXVsZFxVTkdAOTItKCQjIyMjIyMkKC0yOUBHTlVcZGx1fYaPmKGqs7zGz9ni7PX/////////////////////////////////////+/Tt5t/Y0crCu7WuqKKdl5KNiIR/e3h1cm9samlpaWlpaWlpaWlqbG9ydXh7f4SIjZKXnaKorrW7wsrR2N3f4ePl6Ozv8vb6//////////////////////////////Xs4tnPxryzqqGYj4Z9dWxkXFVOR0A5Mi0oJCMjIyMjIyQoLTI5QEdOVVxkbHV9ho+YoaqzvMbP2eLs9f//////////////////////////////////////////////////////////////////////////////////////////////////////////Ny0jGQ8FAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yNLc5vD19fX19fX19fX19fX19fPp39bMwrmwpp2Ui4J5cGdeVk5HQDkxKiQgGxkZGRkZGRsgJCoxOUBHTlZeZ3B5gouUnaawucLM1t/p8/z///////////////////////////////////z17ebf2NHKwru0raegmpSPiYR/e3dyb2xoZWJgX19fX19fX19fX2BiZWhsb3J3e3+EiY+UmqCnrbS7wsrR09XX2dzf4uXp7fL2+//////////////////////////88+nf1szCubCmnZSLgnlwZ15WTkdAOTEqJCAbGRkZGRkZGyAkKjE5QEdOVl5ncHmCi5SdprC5wszW3+nz9fX19fX19fX19fX19fX29/n7/f////////////////////////////////////////////////////////////////////////////////84LiQbEgsKCgoKCgoKCgoKCgoKCg4WICkzPUdRW2RueIKMlqCqtL7I0tzm7Ovr6+vr6+vr6+vr6+vr6+bd08nAtqyjmZCHfXRrYllRSEA5MSojHBYSDw8PDw8PEhYcIyoxOUBIUVlia3R9h5CZo6y2wMnT3ebw+v/////////////////////////////////+9u7m39jRysK7tK2mn5iSjIeBe3dybmllYl9cWVZVVVVVVVVVVVVVVllcX2JlaW5yd3uBh4ySmJ+mrbS7wsnKy83P0tbZ3ODk6e7z+P7///////////////////////rw5t3TycC2rKOZkId9dGtiWVFIQDkxKiMcFhIPDw8PDw8SFhwjKjE5QEhRWWJrdH2HkJmjrLbAydPd5uvr6+vr6+vr6+vr6+vr6+zu7/H09/r9/////////////////////////////////////////////////////////////////////////////zsxKCAZFRQUFBQUFBQUFBQUFBQUFhwkLTY/SVJcZnB6hI2Xoau1v8nT3eTi4eHh4eHh4eHh4eHh4eHh4dvRx720qqCWjYN6cGdeVUxDOjIqIxwVDgoFBQUFBQUKDhUcIyoyOkNMVV5ncHqDjZagqrS9x9Hb5e74//////////////////////////////////jw6ODY0crCu7Stpp+YkYqEfnlzbmllYFxZVVJPTEtLS0tLS0tLS0tMT1JVWVxgZWluc3l+hIqRmJ+mrbS7v8DBw8bJzM/T19vg5erw9vz/////////////////////+O7l29HHvbSqoJaNg3pwZ15VTEM6MiojHBUOCgUFBQUFBQoOFRwjKjI6Q0xVXmdweoONlqCqtL3H0dvh4eHh4eHh4eHh4eHh4eHh4uTl6Ort8fT4/f//////////////////////////////////////////////////////////////////////////PzYuJyIeHh4eHh4eHh4eHh4eHh4gJCoyOkNMVV9ocnyFj5mjrbbAytTc2tjY19fX19fX19fX19fX19fX18/Fu7KonpSKgXdtZFpRSD82LSQcFQ4HAAAAAAAAAAAHDhUcJC02P0hRWmRtd4GKlJ6osrvFz9nj7ff////////////////////////////////78+ri2tLKw7u0raafmJGKg3x2cGtlYFxXU09MSUZDQUFBQUFBQUFBQUNGSUxPU1dcYGVrcHZ8g4qRmJ+mrbS1tre6vL/CxsrO0tfd4uju9fv////////////////////37ePZz8W7sqielIqBd21kWlFIPzYtJBwVDgcAAAAAAAAAAAcOFRwkLTY/SFFaZG13gYqUnqiyu8XP19fX19fX19fX19fX19fX19jY2tze4eTn6+/0+f7///////////////////////////////////////////////////////////////////////9EPDUvKygoKCgoKCgoKCgoKCgoKCktMjlASFFZYmx1foiSm6WvuMLM1NLQz87Nzc3Nzc3Nzc3Nzc3Nzc3NzcS6sKackoh/dWthV05EOzEoIBYOBwAAAAAAAAAAAAAHDhYgKDE7RE5XYWt1f4iSnKawusTO2OLs9v///////////////////////////////vXt5d3UzMS8ta2mn5iRioN8dW5oY11XU05KRkM/PDk3Nzc3Nzc3Nzc3OTw/Q0ZKTlNXXWNobnV8g4qRmJ+mqqusrrCztrm8wMXKz9Ta4Obt9Pv///////////////////bs4tjOxLqwppySiH91a2FXTkQ7MSggFg4HAAAAAAAAAAAAAAcOFiAoMTtETldha3V/iJKcprC6xM3Nzc3Nzc3Nzc3Nzc3Nzc3Nzs/Q0tTX2t7i5uvw9fv//////////////////////////////////////////////////////////////////////0pDPTg0MjIyMjIyMjIyMjIyMjIyMzY6QEdOVl5ncHmCi5WeqLG7xM7LyMbFxMPDw8PDw8PDw8PDw8PDw8PDw7mvpZuRh31zaWBWTEI4LiQbEgoAAAAAAAAAAAAAAAAKEhskLjhCTFZgaXN9h5Gbpa+5w83X4ev1///////////////////////////////58Ojf18/Gvraup5+YkYqDfHVuZ2BaVU9KRUE8OTYzLy0tLS0tLS0tLS0vMzY5PEFFSk9VWmBnbnV8g4qRmJ+goaKkpqmssLO3vMHGzNLY3+bt9Pv/////////////////9evh183Dua+lm5GHfXNpYFZMQjguJBsSCgAAAAAAAAAAAAAAAAoSGyQuOEJMVmBpc32HkZulr7nDw8PDw8PDw8PDw8PDw8PDw8PExcbIy87R1dnd4ujt8/n/////////////////////////////////////////////////////////////////////UUtFQT48PDw8PDw8PDw8PDw8PDw9P0NITlVcZGx1fYaPmKKrtL7HxMG+vLu6ubm5ubm5ubm5ubm5ubm5ubm5ua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X//////////////////////////////fTr4trRycG4sKigmJGKg3x1bmdgWFJMR0E8ODMvLSkmIyMjIyMjIyMjIyYpLS8zODxBR0xSWGBnbnV8g4qRlpaXmJqdoKOmqq6zuL7EytHY3+bt9Pv////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6Wvubm5ubm5ubm5ubm5ubm5ubm5ubq7vL7BxMjM0NXa3+Xr8fj///////////////////////////////////////////////////////////////////9ZU05KSEZGRkZGRkZGRkZGRkZGRkdJTFFWXGNqcnqCi5Sdpq+4wb67t7WysbCvr6+vr6+vr6+vr6+vr6+vr6+vr6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////////////////47+bd1czEu7OropqSioN8dW5nYFhRSkQ/OTMvKyYjIB0ZGRkZGRkZGRkZHSAjJisvMzk/REpRWGBnbnV8g4qMjI2OkJOWmZ2hpquwtrzDytHY3+bt9Pz///////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+vr6+vr6+vr6+vr6+vr6+vr6+vsLGytbe7vsPHzNHX3ePq8ff//////////////////////////////////////////////////////////////////2FcV1RRUFBQUFBQUFBQUFBQUFBQUVJVWV5kanF4gIiQmaGqs7y6tbGuq6mnpqWlpaWlpaWlpaWlpaWlpaWlpaWlpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1/////////////////////////////fTr4tnQx762raWdlIyEfHVuZ2BYUUpDPDYxKyYiHRkWFBAPDw8PDw8PDxAUFhkdIiYrMTY8Q0pRWGBnbnV8goKCg4SHio2QlJidoqiutbvCytHY3+bu9f3/////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulpaWlpaWlpaWlpaWlpaWlpaWlpaWmp6mrrrG1ur7Eyc/V3OLp8fj/////////////////////////////////////////////////////////////////aWVhXVtaWlpaWlpaWlpaWlpaWlpbXF9iZ2xyeH+Hjpaepq+4trGsqKShn52cm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////47+bd1MzDurGooJePh352bmdgWFFKQzw1LigjHRkVEA4KBwUFBQUFBQUFBwoOEBUZHSMoLjU8Q0pRWGBnbnZ4eHh5e32Ag4eLj5SaoKettLvCytHY3+fv9//////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ydn6GkqKyxtrvBx87U2+Lq8fn///////////////////////////////////////////////////////////////9ybmpnZWRkZGRkZGRkZGRkZGRkZGRmaGxwdXqAh42VnKSstLOtqKOfm5iVk5KRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f///////////////////////////fTr4tnQx761rKOakomBeXBoYFhRSkM8NS4nIBsVEAsHBQAAAAAAAAAAAAAAAAUHCxAVGyAnLjU8Q0pRWGBobm5ubm9xc3d6fYKHjJKYn6attLvCytHZ4enx+v////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5GRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkpOVmJufo6its7m/xs3U3OPr8/v//////////////////////////////////////////////////////////////3t3c3Fvbm5ubm5ubm5ubm5ubm5ubnBydXl9goiOlZyjqrKxq6WgmpaSjouJiIeHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1///////////////////////////68efe1czDurGon5aNhHtza2NaUkpDPDUuJyAZEg4HBQAAAAAAAAAAAAAAAAAAAAAFBw4SGSAnLjU8Q0pSWmNkZGRkZWdqbXB0eX6EipGYn6attLzDy9Pb4+z0/f//////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32Hh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eIiYuOkpaaoKWrsbi/xs7V3eXt9f7/////////////////////////////////////////////////////////////hIB9e3l4eHh4eHh4eHh4eHh4eHh4enx+goaLkJaco6qxsaqjnZeSjYmFgn9+fX19fX19fX19fX19fX19fX19fX19fX19fXNpYFZMQjguJBsSCgAAAAAAAAAAAAAAAAoSGyQuOEJMVmBpc32HkZulr7nDzdfh6/X///////////////////////////ft5NrRyL61rKOakYh/d25lXVVMRDw1LicgGRILBQAAAAAAAAAAAAAAAAAAAAAAAAAABQsSGSAnLjU8RExVWlpaWlpbXWFkZ2twdnyDipGYn6autb3Fzdbe5+/4///////////16+HXzcO5r6WbkYd9c2lgVkxCOC4kGxIKAAAAAAAAAAAAAAAAChIbJC44QkxWYGlzfX19fX19fX19fX19fX19fX19fX19fX19fX5/goWJjZKXnaOqsbi/x8/X3+jw+f////////////////////////////////////////////////////////////+NioeEg4KCgoKCgoKCgoKCgoKCgoKEhYiLj5SZnqSqsbGqo5yVj4mEf3t4dnRzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc2thV05EOzEoIBYOBwAAAAAAAAAAAAAHDhYgKDE7RE5XYWt1f4iSnKawusTO2OLs9v/////////////////////////99Orh187Eu7Gon5aNhHtyaWBXT0c/Ni4nIBkSCwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQsSGSAnLjY/R09QUFBQUFFUV1peY2hudXyDipGYn6evt7/I0Nni6/T9//////////bs4tjOxLqwppySiH91a2FXTkQ7MSggFg4HAAAAAAAAAAAAAAcOFiAoMTtETldha3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3NzdHZ4e3+EiY+VnKOqsbnBydHa4uv0/f///////////////////////////////////////////////////////////5aTkI6NjIyMjIyMjIyMjIyMjIyMjI2PkpWYnaGmrLKzq6OclI6HgXt3cm9samlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpamRaUUg/Ni0kHBUOBwAAAAAAAAAABw4VHCQtNj9IUVpkbXeBipSeqLK7xc/Z4+33//////////////////////////rw593UysG3rqSbkol/d25lXFNKQTkxKCAZEgsFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQsSGSAoMTlBSEZGRkZGSEpOUVVaYGdudXyDipGZoamyusPM1N3m8Pn/////////9+3j2c/Fu7KonpSKgXdtZFpRSD82LSQcFQ4HAAAAAAAAAAAHDhUcJC02P0hRWmRqaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlqbG9yd3uBh46UnKOrs7vEzNXd5u/4////////////////////////////////////////////////////////////oJ2amJeWlpaWlpaWlpaWlpaWlpaWl5mbnqKmqq+0tq2lnZWOhn95c25pZWJgX19fX19fX19fX19fX19fX19fX19fX19fX19gYl5VTEM6MiojHBUOCgUFBQUFBQoOFRwjKjI6Q0xVXmdweoONlqCqtL3H0dvl7vj/////////////////////////9+3k2tHHvrSroZiOhXtyaWBXTkU8MysjGxILBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQsSGyMrMzw+PDw8PDw+QURITFJYYGdudXyDi5ObpKy1vsfQ2ePs9f/////////47uXb0ce9tKqglo2DenBnXlVMQzoyKiMcFQ4KBQUFBQUFCg4VHCMqMjpDTFVeYmBfX19fX19fX19fX19fX19fX19fX19fX19fX2BiZWluc3l/ho6VnaWttr7H0Nni6/T9//////////////////////////////////////////////////////////+ppqSioaCgoKCgoKCgoKCgoKCgoKCho6Woq6+zuLqxqKCXj4d/eHFrZWBcWVZVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVZZXFlRSEA5MSojHBYSDw8PDw8PEhYcIyoxOUBIUVlia3R9h5CZo6y2wMnT3ebw+v////////////////////////306uHXzsS7saielYuCeG9lXFNKQTgvJh0VDgUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ4VHSYvODQyMjIyMjQ4Oz9ESlFYYGdudX2FjpafqLG6w8zW3+jy+/////////rw5t3TycC2rKOZkId9dGtiWVFIQDkxKiMcFhIPDw8PDw8SFhwjKjE5QEhRWVxZVlVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVllcYGVrcXh/h4+XoKixusPM1d7n8fr//////////////////////////////////////////////////////////7Owrqyrqqqqqqqqqqqqqqqqqqqqqqutr7G0uLy+tayjmpKJgXlxamNdV1NPTEtLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLTE9TV1ZOR0A5MSokIBsZGRkZGRkbICQqMTlAR05WXmdweYKLlJ2msLnCzNbf6fP8////////////////////////+/Ho3tTLwbeupJuSiH51bGJZT0Y8MysiGRAHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABxAZIisuKygoKCgoKy4xNjxDSlFYYGdvd4CIkZqjrba/ydLc5e/4/////////PPp39bMwrmwpp2Ui4J5cGdeVk5HQDkxKiQgGxkZGRkZGRsgJCoxOUBHTlZXU09MS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tMT1NXXWNqcXmBiZKao6y1vsjR2uTt9///////////////////////////////////////////////////////////vLq3trW0tLS0tLS0tLS0tLS0tLS0tba4u77BxLuxqJ+WjYR7c2tjXFVPSkZDQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDRkpPVVVOR0A5Mi0oJCMjIyMjIyQoLTI5QEdOVVxkbHV9ho+YoaqzvMbP2eLs9f/////////////////////////57+Xc0si+tauhmI6Fe3JoX1VMQzkvJh0VCwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFCxUdJiQiHh4eHh4iJCguNTxDSlFZYWlye4SNlqCps7zGz9ni7PX/////////9ezi2c/GvLOqoZiPhn11bGRcVU5HQDkyLSgkIyMjIyMjJCgtMjlAR05VVU9KRkNBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUNGSk9VXGNrc3uEjZafqLG7xM7X4er0/f/////////////////////////////////////////////////////////Gw8HAv76+vr6+vr6+vr6+vr6+vr6/wMLEx8rBt66km5KJf3duZV1VTkdBPDk3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzk8QUdOVVVOR0A6NjEuLS0tLS0tLjE2OkBHTlVcY2pyeoKLlJ2mrrfAytPc5e/4//////////////////////////fu5NrQxryyqZ+Vi4J4b2VcUkk/Ni0jGRAHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHEBkgGxkVFBQUFRkbICcuNTxDS1NcZW53gIqTnaawucLM1t/p8/z////////47+Xc08rAt66mnZSLgnpyamNcVU5HQDo2MS4tLS0tLS0uMTY6QEdOVVVOR0E8OTc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3OTxBR05VXWVud3+JkpukrrfBy9Te6PH7/////////////////////////////////////////////////////////8/Ny8rJyMjIyMjIyMjIyMjIyMjIyMnKzM7RyL61q6GYjoV7cmlgV09HQDkzLy0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLzM5QEdPV1VOSEM/Ozg3Nzc3Nzc4Oz9DSE5VXGNqcXiAiJCZoaqzvMXO1+Dp8vz/////////////////////////9uzi2M/Fu7GnnZOJf3ZsYllPRjwzKSAWDgUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUOFhkSDwsKCgoLDxIZICcuNT1FTldhanN9h5CZo6y2wMnT3ebw+v////////zy6eDXzsW8s6qhmZCIgHhxamNcVU5IQz87ODc3Nzc3Nzg7P0NITlVXT0dAOTMvLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0vMzlAR09XYGlye4WOmKGrtb7I0tzl7/n/////////////////////////////////////////////////////////2dfV09PS0tLS0tLS0tLS0tLS0tLS09TW2NDGvLKpn5WLgnhvZVxTSkE5MSsmIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMmKzE5QUpTXFZRTEhEQkFBQUFBQUJESExRVlxjanF4f4eOlp6mr7jAydLb5O32///////////////////////////16+HYzsS6sKackoh+dGpgVkxDOS8mHRQKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUEgsFBQAAAAUFCxIZICcvOEFKVF1ncHqDjZagqrS9x9Hb5e74//////////bt5NvSycC4r6aelo6Hf3hxamNcVlFMSERCQUFBQUFBQkRITFFWXFNKQTkxKyYjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyYrMTlBSlNcZW94gouVn6myvMbQ2uTu9//////////////////////////////////////////////////////////j4d/d3dzc3Nzc3Nzc3Nzc3Nzc3Nzd3uDYz8W7saedk4l/dmxiWU9GPDMrIx0ZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGR0jKzM8Rk9ZXllVUU5MS0tLS0tLTE5RVVleZGpxeH+GjZWcpKy0vcXO1+Dp8vr///////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZEAcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABxALBQAAAAAAAAAFCxIZIis0PkhRWmRtd4GKlJ6osrvFz9nj7ff/////////+vLp4NfOxb20rKSclY2Gf3hxamReWVVRTkxLS0tLS0tMTlFVWV5ZT0Y8MysjHRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZHSMrMzxGT1libHZ/iZOdp7G7xc/Y4uz2/////////////////////////////////////////////////////////+zq6efm5ubm5ubm5ubm5ubm5ubm5ufo4djOxLqwppySiH50amBWTEM5LyYdFRAPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8QFR0mLzlDTFZgYl5aV1ZVVVVVVVVWV1peYmdscnh/ho2UnKOqsrrCytPc5O32////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFCwUAAAAAAAAAAAAFCxUeKDE7RE5XYWt1f4iSnKawusTO2OLs9v//////////9u3k3NPKwrqyqqOclI2Gf3hybGdiXlpXVlVVVVVVVVZXWl5iYFZMQzkvJh0VEA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDxAVHSYvOUNMVmBqdH6IkpymsLrEztjh6/X/////////////////////////////////////////////////////////9vTz8fDw8PDw8PDw8PDw8PDw8PDw8evh183Dua+lm5GHfXNpX1VLQTctIxkQBwUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQcQGSMtN0FLVV9pZ2RhYF9fX19fX2BhZGdrcHV6gIeNlJyjqrG4wMjQ2OHp8vv////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUKAAAAAAAAAAAAAAAKEhskLjhCTFZgaXN9h5Gbpa+5w83X4ev1///////////78unh2NDIwLixqqOclI2HgHp1cGtnZGFgX19fX19fYGFkZ2lfVUtBNy0jGRAHBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBxAZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f///////////////////////////////////////////////////////////vz7+vr6+vr6+vr6+vr6+vr6+vr16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lwbWtpaWlpaWlpaWttcHR5fYKIjpWco6qxuL/Gztbe5u/3//////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////37+be1s7Gv7ixqqOclY6Ign15dHBta2lpaWlpaWlpa21waV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1//////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN3dXNzc3Nzc3NzdXd6fYKGi5CWnKOqsbi/xs3V3OTs9Pz/////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFBQAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////z07OTc1c3Gv7ixqqOclpCLhoJ9end1c3Nzc3Nzc3N1d3NpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X/////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc31/fX19fX19fX1/gYOHi4+UmZ6kqrG4v8bN1Nvj6vL6///////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUFAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1//////////////ry6uPb1M3Gv7ixqqSemZSPi4eDgX99fX19fX19fX99c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeHh4eHh4eHh4iKjZCUmJ2hpqyyuL/GzdTb4unx+P////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X///////////////jx6eLb1M3Gv7iyrKahnZiUkI2KiIeHh4eHh4eHh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1///////////////////////////////////////////////////////////////////////////////////9+/Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5GRkZGRkZGRkpSWmZ2hpqqvtLrAxs3U2+Lp8Pj/////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFCgAAAAAAAAAAAAAAChIbJC44QkxWYGlzfYeRm6WvucPN1+Hr9f////////////////jw6eLb1M3GwLq0r6qmoZ2ZlpSSkZGRkZGRkZGHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X7/f////////////////////////////////////////////////////////////////////////////369/Tx7+vh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZubm5ubm5ucnqCjpqqus7i9wsjO1dvi6fD3///////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAULBQAAAAAAAAAAAAULFR4oMTtETldha3V/iJKcprC6xM7Y4uz2//////////////////fw6eLb1c7Iwr24s66qpqOgnpybm5ubm5ubkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr7/H09/r9//////////////////////////////////////////////////////////////////////349PHt6ujl5OHXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WlpaWlpaaoqqyws7e8wMXK0Nbc4+nw9/////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZEAcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABxALBQAAAAAAAAAFCxIZIis0PkhRWmRtd4GKlJ6osrvFz9nj7ff///////////////////fw6ePc1tDKxcC8t7OwrKqopqWlpaWlpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4eTl6Ort8fT4/f////////////////////////////////////////////////////////////////349O/r5+Th3tza2NfNw7mvpZuRh31zaV9VS0E3LSMZEAcFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUHEBkjLTdBS1VfaXN9h5Gbpa+vr6+vsLK0trm8wMXJztPY3uTq8fj/////////////////////////////////////9evh2M7EurCmnJKIfnRqYFZMQzkvJh0UCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFBILBQUAAAAFBQsSGSAnLzhBSlRdZ3B6g42WoKq0vcfR2+Xu+P////////////////////jx6uTe2NPOycXAvLm2tLKwr6+vr6+lm5GHfXNpX1VLQTctIxkQBwUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQcQGSMtN0FLVV9pc32HkZulr7nDzdfY2tze4eTn6+/0+P3///////////////////////////////////////////////////////////759O/r5uLe2tfU0tDPzs3EurCmnJKIfnRqYFZMQzkvJh0VEA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDxAVHSYvOUNMVmBqdH6IkpymsLm5ubm6u73AwsbKztLX3OHm7PL4///////////////////////////////////////27OLYz8W7saedk4l/dmxiWU9GPDMpIBYOBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ4WGRIPCwoKCgsPEhkgJy41PUVOV2Fqc32HkJmjrLbAydPd5vD6//////////////////////jy7Obh3NfSzsrGwsC9u7q5ubm5sKackoh+dGpgVkxDOS8mHRUQDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PEBUdJi85Q0xWYGp0foiSnKawusTNzs/Q0tTX2t7i5uvv9Pn+///////////////////////////////////////////////////////79fDr5uLd2dXRzsvIxsXEw8O7saedk4l/dmxiWU9GPDMrIx0ZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGR0jKzM8Rk9ZYmx2f4mTnaexu8PDw8TFx8nMz9PX2+Dk6e/0+v////////////////////////////////////////fu5NrQxryyqZ+Vi4J4b2VcUkk/Ni0jGRAHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHEBkgGxkVFBQUFRkbICcuNTxDS1NcZW53gIqTnaawucLM1t/p8/z///////////////////////r07+nk4NvX08/MycfFxMPDw7uxp52TiX92bGJZT0Y8MysjHRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZHSMrMzxGT1libHZ/iZOdp7G7w8PExcbIy87R1dnd4ubr8PX7////////////////////////////////////////////////////+fPt6OLd2dTQzMjEwb68u7q5ubmyqZ+Vi4J4b2VcU0pBOTErJiMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjJisxOUFKU1xlb3iCi5WfqbK8xs3Nzs/R09bZ3ODk6e3y9/z/////////////////////////////////////////+e/l3NLIvrWroZiOhXtyaF9VTEM5LyYdFQsFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQsVHSYkIh4eHh4eIiQoLjU8Q0pRWWFpcnuEjZagqbO8xs/Z4uz1//////////////////////////z38u3p5ODc2dbT0c/Ozc3GvLKpn5WLgnhvZVxTSkE5MSsmIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMmKzE5QUpTXGVveIKLlZ+psrm5ubq7vL7BxMjM0NTZ3eLo7fP5//////////////////////////////////////////////////jx6+Xf2tXQzMfDvru3tbKxsK+vr6+roZiOhXtyaWBXT0dAOTMvLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0vMzlAR09XYGlye4WOmKGrtb7I0tfY2dvd3+Ll6e3y9vv////////////////////////////////////////////78eje1MvBt66km5KIfnVsYllPRjwzKyIZEAcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHEBkiKy4rKCgoKCgrLjE2PENKUVhgZ293gIiRmqOttr/J0tzl7/j////////////////////////////79vLt6eXi393b2djX0si+tauhmI6Fe3JpYFdPR0A5My8tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS8zOUBHT1dgaXJ7hY6Yoauvr6+vsLGytbe7vsPHzNDV2t/l6/H4///////////////////////////////////////////////38erj3dfRzMfDvrq1sa6rqaempaWlpaWkm5KJf3duZV1VTkdBPDk3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzk8QUdOVV1lbnd/iZKbpK63wcvU3uLj5ebp7O/y9vr///////////////////////////////////////////////306uHXzsS7saielYuCeG9lXFNKQTgvJh0VDgUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ4VHSYvODQyMjIyMjQ4Oz9ESlFYYGdudX2FjpafqLG6w8zW3+jy+///////////////////////////////+vby7+zp5uXj4t7Uy8G3rqSbkol/d25lXVVOR0E8OTc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3OTxBR05VXWVud3+JkpukpaWlpaWmp6mrrrG1ur7Dx8zR193j6vH3////////////////////////////////////////////+PDp4tzVz8nEvrq1sayopKGfnZybm5ubm5ydlo2Ee3NrY1xVT0pGQ0FBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ0ZKT1VcY2tze4SNlp+osbvEztfh6u3u8PP1+Pz///////////////////////////////////////////////////ft5NrRx760q6GYjoV7cmlgV05FPDMrIxsSCwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAULEhsjKzM8Pjw8PDw8PkFESExSWGBnbnV8g4uTm6Sstb7H0Nnj7PX///////////////////////////////////z49fPw7u3q4dfOxLuxqJ+WjYR7c2tjXFVPSkZDQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDRkpPVVxja3N7hI2WnZybm5ubm5ydn6GkqKyxtbq+xMnP1dzi6fD4//////////////////////////////////////////jx6eLb1M7Hwbu2sayoo5+bmJWTkpGRkZGRkpOVkomBeXFqY11XU09MS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tMT1NXXWNqcXmBiZKao6y1vsjR2uTs7e7w8/X4/P//////////////////////////////////////////////////+vDn3dTKwbeupJuSiX93bmVcU0pBOTEoIBkSCwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFCxIZICgxOUFIRkZGRkZISk5RVVpgZ251fIOKkZmhqbK6w8zU3ebw+f///////////////////////////////////Pj18/Du7ezk2tHIvrWso5qSiYF5cWpjXVdTT0xLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0xPU1ddY2pxeYGJkpWTkpGRkZGRkpOVmJufo6issba7wcfO1Nvi6fH4///////////////////////////////////////68urj29TNxr+5s62oo5+alpKOi4mIh4eHh4eIiYuOj4d/eHFrZWBcWVZVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVZZXGBla3F4f4ePl6CosbrDzNXe4eLj5ebp7O/y9vr////9+/n39vX19fX19fX19fX19fX19fX19fX19fX19fX19fX19Orh187Eu7Gon5aNhHtyaWBXT0c/Ni4nIBkSCwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQsSGSAnLjY/R09QUFBQUFFUV1peY2hudXyDipGYn6evt7/I0Nni6/T19fX19fX19fX19fX19fX19fb3+fv9////+vby7+zp5uXj4uHe1czDurGooJePh394cWtlYFxZVlVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVllcYGVrcXh/h4+Oi4mIh4eHh4eIiYuOkpaan6OorbO5v8bN1Nvj6vL6/////////////////////////////////////PTs5NzVzca/uLGrpaCalpGNiYWCf359fX19fX5/goWJjYZ/eXNuaWViYF9fX19fX19fX19fX19fX19fX19fX19fX19fYGJlaW5zeX+GjpWdpa22vsfQ19fX2Nnb3d/i5ent8vb69/Tx7+7s6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vr6+Ta0ci+tayjmpGIf3duZV1VTEQ8NS4nIBkSCwUAAAAAAAAAAAAAAAAAAAAAAAAAAAULEhkgJy41PERMVVpaWlpaW11hZGdrcHZ8g4qRmJ+mrrW9xc3W3ufr6+vr6+vr6+vr6+vr6+vr6+vr7O7v8fT3+vby7enl4t/d29nY19fX0Me+tq2lnZWOhn95c25pZWJgX19fX19fX19fX19fX19fX19fX19fX19fX19gYmVpbnN5f4aNiYWCf359fX19fX5/goWJjZGWmqClq7G4v8bN1dzk7PT8///////////////////////////////////37+be1s7Gv7ixqqOdl5KNiIR/e3h2dHNzc3NzdHZ4e3+EiIeBe3dyb2xqaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlqbG9yd3uBh46UnKOrs7vEzM3Nzc3Oz9HT1tnc4OTp7fHt6ujl5OLh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4d7VzMO6saiflo2Ee3NrY1pSSkM8NS4nIBkSDgcFAAAAAAAAAAAAAAAAAAAAAAUHDhIZICcuNTxDSlJaY2RkZGRlZ2ptcHR5foSKkZifpq20vMPL09vh4eHh4eHh4eHh4eHh4eHh4eHh4eHi5OXo6u3x7enk4NzZ1tPRz87Nzc3NzMS7s6ujnJSOh4F7d3JvbGppaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWpsb3J3e4GHiIR/e3h2dHNzc3NzdHZ4e3+EiI2Sl52jqrG4v8bO1t7m7/f/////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qqajoJ6cm5ubm5ubm5ucnqCjpqqsqKShn52cm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5uZkIiAeHFqY11XU05KRkNBQUFBQUNGSk5TV11janF4gIiQmaGqs7zFztfg6fL7////////////////////////////7uTb0snAt66mnZSLgnpyamNcVU9KRUE8OTc3Nzc3OTxBRUpPVVxjanJ6gouUnaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWmp6mrrqqmoZ2ZlpSSkZGRkZGRkZGSlJaZnaGmqq+0urq1sa6rqaempaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaanqauusa6nn5iRioN8dW5nYFpVT0pFQTw5NjMvLS0tLS0tLS0tLS8zNjk8QUVKT1VaYGdudXyDipGYn6ChoqSmqaempaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaanqauusbW6urSvqqahnZmWlJKRkZGRkZGRkZKUlpmdoaaqrqupp6alpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlnZSLgnpyamNcVU9KRUE8OTc3Nzc3OTxBRUpPVVxjanJ6gouUnaaut8DJ0tvk7vf////////////////////////////q4dfOxbyzqqGYj4Z9dWxkXFVOR0E8ODMvLS0tLS0vMzg8QUdOVVxkbHV9ho+Yoaqvr6+vr6+vr6+vr6+vr6+vr6+vr6+vr7CxsqymoZ2YlJCNioiHh4eHh4eHh4iKjZCUmJ2hpqyysayopKGfnZybm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubnJ2foaSorK2mn5iRioN8dW5oY11XU05KRkM/PDk3Nzc3Nzc3Nzc3OTw/Q0ZKTlNXXWNobnV8g4qRmJ+mqquopKGfnZybm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubnJ2foaSorLGyrKahnZiUkI2KiIeHh4eHh4eHiIqNkJSYnaGmrLKxsK+vr6+vr6+vr6+vr6+vr6+vr6+vr6+vqqGYj4Z9dWxkXFVOR0E8ODMvLS0tLS0vMzg8QUdOVVxkbHV9ho+YoaqzvMXO1+Hq9P3//////////////////////////+fd1MrBuK+mnZSLgnlwZ15WTkdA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4eHh3tTKwLato5mPhXxyaF9VTEM6MSggFg4HBQAAAAAABQcOFiAoMTpDTFVfaHJ8hY+Zo622wMrU3ujy/P/////////////////////////d08m/tauhl42EenBmXFJJPzYtJBsSCgAAAAAAAAAAAAoSGyQtNj9JUlxmcHqEjZehq7W/ydPd5+vr6+vr6eDXzsW9tKyknJWNhn94cWpkXllVUU5MS0tLS0tLTE5RVVleZGpxeH+Gf3lzbmllYmBfX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fYGJlaW5zeX+GjpWdpa2rpaCalpGNiYWCfnt4dnRzc3Nzc3Nzc3NzdHZ4e36ChYmNkZaaoKWrraWdlY6Gf3lzbmllYmBfX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fYGJlaW5zeX+Gf3hxamReWVVRTkxLS0tLS0tMTlFVWV5kanF4f4aNlZykrLS9xc7X4Onr6+vr6+fd08m/tauhl42EenBmXFJJPzYtJBsSCgAAAAAAAAAAAAoSGyQtNj9JUlxmcHqEjZehq7W/ydPd5/H7/////////////////////////9zSyL60qqCWjIJ4bmRbUUc9MykgFg4FAAAAAAAAAAAABQ4WICkzPUdRW2RueIKMlqCqtL7I0tzm8PX19e3k29LJwLivpp6Wjod/eHFqY1xWUUxIREJBQUFBQUFCREhMUVZcY2pxeH94cWtlYFxZVlVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVWWVxgZWtxeH+Hj5egqLGtqKOfmpaSjouIhYJ/fn19fX19fX19fX1+f4KFiIuOkpaan6OorbGooJePh394cWtlYFxZVlVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVWWVxgZWtxeH94cWpjXFZRTEhEQkFBQUFBQUJESExRVlxjanF4f4eOlp6mr7jAydLb5O319fXw5tzSyL60qqCWjIJ4bmRbUUc9MykgFg4FAAAAAAAAAAAABQ4WICkzPUdRW2RueIKMlqCqtL7I0tzm8Pr/////////////////////////3NLIvrSqoJaMgnhuZFpQRjwyKB4UCgAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjS3Obw+vzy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r6+vr6+vr6+vr6+vr6+vr6+vr6igl4+Hf3hxa2VgXFlWVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVZZXGBla3F1bGRcVU5HQDkyLSgkIyMjIyMjJCgtMjlAR05VXGRsdX2Gj5ihqrO8xs/Z4uz1//////////jx6eLb1M7Hwbu2sayoo5+bmJWTkpGRkZGRkpOVmJufo6issba7wcfO1Nvi6fH4//////////////////////////////////////////jw6eLc1c/JxL66tbGsqKShn52cm5ubm5ucnZ+hpKissbW6vbizrqqmo6CenJubm5ubm5ubnJ6go6aqrrOupp2Ui4J6cmpjXFVOR0A6NjEuLS0tLS0tLjE2OkBHTlVcY2pyenlzbmllYmBfX19fX19fX19fX19fX19fX19fX19fX1xZVlVVVVVVVVZZXGBlaW5zeX+GjpWdpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWdlY6Gf3lzbmllYFxZVlVVVVVVVVZZXF9fX19fX19fX19fX19fX19fX19fX19fYGJlaW5zeXpyamNcVU5HQDo2MS4tLS0tLS0uMTY6QEdOVVxjanJ6gouUnaaut8DK09zl7/j///////////jw6eLc1c/JxL66tbGsqKShn52cm5ubm5ucnZ+hpKissbW6vsTJz9Xc4unw+P////////////////////////////////////////////fx6uPd19HMx8O+urWxrqupp6alpaWlpaanqauusbW6vrq0r6qmoZ2ZlpSSkZGRkZGRkZGSlJaZnaGmqq+qoZmQiIB4cWpjXFVOSEM/Ozg3Nzc3Nzc4Oz9DSE5VXGNqcXiAgXt3cm9samlpaWlpaWlpaWlpaWlpaWlpaWlpY11XU09MS0tLS0tLTE9TV11janF4f4aOlZubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5uVjoZ/eHFqY11XU09MS0tLS0tLTE9TV11jaWlpaWlpaWlpaWlpaWlpaWlpaWlqbG9yd3uBgHhxamNcVU5IQz87ODc3Nzc3Nzg7P0NITlVcY2pxeICIkJmhqrO8xc7X4Ony/P////////////fx6uPd19HMx8O+urWxrqupp6alpaWlpaanqauusbW6vsPHzNHX3ePq8ff///////////////////////////////////////////////jx6+Xf2tXQzMfDvru3tbKxsK+vr6+vsLGytbe7vr+4sqymoZ2YlJCNioiHh4eHh4eHh4iKjZCUmJ2hpqymnpaOh394cWpjXFZRTEhEQkFBQUFBQUJESExRVlxjanF4f4eJhH97eHZ0c3Nzc3Nzc3Nzc3Nzc3Nzc3NxamNcVU9KRkNBQUFBQUFDRkpPVVxjanF4f4ePkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkY+Hf3hxamNcVU9KRkNBQUFBQUFDRkpPVVxjanFzc3Nzc3Nzc3Nzc3Nzc3Nzc3R2eHt/hImHf3hxamNcVlFMSERCQUFBQUFBQkRITFFWXGNqcXh/h46WnqavuMDJ0tvk7fb///////////////jx6+Xf2tXQzMfDvru3tbKxsK+vr6+vsLGytbe7vsPHzNDV2t/l6/H4//////////////////////////////////////////////////nz7eji3dnU0MzIxMG+vLu6ubm5ubm6u7y+wcS/uLGqpJ6ZlI+Lh4OBf319fX19fX19f4GDh4uPlJmepKqknJWNhn94cWpkXllVUU5MS0tLS0tLTE5RVVleZGpxeH+GjZKNiYWCf359fX19fX19fX19fX19fX15cWpjXFVOR0E8OTc3Nzc3Nzk8QUdOVVxjanF5gYeHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4F5cWpjXFVOR0E8OTc3Nzc3Nzk8QUdOVVxjanF5fX19fX19fX19fX19fX19fn+ChYmNko2Gf3hxamReWVVRTkxLS0tLS0tMTlFVWV5kanF4f4aNlZykrLS9xc7X4Ony+v////////////////nz7eji3dnU0MzIxMG+vLu6ubm5ubm6u7y+wcTIzNDU2d3i6O3z+f////////////////////////////////////////////////////v18Ovm4t3Z1dHOy8jGxcTDw8PDw8TFxsjGv7ixqqOclpCLhoJ9end1c3Nzc3Nzc3N1d3p9goaLkJaco6qjnJSNhn94cmxnYl5aV1ZVVVVVVVVWV1peYmdscnh/ho2UmpaSjouJiIeHh4eHh4eHh4eHh4eEe3NrY1xVTkdAOTMvLS0tLS0tLzM5QEdOVVxja3N7fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19e3NrY1xVTkdAOTMvLS0tLS0tLzM5QEdOVVxja3N7hIeHh4eHh4eHh4eHh4eIiYuOkpaalI2Gf3hybGdiXlpXVlVVVVVVVVZXWl5iZ2xyeH+GjZSco6qyusLK09zk7fb///////////////////v18Ovm4t3Z1dHOy8jGxcTDw8PDw8TFxsjLztHV2d3i5uvw9fv///////////////////////////////////////////////////////759O/r5uLe2tfU0tDPzs3Nzc3Nzs/Oxr+4saqjnJWOiIJ9eXRwbWtpaWlpaWlpaWttcHR5fYKIjpWco6qjnJSNh4B6dXBrZ2RhYF9fX19fX2BhZGdrcHV6gIeNlJyjn5uYlZOSkZGRkZGRkZGRkZGRiX93bmVdVU5HQDkxKyYjIyMjIyMmKzE5QEdOVV1lbnRzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3N0bmVdVU5HQDkxKyYjIyMjIyMmKzE5QEdOVV1lbnd/iZGRkZGRkZGRkZGRkZKTlZibn6OclI2HgHp1cGtnZGFgX19fX19fYGFkZ2twdXqAh42UnKOqsbjAyNDY4eny+/////////////////////759O/r5uLe2tfU0tDPzs3Nzc3Nzs/Q0tTX2t7i5uvv9Pn+///////////////////////////////////////////////////////////9+PTv6+fk4d7c2tjY19fX19fY0MjAuLGqo5yUjYeAenVwa2dkYWBfX19fX19gYWRna3B1eoCHjZSco6qjnJWOiIJ9eXRwbWtpaWlpaWlpaWttcHR5fYKIjpWco6qopKGfnZybm5ubm5ubm5ubmI6Fe3JpYFdPR0A5MSojHRkZGRkZGR0jKjE5QEdPV2BpamlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWlpaWppYFdPR0A5MSojHRkZGRkZGR0jKjE5QEdPV2BpcnuFjpibm5ubm5ubm5ubnJ2foaSoqqOclY6Ign15dHBta2lpaWlpaWlpa21wdHl9goiOlZyjqrG4v8bO1t7m7/f////////////////////////9+PTv6+fk4d7c2tjY19fX19fY2Nrc3uHk5+vv9Pj9/////////////////////////////////////////////////////////////////fj08e3q6OXk4uHh4eHh3NPKwrqyqqOclI2Gf3hybGdiXlpXVlVVVVVVVVZXWl5iZ2xyeH+GjZSco6qjnJaQi4aCfXp3dXNzc3Nzc3NzdXd6fYKGi5CWnKOqsbGuq6mnpqWlpaWlpaWlpZ+Vi4J4b2VcU0pBOTEqIxwVEA8PDw8QFRwjKjE5QUpTXGJgX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fX19fYGJcU0pBOTEqIxwVEA8PDw8QFRwjKjE5QUpTXGVveIKLlZ+lpaWlpaWlpaWmp6mrrrGxqqOclpCLhoJ9end1c3Nzc3Nzc3N1d3p9goaLkJaco6qxuL/GzdXc5Oz0/P///////////////////////////fj08e3q6OXk4uHh4eHh4eHi5OXo6u3x9Pj9//////////////////////////////////////////////////////////////////////369/Tx7+7s6+vr6eDXzsW9tKyknJWNhn94cWpkXllVUU5MS0tLS0tLTE5RVVleZGpxeH+GjZWcpKqknpmUj4uHg4F/fX19fX19fX1/gYOHi4+UmZ6kqrG4u7e1srGwr6+vr6+vr6+nnZOJf3ZsYllPRjwzKyMcFQ4HBQUFBQcOFRwjKzM8Rk9ZWVZVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVWWVlPRjwzKyMcFQ4HBQUFBQcOFRwjKzM8Rk9ZYmx2f4mTnaevr6+vr6+vr7CxsrW3u7ixqqSemZSPi4eDgX99fX19fX19fX+Bg4eLj5SZnqSqsbi/xs3U2+Pq8vr///////////////////////////////369/Tx7+7s6+vr6+vr6+zu7/H09/r9/////////////////////////////////////////////////////////////////////////////fv59/b19e3k29LJwLivpp6Wjod/eHFqY1xWUUxIREJBQUFBQUFCREhMUVZcY2pxeH+HjpaepqymoZ2YlJCNioiHh4eHh4eHh4iKjZCUmJ2hpqyyuL/Ewb68u7q5ubm5ubm5sKackoh+dGpgVkxDOS8mHRUOBwAAAAAAAAcOFR0mLzlDTFNPTEtLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0xPU0xDOS8mHRUOBwAAAAAAAAcOFR0mLzlDTFZganR+iJKcprC5ubm5ubm5uru8vsHEv7iyrKahnZiUkI2KiIeHh4eHh4eHiIqNkJSYnaGmrLK4v8bN1Nvi6fH4/////////////////////////////////////fv59/b19fX19fX19vf5+/3///////////////////////////////////////////////////////////////////////////////////////zy6eDXzsW8s6qhmZCIgHhxamNcVU5IQz87ODc3Nzc3Nzg7P0NITlVcY2pxeICIkJmhqq+qpqGdmZaUkpGRkZGRkZGRkpSWmZ2hpqqvtLrAxs3LyMbFxMPDw8PDw7mvpZuRh31zaV9VS0E3LSMZEAcAAAAAAAAAAAcQGSMtN0FLSkZDQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ0ZKS0E3LSMZEAcAAAAAAAAAAAcQGSMtN0FLVV9pc32HkZulr7nDw8PDw8PExcbIy83GwLq0r6qmoZ2ZlpSSkZGRkZGRkZGSlJaZnaGmqq+0usDGzdTb4unw+P//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////+O/l3NPKwLeupp2Ui4J6cmpjXFVOR0A6NjEuLS0tLS0tLjE2OkBHTlVcY2pyeoKLlJ2mrrOuqqajoJ6cm5ubm5ubm5ucnqCjpqqus7i9wsjO1dTS0M/Ozc3Nzc3Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAABQ8ZIy03QUdBPDk3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc5PEFHQTctIxkPBQAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPNzc3Nzc7P0NLU1c7Iwr24s66qpqOgnpybm5ubm5ubm5yeoKOmqq6zuL3CyM7V2+Lp8Pf////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////17OLZz8a8s6qhmI+GfXVsZFxVTkdAOTItKCQjIyMjIyMkKC0yOUBHTlVcZGx1fYaPmKGqs7ezsKyqqKalpaWlpaWlpaaoqqyws7e8wMXK0Nbc3tza2NjX19fXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAFDxkjLTdBQDkzLy0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS8zOUBBNy0jGQ8FAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X19fX2Nja3N7c1tDKxcC8t7OwrKqopqWlpaWlpaWlpqiqrLCzt7zAxcrQ1tzj6fD3/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////PPp39bMwrmwpp2Ui4J5cGdeVk5HQDkxKiQgGxkZGRkZGRsgJCoxOUBHTlZeZ3B5gouUnaawuby5trSysK+vr6+vr6+vsLK0trm8wMXJztPY3uTo5eTi4eHh4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAUPGSMtN0E5MSsmIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjJisxOUE3LSMZDwUAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh4eHh4uTl6OTe2NPOycXAvLm2tLKwr6+vr6+vr6+wsrS2ubzAxcnO09je5Orx+P/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////68Obd08nAtqyjmZCHfXRrYllRSEA5MSojHBYSDw8PDw8PEhYcIyoxOUBIUVlia3R9h5CZo6y2wMLAvbu6ubm5ubm5ubm6u73AwsbKztLX3OHm7PHv7uzr6+vh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAABQ8ZIy03PDMrIx0ZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkdIyszPDctIxkPBQAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr6+vs7u/x7Obh3NfSzsrGwsC9u7q5ubm5ubm5ubq7vcDCxsrO0tfc4ebs8vj///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////ju5dvRx720qqCWjYN6cGdeVUxDOjIqIxwVDgoFBQUFBQUKDhUcIyoyOkNMVV5ncHqDjZagqrS9x8nHxcTDw8PDw8PDw8TFx8nMz9PX2+Dk6e/0+vn39vX16+HXzcO5r6WbkYd9c2lfVUtBNy0jGRAHAAAAAAAAAAAHEBkjLTc5LyYdFRAPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PEBUdJi85Ny0jGRAHAAAAAAAAAAAHEBkjLTdBS1VfaXN9h5Gbpa+5w83X4ev19fb3+fr07+nk4NvX08/MycfFxMPDw8PDw8PDxMXHyczP09fb4OTp7/T6////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9+3j2c/Fu7KonpSKgXdtZFpRSD82LSQcFQ4HAAAAAAAAAAAHDhUcJC02P0hRWmRtd4GKlJ6osrvFz9HPzs3Nzc3Nzc3Nzs/R09bZ3ODk6e3y9/z///////Xr4djOxLqwppySiH50amBWTEM5LyYdFQ4HAAAAAAAABw4VHSYvOTctIxkQBwUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUHEBkjLTc5LyYdFQ4HAAAAAAAABw4VHSYvOUNMVmBqdH6IkpymsLrEztjh6/X///////z38u3p5ODc2dbT0c/Ozc3Nzc3Nzc3Oz9HT1tnc4OTp7fL3/P/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////27OLYzsS6sKackoh/dWthV05EOzEoIBYOBwAAAAAAAAAAAAAHDhYgKDE7RE5XYWt1f4iSnKawusTO2NnY19fX19fX19fY2dvd3+Ll6e3y9vv/////////9uzi2M/Fu7GnnZOJf3ZsYllPRjwzKyMcFQ4HBQUFBQcOFRwjKzM8Ny0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtNzwzKyMcFQ4HBQUFBQcOFRwjKzM8Rk9ZYmx2f4mTnaexu8XP2OLs9v/////////79vLt6eXi393b2djX19fX19fX19jZ293f4uXp7fL2+/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaWBWTEI4LiQbEgoAAAAAAAAAAAAAAAAKEhskLjhCTFZgaXN9h5Gbpa+5w83X4eLh4eHh4eHh4eLj5ebp7O/y9vr////////////37uTa0Ma8sqmflYuCeG9lXFNKQTkxKiMcFRAPDw8PEBUcIyoxOUE3LSMZDwUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8ZIy03QTkxKiMcFRAPDw8PEBUcIyoxOUFKU1xlb3iCi5WfqbK8xtDa5O73////////////+vby7+zp5uXj4uHh4eHh4eHh4uPl5uns7/L2+v//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6+vr6+vr6+vr7O3u8PP1+Pz///////////////nv5dzSyL61q6GYjoV7cmlgV09HQDkxKiMdGRkZGRkZHSMqMTlAQTctIxkPBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDxkjLTdBQDkxKiMdGRkZGRkZHSMqMTlAR09XYGlye4WOmKGrtb7I0tzl7/n///////////////z49fPw7u3s6+vr6+vr6+vs7e7w8/X4/P/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9fX19fX19fX29/j6/P//////////////////+/Ho3tTLwbeupJuSiX93bmVdVU5HQDkxKyYjIyMjIyMmKzE5QEdBNy0jGQ8FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUPGSMtN0FHQDkxKyYjIyMjIyMmKzE5QEdOVV1lbnd/iZKbpK63wcvU3ujx+////////////////////Pr49/b19fX19fX19fb3+Pr8//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1///////////////////////////////////99Orh187Eu7Gon5aNhHtza2NcVU5HQDkzLy0tLS0tLS8zOUBHS0E3LSMZDwUAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUAAAAABQ8ZIy03QUtHQDkzLy0tLS0tLS8zOUBHTlVcY2tze4SNlp+osbvEztfh6vT9////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////37eTa0ci+tayjmpKJgXlxamNcVU5HQTw5Nzc3Nzc3OTxBR05LQTctIxkPBQAAAAAFDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PBQAAAAAFDxkjLTdBS05HQTw5Nzc3Nzc3OTxBR05VXGNqcXmBiZKao6y1vsjR2uTt9//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////rx597VzMO6saigl4+Hf3hxamNcVU9KRkNBQUFBQUFDRkpPVUtBNy0jGQ8FAAAAAAUPGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGQ8FAAAAAAUPGSMtN0FLVU9KRkNBQUFBQUFDRkpPVVxjanF4f4ePl6CosbrDzNXe5/H6//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1/////////////////////////////////////fTr4tnQx762raWdlY6Gf3hxamNdV1NPTEtLS0tLS0xPU1dVS0E3LSMZDwUAAAAABQ8ZIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMZDwUAAAAABQ8ZIy03QUtVV1NPTEtLS0tLS0xPU1ddY2pxeH+GjpWdpa22vsfQ2eLr9P3/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpYFZMQjguJBsSCgAAAAAAAAAAAAAAAAoSGyQuOEJMVmBpc32HkZulr7nDzdfh6/X/////////////////////////////////////+O/m3dXMxLuzq6OclI2Gf3hxa2VgXFlWVVVVVVVVVllcX1VLQTctIxkPBQAAAAAFDxkjLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tIxkPBQAAAAAFDxkjLTdBS1VfXFlWVVVVVVVVVllcYGVrcXh/ho2UnKOrs7vEzNXd5u/4///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////27OLYzsS6sKackoh/dWthV05EOzEoIBYOBwAAAAAAAAAAAAAHDhYgKDE7RE5XYWt1f4iSnKawusTO2OLs9v/////////////////////////////////////99Ovi2tHJwbmxqqOclI2Gf3lzbmllYmBfX19fX19gYmVfVUtBNy0jGQ8FAAAAAAUPGSMtNzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Ny0jGQ8FAAAAAAUPGSMtN0FLVV9lYmBfX19fX19gYmVpbnN5f4aNlJyjqrG5wcnR2uLr9P3///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////ft49nPxbuyqJ6UioF3bWRaUUg/Ni0kHBUOBwAAAAAAAAAABw4VHCQtNj9IUVpkbXeBipSeqLK7xc/Z4+33///////////////////////////////////////58Ojf18/Hv7ixqqOclI6HgXt3cm9samlpaWlpaWpsaV9VS0E3LSMZDwUAAAAABQ8ZIy03QUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUE3LSMZDwUAAAAABQ8ZIy03QUtVX2lsamlpaWlpaWpsb3J3e4GHjpSco6qxuL/Hz9ff6PD5////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////+O7l29HHvbSqoJaNg3pwZ15VTEM6MiojHBUOCgUFBQUFBQoOFRwjKjI6Q0xVXmdweoONlqCqtL3H0dvl7vj///////////////////////////////////////717eXd1c7Gv7ixqqOclY+JhH97eHZ0c3Nzc3NzdHNpX1VLQTctIxkPBQAAAAAFDxkjLTdBS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLQTctIxkPBQAAAAAFDxkjLTdBS1VfaXN0c3Nzc3NzdHZ4e3+EiY+VnKOqsbi/xs7V3eXt9f7////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////68Obd08nAtqyjmZCHfXRrYllRSEA5MSojHBYSDw8PDw8PEhYcIyoxOUBIUVlia3R9h5CZo6y2wMnT3ebw+v////////////////////////////////////////vz6+Pc1M3Gv7ixqqOdl5KNiYWCf359fX19fX19c2lfVUtBNy0jGQ8FAAAAAAUPGSMtN0FLVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUtBNy0jGQ8FAAAAAAUPGSMtN0FLVV9pc319fX19fX1+f4KFiY2Sl52jqrG4v8bN1Nzj6/P7//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////zz6d/WzMK5sKadlIuCeXBnXlZOR0A5MSokIBsZGRkZGRkbICQqMTlAR05WXmdweYKLlJ2msLnCzNbf6fP8//////////////////////////////////////////nx6uLb1M3Gv7ixq6WgmpaSjouJiIeHh4eHh31zaV9VS0E3LSMZDwUAAAAABQ8ZIy03QUtVX19fX19fX19fX19fX19fX19fX19VS0E3LSMZDwUAAAAABQ8ZIy03QUtVX2lzfYeHh4eHh4iJi46SlpqgpauxuL/GzdTb4urx+f////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////Xs4tnPxryzqqGYj4Z9dWxkXFVOR0A5Mi0oJCMjIyMjIyQoLTI5QEdOVVxkbHV9ho+YoaqzvMbP2eLs9f////////////////////////////////////////////jx6eLb1M3Gv7mzraijn5uYlZOSkZGRkZGHfXNpX1VLQTctIxkPBQAAAAAFDxkjLTdBS1VfaWlpaWlpaWlpaWlpaWlpaWlpX1VLQTctIxkPBQAAAAAFDxkjLTdBS1VfaXN9h5GRkZGRkpOVmJufo6its7m/xs3U2+Lp8fj/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////+O/l3NPKwLeupp2Ui4J6cmpjXFVOR0A6NjEuLS0tLS0tLjE2OkBHTlVcY2pyeoKLlJ2mrrfAytPc5e/4//////////////////////////////////////////////fw6eLb1M7Hwbu2sayopKGfnZybm5ubkYd9c2lfVUtBNy0jGQ8FAAAAAAUPGSMtN0FLVV9pc3Nzc3Nzc3Nzc3Nzc3Nzc2lfVUtBNy0jGQ8FAAAAAAUPGSMtN0FLVV9pc32HkZubm5ucnZ+hpKissba7wcfO1Nvi6fD3///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////88ung187FvLOqoZmQiIB4cWpjXFVOSEM/Ozg3Nzc3Nzc4Oz9DSE5VXGNqcXiAiJCZoaqzvMXO1+Dp8vz///////////////////////////////////////////////fw6eLc1c/JxL66tbGuq6mnpqWlpZuRh31zaV9VS0E3LSMZDwUAAAAABQ8ZIy03QUtVX2lzfX19fX19fX19fX19fX1zaV9VS0E3LSMZDwUAAAAABQ8ZIy03QUtVX2lzfYeRm6WlpaanqauusbW6vsTJz9Xc4unw9//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////27eTb0snAuK+mnpaOh394cWpjXFZRTEhEQkFBQUFBQUJESExRVlxjanF4f4eOlp6mr7jAydLb5O32//////////////////////////////////////////////////fx6uPd19HMx8O+u7e1srGwr6+lm5GHfXNpX1VLQTctIxkPBQAAAAAFDxkjLTdBS1VfaXN9h4eHh4eHh4eHh4eHfXNpX1VLQTctIxkPBQAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+vsLGytbe7vsPHzNHX3ePq8ff///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////ry6eDXzsW9tKyknJWNhn94cWpkXllVUU5MS0tLS0tLTE5RVVleZGpxeH+GjZWcpKy0vcXO1+Dp8vr///////////////////////////////////////////////////jx6+Xf2tXQzMjEwb68u7q5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAUPGSMtN0FLVV9pc32HkZGRkZGRkZGRkYd9c2lfVUtBNy0jGQ8FAAAAAAUPGSMtN0FLVV9pc32HkZulr7m6u7y+wcTIzNDV2t/l6/H4//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////bt5NzTysK6sqqjnJSNhn94cmxnYl5aV1ZVVVVVVVVWV1peYmdscnh/ho2UnKOqsrrCytPc5O32//////////////////////////////////////////////////////nz7eji3dnV0c7LyMbFw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAABQ8ZIy03QUtVX2lzfYeRm5ubm5ubm5uRh31zaV9VS0E3LSMZDwUAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPFxsjLztHV2d3i6O3z+f//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////+/Lp4djQyMC4saqjnJSNh4B6dXBrZ2RhYF9fX19fX2BhZGdrcHV6gIeNlJyjqrG4wMjQ2OHp8vv///////////////////////////////////////////////////////v18Ovm4t7a19TS0M3Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAFDxkjLTdBS1VfaXN9h5GbpaWlpaWlm5GHfXNpX1VLQTctIxkPBQAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83Q0tTX2t7i5uvw9fv/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////9+/m3tbOxr+4saqjnJWOiIJ9eXRwbWtpaWlpaWlpaWttcHR5fYKIjpWco6qxuL/Gztbe5u/3//////////////////////////////////////////////////////////759O/r5+Th3tzXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAUPGSMtN0FLVV9pc32HkZulr6+vr6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfc3uHk5+vv9Pn+///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////89Ozk3NXNxr+4saqjnJaQi4aCfXp3dXNzc3Nzc3NzdXd6fYKGi5CWnKOqsbi/xs3V3OTs9Pz////////////////////////////////////////////////////////////9+PTx7ero4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAABQ8ZIy03QUtVX2lzfYeRm6WvubmvpZuRh31zaV9VS0E3LSMZDwUAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Ho6u3x9Pj9///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////68urj29TNxr+4saqknpmUj4uHg4F/fX19fX19fX1/gYOHi4+UmZ6kqrG4v8bN1Nvj6vL6/////////////////////////////////////////////////////////////////fr39Ovh183Dua+lm5GHfXNpX1VLQTctIxkPBQAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5ua+lm5GHfXNpX1VLQTctIxkPBQAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev09/r9///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////48eni29TNxr+4sqymoZ2YlJCNioiHh4eHh4eHh4iKjZCUmJ2hpqyyuL/GzdTb4unx+P/////////////////////////////////////////////////////////////////////16+HXzcO5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAUPGSMtN0FLVV9pc32HkZulr7m5r6WbkYd9c2lfVUtBNy0jGQ8FAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////48Oni29TNxsC6tK+qpqGdmZaUkpGRkZGRkZGRkpSWmZ2hpqqvtLrAxs3U2+Lp8Pj///////////////////////////////////////////////////////////////////////Xr4dfNw7mvpZuRh31zaV9VS0E3LSMZDwUAAAAABQ8ZIy03QUtVX2lzfYeRm6WvubmvpZuRh31zaV9VS0E3LSMZDwUAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////38Oni29XOyMK9uLOuqqajoJ6cm5ubm5ubm5ucnqCjpqqus7i9wsjO1dvi6fD3////////////////////////////////////////////////////////////////////////9evh183Dua+lm5GHfXNpX1VLQTctIxkQBwUFBQUHEBkjLTdBS1VfaXN9h5Gbpa+5ua+lm5GHfXNpX1VLQTctIxkQBwUFBQUHEBkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////38Onj3NbQysXAvLezsKyqqKalpaWlpaWlpaaoqqyws7e8wMXK0Nbc4+nw9//////////////////////////////////////////////////////////////////////////16+HYzsS6sKackoh+dGpgVkxDOS8mHRUQDw8PDxAVHSYvOUNMVmBqdH6IkpymsLq6sKackoh+dGpgVkxDOS8mHRUQDw8PDxAVHSYvOUNMVmBqdH6IkpymsLrEztjh6/X////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////48erk3tjTzsnFwLy5trSysK+vr6+vr6+vsLK0trm8wMXJztPY3uTq8fj///////////////////////////////////////////////////////////////////////////bs4tjPxbuxp52TiX92bGJZT0Y8MysjHRkZGRkZGR0jKzM8Rk9ZYmx2f4mTnaexu7uxp52TiX92bGJZT0Y8MysjHRkZGRkZGR0jKzM8Rk9ZYmx2f4mTnaexu8XP2OLs9v/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////48uzm4dzX0s7KxsLAvbu6ubm5ubm5ubm6u73AwsbKztLX3OHm7PL4////////////////////////////////////////////////////////////////////////////9+7k2tDGvLKpn5WLgnhvZVxTSkE5MSsmIyMjIyMjJisxOUFKU1xlb3iCi5WfqbK8vLKpn5WLgnhvZVxTSkE5MSsmIyMjIyMjJisxOUFKU1xlb3iCi5WfqbK8xtDa5O73///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////69O/p5ODb19PPzMnHxcTDw8PDw8PDw8TFx8nMz9PX2+Dk6e/0+v/////////////////////////////////////////////////////////////////////////////57+Xc0si+tauhmI6Fe3JpYFdPR0A5My8tLS0tLS0vMzlAR09XYGlye4WOmKGrtb6+tauhmI6Fe3JpYFdPR0A5My8tLS0tLS0vMzlAR09XYGlye4WOmKGrtb7I0tzl7/n////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////89/Lt6eTg3NnW09HPzs3Nzc3Nzc3Nzs/R09bZ3ODk6e3y9/z///////////////////////////////////////////////////////////////////////////////vx6N7Uy8G3rqSbkol/d25lXVVOR0E8OTc3Nzc3Nzk8QUdOVV1lbnd/iZKbpK63wcG3rqSbkol/d25lXVVOR0E8OTc3Nzc3Nzk8QUdOVV1lbnd/iZKbpK63wcvU3ujx+///////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////+/by7enl4t/d29nY19fX19fX19fY2dvd3+Ll6e3y9vv//////////////////////////////////////////////////////////////////////////////////fTq4dfOxLuxqJ+WjYR7c2tjXFVPSkZDQUFBQUFBQ0ZKT1VcY2tze4SNlp+osbvExLuxqJ+WjYR7c2tjXFVPSkZDQUFBQUFBQ0ZKT1VcY2tze4SNlp+osbvEztfh6vT9////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////","idobs":"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABISEhISEhISEhISEhISEhISEgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEhISEhISEhISEhISEhISEhISEhISEhISAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTEwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEhISEhISEhISEhISEhISEhISEhISEhISEhISEgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAASEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAASEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAASEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkAAAAAAAAAAAAAAAAAAAAAAAAAABISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAAAAAAAAAAKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkAAAAAAAAAAAAAAAAAAAAAAAAAEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMAAAAAAAAAAAAAAAAAAAAAAAAACgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkAAAAAAAAAAAAAAAAAAAAAABISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMAAAAAAAAAAAAAAAAAAAAAAAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkAAAAAAAAAAAAAAAAAAAAAEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTEwAAAAAAAAAAAAAAAAAAAAAKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkAAAAAAAAAAAAAAAAAABISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTEwAAAAAAAAAAAAAAAAAACgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkAAAAAAAAAAAAAAAAAEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAAAAAAAAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkAAAAAAAAAAAAAAAASEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMAAAAAAAAAAAAAAAAKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkAAAAAAAAAAAAAEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMAAAAAAAAAAAAACgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQAAAAAAAAAAAAASEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTEwAAAAAAAAAAAAAKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQAAAAAAAAAAABISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTAAAAAAAAAAAACgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAAAAAAAAAAAAEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMAAAAAAAAAAAAKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAAABAQEBAQEBEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTBAQEBAQEBAAACgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTEwQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTEwQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTEwQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTEwQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTEwQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEg8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEg8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEg8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBATExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTEwQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEg8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhISEg8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBMTExMTExMTExMTExMTExMTExMTExMTExMTExMTExMTBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEhISEhIPDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBMTExMTExMTExMTExMTExMTExMTExMTExMTExMTEwQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEhISEg8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQExMTExMTExMTExMTExMTExMTExMTExMTExMEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEhISEg8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBMTExMTExMTExMTExMTExMTExMTExMTBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEhISEg8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBATExMTExMTExMTExMTExMTExMTEwQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEhISEg8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQExMTExMTExMTExMTExMTExMEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISEhISEg8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBMTExMTExMTExMTExMTBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISEhISDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQExMTExMTExMTEwQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISEhISDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBMTExMTExMEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQESEhISDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBATExMTBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQECgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWCQkJCQkJCQkJCQkJCQkJCQkJCQkAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAAAACgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAAAPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAAAAAAA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwAAAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYAAAAAAAAAAAAAAAAAAAAAAAAAAAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHAAAAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgAAAAAAAAAAAAAAAAAAAAAAAAAAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWAAAAAAAAAAAAAAAAAAAAAAAAAAICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAPDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHAAAAAAAAAAAAAAAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYAAAAAAAAAAAAAAAAAAAAAAAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAADw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDw8AAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgAAAAAAAAAAAAAAAAAAAAAAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAA8PDw8PDw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcAAAAAAAAAAAAAAAAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWAAAAAAAAAAAAAAAAAAAAAAICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAADw8PDw8PDw8PDw8PDw8PDw8PDwAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcAAAAAAAAAAAAAAAAAABAQEBAQEBAQEBAQEBAQEBAQEBAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYAAAAAAAAAAAAAAAAAAAAAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgAAAAAAAAAAAAAAAAAAAAICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWAAAAAAAAAAAAAAAAAAAAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYAAAAAAAAAAAAAAAAAAAICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgAAAAAAAAAAAAAAAAAAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWAAAAAAAAAAAAAAAAAAICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYAAAAAAAAAAAAAAAAAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgAAAAAAAAAAAAAAAAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYNDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFg0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFg0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFg0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFg0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFg0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFg0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYWFg0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFhYWFhYWFhYWFhYWFhYWFhYWFhYNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0CAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0CAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0CAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAANDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0CAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFw0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0CAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4YGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFw0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0CAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFw0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0CAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODhgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFw0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4YGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4YGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODhgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4YGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQ4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0DAwMDAwMDAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABgYGBgYGBgYODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODhgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAwMDAwMDAwMDAwMAAAALCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgMDAwMDAwMDAwMDAwMDAwMDAwMDAwMAAAABgYGBgYGBgYGBgYODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4YGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFw0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgICAgICAgICAgICAgMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4YGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFw0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgICAgICAgICAgICAgICAgMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFw0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgICAgMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODhgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgICAgICAgICAgICAgICAgICAgMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODhgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAgICAgMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODhgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcICAgICAgICAgICAgICAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4YGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFw0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAgICAgIDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4YGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFw0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwgICAgICAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGDg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcNDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHCAgMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4OGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGDg4ODg4ODg4ODg4ODg4ODg4ODg4OGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBg4ODg4ODg4ODg4ODg4ODg4ODhgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXDQ0NDQ0NDQ0NDQ0NDQ0NAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYODg4ODg4ODg4ODg4ODg4YGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFw0NDQ0NDQ0NDQ0NAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGDg4ODg4ODg4ODg4YGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFw0NDQ0NDQ0NAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBg4ODg4ODg4OGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFw0NDQ0NAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYODg4ODhgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFw0NDQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYODg4YGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBhgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBhgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBhgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsHBwcHBwcHBwcHBwcHBwcHBwcHBwcHDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsHBwcHBwcHBwcHBwcHBwcHBwcHBwwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcAAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwAAAAAAAAAAAAAAAAAAAAAAAAAADAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXEREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLAAAAAAAAAAAAAAAAAAAAAAAAAAAMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXEREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsZGRkZGRkZGRkZGRkZGRkZGRkZGQwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxEREREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxEREREREREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxEREREREREREREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCxkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcREREREREREREREREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcREREREREREREREREREREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXEREREREREREREREREREREREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXEREREREREREREREREREREREREREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGwwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXEREREREREREREREREREREREREREREREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCxQUFBQUFBQUFBQUFBQLCwsLCwsLCwsLCxoaGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkbGwwMDAwMDAwMDAwMFRUVFRUVFRUVFRUVFQwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxEREREREREREREREREREREREREREREREREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsLFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBoaGhoZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxEREREREREREREREREREREREREREREREREREREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGxsbGxUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcREREREREREREREREREREREREREREREREREREREREREREDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCwsLCwsLCwsUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBoaGhoaGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkbGxsbGxUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLCwsUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRsbGxsbFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFQwMDAwMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXFxcXFxcXFxcXFxcREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsLCwsLFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGxsbGxsbFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFQwMDAwMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAXFxcXFxcXFxcXFxcXFxcXFxcXEREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLCwsLFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUMDAwMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxcXFxcXFxcXEREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsLCwsLCxQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBoaGhoaGhoZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUMDAwMDAwMDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcXFxcXFxcXFxcXEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLCwsLCwsUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGxsbGxsbGxUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUMDAwMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFxcXFxcXFxEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCwsLFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBoaGhoaGhoaGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkbGxsbGxsbGxUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUMDAwMDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCwsLCxQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGhoZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRsbGxsbGxsbFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUMDAwMDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsLCwsUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGxsbGxsbGxsbFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVDAwMDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDCwsLCwsLCwsLFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGhoaGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVDAwMDAwMDAwGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMLCwsLCwsLCxQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQaGhoaGhoaGhoZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRsbGxsbGxsbGxUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVDAwMDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLCwsUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGxsbGxsbGxsbGxUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVDAwMDAwMBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwsLCwsLFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQaGhoaGhoaGhoaGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkbGxsbGxsbGxsbFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVDAwMDAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBoaGhoaGhoaGhoZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUAAAAAAAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAwMAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGxsbGxsbGxsbGxUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFQAAAAAAAAAGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMDAwMDAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQaGhoaGhoaGhoaGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkbGxsbGxsbGxsbGxUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVAAAAAAAAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMDAwMAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGhoaGhoZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRsbGxsbGxsbGxsbFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUAAAAAAAAAAAAAAAYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQMDAwMDAwMDAwMDAwMAAAAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFQAAAAAAAAAAAAAAAAAABgYGBgYGBgYGBgYGBgYGBgYGBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGxsbGxsbGxsbGxsbGxUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRsbGxsbGxsbGxsbGxsbGxUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkbGxsbGxsbGxsbGxsbGxsbFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGxsbGxsbGxsbGxsbGxsbGxsbFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGRkbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRkZGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkZGRsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGRkbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRkZGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkZGRsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQUFBoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGRkbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVFRUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAARERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUFBQaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRkZGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFRUVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUFBQUGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkZGRsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFRUVFQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBQUGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGRkbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUVFQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQUFBoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRkZGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVFRUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQUFBQUFBQUFBQaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkZGRsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVFRUVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUFBQUFBQUGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhkbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVFRUVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAARERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFBQUFBoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsVFRUVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhobGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAARERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERERAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhobGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAARERERERERERERERERERERERERERERERERERERERERERERERERERERERERAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREREREQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREREQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhobGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREREREREREREREREREREREREREREREREREREREREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEREREREREREREREREREREREREREREREREREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGhoaGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbGxsbAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA","vert":"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACgwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFBYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACChQeKCsrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgsVHigyPD4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RklJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIKFB4oMjxGUFJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUkk+NCsgFgwCAAAAAAAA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oKKioqKioJqUjoqFgn99e3t7e3t7e3t7e3t7e3t7e3t7e3t9f4KFio6UmqCioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKimpGIfnVtZFxUTEU+NzEsJyQhICAhIyYrMDY8Q0pSWmNrdH2Gj5iioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqKiopqRiH51bWRcVExFPjcxKyYjISAgISMmKzA3PUNKUlpianN8hY+YoaKioqKioqKioqKioqKioqKioqKioqKioqKioqKioqCalI6KhYJ/fXt7e3t7e3t7e3t7e3t7e3t7e3t7fX+ChYqOlJqgoqKioqKimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqqyspp+YkoyGgXx4dXNxcXBwcHBwcHBwcHBwcHBwcHBxcXN1eHyBhoySmJ+mrKysrKysrKysrKysrKysrKysrKysrKysrKysqqCXjoR7cWhfVk5GPjcwKSMeGhcWFhcZHSIoLjU8RExVXmdweYKLlZ6orKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKqgl46Ee3FoX1ZORj43MCkjHRkXFhYXGR0iKS81PERMVF1mb3iCi5WeqKysrKysrKysrKysrKysrKysrKysrKysrKysrKafmJKMhoF8eHVzcXFwcHBwcHBwcHBwcHBwcHBwcXFzdXh8gYaMkpifpqysrKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqsKigmJGKhH54c29saWdnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnaWxvc3h+hIqRmKCosLe3t7e3t7e3t7e3t7e3t7e3t7e3t7e3t7GnnpSKgXduZFtSSUA4MCkiGxURDQwMDRAUGiAnLjY/SFFZYmx1foiSm6Wvt7e3t7e3t7e3t7e3t7e3t7e3t7e3t7e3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/f39/f39/f39/f39/f368Obc0si+tKqgloyCeG5kWlBGPDMpHxUMAgAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtLe3t7e3t7e4ury/wsXJztLXzcO5sKackoh/dWxiWU9GPjYuKCMhICAgICAgICAgICAgICAgICEjKC42PkZPWWJsdX+IkpyimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagmpCGfXNpX1ZMQjkwKCAaFxYWFhYWFhYWFhYWFhYWFhYXGiAoMDlCTFZfaXN9hpCapK64wszOycXBvbm2s7Gvra2srKysra2roZeNg3lvZVtRSD40KyEXDQYAAAAAAAAAAAQMFR8pMzxGUFpkbniCjJagqrS+yNLc5vD6//////////////////////////////////////////////////////////////////////////////////////////////vx593Tyb+1q6GXjYN5b2ZcUkg+NSshGA8GAAAAAAAAAAAFDRYgKTM9R1FbZG54goyWoKqtraysrKytra6wsrW4vMDFyc7MwriupJqQhn1zaV9WTEI5MCggGhcWFhYWFhYWFhYWFhYWFhYWFxogKDA5QkxWX2lzfYaQmqKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCZj4V7cWddU0pANiwjGhINDAwMDAwMDAwMDAwMDAwMDA0SGiMsNkBKU11ncXuFj5mjrbfBy8bBvLi0sKypp6Wjo6KioqKjo6WimI6Ee3FnXVRKQDctJBsTCwIAAAAAAAACCRIaIyw1PkhSXGZveYONl6Grtb/J093n8fv//////////////////////////////////////////////////////////////////////////////////////////////PLo3tTKwLasopiPhXtxaF5US0E3LiUcEgkCAAAAAAAAAgkRGiQtNj9JUlxmcHqEjZehpaOjoqKioqOjpKaprK+zt7zAxcrBt62jmY+Fe3FnXVNKQDYsIxoSDQwMDAwMDAwMDAwMDAwMDAwNEhojLDZASlNdZ3F7hY+ZopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoJmPhXtxZ11TST81KyEXDQQCAgICAgICAgICAgICAgICBA0XISs1P0lTXWdxe4WPmaOttsDCvbizrqqno6Cdm5qZmJiYmJmam52akId9c2pgVk1DOjEpIRkQCQQAAAAABAkQFx8oMDlCS1VeaHF7hY+Yoqy2wMrU3ujy/P/////////////////////////////////////////////////////////////////////////////////////////////98+nf1cvCuK6km5GHfnRqYVdORDsyKB8XEAkEAAAAAAQJEBcfJzA6Q0xVX2hyfIWPmZ2bmpmYmJiYmZmbnJ+ipqqus7e8wcG3raOZj4V7cWddU0k/NSshFw0EAgICAgICAgICAgICAgICAgQNFyErNT9JU11ncXuFj5mimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAILFR4oMjxGUFpkbniCjJagmI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SVJcZnB6hI2Xoau1v7q1r6qloZ2alpORkI+Ojo6Oj5CRk5aTiX92bGNaUUg/Ny8mHhcSDAoICAoMERceJS02PkZPWGJrdH6HkZukrrjCy9Xf6fP9//////////////////////////////////////////////////////////////////////////////////////////////716+HXzsS6saedk4qAd21kW1FIPzYtJR4XEgwKCAgKDBEXHiUtNT1HUFlibHV+iJKWk5GQj46Ojo6Pj5GTlZmdoaWqrrO4vresopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAgwWICs0PklSXGdwe4WOmKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAIMFiApMz1HUVtkbniCjJagqrS4sqynop2YlJCNioeGhYWFhYWFhoeKjI+Mg3lwZ15VTUU8NCwlHxoVExISExUaHyUsMztDTFRdZm94gYqUnaexusTO1+Hr9f7///////////////////////////////////////////////////////////////////////////////////////////////ft49rQxr2zqaCWjYN6cWheVUxDOzMsJR8aFRMSEhMVGh8lLDM7Q0tUXWZveYKLkI2Kh4aFhYWFhYWFh4mMj5SYnaGmq7C2t6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SVJcZ3B7hY6YopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoJiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtLCqpJ6ZlI+Lh4OAfnx7e3t7e3t8foCDhoqGfXRsY1tTSkI6My0oIx8dHBwdHyMnLTM6QUlRWmJqc3yFjpehqrO9x9Da4+33////////////////////////////////////////////////////////////////////////////////////////////////+fDm3NPJv7aso5qQh351a2JaUUlBOjMtKCMfHRwcHR8jJy0zOkFJUVlhanN8houHg4B+fHt7e3t7e3t9f4OGi4+UmJ2iqK61rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAIMFiArND5JUlxncHuFjpiimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagmI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAACChQeKDI8RlBaZG54goyWoKqvqKKclpGLhoJ+end0cnFwcHBwcXJ0dnl8gYWCeXFpYFhQSUE7NjAsKSYmJiYpLDA1O0FJUFdfZ3B4gYqSm6Sut8DK093m8Pj7/v////////////////////////////////////////////////////////////////////////////////////////////v48unf1czDubCnnZSLgnlwZ19XUElBOzYwLCkmJiYmKSwwNTtBSVBXX2dveIGGgn16d3RycXBwcHBxcXN2eX2ChouPlJqgp62sopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAgwWICs0PklSXGdwe4WOmKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqqihmpSOiIN+eXVxbWpoZ2dnZ2dnaGptb3N4fYJ/d25mXldQSUM+OTUzMDAwMDM1OT1DSVBXXmVtdX6GjpegqbK7xM3W4Onr7vH1+f3//////////////////////////////////////////////////////////////////////////////////////vr28u/s6eLZ0Ma9tKqhmI+GfnVtZV5XUElDPjk1MzAwMDAzNTk9Q0lQV15lbXV9gn15dHBtamhnZ2dnZ2doamxwdHl9goeMkpifpqyimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SVJcZ3B7hY6YopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoJiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAgsVHigyPEZQWmRueIKMlqCooZqTjIaAenVwa2hkYV5dXFxcXF1eYWNmam90eX58dGxlXldRTEZCPjw6Ojo6PD5CRktRV15lbHN7g4uUnKWttr/I0drc3+Lk6Ovv9Pj9//////////////////////////////////////////////////////////////////////////////////r18Ozp5eLg3drTysG4rqWdlIuDe3NsZV5XUUxGQj48Ojo6Ojw+QkZLUVdeZWxze4B6dXBrZ2RhXl1cXFxcXV5gY2drcHR5foSKkZifp6KYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAIMFiArND5JUlxncHuFjpiimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagmI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKGak4yFfnhybWdiXltXVFNSUlJSU1RXWV1hZ2twdnx6c2xlX1pUT0tIRkRERERGSEtPVFlfZWxzeoGJkZmiqrK7xMzO0NPV2Nve4ubr8PX6//////////////////////////////////////////////////////////////////////////////z28ezn49/c2dbT0c7NxbyzqqKZkYmBenNsZV9aVE9LSEZERERERkhLT1RZX2Vsc3p+eHJsZ2JeWldUU1JSUlJTVFZaXmJna3B2fIOKkZmhopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAgwWICs0PklSXGdwe4WOmKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagm5OMhX52cGpkX1pVUU5LSUlJSUlJS01QVFleY2hudXx6c21nYl1YVVJPTk5OTk9SVVhdYWdtc3qBiI+Xn6evuMDBwsTGyczO0tXZ3eLn7PL4/v/////////////////////////////////////////////////////////////////////////58+7o49/a1tLPzMrHxcPCwbivp5+Xj4iBenNtZ2JdWFVST05OTk5PUlVYXWFnbXN6fnZwamReWVVRTktJSUlJSUlKTVFVWV5jaG51fIOLk5uimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SVJcZ3B7hY6YopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACChQeKDI8RlBaZG54goyWoJiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAgsVHigyPEZQWmRueIKMlp2VjYV+dm9oYlxWUUxIREE/Pj4+Pj9BQ0dLUVVaYGdudXx7dXBqZmJeXFlYWFhYWVxeYmZqb3V7gYiPlp6lrbW3t7e5ur2/wsXIzNDU2d/k6vD2/f/////////////////////////////////////////////////////////////////////+9/Hr5uDb1tHNycbDwL27ubi3t7WtpZ6Wj4iBe3VwamZiXlxZWFhYWFlcXmJmam91e352b2hiXFZRTEhEQT8+Pj4+P0BDSExRVVpgZ251fYWNlZ2YjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAIMFiArND5JUlxncHuFjpiimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagmI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAACCxUeKDI8RlBaZG54goyWmJCHf3dvaGFaVE5JQz87NzU0NDQ0NTc6PUNITFJYX2dudn5+eHNva2hlY2JiYmJjZWhrb3N4fYOJj5adpKysrKytra+xs7a4u7/Dx8zR1tzi6O/2/P///////////////////////////////////////////////////////////////////fbv6ePd2NLNyMTAvLm3tLGvrq2srKyspJ2Wj4mDfnhzb2toZWNiYmJiY2Voa29zeH2AeHBoYVpUTkhDPzs3NTQ0NDQ1Nzo/Q0hMUlhfZ293f4ePl5iOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAgwWICs0PklSXGdwe4WOmKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJaTi4J5cWlhWlNMRkA7NjIuKysrKysrLjA1Oj9ESlFYYGhweYGBfHh0cW9tbGxsbG1vcXR4fIGFi5GXnaSjoqKioqOjpaeprK+ytrq+w8jO1Nrh6O70+/////////////////////////////////////////////////////////////////327+jh29XPysS/u7ezsK2qp6Wko6KioqKjo56XkYuGgXx4dHFvbWxsbGxtb3F0eHyBgnpyamJaU0xGQDo2MS4rKysrKystMTY6P0RKUVlhaXF5gYmSmI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SVJcZ3B7hY6YopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACChQeKDI8RlBaZG54goyWoJiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAgoUHigyPEZQWmRueIKMlo6FfXRsY1tTTEU+ODItKCUhICAgICEkJy0xNjxDSlJaY2tzfIWFgX57eXd2dnZ2d3l7foGFio6TmZ6bmpmYmJiYmZqbnaCipamssbW7wMbM09rg5u30+//////////////////////////////////////////////////////////////99u/o4drTzcfBvLeyrammo6Cem5qZmJiYmJmam52ZlI6KhYF+e3l3dnZ2dnd5e36BhYV9dWxkXFRMRT44Mi0oJCEgICAgISQoLTE2PENLU1tja3N7hI2WjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAIMFiArND5JUlxncHuFjpiimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagmI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyTioF4b2deVU1FPjcwKiUfHBgWFhYWGBofJCguNTxETFVdZm94gYqKh4WCgYCAgICBgoWHio6Sl5qXlJKQj46Ojo6PkJGTlpmcn6OorbK4vsXL0tjf5u30/P///////////////////////////////////////////////////////////vbv6OHZ0szFv7m0rqmkoJ2al5SSkI+Ojo6Oj5CRk5aZl5KOioeFgoGAgICAgYKFh4qKgXhvZ15WTkY+NzAqJB8bGBYWFhYXGx8kKC41PUVNVV1lbnd/iZKOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAgwWICs0PklSXGdwe4WOmKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjI+GfHNqYVlRSD83MCkiHBcSDwwMDAwPERYbICcuNj5HT1hhanN8hY+Rj4yLioqKiouMj5GUl5eTkI2KiIaFhYWFhYWGh4qNj5KWmp+kqrC3vcTK0djf5u72/v/////////////////////////////////////////////////////////37+jh2dLLxL63saumoJuXk5CNioiGhYWFhYWFhoeKjY+SlpeUkY+Mi4qKioqLjI+Rj4V8c2phWVFIQDgwKSIcFhIPDAwMDA0SFhsgJy83P0dPV2BpcnuFjo6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SVJcZ3B7hY6YopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoJiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMjIN5b2ZdVEtDOjEpIhsUDwkGAgICAgUJDRIZICgxOUJLVF1mb3iCi5WYlpWUlJSUlZaYm5iTjoqGhIF+fHt7e3t7e3x+gIOGiY2Rl5yiqK+2vMPK0djg6PD4////////////////////////////////////////////////////////+fHp4drSy8S9tq+po52Yk46KhoSBfnx7e3t7e3t8foCDhomNkZebmJaVlJSUlJWWmJWLgnhvZl1US0M6MioiGxQOCQUCAgICBQkOEhkhKTE5QUpTXGVveIKLjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAIMFiArND5JUlxncHuFjpiimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagmI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyKgHZtY1lQRz01LSQbFAwGAgAAAAAAAAAFCxIbIyw1PUZPWWJsdX+Ikpygnp6enp6eoJuVkIqFgX16d3RycXBwcHBxcnR3eXyAhImOlJqhqK60u8PK0tri6vL6//////////////////////////////////////////////////////zz6+Pb08zEvbavqKGblZCKhYF9end0cnFwcHBwcXJ0d3l8gISJjpSaoJ6enp6enqCckoh/dWxiWU9GPTUtJBwUDAYAAAAAAAAAAAULExsjKzM8Rk9ZYmx1f4iOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAgwWICs0PklSXGdwe4WOmKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCZj4V7cWddU0k/NSshFw0EAAAAAAAAAAAAAAAAAAAAAAIMFR8pMzxGUFpkbniCjId+dGphV01DOjAnHxYNBgAAAAAAAAAAAAAFDBUeJzA5QkxWX2lzfIaQmaOoqKioqKGak42Hgnx4dHBua2hnZ2dnZ2doam1wc3d7gIaMk5qgpq20vMTM1Nzk7fX+////////////////////////////////////////////////////9+7m3dXNxb62r6ihmpONh4J8eHRwbmtoZ2dnZ2dnaGptcHN3e4CGjJOaoKaoqKiopJqQhn1zaV9WTEI5MCcfFg4GAAAAAAAAAAAAAAYNFR0mLzlCTFZfaXN8ho6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SVJcZ3B7hY6YopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoJmPhXtxZ11TSkA2LCMaEgsKCgoKCgoKCgoKCgoKCgoKChAZIiw1PkhSXGZveYONhXxyaF5US0E3LiQaEQkAAAAAAAAAAAAAAAAIERojLDZASlNdZ3B6hI6Yoquyr6ihmpOMhX95dG9qZ2RhX11cXFxcXV5hZGZpbnJ4foWMkpifpq62vsbO1t/o8Pn///////////////////////////////////////////////////rx6eDYz8e/t6+ooZqTjIV/eXRvamdkYV9dXFxcXF1eYWRmaW5yeH6FjJKYn6ausq2jmY+Fe3FnXVNKQDYsIxoRCQAAAAAAAAAAAAAAAAcQGSMsNkBKU11ncHqEjoV7cWddU0k/NSwiGRAKCgoKCgoKCgoKCgoKCgoKCgoQGSIsNT9JU11ncXuFj5mimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagmpCGfXNpX1ZMQjkwKCAZFRQUFBQUFBQUFBQUFBQUFBQUGB4mLzhCS1VeaHF7hY2EenBmXFJJPzUrIRgPBQAAAAAAAAAAAAAAAAQNFyAqND1HUVtlb3mDjZegqrGpoZqTjIV+d3FsZmFdWlhVU1JSUlJTVFdaXGBlanB3foSKkZigqLC4wMnR2uPr9P3////////////////////////////////////////////////+9ezk29PKwbmxqaGak4yFfndxbGZhXVpYVVNSUlJSU1RXWlxgZWpwd36EipGYoKiwq6GXjYR6cGZcUkk/NSshFw0EAAAAAAAAAAAAAAAABA0XICo0PUdRW2VveYONhnxyaF9VS0I4LyYeGBQUFBQUFBQUFBQUFBQUFBQUFBgeJi84QktVX2hyfIaQmqKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCckoh/dWxiWU9GPjYuJyIeHh4eHh4eHh4eHh4eHh4eHh4gJiw0PEVOWGFrdH6HjIJ4bmRbUUc9MykgFgwCAAAAAAAAAAAAAAAAAgoUHigyPEZQWmRueIKMlqCqq6Obk4yFfnZvaWNeWFRRTktJSUlJSUlLTlBTV1xiaG92fIOKkpqiqrK7xM3V3ubv+P////////////////////////////////////////////////nw59/WzcW8tKujm5OMhX52b2ljXlhUUU5LSUlJSUlJS05QU1dcYmhvdnyDipKaoqqqoJaMgnhuZFtRRz0zKSAWDAIAAAAAAAAAAAAAAAACChQeKDI8RlBaZG54goyIfnRrYVhORTw0LCYgHh4eHh4eHh4eHh4eHh4eHh4eICYsNDxFTlhha3R+iJKbopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoJ6Vi4J4b2ZdVExEPDUvKygoKCgoKCgoKCgoKCgoKCgoKCouNDpCSlNcZW53gYqMgnhuZFpQRjwyKB4UCgAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKqmnZWNhX52b2hhW1VQS0dFQj8+Pj4+P0FERkpOVFphaG51fISMlJylrba/x9DZ4uv0/f/////////////////////////////////////////////+9ezj2tHIwLevpp2VjYV+dm9oYVtVUEtHRUI/Pj4+Pj9BREZKTlRaYWhudXyEjJScpaqgloyCeG5kWlBGPDIoHhQKAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjIqBd25lXFNKQjo0LiooKCgoKCgoKCgoKCgoKCgoKCgqLjQ6QkpTXGVud4GKlJ6imI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagoZiPhXxzamJaUkpDPTg0MjIyMjIyMjIyMjIyMjIyMjIyNDc8QklQWGBpcnuEjoyCeG5kWlBGPDIoHhQKAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqqGYkId/d29oYVpTTUhCPjs4NTQ0NDQ1Nzo9QUZMU1pgZ252foaOl6CpsbrDy9Te5/D5//////////////////////////////////////////////vx6N/WzcS7sqmhmJCHf3dvaGFaU01IQj47ODU0NDQ0NTc6PUFGTFNaYGdudn6GjpegqaCWjIJ4bmRaUEY8MigeFAoAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMjoR7cmlgWFBJQjw3NDIyMjIyMjIyMjIyMjIyMjIyMjQ3PEJJUFhgaXJ7hI6XoKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgoUHigyPEZQWmRueIKMlqClnJOKgXhwaGBYUUtFQT48PDw8PDw8PDw8PDw8PDw8PDw9QERKUFdeZm53gIiRjIJ4bmRbUUc9MykgFgwCAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqClnZSLgnlxaWFaU0xFPzo1MS8sKysrKysuMTQ4PkVMUlhgaHB4gYqSm6Ostb7H0Nrj7Pb/////////////////////////////////////////////9+7l29LJv7atpJyTi4J5cWlhWlNMRT86NTEvLCsrKysrLjE0OD5FTFJYYGhweIGKkpukoJaMgnhuZFpQRjwyKB4UCgIAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyRiIB3bmZeV1BKREA9PDw8PDw8PDw8PDw8PDw8PDw8PUBESlBXXmZud4CIkZukopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKmgl46GfnZuZ2BZU05KSEZGRkZGRkZGRkZGRkZGRkZGRkdKTVJYXmVsdHyFjZaNhHpwZlxSST81KyEXDQUAAAAAAAAAAAAAAAACDBYgKTM9R1FbZG54goyWoKGYj4Z9dGxjW1NMRT43MSwoJSIgICAgISQnKzA3PkRKUlpianN8hY2Wn6ixusPN1uDp8/z///////////////////////////////////////////706+HYzsW8sqmgl46FfXRsY1tTTEU+NzEsKCUiICAgICEkJyswNz5ESlJaYmpzfIWOl6Cgl42DeW9lW1FHPTQqIBcNBQAAAAAAAAAAAAAAAAQMFR8pMzxGUFpkbniCjJaNhXx0bGVeWFJNSkdGRkZGRkZGRkZGRkZGRkZGRkZHSk1SWF5lbHR8hY2Wn6iimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqqWclIyEfHVuZ2FcV1RRUFBQUFBQUFBQUFBQUFBQUFBQUVNWW2BmbHN6goqSmY+Fe3FoXlRKQDctJBoRCAAAAAAAAAAAAAAAAAYPGCErNT9JUlxmcHqEjZehnZSLgnlwZ15VTUU+NzApJB4cGRYWFhYYGx0iKTA2PERMVF1mbneAiJGbpK23wMrT3ebw+v//////////////////////////////////////////+/Ho3tXLwrivpZyTioF4b2deVU1FPjcwKSQeHBkWFhYWGBsdIikwNjxETFRdZm94gYqTnKKYjoR6cGddU0pANy0kGhEIAAAAAAAAAAAAAAAABxAZIyw1PkhSXGZveYONl5KKgnpzbGZgW1ZTUVBQUFBQUFBQUFBQUFBQUFBQUFFTVltgZmxzeoKKkpujrKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqqqKakoqDfHVvaWVhXVtaWlpaWlpaWlpaWlpaWlpaWlpbXWBkaG50eoGIkJibkYd9c2pgVk1DOjAnHhUMBQAAAAAAAAAAAAAEDBQcJS43QUtUXmhyfIWPmaKZj4Z9dGtiWVFIPzcwKSIbFhIPDAwMDA8SFBsiKC42PkZPWGBpcnuEjpegqrS9x9Ha5O73///////////////////////////////////////////57+Xc0si/tayimY+GfHNqYVlRSD83MCkiGxYSDwwMDAwPEhQbIiguNj5GT1hhanN8hY+YoZmQhnxzaWBWTUM6MCcdFAwEAAAAAAAAAAAAAAQMFB0mLzlCS1VeaHF7hY+YmJCIgXp0bmhkYF1bWlpaWlpaWlpaWlpaWlpaWlpaW11gZGhudHqBiJCYoKmsopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKqwqKCYkYqDfXdybmpnZWRkZGRkZGRkZGRkZGRkZGRkZGVnaW1xdnyCiI+XnpyTiX92bGNZUEc9NSwjGxILBAAAAAAAAAAAAgkSGiIqMjtETldhanR+h5Gbn5WMg3lwZ15VTEM6MSkiGxQNCAYCAgICBQgMFBogKDA5QkpTXGVud4GKlJ6nsbvEztji6/X///////////////////////////////////////////bs49nPxryyqZ+VjIN5b2ZdVEtDOjEpIhsUDQgGAgICAgUIDBQaICgwOUJLVF1mb3iCi5WenJKJf3ZsY1lQRj00KyIaEgsEAAAAAAAAAAACChIaIiszPEZPWGJrdH6HkZuel4+Ignx2cW1pZ2VkZGRkZGRkZGRkZGRkZGRkZGRlZ2ltcXZ8goiPl56mrqyimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrSupp+YkYuFgHt3c3Fvbm5ubm5ubm5ubm5ubm5ubm5ub3Bzdnp/hIqQlp2ln5WMg3lvZl1US0I5MSggGRIMBwIAAAAAAgcMEBcfKDA4QElSW2Rtd4CKk52ck4l/dmxjWlFIPzYtJBsUDAYAAAAAAAAAAAYMEhojLDQ8RU5YYWt0foiSm6WvuMLM1uDp8/3////////////////////////////////////////+9Orh183DurCmnJOJf3ZsY1lQRz01LSQbFAwGAAAAAAAAAAAGDBIaIyw1PUZPWWJsdX+IkpyflYyDeW9mXFNKQTgwKCAZEgwHAgAAAAACBwwQGCAoMDhBSlNcZW94gYqUnaWdlpCKhH96dnNwb25ubm5ubm5ubm5ubm5ubm5ubm9wc3Z6f4SKkJadpay0rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtLStpp+Zk46IhIB9e3l4eHh4eHh4eHh4eHh4eHh4eHh5enx/g4eMkpiepKuimY+GfHNqYVhPRz42LicgGhUQCwoICAoLDxQZHiUtNj5GTlZfaHF6g42WoJuRh31zamBWTUM6MSgfFg0GAAAAAAAAAAAAAAQMFR4mLzhCS1VfaHJ8hY+Zo622wMrU3ujy/P////////////////////////////////////////zz6d/Vy8G3rqSakId9c2pgVk1DOjAnHxYNBgAAAAAAAAAAAAAEDBUeJzA5QkxWX2lzfIaQmaKZj4Z8c2lgV05GPjYuJyAaFBALCggICgsPFBkeJi42PkZOV2BpcnuFjpehqqSemJKMh4N/fHp5eHh4eHh4eHh4eHh4eHh4eHh4eXp8f4OHjJKYnqSrs7esopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0u7Sup6GblpGNioeEg4KCgoKCgoKCgoKCgoKCgoKCgoOEhomMkJWaoKasr6Wck4qBeG9mXVVMRDw1LigjHRkVFBISExUYHSImLDM7Q0xUXGRtdX6HkJqimI+Fe3FoXlRKQDctJBsSCQAAAAAAAAAAAAAAAAgQGSIsNT9JUlxmcHqEjZehq7W/ydPd5/H7////////////////////////////////////////+/Hn3dPKwLasopiOhHtxZ11USkA3LSQaEQkAAAAAAAAAAAAAAAAIERojLDZASlNdZ3B6hI6YopySiYB3bmVcVExEPDUuKCIdGRUTEhITFRgdIiYsNDxETFRcZW53f4mSm6SurKagmpWQjImGhIOCgoKCgoKCgoKCgoKCgoKCgoKDhIaJjJCVmqCmrLO6t6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+vLWvqaSfmpaTkI6NjIyMjIyMjIyMjIyMjIyMjIyMjY6QkpaZnqKorrSyqaCXjoV8c2tjWlJKQzw2MCsmIh4dHBwdHiElKy80OkFJUVpianJ6g4yVnqGXjYN5b2ZcUkg+NSshFw0FAAAAAAAAAAAAAAAAAgwWICkzPUdRW2RueIKMlqCqtL7I0tzm8Pr////////////////////////////////////////68Obd08m/tauhl42DeW9lW1FIPjQrIRcNBQAAAAAAAAAAAAAAAAQNFyAqND1HUVtlb3mDjZegn5aNhHtyamJaUkpDPDYwKyYiHh0cHB0eISUrLzQ6QkpSWmJqcnuEjZafqLG0rqiinpmWkpCOjYyMjIyMjIyMjIyMjIyMjIyMjI2OkJKWmZ6iqK60usC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7DvbeyrKijoJ2amJeWlpaWlpaWlpaWlpaWlpaWlpaXmJmcn6Knq7C2vLatpJuSioF5cGhgWFFKRD45My8rKCcmJiYoKy4zODxCSVBXX2dweICIkZmioJaMgnhuZFpQRjwzKR8VDAIAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjS3Obw+v////////////////////////////////////////rw5tzSyL60qqCWjIJ4bmRaUEY8MigeFQsCAAAAAAAAAAAAAAAAAgoUHigyPEZQWmRueIKMlqCjmpGJgHhwaGBYUUpEPjgzLysoJiYmJigrLjM4PEJJUFhgaHB4gImRmqOstby2sKunop+cmZiXlpaWlpaWlpaWlpaWlpaWlpaWl5iZnJ+ip6uwtrzCwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACChQeKDI8RlBaZG54goyWoKq0vsjFv7q1sa2ppqSioaCgoKCgoKCgoKCgoKCgoKCgoKCio6aorLC0ub7Eu7KpoJePh352bmdfWFJMRkE8ODQyMTAwMDI0NztBRUpQV15lbXV+ho6WnqegloyCeG5kWlBGPDIoHhQKAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yNLc5vD6////////////////////////////////////////+vDm3NLIvrSqoJaMgnhuZFpQRjwyKB4UCgAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKifl46GfnZuZ19YUkxGQTw4NDIwMDAwMjQ3O0FFSlBXXmZudn6GjpefqLG6w765tLCsqKajoqCgoKCgoKCgoKCgoKCgoKCgoKCgoqOmqKywtLm+xMrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yM3Iw766trOwrqyrqqqqqqqqqqqqqqqqqqqqqqqqqqutr7K1ub3Cx8i/tq6lnZSMhHx1bmdgWlRPSkVBPjw6Ojo6PD5BRElOU1heZWxze4OLlJykqqCWjIJ4bmRaUEY8MigeFAoCAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7I0tzm8Pr////////////////////////////////////////68Obc0si+tKqgloyCeG5kWlBGPDIoHhQKAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqqSclIyEfHVuZ2BaVE5KRUE+PDo6Ojo8PkFESU5TWF5lbHR8hIyUnKSttb7Hx8K9ubWyr62rqqqqqqqqqqqqqqqqqqqqqqqqqqqrra+ytbm9wsfMysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7Iy87Mx8O/vLq3trW0tLS0tLS0tLS0tLS0tLS0tLS0tbe5vL/CxsrPzcS7s6uimpKKg3x1bmhiXVdTTkpIRkRERERGSEpOUldcYGZsc3qBiZGZoqqqoJeNg3lvZVtRRz00KiAWDAIAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjS3Obw+v////////////////////////////////////////rw5tzSyL60qqCWjIJ4bmRaUEY8MigeFAoCAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqqqKakoqDfHVuaGJcV1NOSkhGREREREZISk5SV1xgZmxzeoKKkpqiqrK7w8zPysbCv7y5t7W0tLS0tLS0tLS0tLS0tLS0tLS0tLW3uby/wsbKz9TKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACChQeKDI8RlBaZG54goyWoKq0vL7BxMjMzMnGw8HAv76+vr6+vr6+vr6+vr6+vr6+vr6/wcPFyMvP09jSycG4sKigmJGKg3x2cGplYFxXVFFQTk5OTk9RVFdbX2VpbnR6gYiPl5+nr6uimI6EenBnXVNJPzUrIRcNBQAAAAAAAAAAAAAAAAILFR4oMjxGUFpkbniCjJagqrS+yNLc5vD6////////////////////////////////////////+vDm3NLIvrSqoJeNg3lvZVtRRz00KiAXDQUAAAAAAAAAAAAAAAACDBYgKTM9R1FbZG54goyWoKqwqKCYkYqDfHZwamVgXFdUUU9OTk5OT1FUV1tfZWludHqBiJCYoKiwuMDI0djTz8vIxcPBv76+vr6+vr6+vr6+vr6+vr6+vr6+v8HDxcjLz9PY1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrGytbe7vsPHzM/Ny8rJyMjIyMjIyMjIyMjIyMjIyMjIyMnLzM/S1djc39fPxr62rqefmJGKhH54c25pZWFdW1pYWFhYWVtdYWRobXJ3fIKIj5aepa21raOZj4V7cWheVEpANy0kGhEIAAAAAAAAAAAAAAAABg8ZIis0PkhRW2VveYONl6Grtb/J093m8Pr////////////////////////////////////////78efd08m/tauimI6EenBnXVNKQDctIxkQBwAAAAAAAAAAAAAAAAcQGSIsNT9JUlxmcHqEjZehq7Wupp+YkYqEfnhybmllYV1bWVhYWFhZW11hZGhtcnd8goiPlp6mrra+xs7W39zY1dLPzMvJyMjIyMjIyMjIyMjIyMjIyMjIyMjJy8zP0tXY3N7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCmp6mrrrG1ur7Eyc/V09PS0tLS0tLS0tLS0tLS0tLS0tLS09TW2Nve4uXl3dTMxLy1raafmJKMhoF7d3JuamdlZGJiYmJjZWdqbXF2e4CFipCXnaSss7iupJuRh31zamBWTUM6MCcdFAwEAAAAAAAAAAAAAAQMFBwlLzhBSlRdZ3F7hI6Yoqy2wMrT3efx+/////////////////////////////////////////zy6N7Uy8G3raOZkIZ8c2lgVkxDOS8mHRQMBAAAAAAAAAAAAAAECxQdJi84QktVX2hyfIWPmaOttrStpp+YkoyGgHt3cm5qZ2VjYmJiYmNlZ2ptcXZ7gIWKkJedpKy0vMTM1Nzk5eLe29jW1NPS0tLS0tLS0tLS0tLS0tLS0tLS0tPU1tjb3uLl3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWm5ydn6GkqKyxtrvBx87U29zc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzd3uDi5ejr7+ri2tLKw7u0raagmpSOiYR/e3dzcW9tbGxsbG1vcXN3en6DiI2SmJ6lq7O6urCmnJOJf3ZsY1lQRj00KyIaEgsGAAAAAAAAAAAECREaIioyO0VOV2Fqc32HkJqkrrfBy9Xf6fP8/////////////////////////////////////////vTq4NbMw7mvppySiX92bGJZT0Y8MysiGhILBAAAAAAAAAAABAsSGSIrMzxFTlhha3R+iJKbpa+4u7StpqCalI6JhH97d3Nxb21sbGxsbW9xc3d6foOIjZKYnqWrs7rCytLa4urv6+jl4uDe3dzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3d7g4uXo6+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJGRkpOVmJufo6its7m/xs3U3OPm5ubm5ubm5ubm5ubm5ubm5ufo6uzu8fT48Ojg2NHKwru0rqiinJeSjYiEgH17eXd2dnZ2d3l7fYCDh4yRlpugpqyzusG8sqmflYyDeW9mXFNKQTgwKCAZEwwGBAAAAAACBgsSFx8nMDhASVJbZG53gIqTnaawusPN1+Hq9P7/////////////////////////////////////////9uzi2M/FvLKon5WLgnhvZVxTSkE4MCggGRIMBgQAAAAAAgYLEhkgJy84QUpTXGVud4GKlJ6nsbvCu7SuqKKcl5GNiISAfXt5d3Z2dnZ3eXt9gIOHjJGWm6CmrLO6wcjQ2ODo8Pj08e7s6ujn5ubm5ubm5ubm5ubm5ubm5ubm5ubn6Ors7vHz6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKHh4eIiYuOkpaaoKWrsbi/xs7V3eXt8PDw8PDw8PDw8PDw8PDw8fL09vj7/v727ubf2NHKw7y2sKqloJqWkY2Kh4SDgYCAgICBgoSHio2QlZqfo6mutLrByL+1rKKZj4Z8c2lgV05GPjYuJyEbFA8NCgoKCgwPExkfJS01PUZOVl9ocXuEjZagqbO8xs/Z4+z2///////////////////////////////////////////47uXb0si+tauhmI6Fe3JpYFdORj42LicgGhQPDQoKCgoMDxMZICcuNT1FTldgaXJ7hI6XoKq0vcfDvLawqqSfmpaRjYqHhIKBgICAgIGChIeKjZCVmp+jqa60usHIz9be5u72/v77+Pb08vHw8PDw8PDw8PDw8PDw8PDw8PDw8PHy9Pb4+/Pp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACChQeKDI8RlBaZG54fX19fX5/goWJjZKXnaOqsbi/x8/X3+jw+fr6+vr6+vr6+vr6+vr7/P7///////z17ebf2NHKxL64sq2oo5+alpOQjo2LioqKiouMjpCTlpqeoqessba8wsjLwrivpZySiYB3bmVcVExEPDUvKSIcGRYUFBQUFRkcISctMztDS1RcZG11foiRmqOttr/J0tzl7/n///////////////////////////////////////////vx6N7Uy8G3rqSbkol/d25lXFRMRDw1LigiHBkWFBQUFBUZHCEnLjU8Q0tTXGVud3+IkZukrbfAysrEvriyraijn5qWk5COjIuKioqKi4yOkJOWmp6ip6yxtrzCyM/W3eTs9Pz///////78+/r6+vr6+vr6+vr6+vr6+vr6+vr6+/z+///98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbnNzc3NzdHZ4e3+EiY+VnKOqsbnBydHa4uv0/f////////////////////////////v07ebf2NLMxsC7trGsqKOgnZqYl5WUlJSUlZaYmp2go6ersLW6v8TK0M7Fu7Kpn5aNhHtyamJaUkpDPTcwKiUjIB4eHh4fIiUpLzU7QUlRWWFqcnqDjJWep7C6w8zW3+jy+////////////////////////////////////////////fTq4dfOxLuxqJ+WjYR7cmpiWlJKQzw2MColIyAeHh4eHyIlKS81PENKUVlhaXJ7hI2Wn6ixusPN0szGwLu1sayoo6CdmpiWlZSUlJSVlpianaCjp6uwtbq/xMrQ1t3k6/P6//////////////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgoUHigyPEZQWmRpaWlpaWlqbG9yd3uBh46UnKOrs7vEzNXd5u/4//////////////////////////////v07ebg2tTOycS+urWxrammpKKgn56enp6eoKKkpqmssLS5vsPHzdLY0si/tqyjmpGJgHhwaGBYUUtFPjgyLywpKCgoKCksLzI3PUNJUFdfZ294gIiRmaKrtL3H0Nnj7PX/////////////////////////////////////////////9+3k2tHIvrWso5qRiYB4cGhgWFFKRD44Mi8sKSgoKCgpLC8yNz1DSlFYYGdvd4CIkZqjrLW+x9Da1M7Iw766tbGtqaakoqCenp6enp6goqSmqaywtLm+w8fN0tje5evy+f///////////////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaX19fX19fX2BiZWluc3l/ho6VnaWttr7H0Nni6/T9//////////////////////////////v07uji3NbRzMfDvrq2s7CurKqpqKioqKiqrK6ws7a5vcHGy9DV2t7VzMO6saifl46GfnZuZ19ZU0xGQDs4NjMyMjIyMzU4O0BFS1FXXmVtdX2Fjpaep7C4wcvU3ebw+f/////////////////////////////////////////////68efe1czDurGon5eOhn52bmdfWFJMRkA7ODYzMjIyMjM1ODtARUtRWF9nbnV9hY6Wn6ixusPL1N7c1tHMx8O+urazsK6sqqioqKioqKqsrrCztrm9wcbL0NXa4Obs8/n////////////////////////////////////////////////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFVVVVVVVVVVVllcYGVrcXh/h4+XoKixusPM1d7n8fr///////////////////////////////z28Ork39rV0MvHw7+8ure2tLOysrKysrS1t7q8v8PGys/U2d7j4tnQx761raSclIyEfHVuZ2FaVE5JRUI/PTw8PDw8PkJFSU1TWV9lbHN7g4uTnKSstb3Gz9jh6vP9//////////////////////////////////////////////306+LZ0Me+ta2knJSMhHx1bmdgWlROSUVCPz08PDw8PD5CRUlNU1lfZ251fIOLk5ukrLW+x9DZ4uTf2dTQy8fDv7y6t7W0srKysrKytLW3ury/w8bKz9TZ3uPo7vT6//////////////////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgoUHigyPEZLS0tLS0tLS0tMT1NXXWNqcXmBiZKao6y1vsjR2uTt9/////////////////////////////////748u3o4t3Z1NDMycbDwcC+vby8vLy8vr/Bw8bJzNDT2Nzi5uvm3dTMw7uyqqKakoqDfHVvaGJcVlJOTElHRkZGRkZIS05SVlthZ21zeoGJkZmhqbK6wsvT3OXu9/////////////////////////////////////////////////jv5t3UzMO7sqqimpKKg3x1bmhiXFZSTkxJR0ZGRkZGSEtOUlZbYWdudXyDipGZoamyusPM1N3m7Ofi3dnU0MzJxsPBv768vLy8vLy+v8HDxsnM0NPY3OLm6/H2/P///////////////////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8QUFBQUFBQUFBQUNGSk9VXGNrc3uEjZafqLG7xM7X4er0/f/////////////////////////////////69fDr5uLd2dbSz83LysjHxsbGxsbHycvNz9LV2d3h5erv9Ovi2dHIwLiwqKCYkYqDfXZwamRfW1hVUlFQUFBQUFJVWFtfZGlvdXuBiI+Xn6evt8DI0Nnh6vP8/////////////////////////////////////////////////fTr4tnRyMC4sKigmJGKg3x2cGpkX1tYVVJRUFBQUFBSVVhbX2Rpb3V8g4qRmJ+nr7e/yNDZ4uv08Ovm4t3Z1tLPzcvJx8bGxsbGxsfJy83P0tXZ3eHl6u/0+f7////////////////////////////////////////////////////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjc3Nzc3Nzc3Nzc3OTxBR05VXWVud3+JkpukrrfBy9Te6PH7///////////////////////////////////++fTv6+bj39zZ19XT0tDQ0NDQ0NHT1dfZ3N/i5uru8/j48Off1s7Gvraupp+YkYuFfnhybWhkYl9cW1paWlpaXF5hZGhscXd9g4mPlp2lrbW9xc3W3ubv9///////////////////////////////////////////////////+PDn39bOxr62rqafmJGKhH54cm1oZGJfXFtaWlpaWlxeYWRobHF3fYOKkZifpq61vcXN1t7n7/j49O/r5uPf3NnX1dPR0NDQ0NDQ0dPV19nc3+Lm6u7z+P3///////////////////////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigtLS0tLS0tLS0tLS0vMzlAR09XYGlye4WOmKGrtb7I0tzl7/n//////////////////////////////////////fj08Ozo5ePh393c2tra2tra293f4ePl6Ozv8/f8//317OTc1MzEvLStpp+Zk4yGgHp1cW5raGZkZGRkZGRmaGtucXV6f4WLkZeepKyzu8PL09vk7PT9///////////////////////////////////////////////////99ezk3NTMxLy0raafmJKMhoB6dXFua2hmZGRkZGRkZmhrbnF1en+Fi5GYn6attLzDy9Pb4+z0/f/9+PTw7Ojl4+Hf3dva2tra2trb3d/h4+Xo7O/z9/z//////////////////////////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeIyMjIyMjIyMjIyMjIyYrMTlBSlNcZW94gouVn6myvMbQ2uTu9/////////////////////////////////////////359fLv7Orp5+Xk5OTk5OTl5+jq7O/y9fj8//////ry6uLa0srDu7Stp6GalI6Ig357eHVycG5ubm5ubm9xdHd7foOIjZOZn6Wss7rBydHZ4enx+v/////////////////////////////////////////////////////68uri2tLKw7u0raagmpSOiIN+e3h1cnBubm5ubm5vcXR3e36DiI2TmZ+mrbS7wsrR2eHp8fr//////fn18u/s6ujn5eTk5OTk5OXn6Ors7/L1+Pz////////////////////////////////////////////////////////////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFBkZGRkZGRkZGRkZGRkZHSMrMzxGT1libHZ/iZOdp7G7xc/Y4uz2//////////////////////////////////////////v49fLv7Orp5+bm5ubm5ufp6uzv8fT4+/////////jw6ODY0crCvLWvqKKclpGMiISBfnx6eHh4eHh4eXt+gYSIjJCVm6GnrbO6wcjP19/n7/f////////////////////////////////////////////////////////48Ojg2NHKwru0rqiinJaRjIiEgX58enh4eHh4eHl7foGEiIyQlZuhp620u8LK0djf5+/3////////+/j18u/s6unn5ubm5ubm5+nq7O/x9Pj7//////////////////////////////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoPDw8PDw8PDw8PDw8PDxAVHSYvOUNMVmBqdH6IkpymsLrEztjh6/X//////////////////////////////////////vr28u/s6OXj4d/d3dzc3Nzd3d/h4+Xo6+7y9vr+/////vbu5t/Y0crDvbawqqSemZWRjouIhYSCgoKCgoKDhYeKjpGVmZ6jqa+1u8HIz9bd5e31/f////////////////////////////////////////////////////////727ubf2NHKw7y2sKqknpmVkY6LiIWEgoKCgoKCg4WHio6RlZmeo6mvtbzCytHY3+bu9f3////++vby7+zo5ePh393d3Nzc3N3d3+Hj5ejr7vL2+v7//////////////////////////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwUFBQUFBQUFBQUFBQUFBxAZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////////////////////r18Ozp5eLf3NnX1dPT0tLS0tPT1dfZ3N7h5ens8PX5/v///PTt5t/Y0cvEvriyrKeinpqXlZKPjYyMjIyMjI2PkZSXmp6ip6yxt73Dyc/W3eTr8/v///////////////////////////////////////////////////////////z07ebf2NHKxL64sqynop6al5WSj42MjIyMjIyNj5GUl5qeoqessbe9w8rR2N/m7fT8////+vXw7Onl4t/c2dfV09PS0tLS09PV19nc3uHl6ezw9fr////////////////////////////////////////////////////////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIFAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1//////////////////////////////////z28ezn49/c2dXSz83LysnIyMjIycrLzc/S1djc3+Pn7PH2+///+/Tt5t/Z08zGwLq1sKunpKGem5mXlpaWlpaWl5ibnaCkp6uwtLm/xcvR197k6/L6//////////////////////////////////////////////////////////////v07ebf2NLMxsC6tbCrp6ShnpuZl5aWlpaWlpeYm52gpKersLS5v8XL0djf5u30+////Pbx7Ofj39zZ1dLPzcvKycjIyMjJysvNz9LV2Nzf4+fs8fb8//////////////////////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////////////58+7o49/a1tLPzMnGw8HAv76+vr6/wMHDxsjLz9LW2t7j6O3z+P7/+/Tt5+Ha1M7Iwr24tLCtqqilo6GgoKCgoKChoqSnqq2wtLi9wsfN09nf5ezy+f////////////////////////////////////////////////////////////////v07ebg2tTOyMK9uLSwraqopaOhoKCgoKCgoaKkp6qtsLS4vcLHzdPZ3+bt9Pv///nz7ujj39rW0s/MycbDwcC/vr6+vr/AwcPGyMvP0tba3+Po7vP5/////////////////////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////////////////+9/Hr5uDb1tHNycbDv7y6t7a1tLS0tLW2t7q8v8LFyc3R1trf5erw9vz/+/Xv6OLc1tDLxsG9ure0sa+tq6qqqqqqqqusrrGzt7q9wcbL0NXb4eft8/r//////////////////////////v39/f39/f39/f3+//////////////////////////v07uji3NbQy8bBvbq3tLGvrauqqqqqqqqrrK6xs7e6vcHGy9DV2+Hn7fT7//738evm4NvW0c3JxsK/vLq3trW0tLS0tba3ury/wsXJzdHW2+Dm6/H3/v/////////////////////////////////////////////////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1/////////////////////////////fbv6ePd2NLNyMTAvLm2s7CurKuqqqqqq6yusLK1uLzAxMjN0tfd4uju9fv//fbw6uTe2dPPy8fDwL67uLa1tLS0tLS0tba4ur3Aw8fLz9PY3ePp7/X7/////////////////////fv59/b08/Pz8/Pz8/Pz8/T19/j6/P////////////////////z28Ork3tnTz8vHw8C+u7i2tbS0tLS0tLW2uLq9wMPHy8/T2N3j6e/1+//99u/p493Y0s3IxMC8ubazsK6sq6qqqqqrrK6wsrW4vMDEyM3S2N3j6e/2/f////////////////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X///////////////////////////327+jh29XPysS/u7ezsKyppqSioaCgoKChoqSmqayvs7e7v8TJz9Ta4Obt9Pv//vjy7Obh3NjU0M3Kx8TCwL++vr6+vr6/wMLEx8rN0NTY3OHm6/H3/f/////////////////7+fbz8e/t7Orp6enp6enp6enp6uzt7vDz9fj7/v////////////////748uzm4dzY1NDNysfEwsC/vr6+vr6+v8DCxMfKzdDU2Nzh5uvx9/3//fbv6OHb1c/KxL+7t7OwrKmmpKKhoKCgoKGipKaprK+zt7u/xMrP1dvh6O/2/f///////////////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////////////99u/o4drTzcfBvLeyrammo6CdmpiXlpaWlpeYmpyfoqaprbK2u8HGzNLY3+bt9Pv///r07+rl4d3Z1tTRzszKycjIyMjIyMnKy87Q09bZ3eHl6u70+f////////////////359fLv7Orn5ePi4d/f3t7e3t7e39/g4uPl5uns7vH0+Pz////////////////69O/q5eHd2dbU0c7MysnIyMjIyMjJysvO0NPW2d3h5eru9Pn///327+jh2tPNx8G8t7KtqaajoJ2amJeWlpaWl5ianJ+ipqmtsre8wcfN09rh6O/2/f/////////////////////////////////////////////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1/////////////////////////vbv6OHZ0szFv7m0rqmkoJ2alpOQjo2MjIyMjY6Qk5WZnaCkqa6zuL7EytHY3+bt9fz///338+7q5uPg3drY1tTT0tLS0tLS09TV19rd4OPm6u7z9/z///////////////z38/Ds6OXj4N3b2djX1dXU1NTU1NTV1dbY2dvd3+Ll6Ovv8vb6///////////////99/Pu6ubj4N3a2NbU09LS0tLS0tPU1dfa3eDj5uru8/f8///+9u/o4dnSzMW/ubSuqaSgnZmWk5COjYyMjIyNjpCTlZmdoKSprrS5v8XM0tnh6O/2/f////////////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X////////////////////////37+jh2dLLxL63saumoJuXk5CNioeEg4KCgoKDhIeJjI+Tl5ugpauwtrzDytHY3+bu9v7////89/Pw7Orn5OLg3t3c3Nzc3Nzd3t/h4+bp7PDz9/z///////////////z38+7q5uPf3NnW1NHQzs3Ly8rKysrKysvLzM7P0dPW2Nve4uXp7fL2+////////////////Pfz8Ozq5+Ti4N7d3Nzc3Nzc3d7f4ePm6ezw8/f8//////fv6OHZ0svEvrexq6agm5eTkI2Kh4SDgoKCgoOEh4mMj5OXm6Cmq7G3vsTL0tnh6O/3/////////////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f//////////////////////+fHp4drSy8S9tq+po52Yk46KhoOAfXt5eHh4eHl7fX+DhoqOkpedoqiutbvCytHY4Ojw+P///////fn28/Du6+no5+bm5ubm5ufo6evt8PP2+f3///////////////348+7q5eHd2dbSz83KyMbEw8LBwMDAwMDAwcHCxMXHyczP0tXY3ODk6e7z9/z///////////////359vPw7uvp6Ofm5ubm5ubn6Onr7fDz9vn9///////58enh2tLLxL22r6mjnZiTjoqGg4B9e3l4eHh4eXt9f4OGio6TmJ2jqa+2vcTL0trh6fH5///////////////////////////////////////////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1//////////////////////zz6+Pb08zEvbavqKGblZCKhYF9endzcW9ubm5ub3Fzdnl9gYWKj5SaoKettLvDytLa4urz+//////////9+vf18/Lx8PDw8PDw8fLz9ff5/P/////////////////69e/q5eHc2NTQzMnGw8C+vLq5uLe3t7e3t7e3t7m6u73AwsXIy8/T19vg5eru9Pn+/////////////////fr39fPy8fDw8PDw8PHy8/X3+fz//////////PPr49vTzMS9tq+ooZuVkIqFgX16d3Nxb25ubm5vcXN2eX2BhYqQlZuhqK+2vcTL09vj6/P7//////////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X/////////////////////9+7m3dXNxb62r6ihmpONh4J8eHRwbWpnZWRkZGRlZ2pscHR4fIGHjJKYn6attbzEzNTd5e32/v/////////////9/Pv6+vr6+vr7/P3+///////////////////9+PLs5+Lc2NPPy8fDv7y6t7SysK+uraysrKysrK2tr7CytLa5vL/CxsrO0tfc4ebr8fb8/////////////////////fz7+vr6+vr6+/z9/v/////////////27ubd1c3FvravqKGak42Hgnx4dHBtamdlZGRkZGVnamxwdHh8goeNk5qhqK+2vcXN1N3l7fb+/////////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f////////////////////rx6eDYz8e/t6+ooZqTjIV/eXRvamdkYV1bWlpaWltdYGNnam9zeX6EipGYn6eutr7Gz9ff6PH5////////////////////////////////////////////////+/Xv6uTf2dTPysbBvbq2s7CtqqinpaSjoqKioqKio6OlpqiqrK+ytbm8wMXKz9PY3ePo7vT6////////////////////////////////////////////////+vHo4NjPx7+3r6ihmpOMhX95dG9qZ2RhXVtaWlpaW11gY2dqb3R5f4WMk5qhqK+3v8fP19/o8fn////////////////////////////////////////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1///////////////////+9ezk29PKwbmxqaGak4yFfndxbGZhXVpXVFFQUFBQUVRWWl1hZmtwdnyDipGYoKiwuMHJ0trj6/T9//////////////////////////////////////////////rz7efh3NbRy8bBvbi0sK2ppqShnp2bmpmYmJiYmJiZmpucnqCjpqissLO3vMHGy9DV2uDm7PP5//////////////////////////////////////////////717OPb0srBubGpoZqTjIV+d3FsZmFdWldUUVBQUFBRVFZaXWFmbHF3foWMk5qhqbG5wcnS2uPs9f7///////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X///////////////////nw59/WzcW8tKujm5OMhX52b2ljXlhUUU5KSEZGRkZISk1RVFhdY2hudXyDipKaoquzu8TN1d7m7/j////////////////////////////////////////////58uzl39nTzsjDvrm0sKuno6CdmpeVk5KQj46Ojo6Ojo+QkZKUlpmcn6Kmqq6zuL3Cx83S2N7l6/H4////////////////////////////////////////////+fDn39bNxLy0q6Obk4yFfnZvaWNeWFRRTkpIRkZGRkhKTVFUWF5jaW92foWMk5uiq7O7xM3W3ufw+f///////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f/////////////////+9ezj2tHIwLevpp2VjYV+dm9oYVtVUEtHREE+PDw8PD5AQ0dLT1VaYGdudXyEjJSdpa62v8fQ2eLr9P3/////////////////////////////////////////+fLr5N7X0cvGwLu1sKunop6alpOQjouJiIaFhYWFhYWFhYaHiIqNkJKWmZ2hpquwtLm/xMrQ1t3j6vH3/P7///////////////////////////////////////717OPa0ci/t66mnZWNhX52b2hhW1VQS0dEQT48PDw8PkBDR0tQVVthaG92foWNlZ2lrra/yNHa4+z1/v/////////////////////////////////////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4ev1//////////////////vx6N/WzcS7sqmhmJCHf3dvaGFaU01IQj47NzQyMjIyNDc6PkJHTFJYYGdudn6Hj5egqbG6w8vU3ufw+f////////////////////////////////////////ny6+Td1s/Jw724sq2nop6ZlZGNioeEgX9+fHt7e3t7e3t7fH1/gYOGiYyQlJidoqessba8wsjP1dzi6fDy9Pb5/P//////////////////////////////////+/Ho39bNxLuyqaCYkId/d29oYVpTTUhCPjs3NDIyMjI0Nzo+QkhNU1phaG93f4ePl6CpsrvEzdbf6PH6//////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgUAAAAAAAAAAAAAAAAAAAUPGSMtN0FLVV9pc32HkZulr7nDzdfh6/X/////////////////9+7l29LJv7atpJyTi4J5cWlhWlNMRT86NTEuKygoKCgrLTE1OT5ESlFYYGhweYGKkpujrLW+x9Da4+z2///////////////////////////////////////58uvk3dbPyMG7ta+qpJ+alZCMiISAfXt4dXRycXBwcHBwcHFyc3V3enx/g4eLj5SZnqOprrS6wcfO1Nvi5ujq7fDz9/r+///////////////////////////////37uXb0sm/tq2km5OKgnlxaWFaU0xFPzo1MS4rKCgoKCstMTU6P0VMU1phaXB5gYqSm6Sttr/I0dvk7ff//////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQAAAAAAAAAAAAAAAAAABQ8ZIy03QUtVX2lzfYeRm6WvucPN1+Hr9f39/f39/f39/f39/f306+HYzsW8sqmgl46FfXRsY1tTTEU+NzEsKCUhHh4eHiEkKCwxNjxDSlJaY2tzfIWNlp+osbrDzdbg6fP8////////////////////////////////////+vLr5N3Wz8jBurOtp6Kcl5GMh4N+e3dzcW5ramhnZ2dnZ2dnZ2hpa21wc3Z6fYKHjJCVm6CmrLO5v8bN1Nvc3uDj5urt8fX5/v///////////////////////////vTr4djOxbyyqaCXjoV8dGxjW1NMRT43MSwoJCEeHh4eISQoLDE3PkVMU1tja3N8hY6XoKmyu8TO1+Hq9P39/f39/f39/f39/f39/v/////////////////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIFAAAAAAAAAAAAAAAAAAAFDxkjLTdBS1VfaXN9h5Gbpa+5w83X4evz8/Pz8/Pz8/Pz8/Pz8/Ho3tXLwrivpZyTioF4b2deVU1FPjcwKSQeHBgVFBQVFxseIyguNTxETFVdZm53gIiRm6Stt8DK093m8Pr///////////////////////////////////vz6+Td1s/IwbqzrKWfmZSOiYN+enVxbmpnZGJgX11cXFxcXFxdXmBhZGdpbXB0eX6DiI2SmJ6lq7G4v8bN0dLU19nd4OTo7PD1+v/////////////////////////78eje1cvCuK+lnJOKgXhvZl5VTUU+NzApJB4bGBUUFBUXGx4kKTA3PkVNVV1mb3iBipOcpa63wcrU3ufx8/Pz8/Pz8/Pz8/Pz8/P09fb4+v3///////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcFBQUFBQUFBQUFBQUFBQcQGSMtN0FLVV9pc32HkZulr7nDzdfh6unp6enp6enp6enp6enp6eXc0si/tayimY+GfHNqYVlRSD83MCkiGxYSDwsKCgsNEhUbICcuNj5HT1hgaXJ7hI6XoKq0vcfR2uTu9//////////////////////////////////99e3l3dbPyMG6s6uknpeRi4aAe3ZxbGhkYV1bWFZVU1JSUlJSUlNUVldaXWBkZ2twdXp/hYqQl52jqrG4v8bHycvN0NPX29/j5+zx9vz///////////////////////nv5dzSyL+1rKKZj4Z8c2phWFBIPzcwKSIbFhIPCwoKCw0SFhsiKTA3PkdPWGFqc3yFj5ihq7S+yNHb5enp6enp6enp6enp6enp6err7O7x9Pf6/v///////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACCw8PDw8PDw8PDw8PDw8PEBUdJi85Q0xWYGp0foiSnKawusTO2OHg39/e3t7e3t7e3t7e3t7e3tnPxryyqZ+VjIN5b2ZdVEtDOjEpIhsUDQgGAgAAAgUIDBIZICgxOUJKU1xlbneBipSep7G7xM7Y4uv1//////////////////////////////////fv59/Xz8jBurOrpJ2Wj4mDfnhybWhkX1tXVFFOTEtJSUlJSUlJSUtMTlFTVlpeY2hscXd8goiPlZyjqrG4vL2/wcPGys7R1trf4+ju9Pr/////////////////////9+3j2c/GvLKpn5WMg3lvZl1US0I6MSkiGxQNCAUCAAACBQgNFBsiKTE5QktUXWZveIKLlZ6osrvFz9je3t7e3t7e3t7e3t7e3t/f4OHj5efq7fH1+f7////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFBkZGRkZGRkZGRkZGRkZHSMrMzxGT1libHZ/iZOdp7G7xc/Y19bV1dTU1NTU1NTU1NTU1NTU1M7EurCmnJOJf3ZsY1lQRz01LSQbFAwGAAAAAAAAAAAFCxIbIyw0PEVOWGFrdH6Ikpulr7jCzNbg6fP9///////////////////////////////68enh2dHJwbqzq6Sdlo+IgXt1cGplX1tWUk5KSEVCQT8+Pj4+Pj4/QUJER0pNUVVaX2RpbnR6gYeOlJyjqrGys7W3ur3BxMjN0dbb4Obs8vj////////////////////16+HXzsS6sKack4l/dmxjWVBHPTUsJBsUDAYAAAAAAAAAAAYMFBsjLDU9Rk9ZYmx1f4iSnKavucPM1NTU1NTU1NTU1NTU1NTU1dXW19nb3uHk6Ozw9fr///3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHiMjIyMjIyMjIyMjIyMmKzE5QUpTXGVveIKLlZ+psrzG0M/NzMvLysrKysrKysrKysrKysrKysK4rqSbkYd9c2pgVk1DOjAnHxYNBgAAAAAAAAAAAAAFDBUeJi84QktVX2hyfIWPmaOttsDK1N7o8vz//////////////////////////////fTs5NvTy8O7s6yknZaPiIF6c21nYlxXUk1JRUE+Ozg3NTQ0NDQ0NDU3ODs9QERITFJWW2BmbHN5f4aNlJyjqKipq62wtLe7v8TIzdLY3uTq8fj//////////////////fPp4NbMwriupJuRh31zamBWTUM6MCceFg0GAAAAAAAAAAAAAAYMFR4nMDlCTFZfaXN8hpCZo623wcrKysrKysrKysrKysrKysrLy8zNz9HU19vf4+jt8vj+/fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKC0tLS0tLS0tLS0tLS8zOUBHT1dgaXJ7hY6Yoau1vsjIxcPCwcHAwMDAwMDAwMDAwMDAwMDAwLato5mPhXtxaF5USkA3LSQaEQkAAAAAAAAAAAAAAAAIEBkiLDU/SVJcZnB6hI2Xoau1v8nT3efx+//////////////////////////////37+be1s3FvbWtpZ2Wj4iBenNsZV9aVE5JREA7ODQyLy0sKysrKysrKy0uMTQ3Oz9ESU1TWF5la3F4f4aNlZyenp+hpKeqrrK2u7/EytDW3OPp8Pj////////////////88uje1MrAtq2jmY+Fe3FoXlRKQDctJBoRCAAAAAAAAAAAAAAAAAgRGiMsNkBKU11ncHqEjpiiq7W/wMDAwMDAwMDAwMDAwMDAwMHBwsPFyMrO0dba3+Tq8Pb88+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIKFB4oMjc3Nzc3Nzc3Nzc3OTxBR05VXWVud3+JkpukrrfBwb67ubi3t7e3t7e3t7e3t7e3t7e3t7e3tauhl42EenBmXFJJPzUrIRcNBQAAAAAAAAAAAAAAAAIMFiApMz1HUVtkbniCjJagqrS+yNLc5vD6/////////////////////////////PPq4dnQyMC3r6efl4+IgXpzbGVeV1FMRkE7NzIvKyglIyIgICAgICAhIyQoKi4xNjtARUpQV11janF4f4eOlJSUlpianaGlqa2yt7zCyM7U2+Lp8Pj///////////////vx593Tyb+1q6GXjYR6cGZcUkk/NSshFw0FAAAAAAAAAAAAAAAABA0XICo0PUdRW2VveYONl6CqtLe3t7e3t7e3t7e3t7e3t7e3t7e4ubu+wcTIzdHW3OLo7vTz6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEFBQUFBQUFBQUFDRkpPVVxja3N7hI2Wn6ixu7u3tLKwrq2trKysrKysrKysrKysrKysrKysqqCWjIJ4bmRbUUc9MykgFgwCAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7I0tzm8Pr////////////////////////////37uXc08vCurKpoZmRiYF6c2xlXldQSUM+ODMuKSUiHhwZGRYWFhYWFhgZGx4gJCguMjc8QklPVVxjanF4gIiKioqMjpGUmJygpKmutLrAxs3U2+Lq8fn/////////////+vDm3NLIvrSqoJaMgnhuZFtRRz0zKSAWDAIAAAAAAAAAAAAAAAACChQeKDI8RlBaZG54goyWoKqsrKysrKysrKysrKysrKysrKytra6wsrS3u7/Eyc7U2uDm7fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RktLS0tLS0tLS0xPU1ddY2pxeYGJkpqjrLW2sq6rqKako6OioqKioqKioqKioqKioqKioqKioJaMgnhuZFpQRjwyKB4UCgAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjS3Obw+v///////////////////////////PPq4djPxr21rKSck4uDe3NsZV5XUElBOzYwKyUhHBkVEg8PDAwMDAwMDw8SFBgbICUpLzQ6QUdOVVxjanJ6gICAgIKEh4uPk5eboKassri/xs3U2+Pr8/v////////////68Obc0si+tKqgloyCeG5kWlBGPDIoHhQKAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagoqKioqKioqKioqKioqKioqKioqOjpKaoq66ytrvAxszS2N/m7ene1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIMFR8pMzxGUFVVVVVVVVVVVllcYGVrcXh/h4+XoKixsq2ppaGenJqZmZiYmJiYmJiYmJiYmJiYmJiYmJiYloyCeG5kWlBGPDIoHhQKAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yNLc5vD6///////////////////////////37uXc08rBuLCnnpaOhX11bWVeV1BJQTozLSgiHRgTDwsJBgUCAgICAgIFBQkKDxIYHCEmLDM5QEdOVVxkbHV2dnZ2eHt+goWKjpOYnqSqsbi/xs3V3eXt9f3///////////rw5tzSyL60qqCWjIJ4bmRaUEY8MigeFAoAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlpiYmJiYmJiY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X2dvd3+IkJmiq7S9x9DZ4+z2//////////////////////////ft49nPxryyqJ6Vi4F4bmRaUUc+NCshGA8GAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDRcfGhYTEhISEhYaHiQrMjlBSVJbZGx1foiRmqStt8DK093m8Pr////////37eTa0ci+tayjmpGJgHhwaGBYUUpDPTgyLywpKCgoKCksLzI4PUNKUVJKRD45NjU0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ1Njk+REpSWmJqc3yFj5ihq7S+yNHKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjLxbuyqJ6Vi4J4b2ZdVExEPDYwLCsrKysrKysrKysrKysrKysrKysrKysrKysrLDA2PERMVFNNR0E8OTUzMjIyMjI0ODtARUtRWF9nbnV9hY2VnqewuMHL1N3m8Pn////////////////////////+9evh187EurCmnJOJf3VrYlhORTsxKB4VCwIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIKExcSDQoICAgJDRIWHSQrMztETVZfaHF7hI6XoKq0vcfR2uTu+P////////rx597VzMO6saifl46GfnZuZ19YUUtFQDs4NTMyMjIyMzU4O0BFS1FUTEQ8NjAsKysrKysrKysrKysrKysrKysrKysrKysrKyssMDY8RExUXWZveIKLlZ6osrvFz8rAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIKFB4oMjxGUFpkbniCjJagqrS+yM3DubCmnJKIf3VsYllPRj42LigjISAgICAgICAgICAgICAgICAgICAgICAgICEjKC42PkZPWVVPSkZCPjw8PDw8PD5BRUlOU1lgZ251fIOLk5ujrLS9xs/Y4erz/f////////////////////////3z6d/Vy8K4rqSbkYd9c2pgVkxCOC8lHBIIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgREAkEAAAAAAAECA8WHSUuN0BJUltkbneBipSep7G7xc7Y4uz2/////////fTr4tnQx761raSclIyEfHVuZ2BZU05JRUI+PDw8PDw8PkJFSU5TWU9GPjYuKCMhICAgICAgICAgICAgICAgICAgICAgICAgISMoLjY+Rk9ZYmx1f4iSnKawucPNysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7IzMK4rqSakIZ9c2lfVkxCOTAoIBoXFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFxogKDA5QkxWXVdTT0tIRkZGRkZGSEpOUlZcYWdudXyDipGZoamxucLL09zl7vf//////////////////////////PLo3tTKwLasopiPhXtxaF5USkA3LSMZDwYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ8JAgAAAAAAAAACCA8YICkyO0VOWGFrdH6Ikpulr7nDzdfh6vT+////////+O/m3dTMw7uyqqKakoqDfHVuZ2FcVlJOS0hGRkZGRkZIS05SVlxWTEI5MCggGhcWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYXGiAoMDlCTFZfaXN9hpCapK64wszKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACDBUfKTM8RlBaZG54goyWoKq0vsjLwbeto5mPhXtxZ11TSkA2LCMaEg0MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwNEhojLDZASlNdYFxYVVJQUFBQUFBRVFdbX2Rpb3V8g4qRmJ+nr7e/x9DY4erz/P/////////////////////////78efd08m/tauhl42DeW9mXFJIPjUrIRcNBQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACCgIAAAAAAAAAAAACChMcJS84QktVX2hyfIaQmqSuuMLL1d/p8/3////////99Ovi2dHIwLiwqKCYkYqDfHVvaWRfW1hVUlBQUFBQUFJVWFtfXVNKQDYsIxoSDQwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDA0SGiMsNkBKU11ncXuFj5mjrbfBy8rAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIMFiApMz1HUVtkbniCjJagqrS+yMvBt62jmY+Fe3FnXVNJPzUrIRcNBAICAgICAgICAgICAgICAgICAgICAgICAgQNFyErND5IUVtlZWJeXFpaWlpaWltdYWRobXJ3fYOKkZifpq21vcXN1d3m7vf///////////////////////////rw5tzSyL60qqCWjIJ4bmRaUEY8MykfFQwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHAAAAAAAAAAAAAAAGDxkiLDU/SVNdZ3F7hY+Zo623wcvV3+nz/f/////////48Off1s7Gvraupp+YkYqDfXdybWhkYl5cWlpaWlpaXF5hZGddU0k/NSshFw0EAgICAgICAgICAgICAgICAgICAgICAgICBA0XISs1P0lTXWdxe4WPmaOtt8HLysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7IysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgsVHigyPEZQWmRua2hmZGRkZGRkZWdqbnF1eoCFi5GYn6attLzDy9Pb4+v0/P//////////////////////////+vDm3NLIvrSqoJaMgnhuZFpQRjwyKB4UCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAIMFiArND5JUlxncHuFjpiirLfAytTe6fP9//////////317OTc1MzEvLStpp+YkYuFgHp1cW5raGZkZGRkZGRmaGtuZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SVJcZ3B7hY6Yoqy3wMrKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACChQeKDI8RlBaZG54goyWoKq0vsjKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG50cW9ubm5ubm5vcXN3e36DiI6TmZ+mrbS7wsrR2eHp8fn////////////////////////////68Obc0si+tKqgloyCeG5kWlBGPDIoHhQKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAAAAAAAAAAAAAAAgwWICs0PklSXGdwe4WOmKKst8DK1N7p8/3///////////ry6uLa0srDu7Stpp+Zk46Ig357eHRxb25ubm5ubm9xdHBnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIMFiArND5JUlxncHuFjpiirLfAysrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yMrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIKFB4oMjxGUFpkbnh7eXh4eHh4eHl7fYCEiIyRlpuhp660u8LK0djf5+/3//////////////////////////////rw5tzSyL60qqCWjIJ4bmRaUEY8MigeFAoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAAAAAAAAAAAAAACDBYgKzQ+SVJcZ3B7hY6Yoqy3wMrU3unz/f////////////jw6ODY0crCu7Sup6GblpGMiISBfnt5eHh4eHh4eXt7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgwWICs0PklSXGdwe4WOmKKst8DKysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgwVHykzPEZQWmRueIKMlqCqtL7IysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgwVHykzPEZQWmRueIKDgoKCgoKCg4SHio2RlZmepKmvtbzCytHY3+bt9f3/////////////////////////////+vDm3NLIvrSqoJaMgnhuZFpQRjwyKB4UCgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAIMFiArND5JUlxncHuFjpiirLfAytTe6fP9/////////////vbu5t/Y0crCvLWvqaSemZWRjoqHhYOCgoKCgoKDhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SVJcZ3B7hY6Yoqy3wMrKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyMjIyMjIyNjpCTlpqeoqessre9w8rR2N/m7fT7///////////////////////////////68Obc0si+tKqgloyCeG5kWlBGPDMpHxUMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACBgAAAAAAAAAAAAAABg8YISs1P0lTXWdxe4WPmaOtt8HL1d/p8/3//////////////PTt5t/Y0crDvbeyrKeinpqXlJGPjYyMjIyMjI2Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIMFiArND5JUlxncHuFjpiirLfAysrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAILFR4oMjxGUFpkbniCjJagqrS+yMrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJaWlpaWlpeYmp2go6ersLW6v8XL0djf5u30+/////////////////////////////////vx593Tyb+1q6GXjYN5b2ZcUkg+NSshFw0FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIJAgAAAAAAAAAAAAAJEhwlLjdBS1ReaHJ8hpCao623wcvV3+nz/f//////////////+/Tt5t/Y0cvFv7q1sKunpKGdm5iXlpaWlpaWjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgwWICs0PklSXGdwe4WOmKKst8DKysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgwWICs0PkhRW2VveYONl6Grtb/JysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgwWICkzPUdRW2RueIKMlqCgoKCgoaKkpqmtsLS4vcLIzdPZ3+bt9Pv//////////////////////////////////PLo3tTKwLasopiPhXtxaF5USkA3LSMZDwYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABQ0HAgAAAAAAAAAABw4WHygyO0ROV2FqdH6HkZulr7nCzNbg6vT+////////////////+/Tt5t/Z083Iwr24tLCtqqekoqGgoKCgoJiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SVJcZ3B7hY6Yoqy3wMrKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACDBUfKTM8RlBaZG54goyWoKq0vsjLwbeto5mPhXtxZ11TST81KyEXDQQCAgICAgICAgICAgICAgICAgICAgICAgIEDRchKzU/SVJcZnB6hI2XoaqqqqqrrK6ws7a6vcHGy9DW2+Hn7vT7///////////////////////////////////98+nf1cvCuK6km5GHfXNqYFZMQjgvJRwSCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIEQ8JAgAAAAAAAggOFRwkLTY/SFFbZG13gIqTnaexusTO2OLs9f//////////////////+/Tu5+Hb1tDLxsG9urezsa6sq6qqqqqjmY+Fe3FnXVNJPzUrIRcNBAICAgICAgICAgICAgICAgICAgICAgICAgQNFyErNT9JU11ncXuFj5mjrbfBy8rAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yMvBt62jmY+Fe3FnXVNKQDYsIxoSDQwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDA0SGiMsNkBKU11ncXuFj5mjrbS0tLW2t7q8v8PHy8/T2d7j6e/1/P////////////////////////////////////716+HXzsS6sKack4l/dWtiWE5FOzEoHhQKAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoTFxAMCAgICAgLEBYcIyoyOkNMVV5ocXqDjZagqbO9xtDa5O33/////////////////////PXv6ePe2dPPy8fDwL26uLa1tLS0raOZj4V7cWddU0pANiwjGhINDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDRIaIyw2QEpTXWdxe4WPmaOtt8HLysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgsVHigyPEZQWmRueIKMlqCqtL7CwcG4rqSakIZ9c2lfVkxCOTAoIBoXFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFxogKDA5QkxWX2lzfYaQmqSuuL6+v8DBw8bJzNDU2Nzh5uzx9/3///////////////////////////////////////ft49nPxryyqJ6Vi4F4bmRaUUc9NCogFw0FAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDRYeGRUSEhISEhQZHiQqMTlASFFZYmt1foeQmqOstr/J09zm8Pn//////////////////////ffx7Obh3NjU0M3Kx8TCwL++vriupJqQhn1zaV9WTEI5MCggGhcWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYXGiAoMDlCTFZfaXN9hpCapK64wMHCwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0ubi3t7ewppySiH91bGJZT0Y+Ni4oIyEgICAgICAgICAgICAgICAgICAgICAgICAhIyguNj5GT1libHV/iJKcprC5w8jJysvNz9LW2d3h5erv9Pr/////////////////////////////////////////+e/l29HIvrSqoZeNhHpwZ11TSkA3LSQbEgoCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgRGiQiHhwcHBwcHSImLDI5QEdOVl5ncHmCi5Sdp7C5w8zV3+ny/P////////////////////////r07+rl4d3Z1tPQzsvKycjDubCmnJKIf3VsYllPRj42LigjISAgICAgICAgICAgICAgICAgICAgICAgICEjKC42PkZPWWJsdX+IkpymsLe3t7i5t6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrKwrq2trKyonpWLgnhvZl1UTEQ8NjAsKysrKysrKysrKysrKysrKysrKysrKysrKyssMDY8RExUXWZveIKLlZ6osrvFz9PT1dfZ3N/j5uru8/f9///////////////////////////////////////////78efd1MrAt62jmZCGfHNpYFZNQzoxKCAXDQYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFDBUeJywoJiYmJiYnKy80OkBHTlVcZGx1fYaPmKGqtL3G0Nni7PX///////////////////////////338+7q5uPg3drX1dTTz8W7sqielYuCeG9mXVRMRDw2MCwrKysrKysrKysrKysrKysrKysrKysrKysrKywwNjxETFRdZm94gouVnqitrKytrq+xrKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgsVHigyPEZQWmRueIKMlqCqqKako6OioqOhmI+FfHNqYlpSSkQ+OTY1NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NTY5PkRKUlpianN8hY+Yoau0vsjR293f4ePl6Ozw8/f8//////////////////////////////////////////////3z6eDWzMO5r6ackol/dmxjWlFIPzYtJBsUCwIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgkSGyMsNTEwMDAwMDE0ODxCSE5VXGNqcnqCi5Sdpa64wcrT3ebv+P/////////////////////////////89/Pw7Onm4+Hf3tvRyL60q6GYj4V8c2piWlJKRD45NjU0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ1Njk+REpSWmJqc3yFj5iho6OioqOkpaeqopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKCenJqZmZiYmZqbk4qBeHBoYFhSTEZCQD8+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4/QEJGTFJYYGhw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GBwhJy41PUVNVV5ncHmDjJWYmJiYmJiYmJiZmZqcnqGlpp+YkoyGgHt3cm9saWdlZGRkZGRmaGtucnd7gIWLkZifpq20vMPL09vj7PT9//////////////////////759fDs6OXh3tzZ19XT09LS0tPKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACDBYgKjQ9R1FbZW95g42XoKq0vsjS3Nzc2tLJwbmxqaGak4yFfndxbGZhXVlWU1FQUFBQUVNWWVxgZWpwd36FjJOaoaagmpSOiYR/e3h1c3Bvbm5ubm5wcnR3e3+EiI6TmZ+lrK6rqKako6OioqKioqKiop2TioB3bWRbUklAOC8nIBkUDwwMDAwPExkgJy42P0hRWl9dXVxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxdXV9bUklAOC8nIBkUDwwMDAwPExkgJy83P0hRWmNsdn+JkpyioqKioqKioqOjpKaoq66tpqCalI6JhH97eHVzcG9ubm5ubnBydHd7f4SIjpOZn6attLvCytHZ4enx+v/////////////////////////++fXx7uvo5ePh393d3Nzc1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIKFB4oMjxGUFpkbniCjJagqrS+yNLc5t7WzcS7s6uim5OMhX52b2ljXlhUUE1KR0ZGRkZHSkxPU1dcYmhvdn6FjJOboqiinJeRjYmFgn98enl4eHh4eHp8foGEiI2Rlpuhp62zt7SysK6traysrKysrKykm5GHfnRqYVdORDsyKiIZEgsGAgICAgYLEhkgKDE7RE1WVlNTUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlNTVldORDsyKiIZEgsGAgICAgYLEhkhKTE6Q01WYGlzfIaQmaOsrKysrKysra2usLK0t7SuqKKcl5GNiYWCf3x6eXh4eHh4enx+gYSIjZGWm6GnrrS7wsrR2N/n7/f//////////////////////////////vv39PHv7Orp5+bm5t7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7I0tzj2tHIv7aupZ2VjYV+dm9oYVtVUEtHQ0A9PDw8PD1AQkZKTlRaYWhvdn6FjZWdpaqkn5qWko6LiIaEg4KCgoKChIWIio6RlpqfpKmvtbvBvru5uLe3t7e3t7e2rKKYj4V7cWheVEtBNy4lHBQLBAAAAAAAAAQLEhskLjdASk9MSklJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUpMT0pBNy4lHBQLBAAAAAAAAAQLExskLTdASlNdZ3B6hI6Yoqu1t7e3t7e3t7i5u77BvLawqqSfmpaSjouIhoSDgoKCgoKEhYiKjpGWmp+kqa+1vMLK0djf5u71/f/////////////////////////////////++/n29PPx8PDp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACChQeKDI8RlBaZG54goyWoKq0vsjS3N/WzcS7sqmgl4+Hf3dvaGFaU01IQj06NzQyMjIyNDY5PUFGTFNaYWhvd3+Hj5egqK2oo5+bmJWSkI6NjIyMjIyNj5KUl5ufo6issre9w8nIxcPCwcHAwMDAv7WroZeNg3lvZlxSSD41KyEYDwYAAAAAAAAAAAUPGCAqND1HRkJAPz4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4/QEJGSD40KyEYDwYAAAAAAAAAAAYNFyAqND1HUVtlb3mDjZegqrS+wMDAwMHBwsPFyMrEvriyraijn5uYlZKQjo2MjIyMjI2PkpSXm5+jqKyyt73DytHY3+bt9Pz////////////////////////////////////////+/Pv68+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yNLc29LJv7atpJuSioF5cGlhWlNMRT86NTAtKigoKCgqLDA0OD5FTFNaYWlweYGJkpqjrLGsqKShnpyZmJeWlpaWlpeZm56gpKissbW6v8XL0dHPzczLy8rKysi+tKqgloyCeG5kWlBGPDMpHxUMAgAAAAAAAAAAAgoUHigyPEQ+OTY1NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDU2OT5EPDIoHhULAgAAAAAAAAAAAgoUHigyPEZQWmRueIKMlqCqtL7IysrKy8vMzc/R0szGwLu1sayopKGenJmYl5aWlpaWl5mbnqCkqKyxtbq/xcvR2N/m7fT7//////////////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgwWICkzPUdRW2RueIKMlqCqtL7I0tzYzsW8sqmgl46FfHNrY1tTTEU+NzEsJyQgHh4eHiAjJyswNz5FTFNbY2tze4SNlp+osbWxrquopqOioKCgoKCgoaOlp6qtsbW6vsPIzdPZ29nX1tXV1NTSyL60qqCWjIJ4bmRaUEY8MigeFAoAAAAAAAAAAAAAChQeKDI8PDYwLCsrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKywwNjw8MigeFAoAAAAAAAAAAAAAChQeKDI8RlBaZG54goyWoKq0vsjS1NTV1dbX2dva1M7Iw766tbGuq6imo6KgoKCgoKCho6Wnqq2xtbq+w8jN09nf5u30+////////////////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SFJcZm95g42Xoau1v8nT3dXLwrivpZyTioF4b2ZdVU1FPjcwKSQeGhcUFBQUFxodIikwNz5FTVVdZW53f4mSm6Sut7u3tLKvrauqqqqqqqqrra+xtLe6vsPHzNDW2+Hl4+Hg39/e3NLIvrSqoJaMgnhuZFpQRjwyKB4UCgAAAAAAAAAAAAAKFB4oMjw2LigjISAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAhIyguNjwyKB4UCgAAAAAAAAAAAAAKFB4oMjxGUFpkbniCjJagqrS+yNLc3t/f4OHj5eLc1tHMx8O+u7e0sq+tq6qqqqqqqqutr7G0t7q+w8fM0Nbb4efu9Pv////////////////////////////////////////////////98+ne1MrAt6yimI6Fe3BnXFJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIMFR8pMzxGUFpkbniCjJagqrS+yNLc0sm/tayimY+GfHNqYVhPRz43MCkiGxYRDQoKCgoNERQbIikwNz5HT1dgaXJ7hY6Yoau0vsG+u7m3tbS0tLS0tLW2uLu9wMPHy9DU2d7j6e7s6+rp6ebc0si+tKqgloyCeG5kWlBGPDIoHhULAgAAAAAAAAAAAgoUHigyOTAoIBoXFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhcaICgwOTIoHhULAgAAAAAAAAAAAgoUHigyPEZQWmRueIKMlqCqtL7I0tzm6enq6+zu6uTf2dTQzMjEwb67ube1tLS0tLS0tba4u73Aw8fL0NTZ3uPp7/X8//////////////////////////////////////////////////3z6d7UysC3rKKYjoV7cGdcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoUHigyPEZQWmRueIKMlqCqtL7I0trQxr2zqZ+WjIN5b2ZdVEtCOTEpIhsUDQgFAgAAAgQIDBQbIikxOUFKU1xlb3iCi5WeqLK7xcjFw8G/vr6+vr6+v8DCxMfKzdDU2d3i5+zx9/b19PPw5t3Tyb+1q6GXjYN5b2VbUUg+NCshGA8GAAAAAAAAAAAEDRcgKjQ2LCMaEg0MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDRIaIyw2NCshFw0FAAAAAAAAAAAFDRcgKjQ9R1FbZW95g42XoKq0vsjS3Obw8/T19vjy7Ofi3dnV0c7KyMXDwb++vr6+vr6/wMLEx8rN0NTZ3eLn7PH3/f///////////////////////////////////////////////////fPp3tTKwLesopiOhXtwZ1xSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACCxUeKDI8RlBaZG54goyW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Z2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dnZ2dcUkk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgwWICs0PklSXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcWFJMRkE8ODU0MjIyMjM1ODtARkxSWFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxSST40KyAWDAIAAAAAAgwWICs0PklSXFxcXFxcXFxcXFxcXFxcXFxcXFxSST40KyAWDAIAAAAAAgwWICs0PklSXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxcXFxSST40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACDBYgKzQ+SVJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJOSkVCPz08PDw8PT9CRUlOUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJJPjQrIBYMAgAAAAACDBYgKzQ+SVJSUlJSUlJSUlJSUlJSUlJSUlJSUlJJPjQrIBYMAgAAAAACDBYgKzQ+SVJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJJPjQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIMFiArND5JSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJR0ZGRkZHSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUk+NCsgFgwCAAAAAAIMFiArND5JSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUk+NCsgFgwCAAAAAAIMFiArND5JSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUlJSUk+NCsgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgwWICs0Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj40KyAWDAIAAAAAAgwWICs0Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj40KyAWDAIAAAAAAgwWICs0Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj4+Pj40KyAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACDBYgKzQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQrIBYMAgAAAAACDBYgKzQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQrIBYMAgAAAAACDBYgKzQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQ0NDQrIBYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIMFiArKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysgFgwCAAAAAAIMFiArKysrKysrKysrKysrKysrKysrKysrKysrKysrKysgFgwCAAAAAAIMFiArKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysrKysgFgwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgwWICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAWDAIAAAAAAgwWICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAWDAIAAAAAAgwWICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAWDAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACDBYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYMAgAAAAACDBYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYMAgAAAAACDBYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYMAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwCAAAAAAIMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwCAAAAAAIMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA","obs":[{"i":0,"nom":"colonne_0","k":"pilier","x":8.8,"y":5.0,"w":1.2,"d":1.2,"h":9.0,"haut":1,"champ":1,"c":1,"r":0.62},{"i":1,"nom":"colonne_1","k":"pilier","x":8.8,"y":11.0,"w":1.2,"d":1.2,"h":9.0,"haut":1,"champ":1,"c":1,"r":0.62},{"i":2,"nom":"colonne_2","k":"pilier","x":8.8,"y":17.0,"w":1.2,"d":1.2,"h":9.0,"haut":1,"champ":1,"c":1,"r":0.62},{"i":3,"nom":"colonne_3","k":"pilier","x":27.0,"y":5.0,"w":1.2,"d":1.2,"h":9.0,"haut":1,"champ":1,"c":1,"r":0.62},{"i":4,"nom":"colonne_4","k":"pilier","x":27.0,"y":11.0,"w":1.2,"d":1.2,"h":9.0,"haut":1,"champ":1,"c":1,"r":0.62},{"i":5,"nom":"colonne_5","k":"pilier","x":27.0,"y":17.0,"w":1.2,"d":1.2,"h":9.0,"haut":1,"champ":1,"c":1,"r":0.62},{"i":6,"nom":"cristal","k":"cristal","x":17.9,"y":12.8,"w":3.4,"d":3.4,"h":4.6,"haut":1,"champ":1,"c":1,"r":1.72},{"i":7,"nom":"elyra","k":"elyra","x":20.35,"y":12.8,"w":1.1,"d":1.1,"h":2.0,"haut":1,"champ":1,"c":1,"r":0.55},{"i":8,"nom":"statue_g","k":"statue","x":4.5,"y":3.7,"w":1.6,"d":1.6,"h":3.7,"haut":1,"champ":1},{"i":9,"nom":"statue_d","k":"statue","x":31.3,"y":3.7,"w":1.6,"d":1.6,"h":3.7,"haut":1,"champ":1},{"i":10,"nom":"paravent_g","k":"pan","x":12.8,"y":16.85,"w":3.2,"d":0.5,"h":2.9,"haut":1,"champ":1},{"i":11,"nom":"paravent_d","k":"pan","x":23.0,"y":16.85,"w":3.2,"d":0.5,"h":2.9,"haut":1,"champ":1},{"i":12,"nom":"banc_g","k":"banc","x":5.8,"y":12.95,"w":2.4,"d":0.7,"h":0.55,"haut":0,"champ":1},{"i":13,"nom":"banc_d","k":"banc","x":30.0,"y":12.95,"w":2.4,"d":0.7,"h":0.55,"haut":0,"champ":1},{"i":14,"nom":"vasque_g","k":"vasque","x":13.2,"y":6.2,"w":1.2,"d":1.2,"h":0.95,"haut":0,"champ":1,"c":1,"r":0.62},{"i":15,"nom":"vasque_d","k":"vasque","x":22.6,"y":6.2,"w":1.2,"d":1.2,"h":0.95,"haut":0,"champ":1,"c":1,"r":0.62},{"i":16,"nom":"vasque_bg","k":"vasque","x":5.4,"y":20.2,"w":1.2,"d":1.2,"h":0.95,"haut":0,"champ":1,"c":1,"r":0.62},{"i":17,"nom":"brasero_g","k":"brasero","x":11.4,"y":2.4,"w":0.8,"d":0.8,"h":1.75,"haut":1,"champ":1,"c":1,"r":0.42},{"i":18,"nom":"brasero_d","k":"brasero","x":24.4,"y":2.4,"w":0.8,"d":0.8,"h":1.75,"haut":1,"champ":1,"c":1,"r":0.42},{"i":19,"nom":"brasero_bg","k":"brasero","x":14.0,"y":19.3,"w":0.8,"d":0.8,"h":1.75,"haut":1,"champ":1,"c":1,"r":0.42},{"i":20,"nom":"brasero_bd","k":"brasero","x":21.8,"y":19.3,"w":0.8,"d":0.8,"h":1.75,"haut":1,"champ":1,"c":1,"r":0.42},{"i":21,"nom":"console","k":"console","x":1.275,"y":9.225,"w":1.35,"d":1.85,"h":1.05,"haut":1,"champ":1},{"i":22,"nom":"lanterne_or","k":"lanterne","x":2.75,"y":16.0,"w":1.0,"d":1.0,"h":2.85,"haut":1,"champ":1,"c":1,"r":0.5},{"i":23,"nom":"lanterne_rouge","k":"lanterne","x":33.05,"y":16.0,"w":1.0,"d":1.0,"h":2.85,"haut":1,"champ":1,"c":1,"r":0.5},{"i":24,"nom":"niche_haut","k":"balustrade","x":17.9,"y":19.9,"w":4.6,"d":0.4,"h":0.95,"haut":0,"champ":1},{"i":25,"nom":"niche_g","k":"balustrade","x":15.8,"y":21.0,"w":0.4,"d":2.6,"h":0.95,"haut":0,"champ":1},{"i":26,"nom":"niche_d","k":"balustrade","x":20.0,"y":21.0,"w":0.4,"d":2.6,"h":0.95,"haut":0,"champ":1}],"rondes":[[6.6,7.2],[29.2,7.2],[6.4,18.4],[29.4,17.6],[17.9,7.0],[18.0,14.97],[12.4,10.6],[23.4,10.6],[11.0,19.0],[24.8,19.0],[5.4,10.4],[30.4,10.4],[23.8,21.0],[14.4,6.9]],"routes":{"A":[[6.6,7.2],[12.2,8.6],[11.8,13.6],[6.4,14.8],[5.4,9.6]],"B":[[29.2,7.2],[23.6,8.6],[24.0,13.6],[29.4,14.8],[30.4,9.6]],"C":[[14.4,6.9],[21.4,6.9],[23.4,10.6],[21.8,13.9],[14.0,13.9],[12.6,10.6]],"D":[[11.0,14.2],[16.6,17.4],[12.4,20.9],[8.0,21.4],[7.6,17.8]],"E":[[24.8,14.2],[19.2,17.4],[23.6,20.9],[28.2,21.2],[28.2,17.8]],"F":[[14.4,6.9],[21.4,6.9],[25.0,9.0],[23.0,14.0],[18.0,14.99],[12.8,14.0],[10.8,9.0]]},"postes":{"13.4,6.6":[15.4,6.6],"18.4,6.6":[20.4,6.6],"15.9,15.2":[17.9,15.2],"9.0,8.2":[11.0,8.2],"22.8,8.2":[24.8,8.2],"4.0,7.8":[6.0,7.8]},"portes":[[9.62,0.36],[26.18,0.36]],"temple":{"grosbec":{"x":15.9,"y":-0.35,"porte":[12.65,19.15]},"aura":4.3,"cristal":{"x":15.9,"y":12.8,"r":1.72},"elyra":{"x":18.35,"y":12.8,"r":0.55},"console":{"x0":-1.39,"x1":-0.04,"y0":8.3,"y1":10.15,"h":1.05,"ici":[0.95,9.3],"r":1.35},"lanternes":{"or_":[0.75,16.0],"rouge":[31.05,16.0]},"niche":{"x0":13.6,"x1":18.2,"y0":19.7,"ep":0.4,"depart":[15.9,21.3]}}};
/* ======================= la salle peinte de Romain (combat du Pisteur en 3D, 2 décembre) =======================
   Les règles du combat ne changent pas (combat-pisteur/src) : seule la salle change. Ses obstacles, ses murs, ses routes viennent du
   plan vert de Romain (outils/salle-pisteur/generer.py → site/pisteur/monde.json et champs.png, recopiés dans ce fichier par
   construire.py). Coordonnées du jeu : X = x de la salle + MO.dx (la salle commence à 0,2), Y = y.
   - les murs : tout ce qui n'est ni son vert ni un trou de son vert ; « champ du mur » = la distance au bord (au dixième de pas) ;
   - les obstacles : un par trou du vert (le pilier du fond à gauche et sa caisse : deux) ; « champ des obstacles » = la distance au plus
     proche, et lequel c'est ;
   - le Pisteur, lui, marche AU PIXEL PRÈS sur le vert de Romain (SOL3, lu par la vue 3D dans pisteur/sol.png). */
const MO=MONDE_DATA,DX=MO.dx,CPAS=MO.cpas,CNX=MO.cnx,CNY=MO.cny,CX0=MO.x0,CY0=MO.y0;
const CH_MUR=decoder(MO.mur),CH_OBS=decoder(MO.dobs),CH_ID=decoder(MO.idobs),CH_VERT=decoder(MO.vert);
function decoder(b){const t=atob(b),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);return u;}
function kCase(x,y){const i=Math.floor((x-CX0)/CPAS),j=Math.floor((y-CY0)/CPAS);return i<0||j<0||i>=CNX||j>=CNY?-1:j*CNX+i;}
function dMur(x,y){const k=kCase(x,y);return k<0?0:CH_MUR[k]/100;}
function dObs(x,y){const k=kCase(x,y);return k<0?9:CH_OBS[k]/100;}
function idObs(x,y){const k=kCase(x,y);return k<0?0:CH_ID[k];}
function dVert(x,y){const k=kCase(x,y);return k<0?0:CH_VERT[k]/100;}   /* (la distance au bord du vert de Romain, là où le Pisteur pose les pieds) */
const OBS0=MO.obs.map(o=>Object.assign({},o));
let OBS=[],nuages=[];
/* (champ : un trou du plan vert ; sinon, comme avant : un rond ou un rectangle — la dalle plantée du porte-dalle) */
function dansObs(x,y,o,m){
  if(o.champ){const k=kCase(x,y);return k>=0&&CH_ID[k]===o.i+1&&CH_OBS[k]/100<m+0.05;}
  return o.c?hyp(x-o.x,y-o.y)<o.r+m:(Math.abs(x-o.x)<o.w/2+m&&Math.abs(y-o.y)<o.d/2+m);
}
function horsSalle(x,y,r){return dMur(x,y)<=r;}
/* le Pisteur : son vert, au pixel près (en l'air : le vert et ce qu'on saute) */
/* (4 décembre, Romain : « il est bloqué par les murs, mais son corps passe à travers ») : à pied, son corps tient aussi dans le vert —
   le milieu de ses pieds reste à MARGE_P du bord (son épaule, sa dague) ; en l'air, il passe tout ce qui se saute */
const MARGE_P=0.35;   // (le 4 décembre : 0,2 → 0,35, Romain : « augmenter la hitbox » ; le vert reste d’un seul tenant)
function solOk(x,y,enLair){const S=window.SOL3;if(!S)return dMur(x,y)>0.3&&dObs(x,y)>0.3;return enLair?(S.marche(x-DX,y)||S.saute(x-DX,y)):S.marche(x-DX,y)&&dVert(x,y)>=MARGE_P;}
function versValide(e,enLair){
  if(solOk(e.x,e.y,enLair)){e.vx3=e.x;e.vy3=e.y;return null;}
  const ox=e.vx3!=null?e.vx3:e.x,oy=e.vy3!=null?e.vy3:e.y;
  if(hyp(e.x-ox,e.y-oy)<0.6){                                  /* un petit pas contre le bord : il glisse le long */
    if(solOk(e.x,oy,enLair)){e.y=oy;e.vx3=e.x;e.vy3=e.y;return 'mur';}
    if(solOk(ox,e.y,enLair)){e.x=ox;e.vx3=e.x;e.vy3=e.y;return 'mur';}
  }
  for(let r=0.08;r<1.6;r+=0.08)for(let k=0;k<16;k++){const a=k/16*TAU,x=e.x+Math.cos(a)*r,y=e.y+Math.sin(a)*r;if(solOk(x,y,enLair)){e.x=x;e.y=y;e.vx3=x;e.vy3=y;return 'mur';}}
  e.x=ox;e.y=oy;return 'mur';
}
/* pousser hors des obstacles et des murs (les golems) ; le Pisteur, lui, reste sur le vert */
function gradChamp(f,x,y){const h=0.12;let gx=f(x+h,y)-f(x-h,y),gy=f(x,y+h)-f(x,y-h),n=hyp(gx,gy);
  if(n<1e-6){let b=-1,bx=0,by=0;for(let k=0;k<12;k++){const a=k/12*TAU,v=f(x+Math.cos(a)*0.3,y+Math.sin(a)*0.3);if(v>b){b=v;bx=Math.cos(a);by=Math.sin(a);}}return [bx,by];}
  return [gx/n,gy/n];}
/* (5 décembre, Romain : « sur la caisse de gauche, le chien ne peut pas faire le tour de la caisse ») Le Pisteur se glisse entre le coin
   de la caisse de gauche et le coin de la jardinière (un demi-pas de large) ; le rôdeur, lui, était repoussé : il devait refaire tout le
   tour par l'autre côté, et le Pisteur tournait autour de la caisse sans risque. Dans ces passages serrés, les petits golems (le rôdeur,
   le javelot…) se font plus minces : [x0, x1, y0, y1, leur rayon là]. */
const SERRES=[];   /* (le temple : pas de passage serré connu) */
function serre(x,y){for(const z of SERRES)if(x>z[0]&&x<z[1]&&y>z[2]&&y<z[3])return z[4];return 0;}
function pousserHors(e,r,seulHauts){
  if(e===P)return versValide(e,!!seulHauts);
  if(r<=0.42){const z=serre(e.x,e.y);if(z)r=Math.min(r,z);}
  let heurt=null;
  for(let k=0;k<3;k++){
    const d=dObs(e.x,e.y),id=idObs(e.x,e.y);if(!id||d>=r)break;
    const o=OBS.find(q=>q.champ&&q.i===id-1);if(!o||(seulHauts&&!o.haut))break;
    const [gx,gy]=gradChamp(dObs,e.x,e.y);e.x+=gx*(r-d+0.02);e.y+=gy*(r-d+0.02);heurt=o;
  }
  for(const o of OBS){
    if(o.champ||(seulHauts&&!o.haut))continue;
    if(o.c){const dx=e.x-o.x,dy=e.y-o.y,d=hyp(dx,dy),m=o.r+r;if(d<m){heurt=o;if(d<1e-4){e.x+=m;continue;}e.x=o.x+dx/d*m;e.y=o.y+dy/d*m;}}
    else{
      const qx=clamp(e.x,o.x-o.w/2,o.x+o.w/2),qy=clamp(e.y,o.y-o.d/2,o.y+o.d/2),dx=e.x-qx,dy=e.y-qy,d=hyp(dx,dy);
      if(d<r){heurt=o;
        if(d>1e-4){e.x=qx+dx/d*r;e.y=qy+dy/d*r;}
        else{const l=e.x-(o.x-o.w/2),ri=(o.x+o.w/2)-e.x,t=e.y-(o.y-o.d/2),b=(o.y+o.d/2)-e.y,mn=Math.min(l,ri,t,b);
          if(mn===l)e.x=o.x-o.w/2-r;else if(mn===ri)e.x=o.x+o.w/2+r;else if(mn===t)e.y=o.y-o.d/2-r;else e.y=o.y+o.d/2+r;}
      }
    }
  }
  for(let k=0;k<3;k++){const d=dMur(e.x,e.y);if(d>=r)break;const [gx,gy]=gradChamp(dMur,e.x,e.y);e.x+=gx*(r-d+0.02);e.y+=gy*(r-d+0.02);heurt=heurt||'mur';}
  return heurt;
}
function obsEn(x,y,m,seulHauts){   /* (les trous du vert : une seule lecture du champ ; puis ce qui a été posé, comme la dalle plantée) */
  const k=kCase(x,y);if(k>=0&&CH_ID[k]&&CH_OBS[k]/100<m+0.05){const id=CH_ID[k]-1;for(const o of OBS)if(o.champ&&o.i===id&&(!seulHauts||o.haut))return o;}
  for(const o of OBS){if(o.champ||(seulHauts&&!o.haut))continue;if(dansObs(x,y,o,m))return o;}return null;}
/* le regard : arrêté par les obstacles et par les murs (les comptoirs, les blocs, les cages… qui avancent dans la salle) */
function bloqueVue(x,y,m,seulHauts){if(dMur(x,y)<=0.02)return true;for(const o of OBS){if(o.fond||(seulHauts&&!o.haut))continue;if(dansObs(x,y,o,m))return true;}return false;}
function vue(ax,ay,bx,by,seulHauts){
  const d=hyp(bx-ax,by-ay),n=Math.ceil(d/0.2);
  for(let k=1;k<n;k++){const t=k/n,x=lerp(ax,bx,t),y=lerp(ay,by,t);if(bloqueVue(x,y,0.04,seulHauts))return false;}
  return true;
}
function rayon(x,y,a,max,m,seulHauts){const c=Math.cos(a),s=Math.sin(a);for(let L=0.3;L<max;L+=0.15){const qx=x+c*L,qy=y+s*L;if(horsSalle(qx,qy,m))return L;for(const o of OBS){if(o.fond||(seulHauts&&!o.haut))continue;if(dansObs(qx,qy,o,m))return L;}}return max;}
function dansNuage(x,y){for(const n of nuages)if(hyp(x-n.x,y-n.y)<n.r)return true;return false;}

/* ===== grille3d ===== */
/* ---- la grille pour trouver son chemin (les golems) : les cases loin des murs et des obstacles (plan vert de Romain) ---- */
/* (4 décembre : des cases plus fines, 0,35 pas au lieu de 0,5 : les passages étroits du plan vert de Romain restent ouverts) */
const CEL=0.25,GW=Math.round(RW/CEL),GH=Math.round(RD/CEL);   // (le 4 décembre au soir : 0,25 — entre le pilier et la caisse du bas, le rôdeur ne trouvait pas le passage)
/* (4 décembre) une grille par carrure : un golem large (le colosse, le bélier…) ne cherche plus à passer là où il ne tient pas ;
   avant, tous prenaient celle du rôdeur (0,42 pas des murs) et les gros restaient coincés en poussant contre les objets */
const MARGES=[0.42,0.52,0.58,0.65,1.08],GRILLES=MARGES.map(()=>new Uint8Array(GW*GH));
let bloque=GRILLES[0];
const dur=new Uint8Array(GW*GH);   /* (dur : la case est DANS un mur ou un obstacle, pas seulement trop près) */
function classeDe(g){const r=g.r||0.4;return r<=0.42?0:r<=0.5?1:r<=0.56?2:r<=0.63?3:4;}
function grilleDe(g){bloque=GRILLES[classeDe(g)];}
const DIRS=[[1,0,1],[-1,0,1],[0,1,1],[0,-1,1],[1,1,1.414],[1,-1,1.414],[-1,1,1.414],[-1,-1,1.414]];
let cachettes=[],RONDES=[];
/* (4 décembre au soir) une case est libre si un de ses points l'est (le milieu d'abord, puis huit autres) ; le golem vise ce point-là.
   Un passage en biais entre deux objets (le muret et la caisse du bas : 0,5 pas de marge au mieux) passait entre les milieux des cases. */
const SOUS=[[0,0],[-0.3,-0.3],[0.3,-0.3],[-0.3,0.3],[0.3,0.3],[0,-0.4],[0,0.4],[-0.4,0],[0.4,0]];
const PTX=MARGES.map(()=>new Float32Array(GW*GH)),PTY=MARGES.map(()=>new Float32Array(GW*GH)),CLASSE_DE=new Map(GRILLES.map((G_,c)=>[G_,c]));
function ptCel(n){const c=CLASSE_DE.get(bloque);return c==null?[((n%GW)+0.5)*CEL,(((n/GW)|0)+0.5)*CEL]:[PTX[c][n],PTY[c][n]];}
function majGrille(){
  for(let j=0;j<GH;j++)for(let i=0;i<GW;i++){
    const x=(i+0.5)*CEL,y=(j+0.5)*CEL,n=j*GW+i;
    dur[n]=horsSalle(x,y,0.06)||obsEn(x,y,0.06,false)?1:0;
    let k0=0;
    MARGES.forEach((m,c)=>{
      let libre=false;
      if(!dur[n])for(let k=k0;k<SOUS.length;k++){const xx=x+SOUS[k][0]*CEL,yy=y+SOUS[k][1]*CEL,mm=c===0?(serre(xx,yy)||m):m;   /* (les passages serrés : src/monde3d.js) */
        if(!horsSalle(xx,yy,mm)&&!obsEn(xx,yy,mm,false)){libre=true;PTX[c][n]=xx;PTY[c][n]=yy;k0=k;break;}}
      if(!libre)k0=SOUS.length;   /* (plus large : pas libre non plus) */
      GRILLES[c][n]=libre?0:1;
    });
  }
  bloque=GRILLES[0];
  /* les cachettes : les coins libres collés aux obstacles */
  cachettes=[];
  for(const o of OBS){
    if(o.fond)continue;
    const pts=o.c?[[o.r+0.75,0],[-o.r-0.75,0],[0,o.r+0.75],[0,-o.r-0.75]]:[[o.w/2+0.75,0],[-o.w/2-0.75,0],[0,o.d/2+0.75],[0,-o.d/2-0.75]];
    for(const [dx,dy] of pts){const x=o.x+dx,y=o.y+dy;if(!horsSalle(x,y,0.5)&&!bloque[cel(x,y)])cachettes.push({x,y,o});}
  }
  RONDES=MO.rondes.filter(q=>!bloque[cel(q[0],q[1])]).map(q=>({x:q[0],y:q[1]}));
}

/* ---- (4 décembre, Romain : « quand je contournais une caisse, ils arrivaient pas à me suivre ») ----
   En chasse, un golem allait tout droit vers le Pisteur (comme dans la salle 2D, faite de blocs simples) et glissait contre ce qui le
   gênait. Dans la salle peinte, il restait collé derrière une caisse. Maintenant : tout droit si la voie est libre, sinon il suit le
   chemin (le même pour tous, refait quand le Pisteur bouge), en coupant au plus court dès qu'il voit plus loin. Ses règles ne changent pas. */
function voieLibre(x0,y0,x1,y1,m){const d=hyp(x1-x0,y1-y0),n=Math.max(1,Math.ceil(d/0.2));for(let k=1;k<=n;k++){const u=k/n,x=x0+(x1-x0)*u,y=y0+(y1-y0)*u,mm=m<=0.34?Math.min(m,serre(x,y)||m):m;if(horsSalle(x,y,mm)||obsEn(x,y,mm,false))return false;}return true;}
const chPs=MARGES.map(()=>({D:null,x:-99,y:-99,t:-9}));
function suivreP(g,v,dt){grilleDe(g);try{suivreP0(g,v,dt);}finally{bloque=GRILLES[0];}}
function suivreP0(g,v,dt){
  const m=Math.min(g.r,1.0)*0.8;
  if(window.__toutDroit){allerVers(g,P.x,P.y,v,dt);return;}   /* (pour les essais : comme avant le 4 décembre) */
  if(voieLibre(g.x,g.y,P.x,P.y,m)){allerVers(g,P.x,P.y,v,dt);return;}
  const C=chPs[classeDe(g)];if(!C.D||hyp(P.x-C.x,P.y-C.y)>0.35||tReel-C.t>0.6){C.D=champ(P.x,P.y);C.x=P.x;C.y=P.y;C.t=tReel;}const chP=C.D;
  let c=cel(g.x,g.y),tx=null,ty=null;
  for(let k=0;k<10;k++){
    const q=pasVers({x:((c%GW)+0.5)*CEL,y:(((c/GW)|0)+0.5)*CEL},chP),n=cel(q[0],q[1]);if(n===c)break;c=n;
    if(k===0||voieLibre(g.x,g.y,q[0],q[1],m)){tx=q[0];ty=q[1];}else break;
  }
  if(tx===null){allerVers(g,P.x,P.y,v,dt);return;}
  allerVers(g,tx,ty,v,dt);
}

/* ===== monde (le chemin) ===== */
function cel(x,y){return clamp(Math.floor(y/CEL),0,GH-1)*GW+clamp(Math.floor(x/CEL),0,GW-1);}
const tas={v:new Float32Array(GW*GH*8),n:new Int32Array(GW*GH*8),k:0};
function tasPush(c,n){let i=tas.k++;tas.v[i]=c;tas.n[i]=n;while(i>0){const p=(i-1)>>1;if(tas.v[p]<=tas.v[i])break;const tv=tas.v[p],tn=tas.n[p];tas.v[p]=tas.v[i];tas.n[p]=tas.n[i];tas.v[i]=tv;tas.n[i]=tn;i=p;}}
function tasPop(){const rv=tas.v[0],rn=tas.n[0];tas.k--;if(tas.k>0){tas.v[0]=tas.v[tas.k];tas.n[0]=tas.n[tas.k];let i=0;for(;;){const l=2*i+1,r=l+1;let m=i;if(l<tas.k&&tas.v[l]<tas.v[m])m=l;if(r<tas.k&&tas.v[r]<tas.v[m])m=r;if(m===i)break;const tv=tas.v[m],tn=tas.n[m];tas.v[m]=tas.v[i];tas.n[m]=tas.n[i];tas.v[i]=tv;tas.n[i]=tn;i=m;}}return [rv,rn];}
function champ(tx,ty,penal){
  const D=new Float32Array(GW*GH).fill(1e9);let s=cel(tx,ty);
  if(bloque[s]){const vu=new Uint8Array(GW*GH),fi=[s];vu[s]=1;let tr=-1;for(let q=0;q<fi.length&&tr<0&&q<4000;q++){const n=fi[q],i=n%GW,j=(n/GW)|0;for(const [di,dj] of DIRS){const ni=i+di,nj=j+dj;if(ni<0||nj<0||ni>=GW||nj>=GH)continue;const m=nj*GW+ni;if(vu[m]||dur[m])continue;vu[m]=1;if(!bloque[m]){tr=m;break;}fi.push(m);}}if(tr>=0)s=tr;}
  if(bloque[s]){let bd=1e9,bs=s;for(let j=0;j<GH;j++)for(let i=0;i<GW;i++){const n=j*GW+i;if(bloque[n])continue;const d=hyp((i+0.5)*CEL-tx,(j+0.5)*CEL-ty);if(d<bd){bd=d;bs=n;}}s=bs;}
  D[s]=0;tas.k=0;tasPush(0,s);
  while(tas.k>0){
    const [c,n]=tasPop();if(c>D[n])continue;const i=n%GW,j=(n/GW)|0;
    for(const [di,dj,w] of DIRS){
      const ni=i+di,nj=j+dj;if(ni<0||nj<0||ni>=GW||nj>=GH)continue;const m=nj*GW+ni;if(bloque[m])continue;
      if(di&&dj&&(bloque[j*GW+ni]||bloque[nj*GW+i]))continue;
      const nc=c+w+(penal?penal(m):0);if(nc<D[m]){D[m]=nc;tasPush(nc,m);}
    }
  }
  return D;
}
function pasVers(g,D,fuir){
  const c=cel(g.x,g.y),i=c%GW,j=(c/GW)|0;let best=c,bd=fuir?(D[c]>=1e8?-1:D[c]):D[c];
  for(const [di,dj] of DIRS){
    const ni=i+di,nj=j+dj;if(ni<0||nj<0||ni>=GW||nj>=GH)continue;const n=nj*GW+ni;if(bloque[n]||D[n]>=1e8)continue;
    if(di&&dj&&(bloque[j*GW+ni]||bloque[nj*GW+i]))continue;
    if(fuir?D[n]>bd:D[n]<bd){bd=D[n];best=n;}
  }
  if(best===c&&bloque[c]&&!fuir){
    /* il s'est retrouvé collé contre un obstacle, là où aucun chemin ne passe : il rejoint la case libre la plus proche */
    let br=1e9;
    for(let dj=-4;dj<=4;dj++)for(let di=-4;di<=4;di++){
      const ni=i+di,nj=j+dj;if(ni<0||nj<0||ni>=GW||nj>=GH)continue;const n=nj*GW+ni;if(bloque[n]||D[n]>=1e8)continue;
      const r=di*di+dj*dj;if(r<br){br=r;best=n;}
    }
  }
  return ptCel(best);
}
function allerVers(g,tx,ty,v,dt){const dx=tx-g.x,dy=ty-g.y,d=hyp(dx,dy);if(d<1e-3)return 0;const s=Math.min(v*dt,d);g.x+=dx/d*s;g.y+=dy/d*s;g.marche=(g.marche||0)+s;g.dirM=Math.atan2(dy,dx);return s;}

/* ===== pisteur ===== */
/* ======================= les réglages : tous les chiffres du combat (Bible §17.12 à §17.16) =======================
   (R) = fixé par Romain le 25 novembre ; (C) = point de départ de Claude, à régler à l'essai. Les durées sont en secondes,
   les distances en pas, les vitesses en pas par seconde. */
const REG={
  vie:100,                                        /* (R) une barre de 100 pour TOUT le combat : elle ne remonte plus entre les vagues ; à terre, on recommence tout */
  bandage:{nb:99,soin:20,dur:3},                   /* (R) cinq bandages pour tout le combat ; 20 points chacun ; trois secondes sans bouger, dans l'ombre ; coupé = perdu */
  vit:3.6,vitOmbre:2.8,                           /* (C) */
  dague:{dmg:[10,10,20],dur:[0.6,0.6,0.8],frappe:0.08,portee:1.5,oubli:2},   /* (R) 10, 10, 20 en 2 s ; (C) retour au rang 1 après 2 s */
  saut:{L:3,dur:0.32,cd:3},                       /* (C) 3 pas ; recharge 3 s */
  ombre:{cd:3,portee:3,cone:0.7,hesite:0.5},      /* (R) on y reste tant qu'on veut ; elle revient après 3 s D'AFFILÉE sans être vu : le compte repart de zéro dès qu'un golem
                                                     revoit le Pisteur (25 novembre, 22 h) ; (C) éventail de 3 pas, une demi-seconde d'hésitation */
  vue:{portee:10,voir:0.35,marge:30},             /* (R) à découvert, le regard porte loin devant le golem, jamais dans son dos, jamais plus loin que l'écran du joueur ;
                                                     (C) 10 pas, 0,35 s pour remarquer, le golem doit être à 30 points du bord de l'écran */
  embuscade:{dmg:30,portee:3.3,dur:0.42,frappe:0.16},   /* (R) 30 : la tête de mort à 30 de vie ou moins */
  assomme:{sonne:2,dur:0.42,frappe:0.16},         /* (R) 0 dégât, 2 s, pareil pour tous */
  sautOmbre:{portee:6,cd:5},                      /* (C) */
  saigne:{dmg:2,fois:4},                          /* (R) 2 par seconde pendant 4 s */
  cri:6,                                          /* (C) jusqu'où porte le cri d'un golem blessé */
  regard:3.14,                                    /* (R) un quart de tour en une demi-seconde */
  /* LES COLÈRES (25 novembre au soir). Un groupe frappé par le Pisteur, et qui le sait, se met en colère jusqu'à sa mort : chaque
     sorte de golem a la sienne. « lien » : s'ils voient le Pisteur moins de 4 s après qu'un des leurs a été frappé, ils ont compris. */
  colere:{lien:4},                                /* (C) */
  ruee:2.5,                                       /* (R) un golem blessé sans être tué : tout son groupe se rue sur le Pisteur (les autres groupes ne bougent pas) ; (C) pendant 2,5 s */
  chien:{morsure:10,/* (R, 5 décembre, après avoir joué contre le nouveau rôdeur : « s'il nous attrape, ça doit faire très mal… au lieu de 3, tu mets 10 ») */ramasse:0.5,cdMorsure:1.6,plaqT:1.1,plaqFige:0.4,plaqDur:1.5,plaqL:4.2,cdPlaq:8,entrePlaq:3.5,
    flair:3.6,nez:1.2},                           /* (R) en colère, la meute flaire la piste, même dans l'ombre ; (R, 25 novembre, 22 h) sur la piste elle va aussi vite que la course
                                                     du Pisteur à découvert (3,6) : on ne la sème plus en marchant, il faut sauter un mur ; (C) elle le trouve à 1,2 pas */
  javelot:{lancer:40,sonne:0.5,armeT:1.0,figeT:0.5,v:12,cdLancer:5,recul:3,cdRecul:6,pique:5},
  dalle:{porteeCharge:6.5,vCharge:11,lent:0.5,cdCharge:7,leveT:1.2,rayon:2.2,dmg:10,sonne:2,cdLeve:5,patte:5},
                                                  /* (R) en colère, le garde se colle au dos de son javelot blessé : il faut d'abord l'assommer */
  faucheur:{faux:8,fauche:30,faucheT:1.0,figeT:0.5,rayon:3,cdFauche:4,cdVolte:5,recup:0.9,
    fenetre:5,vFantome:1.5},                      /* (R) frappé sans être fini, il devient un fantôme qu'on voit mais qu'on ne peut pas toucher ; dès qu'on se montre il surgit et fauche, puis reste 5 s visible */
  mortier:{obus:30,obusT:1.5,rayon:1.15,cd:2.8,
    aveugle:0.9,aveugleR:[2.4,7]},                /* (R, 25 novembre, 22 h) dès qu'il VOIT le Pisteur de ses yeux, il se déchaîne, et il ne s'arrête plus jamais : il vise quand lui
                                                     ou son groupe voit le Pisteur, sinon il bombarde à l'aveugle tout autour de lui. Il n'est plus lié à la colère de son groupe.
                                                     Ses obus blessent tout le monde, mais les golems sortent toujours du rouge, sauf celui qui est assommé ou endormi.
                                                     (C) un obus visé toutes les 3,3 s, un obus à l'aveugle toutes les 1,4 s, de 2,4 à 7 pas */
  repare:{soin:30,T:3,portee:0.9},                /* (R) le réparateur : fragile, aucun dégât, il répare lentement les blessés de son groupe ; (C) 30 points toutes les 3 s, penché sur le blessé */
  /* LES TROIS CARTES DORÉES (25 novembre, 22 h) : une seule fois chacune pour tout le combat, dans l'ombre seulement. Ce sont des clés pour
     les nœuds trop serrés, pas des sorties de secours. */
  cartes:{fleche:{portee:14},          /* (R) la flèche qui endort : n'importe quel golem sauf le colosse ; il dort pour de bon, il se réveille si on le frappe */
    sifflet:{portee:16,loin:8,duree:16},              /* (R) le sifflet : un bruit ailleurs dans la salle, un groupe part voir ; (C) à 8 pas au moins, pendant 16 s */
    cape:{dur:10}},                               /* (R) la cape d'ombre : dix secondes où rien ne sort le Pisteur de l'ombre, ni un regard ni son propre coup */
  belier:{tete:8,teteT:0.38,envoi:4.5,cdTete:1.4,charge:40,gratteT:1.0,figeT:0.4,vCharge:12,L:11,cdCharge:6,
    fou:1.25,cdChargeFou:3.5},                    /* (R) en colère, il devient fou : il court dans toute la salle et charge dès qu'il voit le Pisteur */
  cuirasse:{coup:10,coupT:0.8,
    boule:30,vRoule:5,ramasseT:1.0,chocCD:1.0,penchant:0.2},   /* (R) frappé une fois, il se met en boule et ne s'arrête plus de rouler ; il rebondit, il va plus vite que le Pisteur, 30 points au passage,
                                                     il ne blesse pas les autres golems ; (C) 5 pas par seconde, une seconde pour se ramasser, un rebond sur cinq penche vers le Pisteur quand il est à découvert */
  colosse:{onde:40,ondeT:1.7,figeT:0.6,rayon:5.5, /* (R) insensible au coup qui assomme ; plus de coup de poing : que des attaques de zone, larges, qui s'enchaînent */
    pilon:{r:3,T:1.3,dmg:30},anneau:{r0:2.6,r1:5.8,T:1.5,dmg:30},croix:{l:2,L:6.5,T:1.5,dmg:30},entre:0.6,portee:5.2,
    perimetre:6.5,chaineT:[0.3,0.45]}             /* (R) blessé, on ne peut plus le quitter : sa chaîne ramène le Pisteur au contact, sans dégât, et une zone rouge repart aussitôt */
};

/* ======================= l'état du combat ======================= */
let etatJeu='regles',enPause=false,tourne=false,invincible=false;
let hitstop=0,sec=0,flashR=0,flashB=0,flashV=0,defaiteDans=0,finDans=0;
const P={};
let G=[],javs=[],obus=[],parts=[];
let vague=0,phase='',phaseT=0,file=[],stats={},bandeau=null,tVague=0,nVoient=0,dernierPlaquage=-9,grpVoit={};
let grpColere={},grpFrappe={},piste=[],pisteBase=0,nFlair=0;      /* les groupes en colère ; la piste que laisse le Pisteur */
let sauves=[];                                                    /* au début de chaque vague : la vie, les bandages et les cartes (pour repartir de cette vague-là) */
const CARTES=['fleche','sifflet','cape'];
let demo=null,demoPose=false;                      /* l'extrait d'avant le jeu (voir les écrans) */
/* Grosbec n'apparaît plus (version 9, Romain : « on voit pas le Grosbec ») : ses gestes et ses cris ne font plus rien */
function gbGeste(){}
function gbDire(){}
function resetP(){
  Object.assign(P,{x:17.9,y:21.3,z:0,fa:-Math.PI/2,etat:'libre',t:0,dur:0,hp:REG.vie,max:REG.vie,saigne:[],
    cartes:{fleche:1,sifflet:1,cape:1},capeT:0,cibles:{fleche:null,sifflet:null},tirT:-9,
    bandages:REG.bandage.nb,rang:1,rangT:-9,rangCoup:1,sautCD:0,ombre:false,ombreCD:0,sautOmbreCD:0,tampon:0,lentT:0,
    coupFait:false,cible:null,ax:0,ay:0,bx:0,by:0,vx:0,vy:0,saute:false,slash:null,pas:0,lx:17.9,ly:21.3,court:false,fondu:0,
    aPortee:null,cibleSO:null,touchT:-9});
}

/* (25 novembre, 23 h) Plus de conteur, plus aucun texte d'aide : Romain veut qu'on apprenne en jouant. Ce qui était dit est montré :
   un bouton refusé tremble, et le bouton qui débloque la situation clignote. */

/* ======================= les doigts : ce que le joueur demande ======================= */
const inp={mx:0,my:0};
const clav={h:0,b:0,g:0,d:0};
const joy={id:null,bx:0,by:0,x:0,y:0,mx:0,my:0,vx:0,vy:0};
const robot={mx:0,my:0};
const tenu=[false,false,false,false,false];        /* les boutons 1 à 4 gardés sous le doigt */
let sautDemande=false;
function lireEntrees(){
  let mx=joy.mx+(clav.d-clav.g)+robot.mx,my=joy.my+(clav.b-clav.h)+robot.my;const n=hyp(mx,my);if(n>1){mx/=n;my/=n;}
  inp.mx=mx;inp.my=my;
}
const vivant=g=>g.etat!=='mort'&&g.etat!=='entre';
const GESTES={dague:1,embuscade:1,assomme:1};                      /* un seul geste d'attaque à la fois */
const BLOQUE={plaque:1,sonne:1,vol:1,aterre:1,chaine:1};           /* là, le Pisteur ne peut rien faire */
function pPeutBouger(){return !BLOQUE[P.etat]&&P.lentT<=0;}
/* Un bouton vient d'être touché. Pendant un geste, le jeu garde cet appui en mémoire (un seul, le dernier) et le joue juste après.
   Le saut, lui, passe devant tout. */
function appui(n){
  if(etatJeu!=='jeu'||enPause)return;
  if(n===3){sautDemande=true;return;}
  if(BLOQUE[P.etat]||P.etat==='bandage')return;      /* pendant un bandage, seul le saut répond (et le bandage est perdu) */
  if(GESTES[P.etat]||P.etat==='saut'||P.etat==='sautOmbre')P.tampon=n;else lancer(n);
}
function lancer(n){
  if(P.ombre){if(n===1)return debutEmbuscade();if(n===2)return debutAssomme();if(n===4)return debutBandage();}
  else{if(n===1)return debutDague();if(n===4)return entrerOmbre();
    if(n===2){son('refus');refuser(2,4);}}        /* (le bouton 2 ne sert que dans l'ombre : assommer) */
  return false;
}
function finGeste(){
  P.etat='libre';P.t=0;P.z=0;
  if(P.tampon){const n=P.tampon;P.tampon=0;lancer(n);}
  else if(tenu[1]&&!P.ombre)lancer(1);
}

/* ======================= se déplacer ======================= */
function vitesseP(){return (P.ombre?REG.vitOmbre:REG.vit)*(P.lentT>0?0.1:1);}
function deplacer(f,dt){
  const v=vitesseP()*f;P.x+=inp.mx*v*dt;P.y+=inp.my*v*dt;
  pousserHors(P,0.33,false);
  for(const g of G){if(!vivant(g)||g.z>0.2||g.fantome||g.etat==='roule')continue;const dx=P.x-g.x,dy=P.y-g.y,d=hyp(dx,dy),m=g.r+0.3;if(d<m&&d>1e-4){P.x=g.x+dx/d*m;P.y=g.y+dy/d*m;}}
  pousserHors(P,0.33,false);
}
function libererDesMurs(a){
  const ux=Math.cos(a),uy=Math.sin(a);
  let k=0;while(obsEn(P.x,P.y,0.33,false)&&k<30){P.x+=ux*0.1;P.y+=uy*0.1;k++;}
  pousserHors(P,0.33,false);
}

/* ======================= l'ombre ======================= */
function entrerOmbre(){
  if(P.ombre)return false;
  if(nVoient>0){son('refus');refuser(4);for(const g of G)if(g.voit)g.excl=tReel+0.7;return false;}      /* (le « ! » se rallume sur ceux qui le voient) */
  if(P.ombreCD>0){son('refus');refuser(4);return false;}
  P.ombre=true;P.rang=1;P.tampon=0;flashV=0.55;son('ombre');eclatOmbre(P.x,P.y,0.6);stats.ombres++;
  for(const g of G){g.hes=0;g.rem=0;}
  majBoutons();
  return true;
}
function sortirOmbre(pourquoi){
  if(!P.ombre)return;
  if(P.capeT>0&&pourquoi!=='fin')return;             /* la cape d'ombre : dix secondes où rien ne l'en sort, ni un regard, ni un coup, ni sa propre lame */
  P.ombre=false;P.ombreCD=REG.ombre.cd;P.rang=1;
  eclatOmbre(P.x,P.y,0.6);majBoutons();
  if(pourquoi==='vu'){texte(P.x,P.y,2.2,'Repéré !','#ff7a6a');son('alerte');stats.reperages++;}
  else if(pourquoi==='flaire'){texte(P.x,P.y,2.2,'Flairé !','#ffb070');son('alerte');stats.flaires++;}
}

/* ======================= le bouton 1 : la dague (à découvert), l'embuscade (dans l'ombre) ======================= */
/* le golem que la lame peut atteindre : le plus proche, plutôt devant */
function cibleDague0(marge){
  let best=null,bs=1e9;
  for(const g of G){
    if(!vivant(g)||g.fantome)continue;
    const dx=g.x-P.x,dy=g.y-P.y,d=hyp(dx,dy)-g.r;if(d>REG.dague.portee+(marge||0))continue;
    const a=Math.abs(ang(Math.atan2(dy,dx)-P.fa));if(a>2.0)continue;
    const s=d+a*0.7;if(s<bs){bs=s;best=g;}
  }
  return best;
}
function debutDague(){
  if(tReel-P.rangT>REG.dague.oubli)P.rang=1;
  const c=cibleDague(0.7);if(c)P.fa=Math.atan2(c.y-P.y,c.x-P.x);
  P.etat='dague';P.t=0;P.coupFait=false;P.rangCoup=P.rang;P.dur=REG.dague.dur[P.rang-1];P.cible=c;son('swish'+P.rang);
  return true;
}
function frapperDague(){
  const r=P.rangCoup,c=cibleDague(0);let touche=false;
  if(c&&Math.abs(ang(Math.atan2(c.y-P.y,c.x-P.x)-P.fa))<1.25){
    const res=blesserG(c,REG.dague.dmg[r-1],'dague');
    touche=res===true;
    if(touche&&r===3){secousse(4);hitstop=Math.max(hitstop,0.06);}
  }
  P.slash={t:tReel,a:P.fa,tour:false,der:r===3,n:r};
  if(touche){P.rang=r%3+1;P.rangT=tReel;stats.dagues++;}
  else P.rang=1;
  majBoutons();
}
/* dans l'ombre : le golem à portée de main (l'embuscade, le coup qui assomme) */
function cibleProche0(R){
  let best=null,bd=1e9;
  for(const g of G){if(!vivant(g)||g.fantome)continue;const d=hyp(g.x-P.x,g.y-P.y)-g.r;if(d<R&&d<bd&&vue(P.x,P.y,g.x,g.y)){bd=d;best=g;}}
  /* un javelot couvert par son garde : si le garde est à portée lui aussi, c'est lui que la main trouve */
  if(best){const gd=gardeDe(best);if(gd&&hyp(gd.x-P.x,gd.y-P.y)-gd.r<R&&vue(P.x,P.y,gd.x,gd.y))best=gd;}
  return best;
}
function debutSurprise(nom){
  const g=cibleProche(REG.embuscade.portee);
  if(!g){son('refus');refuser(nom==='embuscade'?1:2);return false;}
  const dx=g.x-P.x,dy=g.y-P.y,d=hyp(dx,dy)||1,k=Math.max(0,d-(g.r+0.5));
  Object.assign(P,{etat:nom,t:0,coupFait:false,cible:g,ax:P.x,ay:P.y,bx:P.x+dx/d*k,by:P.y+dy/d*k,dur:REG[nom].dur,fa:Math.atan2(dy,dx)});
  son('ombre');return true;
}
function debutEmbuscade(){return debutSurprise('embuscade');}
function debutAssomme(){return debutSurprise('assomme');}
function frapperEmbuscade(){
  const g=P.cible;sortirOmbre('attaque');
  if(!g||!vivant(g))return;
  const mort=g.hp<=REG.embuscade.dmg,res=blesserG(g,REG.embuscade.dmg,'embuscade');
  secousse(6);hitstop=Math.max(hitstop,0.09);flashV=0.5;son('assassin');stats.embuscades++;eclatOmbre(g.x,g.y,g.T.h*0.5);
  P.slash={t:tReel,a:P.fa,tour:false,der:true,n:3,v:1};
  if(res!==true)return;                              /* parée par le garde */
  if(mort){texte(g.x,g.y,g.T.h+0.5,'Sans un bruit','#c8b6ff');}
  else{texte(g.x,g.y,g.T.h+0.5,'Embuscade !','#c8b6ff');}
}
function frapperAssomme(){
  const g=P.cible;sortirOmbre('attaque');
  if(!g||!vivant(g))return;
  if(g.type==='colosse'){
    /* le plus gros de tous : rien ne l'assomme */
    texte(g.x,g.y,g.T.h+0.5,'Insensible','#cfd8e6');son('ting');stats.insensibles++;P.slash={t:tReel,a:P.fa,tour:false,der:true,n:3,v:1};
    g.su.x=P.x;g.su.y=P.y;g.suT=tReel;g.bruit=false;if(g.mode!=='chasse'){g.mode='chasse';g.reagit=g.T.reac;g.excl=tReel+0.8;}
    return;
  }
  sonner(g,REG.assomme.sonne);g.reveil=true;g.flash=1;
  secousse(4);hitstop=Math.max(hitstop,0.06);son('bong');stats.assommes++;etincelles(g.x,g.y,g.T.h*0.9,'#ffe08a',9);
  texte(g.x,g.y,g.T.h+0.5,'Assommé !','#ffe08a');
}

/* ======================= le bouton 2 : rien à découvert (la case est réservée à une carte), le coup qui assomme dans l'ombre ======================= */

/* ======================= le bouton 3 : le saut, et le saut d'ombre ======================= */
/* où se poser dans le dos d'un golem */
function dos(g){
  for(const da of [0,0.7,-0.7,1.3,-1.3,2.0,-2.0]){
    const a=g.reg+Math.PI+da,x=g.x+Math.cos(a)*(g.r+0.7),y=g.y+Math.sin(a)*(g.r+0.7);
    if(!horsSalle(x,y,0.33)&&!obsEn(x,y,0.3,false))return {x,y};
  }
  return null;
}
function cibleSautOmbre(){
  let best=null,bd=1e9;
  for(const g of G){if(!vivant(g)||g.fantome||g.etat==='roule')continue;const d=hyp(g.x-P.x,g.y-P.y);if(d<REG.sautOmbre.portee&&d>g.r+1.2&&d<bd&&dos(g)){bd=d;best=g;}}
  return best;
}
function demanderSaut(){
  if(etatJeu!=='jeu'||enPause)return;
  if(BLOQUE[P.etat]||P.etat==='saut'||P.etat==='sautOmbre')return;
  if(P.ombre&&P.sautOmbreCD<=0){const g=cibleSautOmbre();if(g){if(P.etat==='bandage')bandagePerdu();sautOmbre(g);return;}}
  if(P.sautCD>0){son('refus');return;}
  /* le saut répond tout de suite : il coupe le coup en cours et annule le geste en attente, qui n'est pas dépensé.
     Il coupe aussi un bandage en cours, et celui-là est perdu. */
  if(P.etat==='bandage')bandagePerdu();
  P.tampon=0;
  const n=hyp(inp.mx,inp.my),a=n>0.2?Math.atan2(inp.my,inp.mx):P.fa,L=REG.saut.L*(P.lentT>0?0.1:1);P.fa=a;
  P.etat='saut';P.t=0;P.dur=REG.saut.dur;P.vx=Math.cos(a)*L/P.dur;P.vy=Math.sin(a)*L/P.dur;P.sautCD=REG.saut.cd;P.saute=false;son('saut');stats.sauts++;
  bSaut.classList.remove('anneau');
}
function sautOmbre(g){
  const s=dos(g);if(!s)return;
  P.tampon=0;
  Object.assign(P,{etat:'sautOmbre',t:0,cible:g,ax:P.x,ay:P.y,bx:s.x,by:s.y,coupFait:false});
  P.sautOmbreCD=REG.sautOmbre.cd;son('ombre');stats.sautsOmbre++;eclatOmbre(P.x,P.y,0.6);
}

/* ======================= le bouton 4 : l'ombre (à découvert), le bandage (dans l'ombre) =======================
   Cinq bandages pour tout le combat. Chacun rend 20 points, au bout de trois secondes sans bouger. Le bandage est pris
   dans le sac dès qu'on commence : un coup reçu avant la fin (ou un saut pour filer), et il est perdu. */
function debutBandage(){
  if(P.bandages<=0){son('refus');refuser(4);return false;}
  if(P.hp>=P.max){son('refus');refuser(4);return false;}
  P.bandages--;P.etat='bandage';P.t=0;P.dur=REG.bandage.dur;stats.bandagesPoses++;son('ramasse');
  return true;
}
function bandagePerdu(){
  P.etat='libre';P.t=0;stats.bandagesPerdus++;texte(P.x,P.y,2.4,'✗','#ff9a8a');son('perdu');
}
function finBandage(){
  const av=P.hp;P.hp=Math.min(P.max,P.hp+REG.bandage.soin);stats.soins+=P.hp-av;
  texte(P.x,P.y,2.2,'+'+(P.hp-av),'#9fe6c0');son('choix');
}

/* ======================= les trois cartes dorées (25 novembre, 22 h) =======================
   Trois petites icônes en haut de l'écran. Chacune ne sert qu'UNE fois dans tout le combat, et seulement dans l'ombre : ce sont des clés
   pour les nœuds trop serrés (Romain : « grâce à la carte, ça va débloquer le truc »), pas des sorties de secours quand on s'est trompé.
   (25 novembre, 23 h) Un simple appui, comme les autres boutons : rien à lire, rien à deviner.
   - la flèche qui endort : le golem qui porte la petite flèche dorée s'endort pour de bon (le colosse : jamais) ; il se réveille dès qu'on le frappe ;
   - le sifflet : le groupe du golem qui porte la petite note dorée part voir un bruit à l'autre bout de la salle ;
   - la cape d'ombre : pendant dix secondes, rien ne sort le Pisteur de l'ombre.
   La marque dorée se pose sur le golem le plus près de là où le Pisteur regarde. Sans cible, ou à découvert, la carte n'est pas dépensée. */
function jouerCarte(nom){
  if(etatJeu!=='jeu'||enPause||P.etat==='aterre'||!P.cartes[nom])return false;
  if(!P.ombre){son('refus');refuserCarte(nom,true);return false;}                /* à découvert : c'est le bouton d'ombre qui clignote */
  if(BLOQUE[P.etat]||GESTES[P.etat]||P.etat==='saut'||P.etat==='sautOmbre'||P.etat==='bandage')return false;
  if(nom==='cape'){
    if(P.capeT>0)return false;
    P.cartes.cape=0;stats.cartes++;P.capeT=REG.cartes.cape.dur;flashV=0.7;son('ombre');son('or');eclatOmbre(P.x,P.y,0.6);
    for(const g of G){g.hes=0;g.rem=0;}
    return true;
  }
  const g=cibleCarte(nom);
  if(!g){son('refus');refuserCarte(nom,false);return false;}
  P.cartes[nom]=0;stats.cartes++;P.fa=Math.atan2(g.y-P.y,g.x-P.x);P.tirT=tReel;P.cibles[nom]=null;
  if(nom==='fleche'){parts.push({k:'trait',x:P.x,y:P.y,z:1.1,x1:g.x,y1:g.y,ox:0,oy:0,vie:.3,max:.3});son('tirVise');endormir(g);}
  else siffler(g);
  return true;
}
/* le golem que la carte accroche : le plus près de là où le Pisteur regarde, parmi ceux qu'il voit */
function cibleCarte(nom){
  const C=REG.cartes[nom];let best=null,bs=1e9;
  for(const g of G){
    if(!vivant(g)||g.fantome||g.dort)continue;
    if(nom==='fleche'&&g.type==='colosse')continue;                       /* le colosse : rien ne l'endort */
    if(nom==='sifflet'&&(grpColere[g.grp]||grpVoit[g.grp]||g.leurre||g.type==='colosse'))continue;      /* un groupe en colère n'écoute plus rien */
    const dx=g.x-P.x,dy=g.y-P.y,d=hyp(dx,dy);if(d>C.portee||!vue(P.x,P.y,g.x,g.y))continue;
    const e=Math.abs(ang(Math.atan2(dy,dx)-P.fa));if(e>1.15)continue;
    const s=e*6+d*0.12;if(s<bs){bs=s;best=g;}
  }
  return best;
}

/* ======================= le Pisteur, image après image ======================= */
function majJoueur(dt){
  P.t+=dt;
  P.sautCD=Math.max(0,P.sautCD-dt);
  /* l'ombre revient après trois secondes D'AFFILÉE sans être vu : dès qu'un golem le revoit, le compte repart de zéro */
  if(nVoient>0&&!P.ombre)P.ombreCD=REG.ombre.cd;else P.ombreCD=Math.max(0,P.ombreCD-dt);
  if(P.capeT>0){P.capeT=Math.max(0,P.capeT-dt);if(P.capeT<=0){son('perdu');eclatOmbre(P.x,P.y,0.6);}}
  /* ce que les cartes dorées toucheraient, là, tout de suite : une petite marque dorée le montre sur le golem */
  P.cibles.fleche=P.ombre&&P.cartes.fleche?cibleCarte('fleche'):null;P.cibles.sifflet=P.ombre&&P.cartes.sifflet?cibleCarte('sifflet'):null;
  P.sautOmbreCD=Math.max(0,P.sautOmbreCD-dt);P.lentT=Math.max(0,P.lentT-dt);
  P.fondu=clamp(P.fondu+(P.ombre?dt:-dt)/0.22,0,1);
  /* le saignement : il dure son temps, que le chien soit vivant ou non */
  if(P.saigne.length&&P.etat!=='aterre'){
    let d=0;
    for(const s of P.saigne){s.t-=dt;if(s.t<=0){s.t+=1;s.n--;d+=REG.saigne.dmg;}}
    P.saigne=P.saigne.filter(s=>s.n>0);
    if(d){P.hp=Math.max(0,P.hp-d);stats.recus+=d;stats.saignement+=d;texte(P.x+rnd(-0.3,0.3),P.y,1.7,'−'+d,'#ff5a4a');if(P.hp<=0)tomber();}
  }
  const n=hyp(inp.mx,inp.my);
  if(n>0.2&&P.etat==='libre')P.fa=Math.atan2(inp.my,inp.mx);
  if(sautDemande){sautDemande=false;demanderSaut();}
  switch(P.etat){
    case 'libre':
      deplacer(1,dt);
      if(P.tampon){const b=P.tampon;P.tampon=0;lancer(b);}
      else if(tenu[1]&&!P.ombre)lancer(1);
      break;
    case 'dague':{
      /* la lame part dès qu'on appuie ; la lenteur est dans le retour du bras */
      deplacer(0.35,dt);
      if(P.t<REG.dague.frappe){const c=P.cible;if(c&&vivant(c)&&hyp(c.x-P.x,c.y-P.y)-c.r>0.9){P.x+=Math.cos(P.fa)*7*dt;P.y+=Math.sin(P.fa)*7*dt;pousserHors(P,0.33,false);}}
      if(!P.coupFait&&P.t>=REG.dague.frappe){P.coupFait=true;frapperDague();}
      if(P.t>=P.dur)finGeste();
      break;}
    case 'embuscade':case 'assomme':{
      const k=clamp(P.t/0.14,0,1);P.x=lerp(P.ax,P.bx,k);P.y=lerp(P.ay,P.by,k);P.z=Math.sin(Math.PI*k)*0.35;
      if(Math.random()<0.8)parts.push({k:'fant',x:P.x,y:P.y,z:P.z,vie:0.2,max:0.2});
      if(!P.coupFait&&P.t>=REG[P.etat].frappe){P.coupFait=true;if(P.etat==='embuscade')frapperEmbuscade();else frapperAssomme();}
      if(P.t>=P.dur)finGeste();
      break;}
    case 'bandage':
      /* trois secondes sans bouger : le pouce gauche ne fait rien, seul le saut répond */
      if(P.t>=P.dur){finBandage();finGeste();}
      break;
    case 'saut':{
      const k=Math.min(1,P.t/P.dur);P.x+=P.vx*dt;P.y+=P.vy*dt;P.z=Math.sin(Math.PI*k)*0.75;
      if(obsEn(P.x,P.y,0.2,false)&&!obsEn(P.x,P.y,0.2,true))P.saute=true;
      pousserHors(P,0.33,true);
      if(Math.random()<0.8)parts.push({k:'fant',x:P.x,y:P.y,z:P.z,vie:0.2,max:0.2});
      if(k>=1){
        libererDesMurs(P.fa);
        if(P.saute){stats.murs++;}
        finGeste();
      }
      break;}
    case 'sautOmbre':
      if(!P.coupFait&&P.t>=0.1){P.coupFait=true;P.x=P.bx;P.y=P.by;const g=P.cible;if(g)P.fa=Math.atan2(g.y-P.y,g.x-P.x);eclatOmbre(P.x,P.y,0.6);}
      if(P.t>=0.24)finGeste();
      break;
    case 'plaque':case 'sonne':if(P.t>=P.dur){P.etat='libre';P.t=0;}break;
    case 'chaine':{
      /* la chaîne du colosse le ramène au contact : aucun dégât, mais on ne quitte plus ce combat */
      const k=Math.min(1,P.t/P.dur);P.x=lerp(P.ax,P.bx,k);P.y=lerp(P.ay,P.by,k);P.z=Math.sin(Math.PI*k)*0.5;
      if(k>=1){P.z=0;libererDesMurs(Math.atan2(P.ay-P.by,P.ax-P.bx));P.etat='libre';P.t=0;poussiere(P.x,P.y,1);}
      break;}
    case 'vol':{
      /* envoyé valser par le bélier : il reprend la main dès qu'il retombe */
      const k=Math.min(1,P.t/P.dur);P.x+=P.vx*dt;P.y+=P.vy*dt;P.z=Math.sin(Math.PI*k)*1.1;pousserHors(P,0.33,true);
      if(k>=1){libererDesMurs(Math.atan2(P.vy,P.vx));P.etat='libre';P.t=0;P.z=0;poussiere(P.x,P.y,1);}
      break;}
  }
  if(P.ombre){P.aPortee=cibleProche(REG.embuscade.portee);P.cibleSO=P.sautOmbreCD<=0&&!P.aPortee?cibleSautOmbre():null;}else{P.aPortee=null;P.cibleSO=null;}
  /* la piste : un caillou tous les demi-pas (c'est elle que flaire une meute en colère) */
  if(P.etat!=='aterre'){
    const l=piste[piste.length-1];
    if(!l||hyp(P.x-l.x,P.y-l.y)>0.5){piste.push({x:P.x,y:P.y});if(piste.length>800){piste.splice(0,200);pisteBase+=200;}}
  }
}

/* ======================= prendre un coup ======================= */
/* la VRAIE vibration de l'appareil quand le Pisteur prend un coup (R, 5 décembre : « j'aimerais la vraie vibration »).
   Android : oui. iPhone : Safari ne sait pas vibrer ; une astuce (un interrupteur caché qu'on bascule : l'iPhone fait un petit « toc »)
   qui ne marche que sur les iPhone récents — pas vérifiée. iPad, ordinateur : rien (pas de moteur). Jamais d'erreur si ça ne marche pas. */
function vibrer(ms){
  try{
    if(typeof navigator==='undefined'||typeof document==='undefined')return;
    if(navigator.vibrate){navigator.vibrate(ms);return;}
    if(!/iPhone/.test(navigator.userAgent||''))return;
    const tot=Array.isArray(ms)?ms.reduce((a,b)=>a+b,0):ms,n=Math.max(1,Math.min(4,Math.round(tot/70)));
    for(let k=0;k<n;k++)setTimeout(()=>{try{
      const l=document.createElement('label');l.setAttribute('aria-hidden','true');l.style.display='none';
      const i=document.createElement('input');i.type='checkbox';i.setAttribute('switch','');l.appendChild(i);
      document.head.appendChild(l);l.click();document.head.removeChild(l);}catch(e){}},k*50);
  }catch(e){}
}
/* opt : {sx,sy d'où vient le coup, sonne, plaque (durées), vol:{a,L}, saigne, nom} */
function blesserP(dmg,opt){
  opt=opt||{};
  if(P.etat==='saut'||P.etat==='sautOmbre'){
    if(tReel-P.touchT>0.4){P.touchT=tReel;stats.esquives++;texte(P.x,P.y,1.9,'Esquivé !','#cfe8ff');}
    return false;
  }
  if(etatJeu!=='jeu'||P.etat==='aterre')return false;
  if(invincible){dmg=0;}
  sortirOmbre('coup');
  if(P.etat==='bandage')bandagePerdu();
  if(dmg){P.hp=Math.max(0,P.hp-dmg);stats.recus+=dmg;stats.par[opt.nom||'?']=(stats.par[opt.nom||'?']||0)+dmg;texte(P.x,P.y,1.9,'−'+dmg,'#ff5566');flashR=Math.min(0.7,0.25+dmg/70);secousse(3+dmg/6);son('aie');vibrer(Math.min(240,50+dmg*9));}
  P.touchT=tReel;stats.coups++;
  if(opt.saigne){P.saigne.push({n:REG.saigne.fois,t:1});}
  if(P.hp<=0){tomber();return true;}
  const coupe=()=>{P.tampon=0;P.z=0;};
  if(opt.vol){coupe();P.etat='vol';P.t=0;P.dur=0.45;P.vx=Math.cos(opt.vol.a)*opt.vol.L/P.dur;P.vy=Math.sin(opt.vol.a)*opt.vol.L/P.dur;}
  else if(opt.plaque){coupe();P.etat='plaque';P.t=0;P.dur=opt.plaque;vibrer(200);}
  else if(opt.sonne){coupe();P.etat='sonne';P.t=0;P.dur=opt.sonne;}
  return true;
}
function tomber0(){
  P.hp=0;P.etat='aterre';P.t=0;P.z=0;P.tampon=0;P.saigne=[];P.capeT=0;defaiteDans=1.3;son('chute');stats.chutes++;vibrer([160,70,260]);
}

/* ===== golems ===== */
/* ======================= les huit golems (Bible §17.15 et §17.16) =======================
   Chacun a trois choses : une façon de bouger, un coup de base (jamais de rouge), un coup spécial (annoncé en rouge).
   reac : le temps qu'il met à réagir (plus il est gros, plus c'est long) ; tour : sa vitesse pour se tourner. */
const GT={
  chien:{nom:'rôdeur',hp:30,r:0.38,vit:3.3,tour:8,h:0.8,cone:1.0,reac:0.1,m:'trotteur',sc:0.55,pas:0.9},
  javelot:{nom:'javelot',hp:50,r:0.4,vit:3.2,tour:7,h:1.15,cone:0.9,reac:0.05,m:'danseur',sc:0.6,pas:1.0},
  dalle:{nom:'porte-dalle',hp:80,r:0.56,vit:2.4,tour:3,h:1.2,cone:0.9,reac:0.65,m:'bouclier',sc:0.6,pas:1.0},
  faucheur:{nom:'faucheur',hp:80,r:0.5,vit:2.6,tour:3.5,h:1.4,cone:0.9,reac:0.65,m:'soldat',sc:0.6,pas:1.1},
  mortier:{nom:'mortier',hp:30,r:0.5,vit:1.4,tour:2.5,h:1.15,cone:0.9,reac:0.4,m:'lanceur',sc:0.58,pas:1.0},
  belier:{nom:'bélier',hp:80,r:0.62,vit:2.6,tour:2.1,h:1.1,cone:0.9,reac:0.05,m:'fonceur',sc:0.62,pas:1.1,raide:1},
  cuirasse:{nom:'cuirassé',hp:90,r:0.5,vit:1.7,tour:2.5,h:1.45,cone:0.9,reac:0.7,m:'cuirasse',sc:0.58,pas:1.1,armure:1},
  colosse:{nom:'colosse',hp:250,r:1.05,vit:1.5,tour:1.6,h:2.6,cone:1.0,reac:1.1,m:'gros',sc:0.86,pas:1.734},
  /* le neuvième (25 novembre, 22 h) : le réparateur. Fragile (une embuscade le tue), aucun dégât : il répare les blessés de son groupe. */
  repare:{nom:'réparateur',hp:30,r:0.42,vit:2.7,tour:5,h:1.15,cone:0.9,reac:0.4,m:'reparateur',sc:0.6,pas:0.95}
};
function nouveauGolem(type,x,y,tx,ty,spec){
  const TT=GT[type];spec=spec||{};
  return {type,T:TT,x,y,z:0,r:TT.r,hp:TT.hp,max:TT.hp,vit:TT.vit,etat:'entre',t:0,fa:Math.PI/2,reg:Math.PI/2,regC:Math.PI/2,tx,ty,
    mode:'ronde',su:{x,y},suT:-99,bruit:false,voit:false,rem:0,hes:0,reagit:0,sonne:0,reveil:false,lentT:0,
    cd:rnd(0.1,0.4),cdS:rnd(1.2,2.6),cdM:rnd(0.3,1.2),zone:null,flash:0,marche:0,dirM:Math.PI/2,bouge:false,tFrappe:-9,excl:0,inter:0,id:Math.random(),
    grp:spec.grp||0,route:spec.route||null,ri:spec.ri||0,poste:spec.poste?{x:spec.poste[0],y:spec.poste[1]}:null,posteA:spec.a==null?Math.PI/2:spec.a,
    aDalle:type==='dalle',pauseT:-9,pauseD:2,ch:null,chT:-9,chX:0,chY:0,fouilleT:0,fouilleA:0,recup:0.3,va:0,vL:0,lim:null,
    sx:0,sy:0,ex:0,ey:0,tirX:null,tirY:0,aTouche:false,touches:null,parcouru:0,balai:null,vx:x,vy:y,jamaisVu:true,yaw:0,vuMaint:true,
    colere:false,pi:0,piT:0,colle:null,furie:false,fenetre:0,fantome:false,boule:false,aRoule:false,tChoc:-9,enrage:false,zk:'',sac:null,but:null,butT:0,aveugle:false,accroche:false,
    rue:-9,dechaine:false,dort:false,leurre:null,soin:null,soinT:0,penche:false};
}

/* ======================= voir et entendre : un golem sait ce qu'il a vu lui-même, et ce qu'a vu son groupe =======================
   Le regard d'un golem, c'est l'éventail dessiné au sol devant lui : c'est le dessin qui fait foi. Un mur l'arrête toujours.
   À découvert, il porte loin (10 pas), mais jamais dans le dos du golem, et jamais plus loin que l'écran du joueur : un golem
   que le joueur n'a pas sous les yeux ne voit pas le Pisteur (Romain : « sinon c'est pas juste »).
   Dans l'ombre, l'éventail reste court (3 pas), avec une demi-seconde d'hésitation. */
/* ce que le joueur a sous les yeux, là où l'image se pose quand le Pisteur est immobile : la marge autour d'un point, en points d'écran */
function voitBrut(g){
  if(!vivant(g)||g.sonne>0||g.dort||P.etat==='aterre')return false;
  if(P.ombre&&P.capeT>0)return false;                          /* la cape d'ombre : dix secondes où aucun regard ne le trouve */
  if(g.penche)return false;                                    /* le réparateur penché sur un blessé ne regarde rien d'autre */
  if(g.etat==='roule'||g.etat==='ramasse')return false;       /* en boule, le cuirassé ne voit plus rien */
  if(g.enrage)return true;                                     /* le colosse blessé ne lâche plus le Pisteur */
  const dx=P.x-g.x,dy=P.y-g.y,d=hyp(dx,dy);
  if(P.ombre){
    if(d>REG.ombre.portee)return false;
    if(Math.abs(ang(Math.atan2(dy,dx)-g.reg))>REG.ombre.cone)return false;
  }else if(d>g.r+0.55){                                        /* (s'il lui rentre dedans, le golem le sent, même de dos) */
    if(d>REG.vue.portee)return false;
    if(Math.abs(ang(Math.atan2(dy,dx)-g.reg))>g.T.cone)return false;
    if(margeEcran(g.x,g.y)<REG.vue.marge)return false;
  }
  return vue(g.x,g.y,P.x,P.y);
}
/* un golem voit-il cet endroit (un copain qui tombe, par exemple) ? Le même regard qu'à découvert. */
function voitPoint(o,x,y){
  const dx=x-o.x,dy=y-o.y,d=hyp(dx,dy);
  return d<=REG.vue.portee&&Math.abs(ang(Math.atan2(dy,dx)-o.reg))<=o.T.cone&&vue(o.x,o.y,x,y);
}
/* jusqu'où porte un regard dans une direction : le premier mur ou le premier obstacle sur la ligne (calcul exact et rapide,
   pour dessiner les longs éventails sans peser sur la vitesse) */
let dernierVuT=-9;
function majPerception(dt){
  let n=0;const gv={};
  for(const g of G){
    const av=g.voit;
    if(!vivant(g)||g.dort){g.voit=false;g.rem=0;g.hes=0;continue;}
    const brut=voitBrut(g);
    if(P.ombre){
      /* entré dans l'éventail, le Pisteur n'est pas repéré tout de suite : une demi-seconde d'hésitation, le temps de reculer */
      g.voit=false;g.rem=0;
      if(brut){g.hes+=dt/REG.ombre.hesite;if(g.hes>=1){g.hes=0;sortirOmbre('vu');g.rem=1;g.voit=true;}}
      else g.hes=Math.max(0,g.hes-dt*2.5);
    }else{
      g.hes=0;
      if(brut){g.rem=Math.min(1,g.rem+dt/(g.mode==='chasse'?0.1:REG.vue.voir));g.voit=g.rem>=1;}
      else{g.rem=Math.max(0,g.rem-dt*3);g.voit=false;}
    }
    if(g.voit){
      /* il vient de le voir : le son qui le dit — quand plus personne ne le voyait depuis une bonne seconde, ou quand ce golem-là n'était pas déjà à ses trousses
         (pas à chaque fois qu'un bélier le perd des yeux une demi-seconde : le signal ne voudrait plus rien dire) */
      if(!av&&(tReel-dernierVuT>1.2||g.mode!=='chasse'))son('repere',g);
      n++;gv[g.grp]=1;g.su.x=P.x;g.su.y=P.y;g.suT=tReel;g.bruit=false;g.leurre=null;
      if(g.type==='mortier'&&!g.dechaine)dechainer(g);          /* le mortier qui VOIT le Pisteur ne s'arrêtera plus de tirer */
      /* ils viennent de voir tomber ou crier un des leurs, et voilà le Pisteur : ils ont compris */
      if(grpFrappe[g.grp]!=null&&tReel-grpFrappe[g.grp]<REG.colere.lien)facher(g.grp);
      if(g.mode!=='chasse'){
        g.mode='chasse';g.reagit=g.T.reac;g.excl=tReel+0.8;g.ch=null;
        stats.alerte1=1;
      }
    }
  }
  /* un groupe est soudé : ce que l'un voit, les autres du groupe le savent aussitôt et rappliquent. Les autres groupes ne savent rien. */
  for(const g of G){
    if(!gv[g.grp]||g.voit||!vivant(g)||g.sonne>0||g.dort)continue;
    g.su.x=P.x;g.su.y=P.y;g.suT=tReel;g.bruit=false;g.leurre=null;
    if(g.mode!=='chasse'){
      g.mode='chasse';g.reagit=g.T.reac;g.excl=tReel+0.8;g.ch=null;
    }
  }
  /* la meute en colère : tant qu'elle voit le Pisteur, sa piste repart de là ; et si elle le rattrape dans l'ombre, elle le trouve au flair */
  const finP=pisteBase+piste.length-1;nFlair=0;
  for(const g of G){
    if(gv[g.grp]){g.pi=finP;g.piT=tReel;}
    if(g.type!=='chien'||!g.colere||!vivant(g)||g.sonne>0||g.dort)continue;
    nFlair++;
    if(P.ombre&&P.capeT<=0&&P.etat!=='embuscade'&&P.etat!=='assomme'&&P.etat!=='sautOmbre'&&hyp(P.x-g.x,P.y-g.y)<g.r+REG.chien.nez&&vue(g.x,g.y,P.x,P.y)){
      sortirOmbre('flaire');g.rem=1;g.voit=true;g.su.x=P.x;g.su.y=P.y;g.suT=tReel;g.bruit=false;g.reagit=Math.max(g.reagit,0.3);g.excl=tReel+0.8;
    }
  }
  grpVoit=gv;
  if(nVoient>0&&n===0&&phase==='vague'&&P.etat!=='aterre'){
    stats.semes++;
  }
  nVoient=n;if(n>0)dernierVuT=tReel;
  if(phase==='vague'){if(P.ombre)stats.tOmbre+=dt;else if(n>0)stats.tVu+=dt;}
}
/* un bruit : le golem sait d'où il vient, pas où est le Pisteur ; il va voir */
function avertir(o,x,y,seul){
  if(!seul)for(const m of G)if(m!==o&&m.grp===o.grp)avertir(m,x,y,true);       /* et tout son groupe avec lui */
  if(!vivant(o)||o.sonne>0||o.voit||o.dort)return;
  if(o.mode==='chasse'&&!o.bruit&&tReel-o.suT<2)return;       /* il sait déjà mieux que ça */
  if(o.leurre&&tReel<o.leurre.t)return;                       /* il est parti voir d'où venait le coup de sifflet */
  o.su.x=x;o.su.y=y;o.suT=tReel;o.bruit=true;o.ch=null;
  if(o.mode!=='chasse'){o.mode='chasse';o.reagit=o.T.reac+0.15;o.inter=tReel+1.5;}
}
/* un golem touché qui n'est pas mort crie : ceux d'à côté sont avertis (et leur groupe), et tout son groupe à lui, même loin */
function crier(g){
  son('cri',g);
  for(const o of G){if(o===g||!vivant(o))continue;if(o.grp===g.grp||hyp(o.x-g.x,o.y-g.y)<REG.cri*(o.type==='mortier'?2:1))avertir(o,g.x,g.y);}
  parts.push({k:'cri',x:g.x,y:g.y,z:g.T.h*0.6,ox:0,oy:0,vie:.5,max:.5,s:1});
}
function sonner(g,d){
  if(!vivant(g))return;
  g.sonne=Math.max(g.sonne,d);g.zone=null;g.z=0;g.etat='normal';g.t=0;g.voit=false;g.rem=0;g.hes=0;g.lim=null;g.dort=false;g.penche=false;g.soinT=0;
}
function reveiller(g){
  g.sonne=0;
  if(!g.reveil)return;
  /* il se réveille : il sait qu'on l'a frappé, et il appelle */
  g.reveil=false;
  const pres=!P.ombre&&hyp(P.x-g.x,P.y-g.y)<4&&vue(g.x,g.y,P.x,P.y);
  g.su.x=pres?P.x:g.x;g.su.y=pres?P.y:g.y;g.suT=tReel;g.bruit=!pres;g.mode='chasse';g.reagit=g.T.reac;g.excl=tReel+0.8;
  if(pres){g.fa=Math.atan2(P.y-g.y,P.x-g.x);g.reg=g.fa;g.rem=1;}
  if(g.furie)g.fenetre=tReel+REG.faucheur.fenetre;
  facher(g.grp);crier(g);
}

/* ======================= blesser un golem ======================= */
const DU_PISTEUR={dague:1,embuscade:1};
/* rend true (touché), 'ting' (l'armure du cuirassé), 'pare' (la dalle du garde) ou false (rien : un fantôme) */
function blesserG0(g,dmg,src,opt){
  if(!vivant(g)||g.fantome)return false;
  const moi=!!DU_PISTEUR[src];
  if(g.dort){g.dort=false;texte(g.x,g.y,g.T.h+0.9,'Réveillé !','#ffe08a');}          /* endormi par la flèche : le premier coup le réveille */
  if(moi){
    grpFrappe[g.grp]=tReel;
    /* le javelot couvert par son garde : la dalle pare tout ce qui vient du Pisteur */
    const gd=gardeDe(g);
    if(gd){
      son('ting',g);etincelles(g.x,g.y,g.T.h*0.6,'#e8f4ff',8);texte(g.x,g.y,g.T.h+0.5,'Paré !','#cfd8e6');stats.pares++;gd.flash=1;
      ruer(g);
      return 'pare';
    }
  }
  if(g.T.armure&&src==='dague'){
    /* le cuirassé : la lame fait « ting », sa barre de vie ne bouge pas */
    son('ting',g);etincelles(g.x,g.y,g.T.h*0.6,'#e8f4ff',6);texte(g.x,g.y,g.T.h+0.4,'Ting !','#cfd8e6');stats.tings++;
    colereDe(g);
    if(g.sonne<=0){ruer(g);facher(g.grp);}
    return 'ting';
  }
  g.hp-=dmg;g.flash=1;stats.degats+=dmg;
  if(!moi){stats.entreEux+=dmg;texte(g.x,g.y,g.T.h+0.3,'−'+dmg,'#ffb070');}
  else texte(g.x+rnd(-0.2,0.2),g.y,g.T.h+0.3,'−'+dmg,src==='embuscade'?'#d6c4ff':'#fff2c0');
  hitstop=Math.max(hitstop,src==='dague'?0.04:0.02);
  etincelles(g.x,g.y,g.T.h*0.55,src==='embuscade'?'#d6c4ff':moi?'#fff2c0':'#ff9a4a',src==='dague'?8:5);if(src!=='embuscade')son(src==='dague'?'dague'+clamp(P.rangCoup||1,1,3):'frappe',g);   /* (version 11 : un son par coup de dague ; l'embuscade a le sien) */
  if(g.hp<=0){tuer(g,src);return true;}
  if(moi){
    colereDe(g);
    if(g.sonne>0)g.reveil=true;                                 /* sonné, il ne peut pas crier */
    else{
      ruer(g);facher(g.grp);crier(g);
      /* le javelot réagit dans l'instant : un bond en arrière */
      if(g.type==='javelot'&&g.cdM<=0&&(g.etat==='normal'||g.etat==='base'||g.etat==='recup'))reculJavelot(g);
    }
  }
  return true;
}
function tuer(g,src){
  g.etat='mort';g.t=0;g.zone=null;g.z=0;g.lim=null;stats.tues++;if(!DU_PISTEUR[src])stats.tuesEntreEux++;
  son('acheve',g);secousse(g.type==='colosse'?10:4);
  eclatBrise(g.x,g.y,g.T.h*0.55,g.type==='colosse'?2:1);cailloux(g);
  if(g.type==='colosse'){flashB=0.5;}
  /* tué d'un coup, il ne prévient personne : seuls ceux qui avaient la vue sur lui s'activent et viennent chercher.
     Si c'est un des siens qui l'a vu tomber sous la lame du Pisteur, tout son groupe se met en colère. */
  for(const o of G){
    if(o===g||!vivant(o)||o.sonne>0||o.voit||o.dort||o.penche)continue;
    if(voitPoint(o,g.x,g.y)){avertir(o,g.x,g.y);if(DU_PISTEUR[src]&&o.grp===g.grp)facher(g.grp);}
  }
}

/* ======================= le rouge : il prévient, il blesse tout le monde, et les golems essaient d'en sortir ======================= */
function dansZone(z,x,y,m){
  const dx=x-z.x,dy=y-z.y,d=hyp(dx,dy);
  switch(z.k){
    case 'cercle':return d<z.r+m;
    case 'anneau':return d>z.r0-m&&d<z.r1+m;
    case 'croix':{const u=dx*Math.cos(z.a)+dy*Math.sin(z.a),v=-dx*Math.sin(z.a)+dy*Math.cos(z.a);return (Math.abs(v)<z.l/2+m&&Math.abs(u)<z.L+m)||(Math.abs(u)<z.l/2+m&&Math.abs(v)<z.L+m);}
    case 'cone':return d<z.R+m&&(d<0.4||Math.abs(ang(Math.atan2(dy,dx)-z.a))<z.h+m/Math.max(d,0.6));
    case 'demi':{
      const da=ang(Math.atan2(dy,dx)-z.a);if(Math.abs(da)>Math.PI/2+m/Math.max(d,0.6))return false;
      if(!z.lim)return d<z.R+m;
      const i=clamp(Math.round((da+Math.PI/2)/Math.PI*(z.lim.length-1)),0,z.lim.length-1);return d<z.lim[i]+m;}
    default:{const u=dx*Math.cos(z.a)+dy*Math.sin(z.a),v=-dx*Math.sin(z.a)+dy*Math.cos(z.a);return u>-0.25&&u<z.L+m&&Math.abs(v)<z.l/2+m;}
  }
}
function jeton(){let n=0;for(const g of G)if(g.zone)n++;return n<2;}
function fuirRouge(g,dt){
  let z=null,presse=0;
  for(const o of G){if(o===g||!o.zone||o.zone.p<0.12||o.zone.k==='fin')continue;if(dansZone(o.zone,g.x,g.y,g.r*0.7+0.15)){z=o.zone;break;}}
  /* les obus : un golem en sort toujours à temps (Romain, 25 novembre, 22 h) ; s'il est trop lent, il presse le pas */
  if(!z)for(const o of obus){if(o.de===g)continue;const d=hyp(g.x-o.x1,g.y-o.y1),lim=o.r+g.r*0.7+0.25;if(d<lim){z={k:'cercle',x:o.x1,y:o.y1,r:o.r};presse=Math.min(7,(lim-d)/Math.max(0.12,o.dur-o.t-0.1));break;}}
  if(!z)return false;
  let a;
  if(z.k==='cercle'||z.k==='cone'||z.k==='demi')a=Math.atan2(g.y-z.y,g.x-z.x);
  else if(z.k==='anneau'){a=Math.atan2(g.y-z.y,g.x-z.x);if(hyp(g.x-z.x,g.y-z.y)<(z.r0+z.r1)/2)a+=Math.PI;}
  else if(z.k==='croix'){const b=Math.atan2(g.y-z.y,g.x-z.x),da=ang(b-z.a),br=Math.round(da/(Math.PI/2))*(Math.PI/2);a=b+(da>=br?1:-1)*Math.PI/2;}
  else{const v=-(g.x-z.x)*Math.sin(z.a)+(g.y-z.y)*Math.cos(z.a);a=z.a+(v>=0?1:-1)*Math.PI/2;}
  const v=Math.max(g.vit*fV(g),presse);g.x+=Math.cos(a)*v*dt;g.y+=Math.sin(a)*v*dt;g.marche+=v*dt;g.dirM=a;g.fuit=tReel;
  return true;
}
/* le coup rouge tombe : tous ceux qui sont dedans le prennent, golems compris */
function frapperZone(g,z,dmg,effetP){
  let aTouche=false;
  if(dansZone(z,P.x,P.y,0.25)&&blesserP(dmg,Object.assign({sx:g.x,sy:g.y},effetP||{})))aTouche=true;
  for(const o of G){if(o===g||!vivant(o))continue;if(dansZone(z,o.x,o.y,o.r*0.5))blesserG(o,dmg,'rouge');}
  return aTouche;
}

/* ======================= bouger ======================= */
const fV=g=>1;                                            /* (le ralentissement de la dague circulaire : retirée ; la place est gardée pour une carte) */
function tourner(g,cible,dt,f){const d=ang(cible-g.fa),v=g.T.tour*(f||1);g.fa+=clamp(d,-v*dt,v*dt);}
function allerBut(g,x,y,v,dt,tol){grilleDe(g);try{return allerBut0(g,x,y,v,dt,tol);}finally{bloque=GRILLES[0];}}
function allerBut0(g,x,y,v,dt,tol){
  if(hyp(g.x-x,g.y-y)<(tol||0.5))return true;
  if(!g.ch||tReel-g.chT>0.8||Math.abs(g.chX-x)+Math.abs(g.chY-y)>0.6){g.ch=champ(x,y);g.chT=tReel;g.chX=x;g.chY=y;}
  if(g.ch[cel(g.x,g.y)]===0)return true;                  /* il est au plus près de l'endroit visé (le but lui-même est dans un mur) */
  const [tx,ty]=pasVers(g,g.ch),avant=g.x+g.y;allerVers(g,tx,ty,v,dt);
  if(Math.abs(g.x+g.y-avant)<1e-5)return true;
  tourner(g,g.dirM,dt);return false;
}
function versLeP(g,v,dt){suivreP(g,v,dt);}
function chefDe(g){
  for(const o of G)if(o.grp===g.grp&&o.etat==='normal'&&o.mode==='ronde'&&!o.poste&&o.route&&o.sonne<=0&&!o.dort)return o;
  return g;
}
/* la ronde : un vrai trajet. Il marche, s'arrête, regarde à gauche, à droite, et repart. */
function ronde(g,dt){
  g.regC=g.fa;
  if(g.poste){
    if(allerBut(g,g.poste.x,g.poste.y,g.vit*0.6*fV(g),dt,0.35)){tourner(g,g.posteA,dt,0.5);g.regC=g.posteA+Math.sin(tReel*0.7+g.id*6)*0.95;}
    return;
  }
  if(!g.route){g.regC=g.fa+Math.sin(tReel*0.7+g.id*6)*0.9;return;}
  const chef=chefDe(g);
  if(chef!==g){
    /* les autres suivent le premier, en file serrée */
    let k=0;for(const o of G){if(o===g)break;if(o!==chef&&o.grp===g.grp&&vivant(o)&&o.mode==='ronde'&&!o.dort)k++;}
    const rg=Math.floor(k/2),a=chef.fa+Math.PI+(k%2?1:-1)*0.6,L=1.25+rg*0.9,tx=chef.x+Math.cos(a)*L,ty=chef.y+Math.sin(a)*L;
    const arret=tReel<chef.pauseT;
    if(hyp(g.x-tx,g.y-ty)>(arret?0.9:0.45)){
      const libre=!obsEn(tx,ty,0.4,false)&&!horsSalle(tx,ty,0.4);
      allerBut(g,libre?tx:chef.x,libre?ty:chef.y,g.vit*0.62*fV(g),dt,0.35);
    }else{tourner(g,chef.fa,dt,0.5);if(arret)g.regC=g.fa+Math.sin((chef.pauseT-tReel)*2.2+k*2.1)*1.1;}
    if(g.type==='javelot')g.regC=g.fa+Math.sin(tReel*0.9+g.id*5)*0.8;
    return;
  }
  const R=g.route;
  if(tReel<g.pauseT){const u=1-(g.pauseT-tReel)/g.pauseD;g.regC=g.fa+(u<0.45?-1.1:u<0.9?1.1:0);return;}
  const w=R[g.ri%R.length];
  /* celui qui marche devant règle son pas sur le plus lent du groupe (un mortier, un cuirassé) : personne ne reste en arrière */
  let vr=g.vit;for(const o of G)if(o.grp===g.grp&&o!==g&&vivant(o)&&!o.poste&&o.mode==='ronde'&&o.sonne<=0&&!o.dort&&o.vit<vr)vr=o.vit;
  if(allerBut(g,w[0],w[1],vr*0.5*fV(g),dt,0.5)){g.ri++;g.pauseD=2.0;g.pauseT=tReel+2.0;}
  /* le porte-dalle tourne la tête vers son javelot toutes les trois secondes environ */
  if(g.type==='dalle'&&((tReel+g.id*3)%3.2)<0.8){const j=G.find(o=>o.grp===g.grp&&o.type==='javelot'&&vivant(o));if(j)g.regC=Math.atan2(j.y-g.y,j.x-g.x);}
}
const DEVANT={dalle:1,cuirasse:1,belier:1,faucheur:1,colosse:1};      /* ceux qui marchent devant quand le groupe cherche */
/* il ne le voit plus : il va là où il l'a vu (ou entendu) en dernier, en contournant les murs… */
function suivreTrace(g,dt){
  const fin=pisteBase+piste.length-1;if(g.pi==null||g.pi<pisteBase||g.pi>fin)return false;
  let c=piste[g.pi-pisteBase];
  while(g.pi<fin&&(hyp(g.x-c.x,g.y-c.y)<0.6||bloque[cel(c.x,c.y)]||tReel-g.piT>3)){g.pi++;c=piste[g.pi-pisteBase];g.piT=tReel;}
  if(g.pi>=fin&&hyp(g.x-c.x,g.y-c.y)<0.6)return false;
  g.su.x=c.x;g.su.y=c.y;allerBut(g,c.x,c.y,g.vit*fV(g),dt,0.3);g.regC=g.fa+Math.sin(tReel*3+g.id*7)*0.3;
  return true;
}
function chasseSansVue(g,dt){
  g.regC=g.fa;
  if(g.type==='chien'&&!P.ombre&&!g.bruit&&tReel-g.suT<12&&suivreTrace(g,dt))return;
  if(g.type==='mortier'){
    /* le mortier ne court pas voir : il se tourne vers l'endroit qu'on lui montre. Il ne tire que s'il a vu le Pisteur DE SES YEUX
       (alors il est déchaîné : voir mortierDechaine) ; un cri, ou ce que voit son groupe, ne le fait plus tirer. */
    tourner(g,Math.atan2(g.su.y-g.y,g.su.x-g.x),dt);
    if(tReel-g.suT>2.5)debutFouille(g);return;
  }
  /* le groupe cherche ensemble : tout le monde au pas du plus lent, et le javelot derrière son garde */
  let v=g.vit,garde=null;
  /* un des siens vient d'être frappé, ou voit le Pisteur : chacun fonce à sa vitesse. Sinon ils cherchent ensemble, au pas du plus lent. */
  const fonce=tReel<g.rue||!!grpVoit[g.grp];
  for(const o of G){
    if(o===g||o.grp!==g.grp||!vivant(o)||o.sonne>0||o.dort||o.type==='mortier'||o.mode!=='chasse'||o.voit)continue;
    if(o.vit<v&&!fonce)v=o.vit;
    if((g.type==='javelot'||g.type==='repare')&&DEVANT[o.type]&&!garde)garde=o;
  }
  v*=fV(g)*(g.bruit?0.75:1);
  if(garde&&hyp(garde.x-g.su.x,garde.y-g.su.y)>2&&tReel-g.suT<=8){
    let bx=garde.x-Math.cos(garde.dirM)*1.7,by=garde.y-Math.sin(garde.dirM)*1.7;
    if(obsEn(bx,by,0.42,false)||horsSalle(bx,by,0.42)){bx=garde.x;by=garde.y;}
    if(hyp(g.x-bx,g.y-by)>0.5)allerBut(g,bx,by,g.vit*fV(g),dt,0.4);else{tourner(g,garde.fa,dt,0.5);g.regC=g.fa+Math.sin(tReel*0.9+g.id*5)*0.8;}
    return;
  }
  /* (s'il n'y arrive pas au bout de huit secondes — un copain dans le passage — il cherche là où il est) */
  if(allerBut(g,g.su.x,g.su.y,v,dt,0.6)||tReel-g.suT>8)debutFouille(g);
}
/* …et s'il ne trouve personne, il reste là et cherche autour de lui, puis reprend sa ronde */
function debutFouille(g){son('cherche',g);g.mode='fouille';g.fouilleT=4;g.fouilleA=g.fa;g.inter=tReel+4;g.ch=null;}
function fouille(g,dt){
  g.fouilleT-=dt;
  const k=Math.min(3,Math.floor(4-g.fouilleT)),c=g.fouilleA+[-1.3,1.3,Math.PI-0.8,Math.PI+0.8][k];
  tourner(g,c,dt,0.7);g.regC=g.fa;
  if(g.fouilleT<=0){g.mode='ronde';g.ch=null;g.bruit=false;}
}

/* ======================= le coup de base : arrivé au contact, il ne frappe pas tout de suite ======================= */
function finCoup(g,recup){g.zone=null;g.etat='recup';g.recup=recup;g.t=0;g.tFrappe=tReel;}
function sautDe(g,duree,haut){
  const k=Math.min(1,g.t/duree);g.x=lerp(g.sx,g.ex,k);g.y=lerp(g.sy,g.ey,k);g.z=Math.sin(Math.PI*k)*haut;
  if(k>=1){g.z=0;pousserHors(g,g.r,false);}
  return k>=1;
}
/* jusqu'où un golem peut aller tout droit, à pied ou d'un bond : tous les obstacles comptent, l'estrade de Grosbec aussi */
function rayonSol(x,y,a,max,m){const c=Math.cos(a),s=Math.sin(a);for(let L=0.2;L<max;L+=0.2){const qx=x+c*L,qy=y+s*L;if(horsSalle(qx,qy,m)||obsEn(qx,qy,m,false))return L;}return max;}
function viseSaut(g,a,L){L=Math.max(0,Math.min(L,rayonSol(g.x,g.y,a,L+0.3,g.r)-0.2));g.sx=g.x;g.sy=g.y;g.ex=g.x+Math.cos(a)*L;g.ey=g.y+Math.sin(a)*L;}

/* ---- le chien (le rôdeur) : un petit bond pour charger, la morsure qui fait saigner, le plaquage ---- */
function iaChien(g,dt,d){
  const versP=Math.atan2(P.y-g.y,P.x-g.x),C=REG.chien;
  switch(g.etat){
    case 'normal':{
      g.regC=versP;tourner(g,versP,dt);
      if(g.cdS<=0&&d>2.2&&d<4.4&&pPeutBouger()&&P.etat!=='saut'&&tReel-dernierPlaquage>C.entrePlaq&&jeton()){
        g.etat='vise';g.t=0;g.va=versP;g.vL=C.plaqL;dernierPlaquage=tReel;son('zChien');
        break;}
      if(d<=g.r+0.72){if(g.cd<=0){g.etat='base';g.t=0;}break;}
      if(g.cdM<=0&&d>1.9&&d<3.3){g.etat='bondit';g.t=0;viseSaut(g,versP,Math.min(1.5,d-g.r-0.6)*fV(g));g.cdM=rnd(2.4,3.2);break;}
      versLeP(g,g.vit*fV(g),dt);
      break;}
    case 'bondit':if(sautDe(g,0.2,0.35)){g.etat='normal';g.t=0;}break;
    case 'base':
      /* il se ramasse une demi-seconde : juste le temps de partir */
      g.regC=versP;tourner(g,versP,dt);
      if(g.t>=C.ramasse){
        g.cd=C.cdMorsure;finCoup(g,0.25);son('swishG');
        if(d<g.r+0.98)blesserP(C.morsure,{saigne:1,sx:g.x,sy:g.y,nom:'morsure'});else texte(g.x,g.y,1.4,'Clac !','#cfd8e6');
      }
      break;
    case 'vise':{
      /* la flèche rouge dure : elle suit le Pisteur la première moitié, puis elle se fige */
      const fige=g.t>=C.plaqFige;if(!fige)g.va=versP;
      g.fa=g.va;g.regC=g.va;
      g.zone={k:'fleche',x:g.x,y:g.y,a:g.va,L:Math.min(g.vL,rayonSol(g.x,g.y,g.va,g.vL,g.r)),l:0.8,p:g.t/C.plaqT,fige};
      if(g.t>=C.plaqT){const L=g.zone.L*fV(g);g.zone=null;g.etat='plaque';g.t=0;viseSaut(g,g.va,L);g.aTouche=false;son('bond');}
      break;}
    case 'plaque':{
      const fini=sautDe(g,0.28,0.6);
      if(!g.aTouche&&hyp(g.x-P.x,g.y-P.y)<0.85){
        if(blesserP(0,{plaque:C.plaqDur,sx:g.x,sy:g.y,nom:'plaquage'})){g.aTouche=true;texte(P.x,P.y,2.2,'Plaqué !','#ff7a6a');son('bang');
          }
      }
      if(fini||g.aTouche){
        g.z=0;g.cdS=C.cdPlaq+rnd(0,1.5);
        if(g.aTouche){g.cd=0;finCoup(g,0.2);}else{g.etat='etale';g.t=0;texte(g.x,g.y,1.4,'Raté !','#cfd8e6');poussiere(g.x,g.y,0.8);}
      }
      break;}
    case 'etale':if(g.t>=1){g.etat='normal';g.t=0;}break;
    case 'recup':if(g.t>=g.recup){g.etat='normal';g.t=0;}break;
  }
}

/* ---- le javelot : un recul d'un bond, un coup de pique, le lancer ---- */
function distSeg(px0,py0,ax,ay,bx,by){const vx=bx-ax,vy=by-ay,L=vx*vx+vy*vy||1,t=clamp(((px0-ax)*vx+(py0-ay)*vy)/L,0,1);return hyp(px0-ax-vx*t,py0-ay-vy*t);}
function reculJavelot(g){
  /* trois pas en arrière, du côté où le porte-dalle n'est pas (pour ne pas lui tirer dessus) ; ralenti, il n'en fait que 60 % */
  const L=REG.javelot.recul*fV(g),base=Math.atan2(g.y-P.y,g.x-P.x),dl=G.find(o=>o.type==='dalle'&&vivant(o)&&o.grp===g.grp)||G.find(o=>o.type==='dalle'&&vivant(o));
  let best=null,bs=-1e9;
  for(const da of [0,0.45,-0.45,0.9,-0.9,1.4,-1.4]){
    const a=base+da,l=Math.min(L,rayonSol(g.x,g.y,a,L+0.3,g.r)-0.2);if(l<L*0.4)continue;
    const x=g.x+Math.cos(a)*l,y=g.y+Math.sin(a)*l;let s=l*2-Math.abs(da);
    if(dl&&distSeg(dl.x,dl.y,x,y,P.x,P.y)<1.3)s-=4;
    if(!vue(x,y,P.x,P.y))s-=3;
    if(s>bs){bs=s;best=[x,y];}
  }
  if(!best){g.cdM=1.5;return;}
  g.zone=null;g.etat='recul';g.t=0;g.sx=g.x;g.sy=g.y;g.ex=best[0];g.ey=best[1];g.cdM=REG.javelot.cdRecul;son('bond');
}
function iaJavelot(g,dt,d){
  const versP=Math.atan2(P.y-g.y,P.x-g.x),J=REG.javelot;
  switch(g.etat){
    case 'normal':{
      g.regC=versP;tourner(g,versP,dt);
      if(d<2.2&&g.cdM<=0){reculJavelot(g);if(g.etat==='recul')break;}
      if(g.cdS<=0&&d>2.3&&d<13&&pPeutBouger()&&jeton()){
        g.etat='arme';g.t=0;g.va=versP;son('zJavelot');
        break;}
      if(d<g.r+0.85){if(g.cd<=0){g.etat='base';g.t=0;}break;}
      /* son but : rester loin, sans quitter le Pisteur des yeux */
      if(d<5.2){
        const x0=g.x,y0=g.y;allerVers(g,g.x-Math.cos(versP),g.y-Math.sin(versP),g.vit*0.85*fV(g),dt);pousserHors(g,g.r,false);
        if(hyp(g.x-x0,g.y-y0)<g.vit*dt*0.3){const s=g.id>0.5?1:-1;allerVers(g,g.x-Math.sin(versP)*s,g.y+Math.cos(versP)*s,g.vit*0.85*fV(g),dt);}
      }else if(d>8.5)versLeP(g,g.vit*0.85*fV(g),dt);
      break;}
    case 'recul':
      g.fa=versP;g.regC=versP;
      if(sautDe(g,0.22,0.5)){g.etat='normal';g.t=0;if(g.cdS<1.2)g.cdS=0;}      /* et il lance aussitôt */
      break;
    case 'base':
      g.regC=versP;tourner(g,versP,dt);
      if(g.t>=0.5){g.cd=1.5;finCoup(g,0.3);son('swishG');if(d<g.r+1.1)blesserP(J.pique,{sx:g.x,sy:g.y,nom:'pique'});}
      break;
    case 'arme':{
      /* une seconde pour armer : le trait suit le Pisteur, se fige, et le javelot part pour de bon */
      const fige=g.t>=J.figeT;if(!fige)g.va=versP;
      g.fa=g.va;g.regC=g.va;
      g.zone={k:'fin',x:g.x,y:g.y,a:g.va,L:rayon(g.x,g.y,g.va,16,0.05),l:0.5,p:g.t/J.armeT,fige};
      if(g.t>=J.armeT){
        javs.push({x:g.x+Math.cos(g.va)*0.5,y:g.y+Math.sin(g.va)*0.5,a:g.va,v:J.v,L:0,de:g});
        g.cdS=J.cdLancer;finCoup(g,0.45);son('jav');stats.javelots++;
      }
      break;}
    case 'recup':if(g.t>=g.recup){g.etat='normal';g.t=0;}break;
  }
}

/* ---- le porte-dalle : une charge qui colle, un coup de patte, la dalle qui assomme ---- */
function debutLeve(g){
  g.etat='leve';g.t=0;son('zDalle');
}
function planterDalle(g){
  /* raté : la dalle reste plantée dans le sol, et lui se retrouve à mains nues */
  const cxx=g.x+Math.cos(g.fa)*(g.r+0.8),cyy=g.y+Math.sin(g.fa)*(g.r+0.8),vert=Math.abs(Math.cos(g.fa))>Math.abs(Math.sin(g.fa));
  const o={k:'dalle',x:clamp(cxx,1,RW-1),y:clamp(cyy,2.4,RD-1),w:vert?0.5:1.7,d:vert?1.7:0.5,h:1.3,plantee:true};
  g.aDalle=false;stats.dalles++;
  /* elle ne reste plantée qu'en terrain dégagé : à moins d'un pas et demi d'un mur ou d'un autre obstacle, elle ferait un couloir
     trop étroit où un golem resterait coincé ; là, elle éclate */
  const m=1.4,large=o.x-o.w/2>0.2+m&&o.x+o.w/2<RW-0.2-m&&o.y-o.d/2>Y0+m&&o.y+o.d/2<RD-0.2-m;
  let libre=large&&hyp(o.x-P.x,o.y-P.y)>0.6;
  if(libre)for(const q of OBS){
    const dx=Math.max(0,Math.abs(q.x-o.x)-o.w/2-(q.c?0:q.w/2)),dy=Math.max(0,Math.abs(q.y-o.y)-o.d/2-(q.c?0:q.d/2));
    if(hyp(dx,dy)-(q.c?q.r:0)<m){libre=false;break;}
  }
  texte(g.x,g.y,2.3,'Raté !','#ffcf9a');
  if(libre){
    OBS.push(o);majGrille();pousserHors(P,0.33,false);for(const q of G)if(vivant(q)){pousserHors(q,q.r,false);q.ch=null;}
  }else{
    eclatBrise(o.x,o.y,0.6,1);son('casse',o.x,o.y);
  }
}
function iaDalle(g,dt,d){
  const versP=Math.atan2(P.y-g.y,P.x-g.x),D=REG.dalle;
  switch(g.etat){
    case 'normal':{
      g.regC=versP;tourner(g,versP,dt);
      if(g.colle){
        /* en colère, collé au dos de son javelot : il ne le quitte pas, il cogne seulement ce qui passe à sa portée */
        if(g.aDalle&&g.cdS<=0&&d<1.9&&pPeutBouger()&&jeton()){debutLeve(g);break;}
        if(d<g.r+0.85&&g.cd<=0){g.etat='base';g.t=0;}
        break;
      }
      if(g.cdM<=0&&d>1.8&&d<D.porteeCharge&&P.etat!=='saut'&&P.etat!=='vol'){
        g.etat='charge';g.t=0;g.cdM=D.cdCharge;son('chargeDalle');
        break;}
      if(g.aDalle&&g.cdS<=0&&d<1.9&&pPeutBouger()&&jeton()){debutLeve(g);break;}
      if(d<g.r+0.85){if(g.cd<=0){g.etat='base';g.t=0;}break;}
      versLeP(g,g.vit*fV(g),dt);
      break;}
    case 'charge':{
      /* elle ne s'évite pas : c'est la distance, ou un mur, qui protège. Elle sert à coller le Pisteur, pas à le blesser. */
      g.fa=versP;g.regC=versP;
      if(d>g.r+0.72){const s=Math.min(D.vCharge*fV(g)*dt,d-(g.r+0.7));g.x+=Math.cos(versP)*s;g.y+=Math.sin(versP)*s;g.marche+=s;g.dirM=versP;}
      if(Math.random()<dt*30)poussiere(g.x,g.y,0.7);
      if(d<=g.r+0.9||g.t>0.95){
        const colle=d<=g.r+1.1&&P.etat!=='saut'&&!BLOQUE[P.etat];
        if(colle){P.lentT=D.lent;texte(P.x,P.y,2.1,'Collé !','#ffb070');son('impact');stats.colles++;}
        if(colle&&g.aDalle&&g.cdS<=0.6)debutLeve(g);else{g.etat='normal';g.t=0;}
      }
      break;}
    case 'leve':
      g.zone={k:'cercle',x:g.x,y:g.y,r:D.rayon,p:g.t/D.leveT,fige:true};
      if(g.t>=D.leveT){
        const z=g.zone;son('bang');secousse(8);poussiere(g.x,g.y,1.6);parts.push({k:'onde',x:g.x,y:g.y,z:0,ox:0,oy:0,vie:.35,max:.35,s:2});
        const touche=frapperZone(g,z,D.dmg,{sonne:D.sonne,nom:'dalle'});
        for(const o of G)if(o!==g&&vivant(o)&&dansZone(z,o.x,o.y,o.r*0.5))sonner(o,D.sonne);
        g.cdS=D.cdLeve;finCoup(g,0.8);
        if(!touche)planterDalle(g);
      }
      break;
    case 'base':
      g.regC=versP;tourner(g,versP,dt);
      if(g.t>=0.5){g.cd=1.5;finCoup(g,0.3);son('swishG');if(d<g.r+1.1)blesserP(D.patte,{sx:g.x,sy:g.y,nom:'patte'});}
      break;
    case 'recup':if(g.t>=g.recup){g.etat='normal';g.t=0;}break;
  }
}

/* ---- le faucheur : la volte, un petit coup de faux, le grand fauchage ---- */
function debutFauche(g){
  g.etat='fauche';g.t=0;g.va=g.fa;son('zFaux');
}
function debutVolte(g){
  /* un petit bond en pivotant : il retombe face au Pisteur, à deux pas */
  const base=Math.atan2(g.y-P.y,g.x-P.x);let ex=g.x,ey=g.y;
  for(const da of [0,0.5,-0.5,1,-1]){const x=P.x+Math.cos(base+da)*2,y=P.y+Math.sin(base+da)*2;if(!horsSalle(x,y,g.r)&&!obsEn(x,y,g.r,false)){ex=x;ey=y;break;}}
  g.etat='volte';g.t=0;g.sx=g.x;g.sy=g.y;g.ex=ex;g.ey=ey;g.cdM=REG.faucheur.cdVolte;son('bond');
}
function iaFaucheur(g,dt,d){
  const versP=Math.atan2(P.y-g.y,P.x-g.x),ecart=Math.abs(ang(versP-g.fa)),F=REG.faucheur;
  switch(g.etat){
    case 'normal':{
      if(ecart>1.6&&d<3&&g.cdM<=0){debutVolte(g);break;}
      g.regC=versP;tourner(g,versP,dt);
      if(g.cdS<=0&&d<2.7&&ecart<0.9&&pPeutBouger()&&jeton()){debutFauche(g);break;}
      if(d<g.r+1.4&&ecart<0.8){if(g.cd<=0){g.etat='base';g.t=0;}break;}
      if(d>1.7)versLeP(g,g.vit*fV(g),dt);
      break;}
    case 'volte':
      g.fa+=ang(Math.atan2(P.y-g.ey,P.x-g.ex)-g.fa)*Math.min(1,dt*14);g.reg=g.fa;g.regC=g.fa;
      if(sautDe(g,0.3,0.5)){g.fa=versP;g.reg=versP;if(pPeutBouger())debutFauche(g);else{g.etat='normal';g.t=0;g.cdS=0;}}
      break;
    case 'fauche':{
      /* un demi-cercle de trois pas : il suit le Pisteur la première moitié, puis il se fige */
      const fige=g.t>=F.figeT;if(!fige){tourner(g,versP,dt,0.9);g.va=g.fa;}
      g.fa=g.va;g.regC=g.va;
      g.zone={k:'cone',x:g.x,y:g.y,a:g.va,R:F.rayon,h:Math.PI/2,p:g.t/F.faucheT,fige};
      if(g.t>=F.faucheT){
        const z=g.zone;frapperZone(g,z,F.fauche,{nom:'fauchage'});
        g.balai={t:tReel,a:g.va};g.cdS=F.cdFauche;finCoup(g,F.recup);son('swishG');secousse(4);     /* il met presque une seconde à ramener sa faux */
        if(g.furie)g.fenetre=tReel+F.fenetre;
      }
      break;}
    case 'base':
      g.regC=versP;tourner(g,versP,dt,0.5);
      if(g.t>=0.5){g.cd=1.0;finCoup(g,0.2);son('swishG');if(d<g.r+1.55&&ecart<0.9)blesserP(F.faux,{sx:g.x,sy:g.y,nom:'faux'});}
      break;
    case 'recup':if(g.t>=g.recup){g.etat='normal';g.t=0;}break;
  }
}

/* ---- le mortier : il marche lentement, et il n'a qu'un coup, le tir en cloche ---- */
function iaMortier(g,dt,d){
  const versP=Math.atan2(P.y-g.y,P.x-g.x),M=REG.mortier;
  switch(g.etat){
    case 'normal':
      g.regC=versP;tourner(g,versP,dt);
      if(g.cdS<=0&&d>1.5&&pPeutBouger()){g.etat='tire';g.t=0;g.tirX=null;son('zMortier');break;}
      if(d<3.5){allerVers(g,g.x-Math.cos(versP),g.y-Math.sin(versP),g.vit*fV(g),dt);}
      break;
    case 'tire':
      if(g.t>=(g.aveugle?0.3:0.5)){
        /* le rond rouge reste là où était le Pisteur : il faut rester en mouvement, un mur ne protège pas.
           (à l'aveugle : là où le hasard l'a voulu) */
        const vise=!g.aveugle&&(g.tirX==null||g.voit),tx=vise?P.x:g.tirX,ty=vise?P.y:g.tirY;
        /* jamais un obus là où un des siens n'aurait pas le temps de sortir (il attend) */
        if(!cibleObusOk(clamp(tx,0.8,RW-0.8),clamp(ty,1.8,RD-0.6),g)){g.etat='normal';g.t=0;g.cdS=0.3;g.aveugle=false;break;}
        obus.push({x0:g.x,y0:g.y,x1:clamp(tx,0.8,RW-0.8),y1:clamp(ty,1.8,RD-0.6),t:0,dur:M.obusT,r:M.rayon,de:g});
        g.cdS=g.aveugle?M.aveugle:M.cd;finCoup(g,g.aveugle?0.2:0.5);g.aveugle=false;son('mortier');{const ob=obus[obus.length-1];son('obus',ob.x1,ob.y1);}stats.obus++;
      }
      break;
    case 'recup':if(g.t>=g.recup){g.etat='normal';g.t=0;}break;
  }
}

/* ---- le bélier : un demi-tour lent, un coup de tête qui envoie valser, la charge ---- */
function iaBelier(g,dt,d){
  const versP=Math.atan2(P.y-g.y,P.x-g.x),ecart=Math.abs(ang(versP-g.fa)),B=REG.belier;
  switch(g.etat){
    case 'normal':{
      g.regC=g.fa;tourner(g,versP,dt);                     /* derrière lui, on est tranquille le temps de son demi-tour */
      if(d<g.r+1.2&&ecart<0.6){if(g.cd<=0){g.etat='tete';g.t=0;}break;}
      if(g.cdS<=0&&d>3.2&&d<B.L-1&&ecart<0.35&&pPeutBouger()&&P.etat!=='saut'&&jeton()){
        g.etat='gratte';g.t=0;g.va=g.fa;son('zBelier');
        break;}
      if(ecart<1.0&&d>g.r+0.95)versLeP(g,g.vit*fV(g),dt);
      break;}
    case 'tete':
      if(g.t>=B.teteT){
        g.cd=B.cdTete;finCoup(g,0.35);son('swishG');
        if(d<g.r+1.4&&ecart<0.85&&blesserP(B.tete,{vol:{a:g.fa,L:B.envoi},sx:g.x,sy:g.y,nom:'tete'})){
          son('bang');texte(P.x,P.y,2.2,'Vlan !','#ffb070');
          }
      }
      break;
    case 'gratte':{
      const fige=g.t>=B.figeT;if(!fige){tourner(g,versP,dt);g.va=g.fa;}
      g.fa=g.va;
      g.zone={k:'ligne',x:g.x,y:g.y,a:g.va,L:Math.min(B.L,rayonSol(g.x,g.y,g.va,B.L,g.r*0.7)),l:1.3,p:g.t/B.gratteT,fige};
      if(Math.random()<dt*10)poussiere(g.x-Math.cos(g.fa)*0.5,g.y-Math.sin(g.fa)*0.5,0.7);
      if(g.t>=B.gratteT){g.etat='charge';g.t=0;g.zone=null;g.parcouru=0;g.aTouche=false;g.touches=[];son('chargeBelier');}
      break;}
    case 'charge':{
      const pas=B.vCharge*fV(g)*dt,n=Math.ceil(pas/0.12),ux=Math.cos(g.fa),uy=Math.sin(g.fa);
      for(let s=0;s<n;s++){
        g.x+=ux*pas/n;g.y+=uy*pas/n;g.parcouru+=pas/n;g.marche+=pas/n;
        if(!g.aTouche&&hyp(P.x-g.x,P.y-g.y)<g.r+0.4){
          if(blesserP(B.charge,{vol:{a:g.fa+(Math.random()<.5?0.9:-0.9),L:1.6},sx:g.x,sy:g.y,nom:'charge'})){g.aTouche=true;son('bang');}
        }
        for(const o of G){if(o===g||!vivant(o)||g.touches.indexOf(o)>=0)continue;if(hyp(o.x-g.x,o.y-g.y)<g.r+o.r){g.touches.push(o);blesserG(o,B.charge,'rouge');son('bang');secousse(5);stats.caram++;}}
        const h=pousserHors(g,g.r*0.8,false);
        if(h){
          if(g.aTouche){finCoup(g,0.8);}
          else{g.zone=null;g.etat='normal';g.t=0;g.sonne=2;g.voit=false;g.rem=0;g.tFrappe=tReel;texte(g.x,g.y,2,'BANG !','#ffb070');stats.bang++;
            }
          son('bang');secousse(8);poussiere(g.x,g.y,1.4);g.cdS=g.colere?B.cdChargeFou:B.cdCharge;return;
        }
        if(g.parcouru>B.L){g.cdS=g.colere?B.cdChargeFou:B.cdCharge;finCoup(g,0.6);return;}
      }
      break;}
    case 'recup':if(g.t>=g.recup){g.etat='normal';g.t=0;}break;
  }
}

/* ---- le cuirassé : il marche sur le Pisteur, sans jamais courir ; un coup lent ; son arme, c'est son armure.
        EN COLÈRE (frappé une fois) : il se met en boule et ne s'arrête plus de rouler ---- */
function debutRamasse(g){
  g.etat='ramasse';g.t=0;g.zone=null;son('zBoule');
}
function rebond(g,nx,ny){
  const vx=Math.cos(g.va),vy=Math.sin(g.va),k=vx*nx+vy*ny;if(k>=0)return;        /* il s'en éloignait déjà */
  let a=Math.atan2(vy-2*k*ny,vx-2*k*nx)+rnd(-0.18,0.18);
  /* un rebond sur cinq penche vers le Pisteur, s'il est à découvert (dans l'ombre, la boule ne sait pas où il est : elle roule au hasard) */
  if(!P.ombre&&Math.random()<REG.cuirasse.penchant&&P.etat!=='aterre')a+=ang(Math.atan2(P.y-g.y,P.x-g.x)-a)*0.6;
  if(Math.cos(a)*nx+Math.sin(a)*ny<0.12)a=Math.atan2(ny,nx)+rnd(-0.7,0.7);        /* jamais de retour dans le mur */
  g.va=a;g.fa=a;
}
function rouler(g,dt){
  const C=REG.cuirasse,pas=C.vRoule*dt,n=Math.ceil(pas/0.12);
  for(let s=0;s<n;s++){
    g.x+=Math.cos(g.va)*pas/n;g.y+=Math.sin(g.va)*pas/n;g.marche+=pas/n;
    const bx=g.x,by=g.y;
    if(pousserHors(g,g.r,false)){
      let nx=g.x-bx,ny=g.y-by;const l=hyp(nx,ny);
      if(l<1e-4){nx=-Math.cos(g.va);ny=-Math.sin(g.va);}else{nx/=l;ny/=l;}
      rebond(g,nx,ny);if(Math.random()<0.5)poussiere(g.x,g.y,0.6);
    }
    /* il rebondit sur les autres golems comme sur un mur, sans leur faire de mal */
    for(const o of G){
      if(o===g||!vivant(o)||o.fantome||o.z>0.2)continue;
      const dx=g.x-o.x,dy=g.y-o.y,dd=hyp(dx,dy),m=g.r+o.r;
      if(dd<m&&dd>1e-4){g.x=o.x+dx/dd*m;g.y=o.y+dy/dd*m;rebond(g,dx/dd,dy/dd);}
    }
    /* le Pisteur, lui, prend trente points, même dans l'ombre (en l'air, la boule passe dessous) */
    const dx=g.x-P.x,dy=g.y-P.y,dd=hyp(dx,dy);
    if(dd<g.r+0.34&&tReel-g.tChoc>C.chocCD&&P.etat!=='aterre'&&P.etat!=='chaine'){
      g.tChoc=tReel;
      if(blesserP(C.boule,{sx:g.x,sy:g.y,nom:'boule'})){son('bang');secousse(6);texte(P.x,P.y,2.3,'Bong !','#ffb070');stats.boules++;if(dd>1e-4)rebond(g,dx/dd,dy/dd);}
    }
  }
  g.regC=g.va;g.reg=g.va;
}
function iaCuirasse(g,dt,d){
  const versP=Math.atan2(P.y-g.y,P.x-g.x),ecart=Math.abs(ang(versP-g.fa));
  switch(g.etat){
    case 'normal':
      g.regC=versP;tourner(g,versP,dt);
      if(d<g.r+1.25&&ecart<0.8){if(g.cd<=0){g.etat='base';g.t=0;}break;}
      if(d>g.r+0.9)versLeP(g,g.vit*fV(g),dt);
      break;
    case 'base':
      tourner(g,versP,dt,0.4);
      if(g.t>=REG.cuirasse.coupT){g.cd=1.8;finCoup(g,0.5);son('swishG');if(d<g.r+1.45&&ecart<0.9)blesserP(REG.cuirasse.coup,{sx:g.x,sy:g.y,nom:'cuirasse'});}
      break;
    case 'recup':if(g.t>=g.recup){g.etat='normal';g.t=0;}break;
    case 'ramasse':
      /* il se ramasse (une seconde la première fois, pour qu'on le voie venir), puis il part */
      if(g.t>=REG.cuirasse.ramasseT*(g.aRoule?0.5:1)){
        g.etat='roule';g.t=0;g.aRoule=true;g.va=P.ombre?Math.atan2(g.su.y-g.y,g.su.x-g.x)+rnd(-0.5,0.5):versP;g.fa=g.va;son('zCuirasse');
      }
      break;
    case 'roule':rouler(g,dt);break;
  }
}

/* ---- le colosse : le plus gros, rien ne l'assomme. Plus de coup de poing : il ne fait que des attaques de zone, larges, qui s'enchaînent.
        Il faut se glisser entre les zones : derrière lui (l'onde), loin de lui (le pilon), contre lui ou très loin (l'anneau), en biais (la croix).
        EN COLÈRE (blessé) : on ne peut plus quitter le combat. Qui sort de son périmètre est ramené au contact par sa chaîne. ---- */
function limOnde(g){
  const n=25,lim=new Float32Array(n);
  for(let i=0;i<n;i++)lim[i]=rayon(g.x,g.y,g.va-Math.PI/2+Math.PI*i/(n-1),REG.colosse.rayon,0.05,false);
  return lim;
}
function zoneColosse(g,nom,p){
  const C=REG.colosse;
  if(nom==='onde')return {k:'demi',x:g.x,y:g.y,a:g.va,R:C.rayon,lim:g.lim,p,fige:g.t>=C.figeT};
  if(nom==='pilon')return {k:'cercle',x:g.x,y:g.y,r:C.pilon.r,p,fige:true};
  if(nom==='anneau')return {k:'anneau',x:g.x,y:g.y,r0:C.anneau.r0,r1:C.anneau.r1,p,fige:true};
  return {k:'croix',x:g.x,y:g.y,a:g.va,L:C.croix.L,l:C.croix.l,p,fige:true};
}
function debutZoneColosse(g,nom){
  /* il choisit, dans son sac de quatre coups, le premier qui menace l'endroit où se tient le Pisteur (jamais deux fois le même d'affilée) */
  if(!nom){
    if(!g.sac||!g.sac.length){g.sac=['onde','pilon','anneau','croix'].sort(()=>Math.random()-0.5);if(g.sac[0]===g.zk)g.sac.push(g.sac.shift());}
    g.va=g.fa;g.lim=null;
    let i=g.sac.findIndex(q=>dansZone(zoneColosse(g,q,0),P.x,P.y,0.25));if(i<0)i=g.sac.indexOf('onde');if(i<0)i=0;
    nom=g.sac.splice(i,1)[0];
  }
  g.zk=nom;g.etat='zone';g.t=0;g.va=g.fa;g.lim=null;son('z'+nom);
}
function iaColosse(g,dt,d){
  const versP=Math.atan2(P.y-g.y,P.x-g.x),ecart=Math.abs(ang(versP-g.fa)),C=REG.colosse;
  /* blessé, il ne laisse plus partir le Pisteur : la chaîne */
  if(g.enrage&&g.etat!=='chaine'&&d>C.perimetre&&!BLOQUE[P.etat]&&P.etat!=='saut'&&P.etat!=='sautOmbre'){
    g.zone=null;g.lim=null;g.etat='chaine';g.t=0;g.accroche=false;son('chaine');stats.chaines++;
  }
  switch(g.etat){
    case 'normal':
      g.regC=versP;tourner(g,versP,dt);
      if(g.cdS<=0&&d<C.portee&&ecart<1.2&&pPeutBouger()&&jeton()){debutZoneColosse(g);break;}
      if(d>g.r+1.3)versLeP(g,g.vit*fV(g),dt);
      break;
    case 'zone':{
      const nom=g.zk,T=nom==='onde'?C.ondeT:C[nom].T,dmg=nom==='onde'?C.onde:C[nom].dmg;
      if(nom==='onde'){
        /* un grand demi-disque devant lui, arrêté par les murs : le rouge ne se dessine pas derrière, on voit où on est à l'abri */
        if(g.t<C.figeT){tourner(g,versP,dt);g.va=g.fa;g.lim=limOnde(g);}else if(!g.lim)g.lim=limOnde(g);
        g.fa=g.va;g.regC=g.va;
      }
      g.zone=zoneColosse(g,nom,g.t/T);
      if(g.t>=T){
        const z=g.zone;son('onde');secousse(nom==='onde'?10:7);
        if(nom==='onde')parts.push({k:'souffle',x:g.x,y:g.y,z:0,ox:0,oy:0,vie:.45,max:.45,a:g.va,lim:g.lim});
        else parts.push({k:'onde',x:g.x,y:g.y,z:0,ox:0,oy:0,vie:.4,max:.4,s:nom==='pilon'?2.6:4});
        const abri=nom==='onde'&&!dansZone(z,P.x,P.y,0.25)&&dansZone({k:'demi',x:g.x,y:g.y,a:g.va,R:C.rayon,lim:null},P.x,P.y,0);
        frapperZone(g,z,dmg,{nom});
        if(abri){texte(P.x,P.y,1.9,"À l'abri !",'#9fe6c0');stats.abris++;}
        g.cdS=C.entre;g.lim=null;finCoup(g,0.45);
      }
      break;}
    case 'chaine':
      /* la chaîne part, accroche, ramène le Pisteur devant lui (aucun dégât), et l'onde démarre aussitôt : elle s'évite à pied */
      g.fa=versP;g.regC=versP;g.reg=versP;
      if(!g.accroche&&g.t>=C.chaineT[0]){
        g.accroche=true;
        if(P.etat!=='aterre'){
          sortirOmbre('coup');if(P.etat==='bandage')bandagePerdu();
          Object.assign(P,{etat:'chaine',t:0,dur:C.chaineT[1],ax:P.x,ay:P.y,bx:g.x+Math.cos(versP)*(g.r+1.15),by:g.y+Math.sin(versP)*(g.r+1.15),tampon:0,z:0});
          texte(P.x,P.y,2.3,'Enchaîné !','#ffb070');son('bang');
        }
      }
      if(g.t>=C.chaineT[0]+C.chaineT[1]+0.05)debutZoneColosse(g,'onde');
      break;
    case 'recup':if(g.t>=g.recup){g.etat='normal';g.t=0;}break;
  }
}
const IA={chien:iaChien,javelot:iaJavelot,belier:iaBelier,mortier:iaMortier,dalle:iaDalle,faucheur:iaFaucheur,cuirasse:iaCuirasse,colosse:iaColosse,repare:iaRepare};

/* ======================= les colères (Bible §17.31 et §17.32) =======================
   Un groupe frappé par le Pisteur, ET QUI LE SAIT, se met en colère jusqu'à sa mort (un golem tué d'un seul coup sans témoin : le groupe
   ne sait rien, il n'y a pas de colère). Chaque sorte de golem a la sienne ; les gros groupes les mélangent tout seuls.
   - tout le groupe est touché : la meute flaire la piste ; le garde se colle au dos de son javelot blessé ; le mortier bombarde à l'aveugle ;
     le bélier devient fou ; les autres suivent la meute s'il y en a une ;
   - il faut l'avoir frappé LUI (colereDe) : le faucheur devient un fantôme, le cuirassé une boule, le colosse sort sa chaîne. */
function facher(grp){
  if(grpColere[grp])return;
  grpColere[grp]=tReel;stats.coleres++;
  const fin=pisteBase+piste.length-1;
  for(const g of G){if(g.grp!==grp||g.etat==='mort')continue;g.colere=true;g.pi=fin;g.piT=tReel;g.excl=tReel+0.9;g.but=null;}
  sonColere(grp);
}
function colereDe(g){
  if(g.type==='faucheur'&&!g.furie){g.furie=true;g.fenetre=tReel+REG.faucheur.fenetre;}
  else if(g.type==='cuirasse')g.boule=true;
  else if(g.type==='colosse'&&!g.enrage){
    g.enrage=true;
  }
}
/* le javelot blessé que ce garde doit couvrir ; le garde qui couvre ce javelot */
function javelotACouvrir(g){
  let best=null,bd=1e9;
  for(const o of G){if(o.type!=='javelot'||o.grp!==g.grp||!vivant(o)||o.hp>=o.max||o.dort)continue;const d=hyp(o.x-g.x,o.y-g.y);if(d<bd){bd=d;best=o;}}
  return best;
}
function gardeDe(j){
  if(j.type!=='javelot')return null;
  for(const o of G)if(o.colle===j&&vivant(o)&&o.sonne<=0&&!o.dort&&hyp(o.x-j.x,o.y-j.y)<j.r+o.r+0.8)return o;
  return null;
}
function coller(g,j,dt){
  /* dos à dos : le garde se tient derrière le javelot et regarde derrière lui */
  const a=j.fa+Math.PI,L=j.r+g.r+0.12;let tx=j.x+Math.cos(a)*L,ty=j.y+Math.sin(a)*L;
  if(obsEn(tx,ty,g.r*0.8,false)||horsSalle(tx,ty,g.r)){
    for(const da of [1.2,-1.2,2.2,-2.2]){const x=j.x+Math.cos(a+da)*L,y=j.y+Math.sin(a+da)*L;if(!obsEn(x,y,g.r*0.8,false)&&!horsSalle(x,y,g.r)){tx=x;ty=y;break;}}
  }
  const d=hyp(g.x-tx,g.y-ty);
  if(d>1.6)allerBut(g,tx,ty,g.vit*1.25,dt,0.25);else if(d>0.15)allerVers(g,tx,ty,g.vit*1.25,dt);
  if(hyp(g.x-j.x,g.y-j.y)<j.r+g.r+0.7){
    g.colle=j;
    if(!g.voit){tourner(g,a,dt);g.regC=a+Math.sin(tReel*1.1+g.id*5)*0.7;}
  }
}
/* la meute en colère remonte la piste du Pisteur, le nez au sol, sans courir : dans l'ombre aussi */
function flairer(g,dt){
  const fin=pisteBase+piste.length-1;
  if(g.pi<pisteBase)g.pi=pisteBase;if(g.pi>fin)g.pi=fin;
  let c=piste[g.pi-pisteBase];
  /* il avance de caillou en caillou. Le Pisteur passe là où un golem ne passe pas (tout contre un mur, par-dessus un muret) :
     un caillou qu'il ne peut pas atteindre, ou qu'il n'atteint pas en trois secondes, il le saute et reprend la piste plus loin */
  while(g.pi<fin&&(hyp(g.x-c.x,g.y-c.y)<0.6||bloque[cel(c.x,c.y)]||tReel-g.piT>3)){g.pi++;c=piste[g.pi-pisteBase];g.piT=tReel;}
  if(hyp(g.x-c.x,g.y-c.y)>0.3)allerBut(g,c.x,c.y,REG.chien.flair*fV(g),dt,0.3);
  g.regC=g.fa+Math.sin(tReel*3+g.id*7)*0.35;
}
/* ceux qui n'ont pas de colère à eux suivent la meute qui flaire : elle les mène au Pisteur */
function suivreMeute(g,dt){
  let chef=null;
  for(const o of G)if(o.type==='chien'&&o.grp===g.grp&&o.colere&&vivant(o)&&o.sonne<=0&&!o.dort&&(!chef||o.pi>chef.pi))chef=o;
  if(!chef)return false;
  let bx=chef.x-Math.cos(chef.dirM)*1.7,by=chef.y-Math.sin(chef.dirM)*1.7;
  if(obsEn(bx,by,0.42,false)||horsSalle(bx,by,0.42)){bx=chef.x;by=chef.y;}
  if(hyp(g.x-bx,g.y-by)>0.6)allerBut(g,bx,by,Math.min(g.vit,REG.chien.flair*1.2)*fV(g),dt,0.4);else tourner(g,chef.fa,dt,0.5);
  g.regC=g.fa+Math.sin(tReel*0.9+g.id*5)*0.8;
  return true;
}
/* courir d'un coin de la salle à l'autre (le bélier fou, le fantôme qui cherche) */
function errer(g,dt,v){
  if(!g.but||tReel>g.butT||hyp(g.x-g.but.x,g.y-g.but.y)<0.9){const q=RONDES[(Math.random()*RONDES.length)|0];g.but={x:q.x,y:q.y};g.butT=tReel+9;g.ch=null;}
  allerBut(g,g.but.x,g.but.y,v,dt,0.6);
}
function mortierAveugle(g,dt){
  const M=REG.mortier;g.regC=g.fa+Math.sin(tReel*1.3+g.id*6)*1.2;
  if(g.cdS>0)return;
  /* un point au hasard autour de lui, jamais sur ses amis */
  for(let k=0;k<8;k++){
    const a=Math.random()*TAU,L=rnd(M.aveugleR[0],M.aveugleR[1]),x=g.x+Math.cos(a)*L,y=g.y+Math.sin(a)*L;
    if(horsSalle(x,y,0.6))continue;
    if(!cibleObusOk(x,y,g,0.5))continue;
    g.etat='tire';g.t=0;g.tirX=x;g.tirY=y;g.aveugle=true;
    return;
  }
  g.cdS=0.3;
}
function enColere(g,dt,d){
  switch(g.type){
    case 'chien':flairer(g,dt);return true;
    case 'mortier':return false;                              /* le mortier n'est plus lié à la colère de son groupe : il se déchaîne quand il VOIT le Pisteur (mortierDechaine) */
    case 'repare':return suivreMeute(g,dt);                   /* le réparateur n'a pas de colère : il suit */
    case 'belier':
      if(tReel-g.suT<2.5)return false;                        /* il sait où était le Pisteur à l'instant : il y va d'abord (son demi-tour lent) */
      errer(g,dt,g.vit*REG.belier.fou);tourner(g,g.dirM,dt);g.regC=g.fa;
      return true;
    default:return suivreMeute(g,dt);
  }
}
/* le faucheur frappé qu'on n'a pas fini : un fantôme. On le voit rôder, on ne peut pas le toucher. Dès que le Pisteur se montre,
   il fonce sur lui, surgit et fauche ; après son coup, il reste visible cinq secondes. */
function devenirFantome(g){
  g.fantome=true;g.zone=null;g.but=null;eclatOmbre(g.x,g.y,g.T.h*0.5);texte(g.x,g.y,g.T.h+0.5,"Il s'efface…",'#c8b6ff');son('fantome');
}
function fantome(g,dt,d){
  const F=REG.faucheur,versP=Math.atan2(P.y-g.y,P.x-g.x);
  if(!P.ombre&&P.etat!=='aterre'){
    g.regC=versP;
    if(d<2.5&&vue(g.x,g.y,P.x,P.y)){
      tourner(g,versP,dt);
      if(pPeutBouger()&&P.etat!=='saut'&&jeton()){g.fantome=false;g.fa=versP;g.reg=versP;eclatOmbre(g.x,g.y,g.T.h*0.5);son('fantome');debutFauche(g);}
      return;
    }
    allerBut(g,P.x,P.y,g.vit*F.vFantome,dt,1.2);tourner(g,g.dirM,dt);
  }else{
    errer(g,dt,g.vit*0.6);tourner(g,g.dirM,dt);g.regC=g.fa+Math.sin(tReel*0.8+g.id*5)*0.9;
  }
}

/* ======================= le 25 novembre à 22 h : la ruée, le mortier déchaîné, le réparateur, le sommeil, le sifflet ======================= */
/* Un golem frappé par le Pisteur, et pas tué : tout son groupe sait où est le Pisteur À CET INSTANT et se rue dessus (les autres groupes
   ne bougent pas). Ensuite, chacun ne sait que ce qu'il voit : si le Pisteur a déjà filé, ils ne trouvent personne… et la meute reprend sa piste. */
function ruer(g){
  const fin=pisteBase+piste.length-1;
  for(const o of G){
    if(o.grp!==g.grp||!vivant(o)||o.sonne>0||o.dort)continue;
    o.su.x=P.x;o.su.y=P.y;o.suT=tReel;o.bruit=false;o.ch=null;o.rue=tReel+REG.ruee;o.pi=fin;o.piT=tReel;o.leurre=null;
    if(o.mode!=='chasse'){o.mode='chasse';o.reagit=o.T.reac;o.excl=tReel+0.8;}
  }
}
/* LE MORTIER : dès qu'il voit le Pisteur de ses yeux, il se déchaîne, et il ne s'arrête plus jamais (même si le Pisteur disparaît).
   Il vise quand lui ou son groupe voit le Pisteur ; sinon il bombarde à l'aveugle, tout autour de lui. */
function dechainer(g){
  g.dechaine=true;g.excl=tReel+0.9;g.cdS=Math.min(g.cdS,0.2);son('dechaine');stats.dechaines++;
}
function mortierDechaine(g,dt,d){
  if(g.voit||(grpVoit[g.grp]&&tReel-g.suT<0.5)){
    const versP=Math.atan2(P.y-g.y,P.x-g.x);g.regC=versP;tourner(g,versP,dt);
    if(g.cdS<=0&&d>1.5&&pPeutBouger()){g.etat='tire';g.t=0;g.tirX=null;g.aveugle=false;son('zMortier');return;}
    if(d<3.5)allerVers(g,g.x-Math.cos(versP),g.y-Math.sin(versP),g.vit*fV(g),dt);
  }else mortierAveugle(g,dt);
}
/* Un obus blesse tout le monde, mais les golems en sortent toujours : le mortier ne tire jamais là où un des siens ne pourrait pas
   s'écarter à temps (un golem en plein geste). Celui qui est assommé ou endormi, il ne peut pas le savoir : celui-là prend l'obus. */
function cibleObusOk(x,y,de,marge){
  const M=REG.mortier;
  for(const o of G){
    if(o===de||!vivant(o)||o.fantome||o.sonne>0||o.dort)continue;
    const lim=M.rayon+o.r*0.7+0.3+(marge||0),d=hyp(o.x-x,o.y-y);
    if(d<lim&&(o.etat!=='normal'||o.z>0.1||marge))return false;
  }
  return true;
}
/* LA FLÈCHE QUI ENDORT : il dort pour de bon, jusqu'au premier coup */
function endormir(g){
  if(g.etat==='roule'||g.etat==='ramasse'){g.etat='normal';}
  g.dort=true;g.zone=null;g.z=0;g.etat='normal';g.t=0;g.voit=false;g.rem=0;g.hes=0;g.lim=null;g.sonne=0;g.reveil=false;g.mode='ronde';g.colle=null;g.leurre=null;g.rue=-9;g.bouge=false;
  texte(g.x,g.y,g.T.h+0.6,'Zzz…','#ffe08a');etincelles(g.x,g.y,g.T.h*0.8,'#ffe08a',8);stats.endormis++;
}
/* LE SIFFLET : un bruit ailleurs dans la salle. Tout le groupe du golem visé part voir, loin des autres groupes et loin du Pisteur. */
function siffler(g){
  const C=REG.cartes.sifflet;let best=null,bs=-1e9;
  let gx=0,gy=0,n=0;for(const o of G)if(o.grp===g.grp&&vivant(o)){gx+=o.x;gy+=o.y;n++;}gx/=n;gy/=n;
  for(const q of RONDES){
    const dG=hyp(q.x-gx,q.y-gy);if(dG<C.loin)continue;
    let dA=99;for(const o of G)if(vivant(o)&&o.grp!==g.grp)dA=Math.min(dA,hyp(o.x-q.x,o.y-q.y));
    const s=Math.min(dA,9)+Math.min(hyp(q.x-P.x,q.y-P.y),9)*0.8+Math.min(dG,14)*0.4;
    if(s>bs){bs=s;best=q;}
  }
  if(!best)for(const q of RONDES){const s=hyp(q.x-gx,q.y-gy);if(s>bs){bs=s;best=q;}}
  const L={x:best.x,y:best.y,t:tReel+C.duree,grp:g.grp};
  for(const o of G){
    if(o.grp!==g.grp||!vivant(o)||o.dort||o.sonne>0||o.type==='colosse')continue;
    o.leurre=L;o.mode='ronde';o.ch=null;o.bruit=false;o.reagit=o.T.reac+0.2;o.excl=0;o.fouilleT=0;o.su.x=L.x;o.su.y=L.y;
  }
  parts.push({k:'note',x:best.x,y:best.y,z:1.2,ox:0,oy:0,vie:2.2,max:2.2});son('sifflet');stats.siffles++;
  leurres.push(L);
}
let leurres=[];
function leurrer(g,dt){
  const L=g.leurre;
  if(tReel>=L.t){g.leurre=null;g.ch=null;return false;}
  if(hyp(g.x-L.x,g.y-L.y)>1.8){
    allerBut(g,L.x,L.y,g.vit*0.8*fV(g),dt,1.2);g.regC=g.fa;
  }else{
    /* arrivé : il cherche autour de lui, à gauche, à droite, derrière */
    g.fouilleT+=dt;const k=Math.floor(g.fouilleT/1.3)%4;
    tourner(g,g.id*6+[0,1.6,3.1,4.7][k],dt,0.6);g.regC=g.fa;
  }
  return true;
}
/* LE RÉPARATEUR : il ne se bat pas. Dès qu'un golem de son groupe est blessé, il va se pencher dessus : trente points rendus toutes les
   trois secondes. Penché, il ne regarde rien d'autre : c'est le moment de le cueillir. L'erreur du joueur, c'est de laisser un blessé
   derrière lui ; sa réponse, c'est de tuer le réparateur en premier. */
function patientDe(g){
  let best=null,bd=1e9;
  for(const o of G){
    if(o===g||o.grp!==g.grp||!vivant(o)||o.hp>=o.max||o.etat==='roule'||o.etat==='ramasse'||o.z>0.2)continue;
    const dd=hyp(o.x-g.x,o.y-g.y)-(g.soin===o?1.5:0);if(dd<bd){bd=dd;best=o;}
  }
  return best;
}
function reparer(g,dt){
  const R=REG.repare,o=patientDe(g);
  if(!o){g.soin=null;g.soinT=0;return false;}
  if(g.soin!==o){g.soin=o;g.soinT=0;}
  const dd=hyp(o.x-g.x,o.y-g.y),L=g.r+o.r+R.portee;
  if(dd>L){allerBut(g,o.x,o.y,g.vit*fV(g),dt,L*0.85);g.regC=g.fa;return true;}
  g.penche=true;const a=Math.atan2(o.y-g.y,o.x-g.x);tourner(g,a,dt);g.regC=a;g.soinT+=dt;
  if(g.soinT>=R.T){
    g.soinT=0;const av=o.hp;o.hp=Math.min(o.max,o.hp+R.soin);stats.repares+=o.hp-av;g.tFrappe=tReel;
    texte(o.x,o.y,o.T.h+0.4,'+'+(o.hp-av),'#9fe6c0');etincelles(o.x,o.y,o.T.h*0.5,'#9fe6c0',10);son('soin',o.x,o.y);
  }
  return true;
}
function iaRepare(g,dt,d){
  /* il voit le Pisteur : il recule, c'est tout */
  const versP=Math.atan2(P.y-g.y,P.x-g.x);g.regC=versP;tourner(g,versP,dt);
  if(g.etat==='recup'){if(g.t>=g.recup){g.etat='normal';g.t=0;}return;}
  if(d<5){const x0=g.x,y0=g.y;allerVers(g,g.x-Math.cos(versP),g.y-Math.sin(versP),g.vit*0.85*fV(g),dt);pousserHors(g,g.r,false);
    if(hyp(g.x-x0,g.y-y0)<g.vit*dt*0.3){const s=g.id>0.5?1:-1;allerVers(g,g.x-Math.sin(versP)*s,g.y+Math.cos(versP)*s,g.vit*0.85*fV(g),dt);}}
}

/* ======================= tous les golems, image après image ======================= */
function majGolems(dt){
  for(const g of G){
    sonSrc=g;                                               /* (son.js : les sons de son tour partent de lui) */
    g.t+=dt;g.cd-=dt;g.cdS-=dt;g.cdM-=dt;if(g.flash>0)g.flash=Math.max(0,g.flash-dt*6);
    if(g.etat==='mort')continue;
    g.colle=null;g.penche=false;
    if(g.etat==='entre'){
      allerVers(g,g.tx,g.ty,Math.max(2.4,g.vit),dt);g.fa=Math.atan2(g.ty-g.y,g.tx-g.x);g.reg=g.fa;g.regC=g.fa;g.bouge=true;
      if(hyp(g.x-g.tx,g.y-g.ty)<0.12){g.etat='normal';g.t=0;}
      continue;
    }
    if(g.sonne>0){g.sonne-=dt;g.bouge=false;if(g.sonne<=0)reveiller(g);continue;}       /* sonné : il ne bouge pas, ne crie pas, ne sort pas du rouge */
    if(g.dort){g.bouge=false;g.zone=null;continue;}                                   /* endormi par la flèche : il ne voit rien, n'entend rien, jusqu'au premier coup */
    if(g.furie&&!g.fantome&&g.etat==='normal'&&tReel>g.fenetre)devenirFantome(g);
    const avant=g.marche,d=hyp(P.x-g.x,P.y-g.y);let j=null;
    if(PH2.danse&&p2Danse(g,dt)){}   /* (phase 2, tiers 3 : la danse des anneaux) */
    else if(g.etat!=='normal')IA[g.type](g,dt,d);                 /* un geste commencé va jusqu'au bout */
    else if(g.boule)debutRamasse(g);                         /* le cuirassé en colère ne marche plus : il roule */
    else if(g.fantome)fantome(g,dt,d);
    else if(fuirRouge(g,dt)){}
    else if(g.type==='repare'&&reparer(g,dt)){}             /* un blessé dans son groupe : il y va, se penche dessus, et ne regarde plus rien d'autre */
    else if(g.reagit>0){
      /* plus il est gros, plus il met de temps à réagir */
      g.reagit-=dt;const a=Math.atan2(g.su.y-g.y,g.su.x-g.x);g.regC=a;if(!g.T.raide)tourner(g,a,dt,0.35);
    }
    else if(g.type==='dalle'&&g.colere&&(j=javelotACouvrir(g))){coller(g,j,dt);if(g.voit&&g.colle)iaDalle(g,dt,d);}
    else if(g.type==='mortier'&&g.dechaine)mortierDechaine(g,dt,d);        /* il a vu le Pisteur une fois : il ne s'arrête plus */
    else if(g.voit)IA[g.type](g,dt,d);
    else if(g.mode==='chasse'&&(tReel<g.rue||grpVoit[g.grp]))chasseSansVue(g,dt);      /* un des siens vient d'être frappé, ou voit le Pisteur : il fonce (avant toute colère) */
    else if(g.leurre&&leurrer(g,dt)){}                       /* le coup de sifflet : il est parti voir */
    else if(g.colere&&enColere(g,dt,d)){}
    else if(g.mode==='chasse')chasseSansVue(g,dt);
    else if(g.mode==='fouille')fouille(g,dt);
    else ronde(g,dt);
    /* le regard : il rattrape la direction voulue en douceur (le corps peut tourner d'un coup, le regard balaie) */
    { const lim=g.T.raide?0:1.25,c=g.fa+clamp(ang(g.regC-g.fa),-lim,lim),dr=ang(c-g.reg),v=REG.regard*(g.voit?2:1)*dt;g.reg=ang(g.reg+clamp(dr,-v,v)); }
    g.bouge=g.marche!==avant;
  }
  sonSrc=null;
  const libre=g=>!vivant(g)||g.z>0.1||g.etat==='charge'||g.etat==='roule'||g.fantome;
  for(let i=0;i<G.length;i++){const a=G[i];if(libre(a))continue;
    for(let j=i+1;j<G.length;j++){const b=G[j];if(libre(b))continue;
      const dx=b.x-a.x,dy=b.y-a.y,d=hyp(dx,dy),m=a.r+b.r;
      if(d<m&&d>1e-4){
        /* ils s'écartent, et glissent un peu de côté : deux golems face à face ne restent pas bloqués nez à nez */
        const k=(m-d)/2,wa=a.type==='colosse'||a.sonne>0||a.dort?0.15:1,wb=b.type==='colosse'||b.sonne>0||b.dort?0.15:1,ux=dx/d,uy=dy/d,gl=0.45;
        a.x-=(ux-uy*gl)*k*wa;a.y-=(uy+ux*gl)*k*wa;b.x+=(ux-uy*gl)*k*wb;b.y+=(uy+ux*gl)*k*wb;}
    }}
  for(const g of G){if(vivant(g)&&g.z<=0.1&&g.etat!=='charge'&&g.etat!=='roule')pousserHors(g,g.r,false);}
  G=G.filter(g=>!(g.etat==='mort'&&g.t>0.6));
}

/* ===== vagues ===== */
/* ======================= ce qui vole : les javelots, les obus ======================= */
const porte=[0,0],alerte=[0,0],alerteT=[0,0];   /* les deux portes : ouverte (de 1 à 0), l'œil allumé, et le temps qu'il lui reste à l'être */
function majProjectiles(dt){
  /* le javelot vole vraiment : plus on est loin, plus on a de temps. Un mur l'arrête ; il blesse le premier qu'il touche, golems compris. */
  for(const j of javs){
    const n=Math.ceil(j.v*dt/0.15);
    for(let s=0;s<n&&!j.fini;s++){
      j.x+=Math.cos(j.a)*j.v*dt/n;j.y+=Math.sin(j.a)*j.v*dt/n;j.L+=j.v*dt/n;
      if(hyp(P.x-j.x,P.y-j.y)<0.48&&!j.passe){
        if(blesserP(REG.javelot.lancer,{sonne:REG.javelot.sonne,sx:j.x-Math.cos(j.a),sy:j.y-Math.sin(j.a),nom:'javelot'})){j.fini=true;eclatsBois(j.x,j.y);
          break;}
        j.passe=true;
      }
      let tg=null;for(const g of G){if(g===j.de||!vivant(g))continue;if(hyp(g.x-j.x,g.y-j.y)<g.r+0.2){tg=g;break;}}
      if(tg){blesserG(tg,REG.javelot.lancer,'rouge');j.fini=true;eclatsBois(j.x,j.y);break;}
      if(j.L>18||horsSalle(j.x,j.y,0.15)||obsEn(j.x,j.y,0.05,false)){j.fini=true;eclatsBois(j.x,j.y);break;}
    }
  }
  javs=javs.filter(j=>!j.fini);
  for(const o of obus){
    o.t+=dt;
    if(o.t>=o.dur&&!o.fini){
      o.fini=true;son('impact',o.x1,o.y1);secousse(5);etincelles(o.x1,o.y1,0.2,'#ff8a3a',14);poussiere(o.x1,o.y1,1.4);parts.push({k:'onde',x:o.x1,y:o.y1,z:0,ox:0,oy:0,vie:.3,max:.3,s:1.3});
      /* l'obus blesse tout le monde… mais les golems en sortent toujours à temps (fuirRouge), et le mortier ne tire pas là où un des siens
         est coincé (cibleObusOk). Celui qui ne PEUT PAS sortir, parce que le Pisteur l'a assommé ou endormi, celui-là le prend. */
      { const z={k:'cercle',x:o.x1,y:o.y1,r:o.r};
        if(dansZone(z,P.x,P.y,0.25))blesserP(REG.mortier.obus,{sx:o.x0,sy:o.y0,nom:'obus'});
        for(const q of G){if(q===o.de||!vivant(q)||!(q.sonne>0||q.dort))continue;if(dansZone(z,q.x,q.y,q.r*0.5))blesserG(q,REG.mortier.obus,'rouge');} }
    }
  }
  obus=obus.filter(o=>!o.fini);
}

/* ======================= les vagues (Bible §17.36 à §17.38) : version 8, des combinaisons beaucoup plus dures, sans toucher aux points de vie =======================
   Un groupe (une ligne « m ») reste ensemble : ce que l'un voit, tous le savent ; les autres groupes ne savent rien.
   Romain, 25 novembre, 22 h : des meutes de trois rôdeurs au plus, parfois deux (quatre, c'était répétitif) ; un nouveau golem, le
   réparateur, toujours au milieu d'un groupe ; des combinaisons « vraiment très compliquées à gérer », que les trois cartes dorées
   aident à dénouer. Chaque vague dure a son nœud, et chaque nœud a sa clé… mais la vague se finit aussi sans carte.
   LES RENFORTS (Romain, 26 novembre, à la voix : « à chaque fois qu'on a tué une bande, il y a l'autre qui arrive […] pour qu'il y ait
   toujours du monde », dans toutes les vagues, dès la première) : les groupes sans « apres » entrent au début de la vague ; les groupes
   « apres » attendent en réserve, et dès qu'UNE bande est entièrement tombée, le suivant entre (avec ceux qui le suivent et portent
   « avec ») : il y a toujours autant de bandes dans la salle, tant qu'il en reste en réserve. Avant chaque bande : le cor des
   renforts, l'œil de sa porte s'allume, et elle sort deux secondes après (DELAI_RENFORT). Elle arrive comme les autres : si le
   Pisteur est caché, elle ne le voit pas.
   Dans « m », le premier de la liste marche devant. « ri » : où le groupe commence sa ronde (deux groupes sur la même route marchent
   l'un près de l'autre). */
const ROUTES=MO.routes;   /* (le temple : salle/generer.py) */
const M=(...m)=>m;
const VAGUES=[
  /* 1. apprendre en jouant (plus aucun texte, 25 novembre, 23 h) : un rôdeur tout seul, puis deux. Rien d'autre : c'est ici qu'on
        découvre l'ombre, l'embuscade, la flèche rouge du plaquage et la dague */
  {nom:'Les rôdeurs',
    groupes:[{porte:'p1',route:'C',m:M('chien')},{apres:1,porte:'p2',route:'B',m:M('chien','chien')}]},
  /* 2. un groupe soudé : touche l'un sans le tuer, tous te foncent dessus. D'abord le javelot et son garde, seuls ; puis un javelot
        avec son rôdeur (l'un te court dessus pendant que l'autre vise) */
  {nom:'Le javelot et son garde',
    groupes:[{porte:'p1',route:'C',m:M('dalle','javelot')},{apres:1,porte:'p2',route:'E',m:M('chien','javelot')}]},
  /* 3. le réparateur : laisser un blessé derrière soi, c'est tout refaire */
  {nom:'Le réparateur',
    groupes:[{porte:'p1',route:'F',m:M('faucheur','chien','repare','chien')},{apres:1,porte:'p2',route:'C',m:M('dalle','javelot','repare')}]},
  /* 4. deux groupes collés l'un à l'autre (le nœud du sifflet) */
  {nom:'Deux bandes pour une',
    groupes:[{porte:'p1',route:'F',m:M('belier','javelot')},{porte:'p2',route:'F',ri:5,m:M('chien','chien','chien')}]},
  /* 5. le garde qui charge, mêlé au faucheur (le nœud de Romain : la charge te colle pendant que la faux se lève) */
  {nom:'Le garde et le faucheur',
    groupes:[{porte:'p1',route:'C',m:M('dalle','faucheur','javelot')},{porte:'p2',route:'D',m:M('chien','chien')}]},
  /* 6. la batterie (le nœud de Romain : trois mortiers, deux gardes devant) */
  {nom:'La batterie',
    groupes:[{porte:'p1',m:M({t:'mortier',poste:[11.6,5.8],a:0.6},{t:'mortier',poste:[14.2,5.6],a:2.5},{t:'mortier',poste:[12.9,7.6],a:1.57},{t:'dalle',poste:[11.3,9.9],a:1.57},{t:'belier',poste:[14.5,9.9],a:1.57})},
      {porte:'p2',route:'B',m:M('chien','chien')}]},
  /* 7. trois groupes, trois colères : deux brutes réparées, la boule et son javelot, une meute */
  {nom:'Le rouleau',
    groupes:[{porte:'p1',route:'F',m:M('belier','repare','faucheur')},{porte:'p2',route:'B',m:M('cuirasse','javelot')},{porte:'p1',route:'D',m:M('chien','chien')}]},
  /* 8. le colosse, avec son réparateur : il faut tuer le petit AVANT de toucher au gros */
  {nom:'Le colosse',
    groupes:[{porte:'p1',route:'F',m:M('belier','repare','belier')},{porte:'p2',route:'E',m:M('chien','chien','chien')},{apres:1,porte:'p1',route:'C',m:M('colosse','repare')},{apres:1,avec:1,porte:'p2',m:M({t:'mortier',poste:[22.6,3.6],a:2.2})}]}
];
const CRIS=['Allez, allez !','Trouvez-le !','Attrapez-moi ça !','Écrasez-le !','Débusquez-le !'];
let grpN=0,groupesFaits=0,renforts=[],debutFait=false;
const DELAI_RENFORT=2.0;
function apparaitre(type,ou,spec,i){
  let x,y,tx,ty;
  if(ou==='g'){x=-0.8;y=9.4;tx=1.6;ty=9.4+rnd(-0.6,0.6);}
  else if(ou==='d'){x=RW+0.8;y=9.4;tx=RW-1.6;ty=9.4+rnd(-0.6,0.6);}
  else{const pt=MO.portes[ou==='p1'?0:1],px0=pt[0];x=px0+rnd(-0.3,0.3);y=pt[1];tx=px0+(i%3-1)*0.9;ty=pt[1]+2.8+Math.floor(i/3)*0.7;porte[ou==='p1'?0:1]=1;}
  const g=nouveauGolem(type,x,y,tx,ty,spec);G.push(g);                     /* (version 11 : le portail a ses sons à lui, son.js : majSon) */return g;
}
function lancerGroupe(gr){
  const id=++grpN,route=gr.route?ROUTES[gr.route].filter(q=>!bloque[cel(q[0],q[1])]):null;
  /* les renforts : Grosbec grogne derrière la porte (version 10 : plus de cor), l'œil de la porte s'allume ; la bande sort deux secondes après */
  const pi=gr.porte==='p1'?0:gr.porte==='p2'?1:-1;
  son('renfort',pi>=0?MO.portes[pi][0]:RW/2,1.3);if(pi>=0){alerteT[pi]=Math.max(alerteT[pi],DELAI_RENFORT+(gr.m.length-1)*0.5+0.25);}
  gr.m.forEach((m,i)=>{
    const o=typeof m==='string'?{t:m}:m;
    file.push({quand:phaseT+DELAI_RENFORT+i*0.5,type:o.t,ou:gr.porte,i,spec:{grp:id,route:o.poste?null:route,ri:gr.ri||0,poste:o.poste,a:o.a}});
  });
  renforts.push({id,morte:false});
}
function demarrerVague0(i){
  vague=i;phase='vague';phaseT=0;file=[];tVague=0;groupesFaits=0;renforts=[];debutFait=false;dernierPlaquage=-9;
  /* la vie ne remonte plus entre les vagues : une barre et cinq bandages pour tout le combat */
  P.lentT=0;if(BLOQUE[P.etat]){P.etat='libre';P.t=0;}
  if(OBS.some(o=>o.plantee)){OBS=OBS.filter(o=>!o.plantee);majGrille();}
  javs=[];obus=[];leurres=[];
  /* on garde ce qu'il a en commençant cette vague : à terre, il pourra repartir d'ici */
  sauves[i]={hp:P.hp,bandages:P.bandages,cartes:Object.assign({},P.cartes)};
  const V=VAGUES[i];bandeau={a:`Vague ${i+1} / ${VAGUES.length}`,b:V.nom,t:tReel};majBoutons();
}
function majVagues0(dt){
  phaseT+=dt;
  for(let i=0;i<2;i++){alerteT[i]-=dt;alerte[i]=alerteT[i]>0?Math.min(1,alerte[i]+dt*5):Math.max(0,alerte[i]-dt*2.5);}   /* l'œil des portes */
  for(const s of file)if(!s.fait&&phaseT>=s.quand){s.fait=true;apparaitre(s.type,s.ou,s.spec,s.i);}
  file=file.filter(s=>!s.fait);
  if(essai)return;                                    /* une scène d'essai : pas de vague */
  if(phase==='vague'){
    tVague+=dt;
    const V=VAGUES[vague];
    /* au début de la vague : toutes les bandes qui ne sont pas en réserve sont annoncées ensemble */
    if(!debutFait&&phaseT>=0.5){debutFait=true;while(groupesFaits<V.groupes.length&&!V.groupes[groupesFaits].apres)lancerGroupe(V.groupes[groupesFaits++]);}
    /* dès qu'une bande est entièrement tombée, la suivante de la réserve est annoncée (et celles qui entrent « avec » elle) */
    for(const b of renforts){
      if(b.morte||G.some(g=>g.grp===b.id&&g.etat!=='mort')||file.some(s=>s.spec.grp===b.id))continue;
      b.morte=true;
      if(groupesFaits<V.groupes.length){lancerGroupe(V.groupes[groupesFaits++]);while(groupesFaits<V.groupes.length&&V.groupes[groupesFaits].avec)lancerGroupe(V.groupes[groupesFaits++]);}
    }
    if(debutFait&&groupesFaits>=V.groupes.length&&phaseT>1.5&&!file.length&&!G.some(g=>g.etat!=='mort')){
      phase='fin';phaseT=0;stats.vieFin.push(Math.ceil(P.hp));sortirOmbre('fin');majBoutons();
      texte(P.x,P.y,2.3,'Vague nettoyée !','#9fe6c0');son('choix');
    }
  }else if(phase==='fin'&&phaseT>2.4){
    phase='';
    if(vague+1<VAGUES.length)demarrerVague(vague+1);else victoire();
  }
}
function passerVague0(){for(const g of G)if(g.etat!=='mort'){g.etat='mort';g.t=0;g.zone=null;}file=[];groupesFaits=VAGUES[vague].groupes.length;debutFait=true;for(const b of renforts)b.morte=true;javs=[];obus=[];}

/* ======================= les particules ======================= */
function secousse(a){sec=Math.max(sec,a);}
function etincelles(x,y,z,c,n){for(let i=0;i<n;i++){const a=Math.random()*TAU,v=rnd(80,260);parts.push({k:'e',x,y,z,sx:Math.cos(a)*v,sy:Math.sin(a)*v-60,ox:0,oy:0,vie:rnd(.2,.45),max:.45,c});}}
function poussiere(x,y,s){for(let i=0;i<5;i++)parts.push({k:'p',x:x+rnd(-0.4,0.4)*s,y:y+rnd(-0.2,0.2)*s,z:0,sx:rnd(-30,30),sy:rnd(-30,-6),ox:0,oy:0,vie:rnd(.4,.8),max:.8,s:rnd(6,12)*s});}
function cailloux(g){const n=g.type==='colosse'?30:14,sz=g.type==='colosse'?1.8:1,acier=g.T.armure;for(let i=0;i<n;i++){const a=rnd(-Math.PI,0),v=rnd(60,220);parts.push({k:'c',x:g.x+rnd(-0.3,0.3),y:g.y+rnd(-0.2,0.2),z:g.T.h*0.5,sx:Math.cos(a)*v,sy:Math.sin(a)*v-60,ox:0,oy:0,sol:rnd(-4,8),vie:rnd(1.4,2.2),max:2.2,s:rnd(4,9)*sz,r:Math.random()*6,vr:rnd(-8,8),c:acier?(Math.random()<.5?'#aab8c6':'#5a6674'):Math.random()<.25?'#8a6a30':Math.random()<.5?'#3a3d45':'#4f545e'});}parts.push({k:'tas',x:g.x,y:g.y,z:0,ox:0,oy:0,s:sz,vie:3.5,max:3.5});}
function eclatBrise(x,y,z,s){for(let i=0;i<16*s;i++){const a=Math.random()*TAU,v=rnd(100,320);parts.push({k:'cr',x,y,z,sx:Math.cos(a)*v,sy:Math.sin(a)*v,ox:0,oy:0,vie:rnd(.3,.6),max:.6,s:rnd(3,5)});}parts.push({k:'onde',x,y,z,ox:0,oy:0,vie:.35,max:.35,s});}
function eclatOmbre(x,y,z){for(let i=0;i<12;i++){const a=Math.random()*TAU,v=rnd(40,150);parts.push({k:'o',x,y,z,sx:Math.cos(a)*v,sy:Math.sin(a)*v*0.6-30,ox:0,oy:0,vie:rnd(.3,.6),max:.6,s:rnd(5,11)});}}
function eclatsBois(x,y){for(let i=0;i<8;i++){const a=Math.random()*TAU,v=rnd(60,200);parts.push({k:'c',x,y,z:0.9,sx:Math.cos(a)*v,sy:Math.sin(a)*v-50,ox:0,oy:0,sol:rnd(18,28),vie:1,max:1,s:rnd(3,6),r:Math.random()*6,vr:rnd(-10,10),c:'#8a6236'});}son('casse',x,y);}
let texteN=0,texteT=-9;
function texte(x,y,z,t,c){if(tReel-texteT>0.35)texteN=0;texteT=tReel;parts.push({k:'t',x,y,z,ox:0,oy:-(texteN++%3)*18,t,c,vie:1.15,max:1.15});}
function majParts(dt){
  for(const q of parts){
    q.vie-=dt;
    if(q.k==='c'){q.sy+=650*dt;q.ox+=q.sx*dt;q.oy+=q.sy*dt;q.r+=q.vr*dt;const sol=(q.z*ZH)+q.sol;if(q.oy>sol){q.oy=sol;q.sy*=-0.25;q.sx*=0.5;q.vr*=0.5;}}
    else if(q.k==='e'||q.k==='cr'||q.k==='p'||q.k==='o'){q.ox+=q.sx*dt;q.oy+=q.sy*dt;q.sx*=0.92;q.sy*=0.92;if(q.k==='e')q.sy+=220*dt;}
    else if(q.k==='t')q.oy-=30*dt;
  }
  parts=parts.filter(q=>q.vie>0);if(parts.length>380)parts.splice(0,parts.length-380);
}

/* ===== vue ===== */
/* ======================= ce qu'on voit (combat du Pisteur en 3D, 2 décembre) =======================
   La salle, le Pisteur et les golems sont dessinés en 3D par la page de l'essai (essai3d.js, mode « combat » : window.COMBAT) :
   elle lit l'état du jeu dans window.JEU. Ici, deux dessins à plat, avec le code du jeu 2D :
   - LE SOL (sx) : une grande image vue de haut (FT points par pas) où l'on dessine les zones rouges, les regards des golems, la piste,
     les anneaux ; la 3D la pose sur le sol peint (cachée par ce qui est devant) ;
   - PAR-DESSUS (cx, le canevas #jeu, transparent) : la vie, les bandages, les marques au-dessus des golems, les textes, le pouce. */
const can=$('jeu'),cx=can.getContext('2d');
let S=1,Ws=900,Hs=410,camX=0,camY=0,insetG=0,insetD=0;
const FIN=[1.5e6,0.95e6,0.6e6,0.42e6];let finesse=0,vitesseApp=0;
function mesurerAppareil(){const t0=performance.now();let n=0;while(performance.now()-t0<40){champ(17,10);n++;}vitesseApp=n;}
const sonde=document.createElement('div');sonde.style.cssText='position:fixed;left:0;top:0;width:1px;height:1px;visibility:hidden;padding-left:env(safe-area-inset-left);padding-right:env(safe-area-inset-right)';document.body.appendChild(sonde);
function taille(){
  const vw=innerWidth,vh=innerHeight;
  Hs=vw/vh*410<620?620*vh/vw:410;
  const dpr=Math.min(devicePixelRatio||1,2);can.width=Math.max(1,Math.round(vw*dpr));can.height=Math.max(1,Math.round(vh*dpr));S=can.height/Hs;Ws=can.width/S;
  const cs=getComputedStyle(sonde);insetG=(parseFloat(cs.paddingLeft)||0)*Hs/vh;insetD=(parseFloat(cs.paddingRight)||0)*Hs/vh;
  verifTourne();
}
function verifTourne(){const t=innerHeight>innerWidth*1.05;if(t!==tourne){tourne=t;$('tourne').classList.toggle('on',t);dernier=performance.now();}}
addEventListener('resize',taille);addEventListener('orientationchange',()=>setTimeout(taille,200));
/* ce que l'ancien jeu préparait (le décor, les images des golems) : ici, c'est la 3D qui charge (window.V3PRET) */
const Salle={pret:true,SB:1,adapter(){},preparer(s,ok){ok&&ok();},TORCHES:[],LAMPES:[],portes:[]};
const PS={get essentiel(){return !!window.V3PRET;},get avance(){return window.V3AVANCE||0;},complet:true,lancer(){},rythme(){},dessiner(){return true;}},S0=null;
const GS={regler(){},prevoir(){},precuire(){},file:null,image(){return null;},ombre(){return null;}};
function preparerImages(){}
/* un point du jeu (X, Y, hauteur) → l'écran, en points (Ws × Hs) ; null s'il est derrière la caméra */
function scr(X,Y,z){const V=window.V3;if(!V)return null;const e=V.ecran(X-DX,Y,z||0);if(!e)return null;return [e.x*Ws/innerWidth,e.y*Hs/innerHeight];}
function visible(X,Y,m){return X>-m&&X<Ws+m&&Y>-m&&Y<Hs+m;}
/* (Romain : « un golem que le joueur n'a pas sous les yeux ne voit pas le Pisteur ») : l'écran tel qu'il se pose autour du Pisteur immobile */
function margeEcran(x,y){const V=window.V3;if(!V||!V.surEcran)return -1;const e=V.surEcran(x-DX,y,P.x-DX,P.y),X=e[0]*Ws,Y=e[1]*Hs;return Math.min(X,Ws-X,Y-20,Hs+16-Y);}
function majCamera(){}
const ligne=(a,b,c,d)=>{cx.beginPath();cx.moveTo(a,b);cx.lineTo(c,d);cx.stroke();};
const disque=(x,y,r)=>{cx.beginPath();cx.arc(x,y,Math.max(0.1,r),0,TAU);cx.fill();};
const ovale=(x,y,rx,ry)=>{cx.beginPath();cx.ellipse(x,y,Math.max(0.1,rx),Math.max(0.1,ry),0,0,TAU);cx.fill();};
function polyE(pts,f,s){cx.beginPath();for(let i=0;i<pts.length;i++)i?cx.lineTo(pts[i][0],pts[i][1]):cx.moveTo(pts[i][0],pts[i][1]);cx.closePath();if(f){cx.fillStyle=f;cx.fill();}if(s){cx.strokeStyle=s;cx.stroke();}}
const RG='rgba(255,46,34,';

/* ======================= le sol : une image vue de haut, posée par la 3D sur le sol peint ======================= */
const FT=24,LW=FT/46*1.3,solC=document.createElement('canvas');solC.width=Math.round((MO.cnx*MO.cpas)*FT);solC.height=Math.round((MO.cny*MO.cpas)*FT);
const sx=solC.getContext('2d',{willReadFrequently:true});   /* (5 décembre au soir : ce dessin est renvoyé à la carte graphique à chaque image ; gardé en mémoire ordinaire, il n'a plus à en être relu d'abord — mesuré : 6 ms par image de moins sur l'ordinateur d'essai) */
const fx=X=>(X-CX0)*FT,fy=Y=>(Y-CY0)*FT;
const sdisque=(x,y,r)=>{sx.beginPath();sx.arc(x,y,Math.max(0.1,r),0,TAU);sx.fill();};
const sovale=(x,y,rx,ry)=>{sx.beginPath();sx.ellipse(x,y,Math.max(0.1,rx),Math.max(0.1,ry),0,0,TAU);sx.fill();};
const sligne=(a,b,c,d)=>{sx.beginPath();sx.moveTo(a,b);sx.lineTo(c,d);sx.stroke();};
function solPoly(pts){sx.beginPath();for(let i=0;i<pts.length;i++){const X=fx(pts[i][0]),Y=fy(pts[i][1]);i?sx.lineTo(X,Y):sx.moveTo(X,Y);}sx.closePath();}
function solRect(x,y,a,u0,u1,l){const c=Math.cos(a),s=Math.sin(a),h=l/2;return [[x+c*u0+s*h,y+s*u0-c*h],[x+c*u1+s*h,y+s*u1-c*h],[x+c*u1-s*h,y+s*u1+c*h],[x+c*u0-s*h,y+s*u0+c*h]];}
function solEll(x,y,r){sx.beginPath();sx.ellipse(fx(x),fy(y),Math.max(0.1,r*FT),Math.max(0.1,r*FT),0,0,TAU);}
/* une zone rouge : le contour (plus vif quand elle s'est figée), et dedans le remplissage qui dit quand le coup tombe */
function zoneRemplie(fondF,dedansF,fige){
  fondF();sx.fillStyle=RG+(fige?'.30)':'.2)');sx.fill();
  sx.strokeStyle=fige?((((tReel*14)|0)%2)?'rgba(255,226,190,.95)':RG+'1)'):RG+'.85)';sx.lineWidth=(fige?3.4:2.4)*LW;sx.stroke();
  dedansF();sx.fillStyle=RG+'.45)';sx.fill();
}
function dessinerZone(z){
  const p=clamp(z.p,0,1);sx.lineJoin='round';
  if(z.k==='cercle'){zoneRemplie(()=>solEll(z.x,z.y,z.r),()=>solEll(z.x,z.y,z.r*p),z.fige);}
  else if(z.k==='cone'){
    const secteur=R=>{const pts=[[z.x,z.y]];for(let i=0;i<=16;i++){const a=z.a-z.h+2*z.h*i/16;pts.push([z.x+Math.cos(a)*R,z.y+Math.sin(a)*R]);}solPoly(pts);};
    zoneRemplie(()=>secteur(z.R),()=>secteur(z.R*p),z.fige);
  }else if(z.k==='demi'){
    const n=z.lim?z.lim.length:25,secteur=k=>{const pts=[[z.x,z.y]];for(let i=0;i<n;i++){const a=z.a-Math.PI/2+Math.PI*i/(n-1),R=(z.lim?z.lim[i]:z.R)*k;pts.push([z.x+Math.cos(a)*R,z.y+Math.sin(a)*R]);}solPoly(pts);};
    zoneRemplie(()=>secteur(1),()=>secteur(p),z.fige);
  }else if(z.k==='anneau'){
    const X=fx(z.x),Y=fy(z.y),ann=(a,b)=>{sx.beginPath();sx.ellipse(X,Y,b*FT,b*FT,0,0,TAU);sx.moveTo(X+a*FT,Y);sx.ellipse(X,Y,a*FT,a*FT,0,0,TAU,true);};
    zoneRemplie(()=>ann(z.r0,z.r1),()=>ann(z.r0,z.r0+(z.r1-z.r0)*p),z.fige);
  }else if(z.k==='croix'){
    const bras=L=>{sx.beginPath();for(const q of [0,Math.PI/2]){const r=solRect(z.x,z.y,z.a+q,-L,L,z.l);sx.moveTo(fx(r[0][0]),fy(r[0][1]));for(let i=1;i<4;i++)sx.lineTo(fx(r[i][0]),fy(r[i][1]));sx.closePath();}};
    zoneRemplie(()=>bras(z.L),()=>bras(Math.max(0.3,z.L*p)),z.fige);
  }else if(z.k==='fin'){
    const ex=z.x+Math.cos(z.a)*z.L,ey=z.y+Math.sin(z.a)*z.L;
    sx.strokeStyle=z.fige?((((tReel*22)|0)%2)?'rgba(255,236,200,.95)':RG+'1)'):RG+(0.5+p*0.45)+')';sx.lineWidth=(z.fige?4.4:2.6)*LW;
    if(!z.fige)sx.setLineDash([9*LW,7*LW]);sligne(fx(z.x),fy(z.y),fx(ex),fy(ey));sx.setLineDash([]);
    sx.fillStyle=RG+'.9)';sdisque(fx(ex),fy(ey),(z.fige?6:4.5)*LW);
  }else{
    const L0=0.25;zoneRemplie(()=>solPoly(solRect(z.x,z.y,z.a,L0,z.L,z.l)),()=>solPoly(solRect(z.x,z.y,z.a,L0,L0+(z.L-L0)*p,z.l)),z.fige);
    if(z.k==='fleche'){const c=Math.cos(z.a),s=Math.sin(z.a),tx=z.x+c*(z.L+0.45),ty=z.y+s*(z.L+0.45),bx=z.x+c*z.L,by=z.y+s*z.L,h=z.l*0.85;
      solPoly([[tx,ty],[bx+s*h,by-c*h],[bx-s*h,by+c*h]]);sx.fillStyle=RG+(0.5+p*0.5)+')';sx.fill();}
    if(z.k==='ligne'){sx.strokeStyle=RG+'.7)';sx.lineWidth=(2.6)*LW;const c=Math.cos(z.a),s=Math.sin(z.a);
      for(let u=1.2;u<z.L-0.3;u+=1.3){const ux=z.x+c*u,uy=z.y+s*u,h=z.l*0.3;sx.beginPath();sx.moveTo(fx(ux-c*0.35+s*h),fy(uy-s*0.35-c*h));sx.lineTo(fx(ux),fy(uy));sx.lineTo(fx(ux-c*0.35-s*h),fy(uy-s*0.35+c*h));sx.stroke();}}
  }
}
/* le long regard d'un golem à découvert : le sol un peu éclairci, coupé par les murs */
function porteeRegard(x,y,a,max){const c=Math.cos(a),s=Math.sin(a);for(let L=0.15;L<max;L+=0.15){if(bloqueVue(x+c*L,y+s*L,0.04,false))return Math.max(0,L-0.15);}return max;}
function dessinerRegard(g,f){
  const m=margeEcran(g.x,g.y);if(m<=0)return;
  const k=f*Math.min(1,m/REG.vue.marge),c=g.T.cone,R=REG.vue.portee,n=18;
  sx.save();sx.translate(fx(g.x),fy(g.y));sx.beginPath();sx.moveTo(0,0);
  for(let i=0;i<=n;i++){const a=g.reg-c+2*c*i/n,L=porteeRegard(g.x,g.y,a,R)*FT;sx.lineTo(Math.cos(a)*L,Math.sin(a)*L);}
  sx.closePath();
  const col=g.voit?'255,176,140':'255,240,208',al=(g.voit?0.3:0.2)*k;
  const gr=sx.createRadialGradient(0,0,g.r*FT,0,0,R*FT);gr.addColorStop(0,`rgba(${col},${al})`);gr.addColorStop(0.6,`rgba(${col},${al*0.55})`);gr.addColorStop(1,`rgba(${col},0)`);sx.fillStyle=gr;
  sx.fill();sx.restore();
}
function eventail(g){
  const pts=[[g.x,g.y]],c=REG.ombre.cone,R=REG.ombre.portee;
  for(let i=0;i<=8;i++){const a=g.reg-c+2*c*i/8,L=Math.min(R,rayon(g.x,g.y,a,R,0.04));pts.push([g.x+Math.cos(a)*L,g.y+Math.sin(a)*L]);}
  return pts;
}
function dessinerSol(){
  sx.setTransform(1,0,0,1,0,0);sx.clearRect(0,0,solC.width,solC.height);
  for(const q of parts)if(q.k==='tas'){const a=Math.min(1,q.vie/0.6),X=fx(q.x),Y=fy(q.y),s=q.s*FT/46;sx.globalAlpha=a;sx.fillStyle='#262931';
    for(let i=0;i<6;i++)sovale(X+Math.cos(i*2.1)*9*s,Y+Math.sin(i*2.1)*5*s,5*s,4*s);sx.fillStyle='rgba(255,110,40,.7)';sdisque(X,Y,2.5*s);sx.globalAlpha=1;}
  if(nFlair>0&&phase==='vague'){
    let i0=1e9;for(const g of G)if(g.type==='chien'&&g.colere&&vivant(g)&&g.pi<i0)i0=g.pi;
    i0=Math.max(i0-pisteBase,piste.length-170,0);
    sx.fillStyle=P.fondu>0.5?'rgba(214,190,255,.65)':'rgba(255,196,120,.6)';
    for(let i=i0;i<piste.length;i++){const c=piste[i];sovale(fx(c.x)+(i%2?2:-2)*LW,fy(c.y),2.4*LW,2*LW);}
  }
  if(P.fondu<0.95&&phase==='vague'&&P.etat!=='aterre'){
    for(const g of G){if(vivant(g)&&g.sonne<=0&&!g.dort&&!g.penche&&g.vuMaint&&g.etat!=='roule'&&g.etat!=='ramasse'&&!g.enrage)dessinerRegard(g,1-P.fondu);}
  }
  if(P.fondu>0.05&&phase==='vague'){
    const f=P.fondu;
    for(const g of G){
      if(!vivant(g)||g.sonne>0||g.dort||g.penche||!g.vuMaint||g.etat==='roule'||g.etat==='ramasse'||g.enrage)continue;
      solPoly(eventail(g));
      if(P.capeT>0){sx.fillStyle=`rgba(255,224,138,${0.1*f})`;sx.fill();sx.strokeStyle=`rgba(255,224,138,${0.35*f})`;sx.lineWidth=(1.5)*LW;sx.setLineDash([4*LW,5*LW]);sx.stroke();sx.setLineDash([]);continue;}
      if(g.hes>0.02){sx.fillStyle=`rgba(255,150,40,${(0.25+g.hes*0.4)*f})`;sx.fill();sx.strokeStyle=`rgba(255,180,70,${(0.65+g.hes*0.35)*f})`;sx.lineWidth=(2.4)*LW;}
      else{sx.fillStyle=`rgba(255,244,214,${0.2*f})`;sx.fill();sx.strokeStyle=`rgba(255,244,214,${0.6*f})`;sx.lineWidth=(1.6)*LW;}
      sx.stroke();
    }
    const g=P.aPortee,h=P.cibleSO;
    if(g&&vivant(g)){sx.strokeStyle=`rgba(200,170,255,${0.75+0.25*Math.sin(tReel*9)})`;sx.lineWidth=(3)*LW;solEll(g.x,g.y,g.r+0.32);sx.stroke();}
    if(h&&vivant(h)){sx.strokeStyle='rgba(200,170,255,.75)';sx.lineWidth=(2.4)*LW;sx.setLineDash([6*LW,5*LW]);solEll(h.x,h.y,h.r+0.32);sx.stroke();sx.setLineDash([]);}
  }
  for(const c of [P.cibles.fleche,P.cibles.sifflet]){if(!c||!vivant(c))continue;sx.strokeStyle='rgba(255,224,138,.6)';sx.lineWidth=(2)*LW;sx.setLineDash([3*LW,5*LW]);solEll(c.x,c.y,c.r+0.46);sx.stroke();sx.setLineDash([]);}
  for(const L of leurres){if(tReel>=L.t)continue;const p=(tReel*0.8)%1;sx.strokeStyle=`rgba(255,224,138,${0.85*(1-p)})`;sx.lineWidth=(2.4)*LW;solEll(L.x,L.y,0.35+p*1.1);sx.stroke();}
  for(const o of obus){const k=clamp(o.t/o.dur,0,1);zoneRemplie(()=>solEll(o.x1,o.y1,o.r),()=>solEll(o.x1,o.y1,o.r*k),true);}
  for(const g of G)if(g.zone)dessinerZone(g.zone);
  for(const g of G){if(g.balai&&tReel-g.balai.t<0.22&&vivant(g)){const a=1-(tReel-g.balai.t)/0.22,R=REG.faucheur.rayon,pts=[[g.x,g.y]];for(let i=0;i<=12;i++){const t=g.balai.a-Math.PI/2+Math.PI*i/12;pts.push([g.x+Math.cos(t)*R,g.y+Math.sin(t)*R]);}solPoly(pts);sx.fillStyle=`rgba(255,220,180,${0.55*a})`;sx.fill();}}
  for(const q of parts){
    if(q.k==='onde'){const a=clamp(q.vie/q.max,0,1);sx.strokeStyle=`rgba(255,240,210,${a})`;sx.lineWidth=(3)*LW;solEll(q.x,q.y,(1-a)*0.9*q.s+0.13);sx.stroke();}
    else if(q.k==='souffle'){const a=clamp(q.vie/q.max,0,1),n=q.lim.length,pts=[[q.x,q.y]];for(let i=0;i<n;i++){const t=q.a-Math.PI/2+Math.PI*i/(n-1);pts.push([q.x+Math.cos(t)*q.lim[i],q.y+Math.sin(t)*q.lim[i]]);}
      solPoly(pts);sx.fillStyle=`rgba(255,140,60,${0.6*a})`;sx.fill();sx.strokeStyle=`rgba(255,236,190,${a})`;sx.lineWidth=(3)*LW;sx.stroke();}
    else if(q.k==='cri'){const a=clamp(q.vie/q.max,0,1),R=(1-a)*REG.cri;sx.strokeStyle=`rgba(255,210,58,${a*0.85})`;sx.lineWidth=(2.6)*LW;for(const k of [1,0.72])if(R*k>0.3){solEll(q.x,q.y,R*k);sx.stroke();}}
  }
  /* le Pisteur : la cape d'ombre, le bandage (des anneaux qui se referment), la flèche de sa direction, le ralenti */
  const X=fx(P.x),Y=fy(P.y),cs=Math.cos(P.fa),sn=Math.sin(P.fa);
  if(P.capeT>0&&P.etat!=='aterre'){const k=clamp(P.capeT/REG.cartes.cape.dur,0,1);sx.strokeStyle='rgba(50,34,8,.75)';sx.lineWidth=(6)*LW;solEll(P.x,P.y,0.78);sx.stroke();
    sx.strokeStyle='#ffe08a';sx.lineWidth=(3.6)*LW;sx.beginPath();sx.arc(X,Y,0.78*FT,-Math.PI/2,-Math.PI/2+TAU*k);sx.stroke();}
  if(P.etat==='bandage'){const k=clamp(P.t/REG.bandage.dur,0,1);sx.strokeStyle='rgba(16,40,30,.75)';sx.lineWidth=(5.5)*LW;solEll(P.x,P.y,0.6);sx.stroke();
    sx.strokeStyle='#9fe6c0';sx.lineWidth=(3.4)*LW;sx.beginPath();sx.arc(X,Y,0.6*FT,-Math.PI/2,-Math.PI/2+TAU*k);sx.stroke();}
  if(!BLOQUE[P.etat]&&P.etat!=='sautOmbre'&&P.etat!=='bandage'&&etatJeu==='jeu'){
    const c=P.ombre?'200,170,255':'91,224,230';sx.fillStyle=`rgba(${c},.65)`;
    solPoly([[P.x+cs*1.02,P.y+sn*1.02],[P.x+cs*0.72-sn*0.2,P.y+sn*0.72+cs*0.2],[P.x+cs*0.72+sn*0.2,P.y+sn*0.72-cs*0.2]]);sx.fill();
  }
  if(P.lentT>0){sx.strokeStyle='rgba(255,176,112,.9)';sx.lineWidth=(2.8)*LW;sx.setLineDash([4*LW,4*LW]);solEll(P.x,P.y,0.5);sx.stroke();sx.setLineDash([]);}
  /* le réparateur penché : l'anneau qui se referme sur le blessé */
  for(const g of G){const o=g.soin;if(!g.penche||!o||!vivant(g)||!vivant(o))continue;const k=clamp(g.soinT/REG.repare.T,0,1);
    sx.strokeStyle='rgba(10,40,24,.7)';sx.lineWidth=(5.5)*LW;solEll(o.x,o.y,o.r+0.3);sx.stroke();sx.strokeStyle='#7dffaf';sx.lineWidth=(3.4)*LW;sx.beginPath();sx.arc(fx(o.x),fy(o.y),(o.r+0.3)*FT,-Math.PI/2,-Math.PI/2+TAU*k);sx.stroke();}
  p2Sol();   /* (phase 2 : l'aura, la vague de flammes, les anneaux, l'orbe, la console) */
  window.SOLMAJ=(window.SOLMAJ||0)+1;
}

/* ======================= par-dessus : ce qui flotte au-dessus des têtes ======================= */
function etoiles(X,Y,n,r){for(let i=0;i<n;i++){const a=tReel*4+i*TAU/n,x=X+Math.cos(a)*r,y=Y+Math.sin(a)*r*0.32;polyE([[x,y-4.5],[x+1.4,y-1.4],[x+4.5,y],[x+1.4,y+1.4],[x,y+4.5],[x-1.4,y+1.4],[x-4.5,y],[x-1.4,y-1.4]],'#ffd23a','#7a5a08');}}
function teteDeMort(X,Y,s){
  cx.fillStyle='rgba(30,10,60,.85)';disque(X,Y,9.5*s);
  cx.fillStyle='#fff';cx.beginPath();cx.arc(X,Y-1.5*s,6.4*s,0,TAU);cx.fill();cx.fillRect(X-3.6*s,Y+2*s,7.2*s,4.6*s);
  cx.fillStyle='#2a1460';disque(X-2.5*s,Y-1.8*s,1.9*s);disque(X+2.5*s,Y-1.8*s,1.9*s);polyE([[X,Y+0.6*s],[X-1.2*s,Y+2.6*s],[X+1.2*s,Y+2.6*s]],'#2a1460');
  cx.fillRect(X-1.9*s,Y+4.2*s,0.9*s,2.4*s);cx.fillRect(X+1*s,Y+4.2*s,0.9*s,2.4*s);
}
function marquesGolem(g){
  if(g.etat==='mort')return;
  /* le brouillard léger : derrière un pilier ou un grand mur, on ne voit plus qu'une silhouette pâle, là où on l'a vu en dernier */
  const d=hyp(g.x-P.x,g.y-P.y),vu=g.etat==='entre'||d<2.6||vue(P.x,P.y,g.x,g.y,true);
  g.vuMaint=vu;if(vu){g.vx=g.x;g.vy=g.y;g.jamaisVu=false;}else if(g.jamaisVu)return;
  if(g.fantome)return;
  const H=(g.H3||g.T.h*1.4)+(vu?g.z:0),e=scr(vu?g.x:g.vx,vu?g.y:g.vy,H);if(!e)return;
  const X=e[0];let yh=e[1]-8;
  if(!vu){cx.fillStyle='rgba(200,210,255,.75)';cx.font='900 13px Nunito,sans-serif';cx.textAlign='center';cx.fillText('?',X,yh);return;}
  if(g.sonne>0){etoiles(X,yh,3,13);yh-=12;}
  if(g.dort){cx.textAlign='center';cx.textBaseline='middle';
    for(let i=0;i<3;i++){const u=((tReel*0.55+i/3)%1),s=9+u*9;cx.globalAlpha=(1-u)*0.95;cx.font='900 '+s+'px Nunito,sans-serif';cx.lineWidth=3;cx.strokeStyle='rgba(30,20,0,.8)';cx.strokeText('z',X+8+u*16,yh-u*30);cx.fillStyle='#ffe08a';cx.fillText('z',X+8+u*16,yh-u*30);}
    cx.globalAlpha=1;}
  if(g.hp<g.max||P.fondu>0.5||g.type==='colosse'){
    const w=g.type==='colosse'?84:g.max>=80?46:34,k=Math.max(0,g.hp/g.max);
    cx.fillStyle='rgba(0,0,0,.7)';cx.fillRect(X-w/2-1,yh-6,w+2,6);
    cx.fillStyle=g.T.armure?'#b9c8d8':g.hp<=REG.embuscade.dmg?'#c8a6ff':'#e0473a';cx.fillRect(X-w/2,yh-5,w*k,4);
    if(g.max>REG.embuscade.dmg){cx.fillStyle='rgba(255,255,255,.8)';cx.fillRect(X-w/2+w*REG.embuscade.dmg/g.max-0.5,yh-6,1,6);}
    yh-=10;
  }
  const couvert=gardeDe(g);
  if(couvert){const s=1+0.06*Math.sin(tReel*7),y0=yh-10;polyE([[X-7*s,y0-8*s],[X+7*s,y0-8*s],[X+7*s,y0],[X,y0+8*s],[X-7*s,y0]],'#cfd8e6','#2a3140');cx.fillStyle='#5a6674';cx.fillRect(X-1,y0-6*s,2,10*s);yh-=22;}
  else if(P.ombre&&g.hp<=REG.embuscade.dmg){teteDeMort(X,yh-9,1+0.08*Math.sin(tReel*8));yh-=22;}
  if((g.colere||g.furie||g.boule||g.enrage||g.dechaine)&&!g.dort){
    const r=6+1.2*Math.sin(tReel*9+g.id*6),pts=[];for(let i=0;i<10;i++){const a=i*TAU/10-Math.PI/2,q=i%2?r*0.42:r;pts.push([X+Math.cos(a)*q,yh-8+Math.sin(a)*q]);}
    cx.lineWidth=1.4;polyE(pts,'#ff3a2a','#3a0806');yh-=17;
  }
  {const mf=P.cibles.fleche===g,ms=P.cibles.sifflet===g;
    if(mf||ms){let x0=X-(mf&&ms?10:0);const y0=yh-12,p=1+0.07*Math.sin(tReel*6);
      for(const k of [mf?'f':'',ms?'s':'']){if(!k)continue;
        cx.fillStyle='rgba(30,22,6,.9)';disque(x0,y0,8.5*p);cx.strokeStyle='#ffd23a';cx.lineWidth=1.6;cx.beginPath();cx.arc(x0,y0,8.5*p,0,TAU);cx.stroke();
        if(k==='f'){cx.strokeStyle='#ffe08a';cx.lineWidth=1.8;cx.lineCap='round';ligne(x0-4,y0+4,x0+4,y0-4);ligne(x0+4,y0-4,x0+0.3,y0-3.6);ligne(x0+4,y0-4,x0+3.6,y0-0.3);}
        else{cx.fillStyle='#ffe08a';cx.font='900 12px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='middle';cx.fillText('♪',x0,y0+0.5);}
        x0+=20;}
      yh-=24;}}
  if(g.dort)return;
  if(g.leurre&&tReel<g.leurre.t){cx.font='900 17px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='alphabetic';cx.lineWidth=3.5;cx.strokeStyle='#210';cx.strokeText('♪ ?',X,yh);cx.fillStyle='#ffe08a';cx.fillText('♪ ?',X,yh);return;}
  if(tReel<g.excl){const k=1-(g.excl-tReel)/0.8;cx.font='900 '+(22+8*Math.sin(Math.min(1,k*4)*Math.PI))+'px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='alphabetic';cx.lineWidth=4;cx.strokeStyle='#200';cx.strokeText('!',X,yh);cx.fillStyle='#ff4a3a';cx.fillText('!',X,yh);}
  else if(g.mode==='fouille'||(g.mode==='chasse'&&!g.voit&&g.reagit<=0)){cx.font='900 18px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='alphabetic';cx.lineWidth=3.5;cx.strokeStyle='#210';cx.strokeText('?',X,yh);cx.fillStyle='#ffd23a';cx.fillText('?',X,yh);}
}
function marquesPisteur(){
  const e=scr(P.x,P.y,2.0+P.z);if(!e)return;const [X,Y]=e;
  if(P.etat==='sonne'||P.etat==='plaque')etoiles(X,P.etat==='plaque'?Y+40:Y,3,13);
  if(P.saigne.length){cx.fillStyle='#ff3a2a';for(let i=0;i<Math.min(6,P.saigne.length);i++){const x=X-((Math.min(6,P.saigne.length)-1)*4)+i*8,y=Y-6;cx.beginPath();cx.moveTo(x,y-5);cx.quadraticCurveTo(x+4.5,y+2,x,y+4);cx.quadraticCurveTo(x-4.5,y+2,x,y-5);cx.fill();}}
}
function dessinerAir(){
  cx.lineCap='round';
  for(const g of G){const o=g.soin;if(!g.penche||!o||!vivant(g)||!vivant(o))continue;
    const a=scr(g.x,g.y,0.9),b=scr(o.x,o.y,(o.H3||o.T.h)*0.5);if(!a||!b)continue;const n=6;
    cx.strokeStyle='rgba(120,255,170,.85)';cx.lineWidth=2;cx.beginPath();cx.moveTo(a[0],a[1]);
    for(let i=1;i<n;i++){const u=i/n,w=Math.sin(tReel*22+i*1.9+g.id*9)*5;cx.lineTo(lerp(a[0],b[0],u)+w*0.5,lerp(a[1],b[1],u)+w);}
    cx.lineTo(b[0],b[1]);cx.stroke();}
  for(const g of G){if(g.etat!=='chaine'||!vivant(g))continue;
    const C=REG.colosse,k=g.accroche?1:clamp(g.t/C.chaineT[0],0,1),a=scr(g.x,g.y,2.2),p=scr(P.x,P.y,1.0);if(!a||!p)continue;const bx=lerp(a[0],p[0],k),by=lerp(a[1],p[1],k);
    cx.strokeStyle='#14100c';cx.lineWidth=6;ligne(a[0],a[1],bx,by);cx.strokeStyle='#b9a27a';cx.lineWidth=3;cx.setLineDash([7,5]);ligne(a[0],a[1],bx,by);cx.setLineDash([]);cx.fillStyle='#e8d9b0';disque(bx,by,4.5);}
}
function dessinerParts(){
  for(const q of parts){
    const a=clamp(q.vie/q.max,0,1);
    if(q.k==='e'||q.k==='cr'||q.k==='p'||q.k==='o'||q.k==='c'||q.k==='trait'){
      const e=scr(q.x,q.y,q.z||0);if(!e)continue;const X=e[0]+(q.ox||0),Y=e[1]+(q.oy||0);
      if(q.k==='e'){cx.globalAlpha=a;cx.fillStyle=q.c;cx.fillRect(X-1.6,Y-1.6,3.2,3.2);cx.globalAlpha=1;}
      else if(q.k==='cr'){cx.globalAlpha=a;polyE([[X,Y-q.s],[X+q.s*0.6,Y],[X,Y+q.s],[X-q.s*0.6,Y]],'#ff7a4a');cx.globalAlpha=1;}
      else if(q.k==='p'){cx.fillStyle=`rgba(150,150,160,${a*0.35})`;disque(X,Y,q.s*(1.4-a*0.4));}
      else if(q.k==='o'){cx.fillStyle=`rgba(150,110,230,${a*0.5})`;disque(X,Y,q.s*(1.5-a*0.5));}
      else if(q.k==='c'){cx.globalAlpha=Math.min(1,a*2);cx.save();cx.translate(X,Y);cx.rotate(q.r||0);cx.fillStyle=q.c||'#8a7a66';cx.fillRect(-q.s/2,-q.s/2,q.s,q.s*0.8);cx.restore();cx.globalAlpha=1;}
      else{const b=scr(q.x1,q.y1,0.8);if(!b)continue;const u=1-a,k0=Math.max(0,u*1.6-0.6),k1=Math.min(1,u*1.6);
        cx.strokeStyle='rgba(60,40,0,.8)';cx.lineWidth=4.5;ligne(lerp(e[0],b[0],k0),lerp(e[1],b[1],k0),lerp(e[0],b[0],k1),lerp(e[1],b[1],k1));
        cx.strokeStyle='#ffe08a';cx.lineWidth=2.4;ligne(lerp(e[0],b[0],k0),lerp(e[1],b[1],k0),lerp(e[0],b[0],k1),lerp(e[1],b[1],k1));}
      continue;
    }
    if(q.k==='t'){const e=scr(q.x,q.y,(q.z||0)+0.4);if(!e)continue;const X=e[0]+(q.ox||0),Y=e[1]+(q.oy||0);
      cx.globalAlpha=Math.min(1,a*2);cx.font='900 15px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='middle';cx.lineWidth=4;cx.strokeStyle='rgba(0,0,0,.78)';cx.strokeText(q.t,X,Y);cx.fillStyle=q.c;cx.fillText(q.t,X,Y);cx.globalAlpha=1;}
    else if(q.k==='note'){const e=scr(q.x,q.y,q.z||0);if(!e)continue;cx.globalAlpha=Math.min(1,a*2);cx.fillStyle='#ffe08a';cx.font='900 26px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='middle';cx.fillText('♪',e[0]+Math.sin(tReel*6)*6,e[1]-(1-a)*46);cx.globalAlpha=1;}
  }
}

/* ======================= l'interface dessinée (comme le jeu 2D) ======================= */
let joyVu=false,bandes=null;
const joyR=()=>Hs*0.13;
function dessinerInterface(){
  const L=14+insetG;
  if(!bandes){bandes={};for(const [n,c] of [['v','150,110,255'],['n','0,0,0']]){const b=document.createElement('canvas');b.width=4;b.height=48;const g=b.getContext('2d'),r=g.createLinearGradient(0,0,0,48);r.addColorStop(0,`rgba(${c},${n==='v'?0.55:0.6})`);r.addColorStop(1,`rgba(${c},0)`);g.fillStyle=r;g.fillRect(0,0,4,48);bandes[n]=b;}}
  cx.drawImage(bandes.n,0,0,Ws,54);
  if(P.fondu>0&&etatJeu==='jeu'){cx.globalAlpha=P.fondu;cx.drawImage(bandes.v,0,0,Ws,34);cx.save();cx.translate(0,Hs);cx.scale(1,-1);cx.drawImage(bandes.v,0,0,Ws,34);cx.restore();cx.globalAlpha=1;}
  { const w=190,h=13,x=L,y=11,k=clamp(P.hp/P.max,0,1);
    cx.fillStyle='rgba(0,0,0,.6)';cx.fillRect(x-2,y-2,w+4,h+4);
    cx.fillStyle='#3a1210';cx.fillRect(x,y,w,h);
    cx.fillStyle=k>0.5?'#58c46a':k>0.25?'#f0b030':'#e0473a';cx.fillRect(x,y,w*k,h);
    cx.fillStyle='rgba(255,255,255,.22)';cx.fillRect(x,y,w*k,3);
    cx.strokeStyle='rgba(243,212,138,.7)';cx.lineWidth=1.2;cx.strokeRect(x-1.5,y-1.5,w+3,h+3);
    cx.font='900 11px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='middle';cx.lineWidth=3;cx.strokeStyle='rgba(0,0,0,.7)';cx.strokeText(Math.ceil(P.hp)+' / '+P.max,x+w/2,y+h/2+0.5);cx.fillStyle='#fff';cx.fillText(Math.ceil(P.hp)+' / '+P.max,x+w/2,y+h/2+0.5);
    const nbB=1;cx.font='900 14px Nunito,sans-serif';cx.textAlign='left';cx.textBaseline='middle';cx.fillStyle='#f1e7d0';cx.fillText('∞',x+w+26,y+h/2+1);   /* (bandages illimités) */
    for(let i=0;i<nbB;i++){
      const bx=x+w+12+i*15,plein=true;
      cx.fillStyle=plein?'#f1e7d0':'rgba(241,231,208,.13)';cx.fillRect(bx,y,11,h);
      if(plein){cx.fillStyle='#d8473a';cx.fillRect(bx+4.5,y+2.5,2,h-5);cx.fillRect(bx+2.5,y+h/2-1,6,2);}
      else{cx.strokeStyle='rgba(241,231,208,.3)';cx.lineWidth=1;cx.strokeRect(bx+0.5,y+0.5,10,h-1);}
    }
    for(let i=0;i<P.saigne.length&&i<6;i++){const gx=x+w+44+i*11,gy=y+h/2+1.5;cx.fillStyle='#ff4a3a';disque(gx,gy,3.6);polyE([[gx-3.1,gy-1.6],[gx,gy-8],[gx+3.1,gy-1.6]],'#ff4a3a',null);}
  }
  cx.font='800 12px Nunito,sans-serif';cx.textAlign='left';cx.textBaseline='top';
  if(etatJeu==='jeu'&&!demo&&!essai){
    p2Interface(L);   /* (phase 2 : le tiers, ce qui se passe, l'orbe) */
  }
  cx.textAlign='center';cx.textBaseline='middle';
  if(bandeau&&tReel-bandeau.t<2.8){const t=tReel-bandeau.t,a=t<0.3?t/0.3:t>2.2?Math.max(0,(2.8-t)/0.6):1;cx.globalAlpha=a;
    cx.fillStyle='rgba(4,7,14,.6)';cx.fillRect(Ws/2-130,Hs*0.36-24,260,48);cx.fillStyle='#f3d48a';cx.font='700 24px Cinzel,Georgia,serif';cx.fillText(bandeau.a,Ws/2,Hs*0.36);cx.globalAlpha=1;}
  for(const g of G){
    if(!vivant(g)||!g.vuMaint)continue;
    const e=scr(g.x,g.y,1);if(!e)continue;const [sx_,sy_]=e;
    if(sx_>-6&&sx_<Ws+6&&sy_>-6&&sy_<Hs+6)continue;
    const dx=sx_-Ws/2,dy=sy_-Hs/2,m=26,k=Math.min((Ws/2-m-insetD)/Math.abs(dx||1e-3),(Hs/2-m)/Math.abs(dy||1e-3)),ex=Ws/2+dx*k,ey=Hs/2+dy*k,a=Math.atan2(dy,dx);
    const dang=!!g.zone,s=dang?13+3*Math.sin(tReel*14):9;
    cx.save();cx.translate(ex,ey);cx.rotate(a);polyE([[s,0],[-s*0.7,-s*0.75],[-s*0.4,0],[-s*0.7,s*0.75]],dang?'#ff4a3a':g.voit?'rgba(224,71,58,.9)':'rgba(255,244,214,.75)','rgba(0,0,0,.5)');cx.restore();
  }
  const R=joyR();
  if(joy.id!==null){cx.fillStyle='rgba(10,16,30,.35)';disque(joy.bx,joy.by,R);cx.strokeStyle='rgba(243,212,138,.55)';cx.lineWidth=2;cx.beginPath();cx.arc(joy.bx,joy.by,R,0,TAU);cx.stroke();
    cx.fillStyle='rgba(243,212,138,.6)';disque(joy.bx+joy.vx*R,joy.by+joy.vy*R,R*0.42);}
  else if(etatJeu==='jeu'){const x=L+R+16,y=Hs-R-22;cx.strokeStyle='rgba(243,212,138,.22)';cx.lineWidth=2;cx.beginPath();cx.arc(x,y,R,0,TAU);cx.stroke();cx.fillStyle='rgba(243,212,138,.18)';disque(x,y,R*0.42);
    if(!joyVu){const p=(tReel%1);cx.strokeStyle=`rgba(255,210,58,${0.95*(1-p)})`;cx.lineWidth=3;cx.beginPath();cx.arc(x,y,R*0.42+p*18,0,TAU);cx.stroke();}}
}
function dessiner(dt){
  cx.setTransform(1,0,0,1,0,0);cx.clearRect(0,0,can.width,can.height);
  if(!window.V3PRET)return;
  dessinerSol();
  cx.setTransform(S,0,0,S,0,0);
  for(const g of G)marquesGolem(g);
  if(etatJeu==='jeu')marquesPisteur();
  dessinerAir();dessinerParts();p2Air();
  if(flashR>0){cx.globalAlpha=flashR*0.5;cx.fillStyle='#a01010';cx.fillRect(0,0,Ws,Hs);cx.globalAlpha=1;}
  if(flashB>0){cx.globalAlpha=flashB*0.6;cx.fillStyle='#fff6e0';cx.fillRect(0,0,Ws,Hs);cx.globalAlpha=1;}
  if(flashV>0){cx.globalAlpha=flashV*0.35;cx.fillStyle='#7a4fd6';cx.fillRect(0,0,Ws,Hs);cx.globalAlpha=1;}
  dessinerInterface();
}
/* ======================= le pont vers la 3D ======================= */
window.JEU={P,secousse:a=>secousse(a),get G(){return G;},get javs(){return javs;},get obus(){return obus;},get OBS(){return OBS;},get parts(){return parts;},REG,DX,MO,solC,
  get etat(){return etatJeu;},get pause(){return enPause;},get sec(){return sec;},get hitstop(){return hitstop;},get t(){return tReel;},get porte(){return porte;},get alerte(){return alerte;},
  get phase(){return phase;},get vague(){return vague;},vivant:g=>vivant(g),porteeRegard,solZ:null};

/* ===== phase 2 ===== */
/* ======================= LA PHASE 2 DU PISTEUR (enquête 10) : DANS LE TEMPLE, DANS LE DOS DE GROSBEC =======================
   Romain, 6 décembre, 14 h 12-14 h 17 : « une grande salle qui n'est pas la même que la phase 1 ; au milieu, Raban dans le cristal et
   Elyra qui le soigne pour qu'il tienne le coup ; en haut, Grosbec de dos, avec une aura de feu : le Pisteur ne peut pas aller le taper ;
   une console où l'on tape le code ; à chaque erreur, une nouvelle vague : il ne faut pas faire d'erreur ; les vagues d'ennemis
   arrivent au fur et à mesure, de plus en plus compliquées. »
   Le reste vient de la Bible (§ 18.4 et § 18.14, point 11) : une escouade toutes les 30 s, quatre au plus ; la console ; 200 points à la
   dague une fois le code tapé (l'aura tombe, Grosbec est étourdi, plus d'escouade nouvelle) ; puis son code à lui, que les trois de
   devant tapent ; trois tiers (les orbes au 2e, cuirassés, un colosse et la danse des anneaux au 3e) ; la mort (10 s, il garde ce qu'il
   a fait, il revient dans l'ombre, dans un coin où les golems ne vont pas) ; les bandages illimités ; la vague de flammes (les trois de
   devant le préviennent ; il se cache derrière les murs ; les golems ne craignent pas le feu).
   LES TROIS DE DEVANT NE SONT PAS LÀ (une tablette seule) : un « faux devant » crie ses trois symboles au bout d'un moment (réglable dans
   la pause, ou au bouton), puis tape le code du Pisteur quelques secondes après qu'il l'a montré.
   (R) = Romain ; (C) = choix de Claude, à régler en jouant. Les règles du combat de la phase 1 ne changent pas (les golems, l'ombre, la dague…). */
const P2P={
  escouade:30,maxEsc:4,                      /* (R) une nouvelle escouade toutes les 30 s ; quatre au plus dans la salle, la suivante attend derrière la porte */
  niveau:40,                                 /* (C) les escouades se durcissent toutes les 40 s d'un même tiers (R : « de plus en plus compliquées au fur et à mesure du temps ») */
  devant:90,                                 /* (C) le faux devant crie ses symboles au bout de 90 s (réglable dans la pause ; 0 = au bouton) */
  donne:7,                                   /* (C) le temps que les trois de devant mettent à taper le code du Pisteur */
  aura:20,                                   /* (C) 20 points par seconde dans l'aura de feu (R : « elle l'empêche de s'approcher ») */
  armure:200,                                /* (R) 200 points à la dague (10 s à 20 points par seconde), à chaque tiers */
  mort:10,                                   /* (R) il revient au bout de 10 s, dans l'ombre */
  vague:{tous:[40,55],annonce:2.6,v:9,brule:1.6,dps:30},   /* (R) prévenu par ceux de devant ; (C) toutes les 40 à 55 s, 2,6 s de préavis, le feu avance de 9 pas par seconde et reste 1,6 s ; 30 par seconde */
  orbe:{tous:[22,32],vie:10,bonus:20,boom:20,rayon:2.4,premiere:12},   /* (R) 10 s avant d'exploser (20 points), sa dague ×2 pendant 20 s ; (C) une orbe toutes les 22 à 32 s */
  danse:{tous:60,dure:20,premiere:30,n:5,w:3.6,alerte:0.6,degat:30,motif:[0,1,2,3,4,3,2,1,0]},   /* (R) 1 par minute, 20 s, 30 par anneau, les gardes dansent aussi ; (C) 5 anneaux de 3,6 pas */
  colosse:0.5                                /* (R) un seul colosse, au milieu du troisième tiers */
};
const SYMS=['🌙','⭐','☀️','🔑','🍄','🐟','🌳','🔔','🎩','❤️','🔥','🐱'];   /* (les mêmes que ceux de devant : essai-3d, SYMS) */
const HEROS=[{n:'Barde',e:'🎸'},{n:'Sage',e:'🦉'},{n:'Alchimiste',e:'⚗️'}];
/* les escouades de chaque tiers, de la plus simple à la plus dure (C) ; « mortier » : il prend un poste */
const ESCOUADES={
  1:[['chien','chien'],['dalle','javelot'],['faucheur','chien'],['chien','chien','chien'],['belier','javelot'],['dalle','faucheur','javelot'],['belier','repare','faucheur'],['mortier','dalle','javelot'],['belier','belier','repare']],
  2:[['dalle','javelot','chien'],['faucheur','chien','chien'],['belier','javelot','repare'],['dalle','faucheur','javelot'],['chien','chien','chien','javelot'],['mortier','dalle','belier'],['dalle','faucheur','repare','javelot'],['mortier','mortier','dalle','faucheur']],
  3:[['cuirasse','javelot'],['cuirasse','chien','chien'],['dalle','cuirasse','javelot'],['cuirasse','faucheur','repare'],['cuirasse','cuirasse','javelot'],['belier','cuirasse','repare','chien'],['mortier','cuirasse','dalle']]
};
const ROUTES_P2=['C','A','B','F','D','E'];
/* le temple, en coordonnées du jeu (X = x + DX) : salle/temple.py */
const TP=(()=>{const T=MO.temple,g=T.grosbec;return{gx:g.x+DX,gy:g.y,porte0:g.porte[0]+DX,porte1:g.porte[1]+DX,aura:T.aura,
  ax:g.x+DX,ay:0.8,                                                    /* (le bas de la porte, dans la salle : d'où part le feu) */
  cx:T.console.ici[0]+DX,cy:T.console.ici[1],cr:T.console.r,
  lo:[T.lanternes.or_[0]+DX,T.lanternes.or_[1]],lr:[T.lanternes.rouge[0]+DX,T.lanternes.rouge[1]],
  dep:[T.niche.depart[0]+DX,T.niche.depart[1]],
  cristal:{x:T.cristal.x+DX,y:T.cristal.y},elyra:{x:T.elyra.x+DX,y:T.elyra.y}};})();
/* le dos de l'armure : une cible pour la dague, quand le code est tapé (comme un golem, mais il n'est pas dans G) */
const ARMD={type:'colosse',nom:'armure',T:{h:5.5,armure:false,reac:9,r:1.3},x:TP.gx,y:0.95,z:0,r:1.25,hp:200,max:200,etat:'normal',fantome:false,flash:0,grp:-1,su:{x:0,y:0},suT:0,mode:'ronde',sonne:0,reagit:0,excl:0,armureP2:true};
const PH2={tiers:1,etat:'chasse',tT:0,escT:2,sym:null,symT:-9,saisie:[],code:null,donneT:0,transT:0,mortT:0,auraK:1,auraTic:0,etourdi:0,
  vg:null,vagueT:30,avert:0,orbe:null,orbeT:12,bonusT:0,danse:null,danseT:30,colosse:false,ouvert:false,rangEsc:0,nRoute:0,porteN:0,
  stats:{erreurs:0,morts:0,tiers:[],debut:0},fini:false,cris:[],message:null,flashC:0,flashErr:0};
window.PH2=PH2;window.TP=TP;window.ARMD=ARMD;

/* ---------------- les escouades ---------------- */
function escVivantes(){let n=0;for(const b of renforts){if(b.morte)continue;if(G.some(g=>g.grp===b.id&&g.etat!=='mort')||file.some(s=>s.spec.grp===b.id))n++;else b.morte=true;}return n;}
function lancerEscouade(liste,force){
  if(!liste){
    const L=ESCOUADES[PH2.tiers],k=Math.min(L.length-1,Math.floor(PH2.tT/P2P.niveau)+PH2.rangEsc);
    /* (C) pas deux fois de suite la même : on prend celle du niveau, ou celle d'avant */
    let i=k;if(PH2.derEsc===i&&i>0)i--;PH2.derEsc=i;liste=L[i];
  }
  const postes=Object.values(MO.postes);
  const m=liste.map(t=>t==='mortier'?{t:'mortier',poste:postes[Math.floor(Math.random()*postes.length)],a:Math.PI/2}:t);
  const porte=(PH2.porteN++%2)?'p2':'p1',route=ROUTES_P2[PH2.nRoute++%ROUTES_P2.length];
  lancerGroupe({porte,route,m});
  PH2.stats.escouades=(PH2.stats.escouades||0)+1;
}

/* ---------------- les tiers ---------------- */
function debutTiers(n){
  Object.assign(PH2,{tiers:n,etat:'chasse',tT:0,escT:1.2,sym:null,saisie:[],code:null,donneT:0,transT:0,etourdi:0,vg:null,avert:0,orbe:null,danse:null,colosse:false,rangEsc:0,derEsc:-1});
  PH2.vagueT=n<3?rnd(P2P.vague.tous[0],P2P.vague.tous[1])*0.6:1e9;
  PH2.orbeT=n===2?P2P.orbe.premiere:1e9;PH2.danseT=n===3?P2P.danse.premiere:1e9;
  ARMD.hp=ARMD.max=P2P.armure;ARMD.etat='normal';
  P.cartes={fleche:1,sifflet:1,cape:1};                                 /* (C) les trois cartes dorées reviennent à chaque tiers */
  PH2.stats.tiers.push({debut:tReel});
  bandeau={a:`Tiers ${n} / 3`,b:'',t:tReel};
  if(window.P3D&&P3D.tiers)P3D.tiers(n);
  p2Ecrans();majBoutons();
}
/* (remplace la vague du combat de la phase 1 : demarrer(i) commence au tiers i + 1) */
function demarrerVague(i){
  vague=0;phase='vague';phaseT=0;file=[];tVague=0;groupesFaits=0;renforts=[];debutFait=true;dernierPlaquage=-9;
  P.lentT=0;if(BLOQUE[P.etat]){P.etat='libre';P.t=0;}
  if(OBS.some(o=>o.plantee)){OBS=OBS.filter(o=>!o.plantee);majGrille();}
  javs=[];obus=[];leurres=[];
  PH2.stats={erreurs:0,morts:0,tiers:[],debut:tReel,escouades:0};PH2.fini=false;PH2.mortT=0;PH2.bonusT=0;PH2.flashErr=0;
  /* il entre dans le temple par son abri, en bas à droite, dans l'ombre */
  P.x=TP.dep[0];P.y=TP.dep[1];P.lx=P.x;P.ly=P.y;P.vx3=null;P.fa=-Math.PI/2;P.ombre=true;P.ombreCD=0;P.fondu=1;
  P.bandages=REG.bandage.nb;
  debutTiers(i+1);
}
function passerVague(){   /* (la pause : « essai, tiers suivant ») */
  for(const g of G)if(g.etat!=='mort'){g.etat='mort';g.t=0;g.zone=null;}file=[];for(const b of renforts)b.morte=true;javs=[];obus=[];
  if(PH2.tiers<3)debutTiers(PH2.tiers+1);else p2Victoire();
}

/* ---------------- les trois de devant (faux) : leurs symboles, puis le code du Pisteur ---------------- */
function p2Crier(){
  if(PH2.sym||PH2.etat!=='chasse')return;
  let c;do{c=[0,0,0].map(()=>SYMS[Math.floor(Math.random()*SYMS.length)]);}while(c[0]===c[1]&&c[1]===c[2]);
  PH2.sym=c;PH2.symT=tReel;son('choix');son('or');p2Ecrans();
}
function p2Taper(s){
  if(!PH2.ouvert||!PH2.sym||PH2.etat!=='chasse'||PH2.saisie.length>=3)return;
  PH2.saisie.push(s);son('clic');
  if(PH2.saisie.length===3){
    if(PH2.saisie.join('')===PH2.sym.join(''))p2CodeBon();
    else{
      /* (R) « à chaque erreur, ça fait apparaître une nouvelle vague » : une escouade de plus, tout de suite, et plus dure (au-delà des quatre) */
      PH2.stats.erreurs++;PH2.flashErr=1;PH2.saisie=[];son('refus');son('renfort',TP.cx,TP.cy);secousse(5);texte(P.x,P.y,2.3,'✗','#ff6a5a');
      PH2.rangEsc++;lancerEscouade(null,true);PH2.escT=Math.max(PH2.escT,8);
    }
  }
  p2Ecrans();
}
function p2Effacer(){if(PH2.saisie.length){PH2.saisie.pop();p2Ecrans();}}
function p2CodeBon(){
  /* le code est bon : l'aura tombe, Grosbec est étourdi, plus aucune escouade nouvelle (celles qui sont là restent) */
  PH2.etat='frappe';PH2.saisie=[];PH2.etourdi=1;PH2.flashC=1;PH2.escT=1e9;PH2.avert=0;
  if(PH2.vg&&PH2.vg.t<0)PH2.vg=null;if(PH2.danse)p2FinDanse();
  ARMD.hp=ARMD.max=P2P.armure;
  son('choix');son('gColosse2');secousse(8);flashB=0.4;texte(P.x,P.y,2.4,'✓','#9fe6c0');
  PH2.stats.tiers[PH2.stats.tiers.length-1].code=tReel;
  if(window.P3D&&P3D.etourdi)P3D.etourdi();
  p2Ecrans();
}
function blesserArmure(dmg,src){
  if(PH2.etat!=='frappe'||ARMD.hp<=0)return false;
  ARMD.hp=Math.max(0,ARMD.hp-dmg);ARMD.flash=1;stats.degats+=dmg;
  texte(ARMD.x+rnd(-0.4,0.4),ARMD.y,3.2,'−'+dmg,src==='embuscade'?'#d6c4ff':'#fff2c0');
  etincelles(ARMD.x+rnd(-0.5,0.5),ARMD.y,rnd(1.6,3.4),src==='embuscade'?'#d6c4ff':'#ffd080',8);
  son(src==='embuscade'?'assassin':'dague'+clamp(P.rangCoup||1,1,3),ARMD.x,ARMD.y);hitstop=Math.max(hitstop,0.04);
  if(window.P3D&&P3D.touche)P3D.touche();
  if(ARMD.hp<=0)p2Donne();
  return true;
}
function p2Donne(){
  /* les 200 points : son code à lui apparaît ; il le crie aux trois autres (ici, le faux devant le tape au bout de quelques secondes) */
  let c;do{c=[0,0,0].map(()=>SYMS[Math.floor(Math.random()*SYMS.length)]);}while(c[0]===c[1]&&c[1]===c[2]);
  PH2.etat='donne';PH2.code=c;PH2.donneT=P2P.donne;son('victoire');secousse(10);flashB=0.6;
  PH2.stats.tiers[PH2.stats.tiers.length-1].frappe=tReel;
  if(window.P3D&&P3D.brise)P3D.brise(PH2.tiers);
  p2Ecrans();
}
function p2CodeTape(){
  PH2.stats.tiers[PH2.stats.tiers.length-1].fin=tReel;
  if(PH2.tiers>=3){p2Victoire();return;}
  /* entre deux tiers : Grosbec se relève, gronde ; la bulle tombe devant ; le tiers suivant commence */
  PH2.etat='transfo';PH2.transT=3.2;PH2.code=null;PH2.etourdi=0;son('gColosse4');secousse(6);
  if(window.P3D&&P3D.colere)P3D.colere();
  p2Ecrans();
}
function p2Victoire(){
  PH2.etat='fin';PH2.fini=true;phase='fin';phaseT=0;PH2.code=null;PH2.etourdi=0;sortirOmbre('fin');
  for(const g of G)if(g.etat!=='mort'){g.etat='mort';g.t=0;g.zone=null;}
  if(window.P3D&&P3D.tombe)P3D.tombe();
  son('gColosse5');secousse(14);flashB=0.8;p2Ecrans();
  finDans=4.2;son('victoire');musique(false);
}

/* ---------------- la mort : 10 s, il garde ce qu'il a fait, il revient dans l'ombre, dans son abri ---------------- */
function tomber(){
  P.hp=0;P.etat='aterre';P.t=0;P.z=0;P.tampon=0;P.saigne=[];P.capeT=0;son('chute');stats.chutes++;vibrer([160,70,260]);
  PH2.mortT=P2P.mort;PH2.stats.morts++;PH2.ouvert=false;PH2.saisie=[];
  if(PH2.orbe&&PH2.orbe.porte)PH2.orbe=null;                       /* (l'orbe qu'il portait s'éteint) */
  p2Ecrans();
}
function p2Relever(){
  Object.assign(P,{x:TP.dep[0],y:TP.dep[1],z:0,hp:P.max,etat:'libre',t:0,saigne:[],lentT:0,vx3:null,fa:-Math.PI/2,ombre:true,ombreCD:0,rang:1});P.lx=P.x;P.ly=P.y;
  /* les golems le perdent : il est revenu dans l'ombre, loin d'eux */
  for(const g of G){g.voit=false;g.rem=0;g.hes=0;g.rue=-9;if(g.mode==='chasse'||g.mode==='fouille'){g.mode='ronde';g.ch=null;g.bruit=false;}}
  grpVoit={};piste=[];pisteBase=0;nVoient=0;
  eclatOmbre(P.x,P.y,0.6);son('ombre');majBoutons();p2Ecrans();
}

/* ---------------- la vague de flammes (tiers 1 et 2) : depuis les pieds de Grosbec, à travers toute la salle ---------------- */
/* L'abri : derrière ce qui est haut (les colonnes, les statues, les paravents, le cristal…), sur une longueur à la mesure de l'objet ; le feu
   se referme derrière. Les objets bas (bancs, vasques, la balustrade) ne protègent pas. Calculé une fois, rayon par rayon. */
let ABRIS=null;const NA=240;
function calculerAbris(){
  ABRIS=[];
  for(let i=0;i<NA;i++){
    const a=Math.PI*(i+0.5)/NA,c=Math.cos(a),s=Math.sin(a),L=[];let dedans=null,fin=40;
    for(let r=0.3;r<40;r+=0.08){
      const x=TP.ax+c*r,y=TP.ay+s*r;
      if(horsSalle(x,y,0.02)){fin=r;break;}
      const o=obsEn(x,y,0.02,true);
      if(o&&!dedans){dedans=o;}
      else if(!o&&dedans){const t=dedans.c?2*dedans.r:Math.max(dedans.w,dedans.d),S=clamp(t*2.2,1.6,4.5);L.push([r,r+S]);dedans=null;}
    }
    ABRIS.push({L,fin});
  }
}
function abrite(x,y){
  if(!ABRIS)calculerAbris();
  const a=Math.atan2(y-TP.ay,x-TP.ax);if(a<=0||a>=Math.PI)return true;
  const i=clamp(Math.floor(a/Math.PI*NA),0,NA-1),d=hyp(x-TP.ax,y-TP.ay);
  for(const [r0,r1] of ABRIS[i].L)if(d>=r0-0.1&&d<=r1)return true;
  return false;
}
function majVagueFeu(dt){
  const V=P2P.vague;
  if(PH2.etat==='chasse'&&PH2.tiers<3&&!PH2.vg&&!PH2.danse){
    PH2.vagueT-=dt;
    if(PH2.vagueT<=V.annonce&&!PH2.avert){PH2.avert=1;son('alerte');son('gColosse1');if(window.P3D&&P3D.pied)P3D.pied();p2Ecrans();}   /* (R) ceux de devant crient « Pisteur, cache-toi ! » */
    if(PH2.vagueT<=0){PH2.vg={t:0,tic:0};PH2.avert=0;PH2.vagueT=rnd(V.tous[0],V.tous[1]);son('zonde');secousse(7);p2Ecrans();}
  }
  const W=PH2.vg;if(!W)return;
  W.t+=dt;W.tic-=dt;
  const d=hyp(P.x-TP.ax,P.y-TP.ay),dans=W.t>=d/V.v&&W.t<=d/V.v+V.brule;
  W.brule=dans&&P.y>TP.ay-0.1&&!abrite(P.x,P.y)&&P.etat!=='saut'&&P.etat!=='sautOmbre';
  if(W.brule&&W.tic<=0&&P.etat!=='aterre'){W.tic=0.25;blesserP(Math.round(V.dps*0.25),{nom:'flammes',sx:TP.ax,sy:TP.ay});}
  if(W.t>40/V.v+V.brule){PH2.vg=null;p2Ecrans();}
}

/* ---------------- les orbes (tiers 2) : elles tombent devant Grosbec ; la lanterne de leur couleur ; la dague ×2 ---------------- */
function majOrbes(dt){
  const O=P2P.orbe;
  if(PH2.bonusT>0)PH2.bonusT=Math.max(0,PH2.bonusT-dt);
  if(PH2.tiers===2&&PH2.etat==='chasse'&&!PH2.orbe){
    PH2.orbeT-=dt;
    if(PH2.orbeT<=0){
      for(let k=0;k<60;k++){
        const a=rnd(0.35,Math.PI-0.35),r=rnd(TP.aura+1.3,TP.aura+4.2),x=TP.ax+Math.cos(a)*r,y=TP.ay+Math.sin(a)*r;
        if(horsSalle(x,y,0.6)||obsEn(x,y,0.6,false))continue;
        PH2.orbe={x,y,z:6,coul:Math.random()<0.5?'or':'rouge',t:0,porte:false};son('or');if(window.P3D&&P3D.lache)P3D.lache();break;
      }
      PH2.orbeT=rnd(O.tous[0],O.tous[1]);
    }
  }
  const B=PH2.orbe;if(!B)return;
  B.t+=dt;B.z=Math.max(0,6-B.t*9);
  if(B.porte){B.x=P.x;B.y=P.y;B.z=2.3;}
  else if(B.z<=0&&P.etat!=='aterre'&&hyp(P.x-B.x,P.y-B.y)<0.9){B.porte=true;son('prise');texte(P.x,P.y,2.4,B.coul==='or'?'🟡':'🔴','#fff');}
  if(B.porte){
    for(const [L,c] of [[TP.lo,'or'],[TP.lr,'rouge']]){
      if(hyp(P.x-L[0],P.y-L[1])<1.6){
        if(c===B.coul){PH2.orbe=null;PH2.bonusT=O.bonus;son('soin');son('or');flashB=0.3;texte(P.x,P.y,2.6,'×2','#ffe08a');PH2.stats.orbes=(PH2.stats.orbes||0)+1;if(window.P3D&&P3D.lanterne)P3D.lanterne(c);}
        else p2OrbeBoum();
        return;
      }
    }
  }
  if(B.t>=O.vie)p2OrbeBoum();
}
function p2OrbeBoum(){
  const B=PH2.orbe;if(!B)return;PH2.orbe=null;
  son('impact',B.x,B.y);secousse(6);etincelles(B.x,B.y,1,B.coul==='or'?'#ffd060':'#ff5040',16);parts.push({k:'onde',x:B.x,y:B.y,z:0,ox:0,oy:0,vie:.4,max:.4,s:2.6});
  if(P.etat!=='aterre'&&hyp(P.x-B.x,P.y-B.y)<P2P.orbe.rayon)blesserP(P2P.orbe.boom,{nom:'orbe',sx:B.x,sy:B.y});   /* (R) elle passe à travers les colonnes */
  if(window.P3D&&P3D.orbeBoum)P3D.orbeBoum(B);
}

/* ---------------- la danse des anneaux (tiers 3) : les gardes dansent aussi ---------------- */
const anneauDe=(x,y)=>clamp(Math.floor((hyp(x-TP.ax,y-TP.ay)-TP.aura)/P2P.danse.w),0,P2P.danse.n-1);
function majDanse(dt){
  const D=P2P.danse;
  if(PH2.tiers===3&&PH2.etat==='chasse'&&!PH2.danse){
    PH2.danseT-=dt;
    if(PH2.danseT<=0){PH2.danse={t:0,k:0,st:0,explose:false};PH2.danseT=D.tous;son('gColosse3');if(window.P3D&&P3D.sort)P3D.sort();
      for(const g of G){g.voit=false;g.rem=0;g.zone=null;if(g.mode==='chasse'||g.mode==='fouille'){g.mode='ronde';g.ch=null;}}   /* (R) ils oublient le Pisteur pour survivre */
      p2Ecrans();}
  }
  const Z=PH2.danse;if(!Z)return;
  const T=D.dure/D.motif.length;Z.t+=dt;Z.st+=dt;
  if(!Z.explose&&Z.st>=T*D.alerte){
    Z.explose=true;son('zanneau');secousse(5);const sur=D.motif[Z.k];
    if(P.etat!=='aterre'&&P.etat!=='saut'&&P.etat!=='sautOmbre'&&anneauDe(P.x,P.y)!==sur)blesserP(D.degat,{nom:'anneaux',sx:TP.ax,sy:TP.ay});
    for(const g of G)if(vivant(g)&&g.z<0.2&&anneauDe(g.x,g.y)!==sur)blesserG(g,D.degat,'anneau');
  }
  if(Z.st>=T){Z.k++;Z.st=0;Z.explose=false;if(Z.k>=D.motif.length)p2FinDanse();}
}
function p2FinDanse(){PH2.danse=null;p2Ecrans();}
/* (golems.js : appelée pour chaque golem avant ses règles) pendant la danse, il file vers l'anneau qui ne va pas exploser */
function p2Danse(g,dt){
  const Z=PH2.danse;if(!Z||g.sonne>0||g.dort||g.boule||g.etat==='roule')return false;
  const D=P2P.danse,sur=D.motif[Math.min(Z.k+(Z.explose?1:0),D.motif.length-1)];
  if(g.etat!=='normal'){g.etat='normal';g.t=0;g.zone=null;g.z=0;}
  g.voit=false;
  const a=Math.atan2(g.y-TP.ay,g.x-TP.ax),R=TP.aura+(sur+0.5)*D.w;
  if(anneauDe(g.x,g.y)!==sur){allerBut(g,TP.ax+Math.cos(a)*R,TP.ay+Math.sin(a)*R,g.vit*1.25,dt,0.3);g.regC=g.fa;}
  else{g.regC=g.fa+Math.sin(tReel*2+g.id*5)*0.8;}
  return true;
}

/* ---------------- la boucle ---------------- */
function majVagues(dt){
  phaseT+=dt;
  for(let i=0;i<2;i++){alerteT[i]-=dt;alerte[i]=alerteT[i]>0?Math.min(1,alerte[i]+dt*5):Math.max(0,alerte[i]-dt*2.5);}
  for(const s of file)if(!s.fait&&phaseT>=s.quand){s.fait=true;apparaitre(s.type,s.ou,s.spec,s.i);}
  file=file.filter(s=>!s.fait);
  if(essai||phase!=='vague')return;
  tVague+=dt;PH2.tT+=dt;
  if(P.bandages<50)P.bandages=REG.bandage.nb;                     /* (R) bandages illimités */
  if(PH2.mortT>0){PH2.mortT-=dt;if(PH2.mortT<=0)p2Relever();}
  PH2.flashC=Math.max(0,PH2.flashC-dt*1.5);PH2.flashErr=Math.max(0,PH2.flashErr-dt*1.8);
  /* le faux devant */
  if(PH2.etat==='chasse'&&!PH2.sym&&P2P.devant>0&&PH2.tT>=P2P.devant)p2Crier();
  /* les escouades : pas pendant qu'il est à terre (R : « les malus ne s'accumulent pas ») */
  if(PH2.etat==='chasse'&&PH2.mortT<=0){
    PH2.escT-=dt;
    if(PH2.escT<=0){if(escVivantes()<P2P.maxEsc){lancerEscouade();PH2.escT=P2P.escouade;}else PH2.escT=1.0;}
    if(PH2.tiers===3&&!PH2.colosse&&PH2.tT>=Math.max(20,P2P.devant*P2P.colosse)){PH2.colosse=true;lancerEscouade(['colosse','repare'],true);son('colosseArrive');}
  }
  /* l'aura de feu */
  PH2.auraK+=((PH2.etat==='chasse'||PH2.etat==='transfo'?1:0)-PH2.auraK)*Math.min(1,dt*(PH2.etat==='chasse'?2:3));
  PH2.auraTic-=dt;
  if(PH2.auraK>0.5&&P.etat!=='aterre'&&hyp(P.x-TP.gx,P.y-TP.gy)<TP.aura&&PH2.auraTic<=0){PH2.auraTic=0.5;blesserP(Math.round(P2P.aura*0.5),{nom:'aura',sx:TP.gx,sy:TP.gy-2});}
  /* la console : il s'y tient, elle s'ouvre */
  const pres=P.etat!=='aterre'&&hyp(P.x-TP.cx,P.y-TP.cy)<TP.cr&&PH2.etat==='chasse';
  if(pres!==PH2.ouvert){PH2.ouvert=pres;if(!pres)PH2.saisie=[];else son('clic');p2Ecrans();}
  majVagueFeu(dt);majOrbes(dt);majDanse(dt);
  if(PH2.etat==='donne'){PH2.donneT-=dt;if(PH2.donneT<=0)p2CodeTape();}
  else if(PH2.etat==='transfo'){PH2.transT-=dt;if(PH2.transT<=0)debutTiers(PH2.tiers+1);}
  if(ARMD.flash>0)ARMD.flash=Math.max(0,ARMD.flash-dt*6);
}

/* ---------------- la dague et l'embuscade sur le dos de l'armure (quand le code est tapé) ---------------- */
function armureAPortee(R){
  if(PH2.etat!=='frappe'||ARMD.hp<=0)return null;
  const d=hyp(ARMD.x-P.x,ARMD.y-P.y)-ARMD.r;return d<R?ARMD:null;
}
function cibleDague(marge){
  const g=cibleDague0(marge),a=armureAPortee(REG.dague.portee+(marge||0));
  if(!a)return g;if(!g)return a;
  return hyp(a.x-P.x,a.y-P.y)-a.r<hyp(g.x-P.x,g.y-P.y)-g.r?a:g;
}
function cibleProche(R){
  const g=cibleProche0(R),a=armureAPortee(R);
  if(!a)return g;if(!g)return a;
  return hyp(a.x-P.x,a.y-P.y)-a.r<hyp(g.x-P.x,g.y-P.y)-g.r?a:g;
}
function blesserG(g,dmg,src,opt){
  if(PH2.bonusT>0&&DU_PISTEUR[src])dmg*=2;                        /* (R) l'orbe : sa dague fait deux fois plus de dégâts pendant 20 s */
  if(g===ARMD)return blesserArmure(dmg,src);
  return blesserG0(g,dmg,src,opt);
}

/* ---------------- ce qui se voit en HTML : les trois de devant, la console, son code, la mort ---------------- */
const P2E={dev:$('p2devant'),con:$('p2console'),code:$('p2code'),mort:$('p2mort'),feu:$('p2feu'),btn:$('p2crier')};
function p2Ecrans(){
  if(!P2E.dev)return;
  const jeu=etatJeu==='jeu'&&!PH2.fini;
  /* les trois de devant : leurs symboles, criés (sur une vraie partie, ils les disent à voix haute) */
  const voir=jeu&&PH2.etat==='chasse';
  P2E.dev.classList.toggle('on',voir);
  if(voir){P2E.dev.innerHTML=HEROS.map((h,i)=>`<div class="hero${PH2.sym?' crie':''}"><span class="tete">${h.e}</span><b>${PH2.sym?PH2.sym[i]:'…'}</b></div>`).join('');}
  /* la console */
  P2E.con.classList.toggle('on',jeu&&PH2.ouvert);
  if(jeu&&PH2.ouvert){
    const cases=HEROS.map((h,i)=>`<i class="case${PH2.saisie[i]?' pleine':''}"><span class="tete">${h.e}</span>${PH2.saisie[i]||''}</i>`).join('');
    P2E.con.querySelector('.cases').innerHTML=cases;
    P2E.con.classList.toggle('attend',!PH2.sym);P2E.con.classList.toggle('erreur',PH2.flashErr>0.3);
  }
  /* son code à lui */
  P2E.code.classList.toggle('on',jeu&&PH2.etat==='donne'&&!!PH2.code);
  if(PH2.code)P2E.code.innerHTML=`<span class="mega">📣</span>${PH2.code.map(s=>`<b>${s}</b>`).join('')}<span class="vers">${HEROS.map(h=>h.e).join(' ')}</span>`;
  /* à terre */
  P2E.mort.classList.toggle('on',jeu&&PH2.mortT>0);
  /* « Pisteur, cache-toi ! » */
  P2E.feu.classList.toggle('on',jeu&&(!!PH2.avert||!!PH2.vg));   /* (le cri reste tant que le feu court) */
  if(P2E.btn)P2E.btn.classList.toggle('on',jeu&&PH2.etat==='chasse'&&!PH2.sym&&P2P.devant===0);
}
(()=>{
  if(!P2E.con)return;
  const T=P2E.con.querySelector('.touches');
  for(const s of SYMS){const b=document.createElement('button');b.textContent=s;b.setAttribute('aria-label','Symbole '+s);
    b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();initSon();p2Taper(s);});T.appendChild(b);}
  $('p2efface').addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();p2Effacer();});
  for(const el of [P2E.con,P2E.dev,P2E.code])el.addEventListener('pointerdown',e=>e.stopPropagation());
  if(P2E.btn)P2E.btn.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();p2Crier();});
})();
let p2MortVu=-1;
function p2MajMort(){if(PH2.mortT>0){const n=Math.ceil(PH2.mortT);if(n!==p2MortVu){p2MortVu=n;P2E.mort.querySelector('b').textContent=n;}}}

/* ---------------- dessiné sur le sol et par-dessus (vue.js les appelle) ---------------- */
function p2Sol(){
  /* l'aura de feu autour de Grosbec */
  if(PH2.auraK>0.02){
    const X=fx(TP.gx),Y=fy(TP.gy),R=TP.aura*FT,k=PH2.auraK,b=0.75+0.25*Math.sin(tReel*7);
    const gr=sx.createRadialGradient(X,Y,R*0.2,X,Y,R);gr.addColorStop(0,`rgba(255,120,30,${0.55*k})`);gr.addColorStop(0.75,`rgba(255,70,20,${0.42*k*b})`);gr.addColorStop(1,'rgba(255,40,10,0)');
    sx.fillStyle=gr;sx.beginPath();sx.arc(X,Y,R,0,TAU);sx.fill();
    sx.strokeStyle=`rgba(255,150,60,${0.9*k*b})`;sx.lineWidth=3.2*LW;sx.setLineDash([10*LW,7*LW]);sx.lineDashOffset=-tReel*30;sx.beginPath();sx.arc(X,Y,R*0.98,0,Math.PI);sx.stroke();sx.setLineDash([]);
  }
  /* la vague de flammes : le feu qui avance, sauf derrière ce qui est haut */
  if(PH2.vg){
    const V=P2P.vague,W=PH2.vg,r1=W.t*V.v,r0=Math.max(0,r1-V.v*V.brule);if(!ABRIS)calculerAbris();
    const X0=fx(TP.ax),Y0=fy(TP.ay),fl=0.85+0.15*Math.sin(tReel*23);
    /* une seule teinte qui va du sol roussi (derrière) au front brûlant (devant) ; les flammes elles-mêmes sont en 3D (rendu-p2.js) */
    const gr=sx.createRadialGradient(X0,Y0,r0*FT,X0,Y0,r1*FT);
    gr.addColorStop(0,'rgba(255,60,10,0)');gr.addColorStop(0.55,`rgba(255,80,20,${0.16*fl})`);gr.addColorStop(0.88,`rgba(255,130,40,${0.42*fl})`);gr.addColorStop(1,`rgba(255,215,140,${0.7*fl})`);
    sx.fillStyle=gr;sx.beginPath();
    for(let i=0;i<NA;i++){
      const A=ABRIS[i],a0=Math.PI*i/NA,a1=Math.PI*(i+1)/NA,lo=r0,hi=Math.min(r1,A.fin);if(hi<=lo)continue;
      let segs=[[lo,hi]];for(const [s0,s1] of A.L){const n=[];for(const [u,v] of segs){if(s1<=u||s0>=v){n.push([u,v]);continue;}if(s0>u)n.push([u,s0]);if(s1<v)n.push([s1,v]);}segs=n;}
      for(const [u,v] of segs){
        sx.moveTo(X0+Math.cos(a0)*u*FT,Y0+Math.sin(a0)*u*FT);sx.lineTo(X0+Math.cos(a0)*v*FT,Y0+Math.sin(a0)*v*FT);
        sx.lineTo(X0+Math.cos(a1)*v*FT,Y0+Math.sin(a1)*v*FT);sx.lineTo(X0+Math.cos(a1)*u*FT,Y0+Math.sin(a1)*u*FT);sx.closePath();
      }
    }
    sx.fill();
  }else if(PH2.avert){
    /* le préavis : le sol rougeoie au pied de Grosbec */
    const X=fx(TP.ax),Y=fy(TP.ay),R=(TP.aura+1.5)*FT,a=0.35+0.25*Math.sin(tReel*14);
    const gr=sx.createRadialGradient(X,Y,0,X,Y,R);gr.addColorStop(0,`rgba(255,90,20,${a})`);gr.addColorStop(1,'rgba(255,60,10,0)');sx.fillStyle=gr;sx.beginPath();sx.arc(X,Y,R,0,Math.PI);sx.fill();
  }
  /* la danse des anneaux : de l'énergie qui monte dans les anneaux qui vont éclater ; celui qui reste calme est bordé d'or */
  if(PH2.danse){
    const D=P2P.danse,Z=PH2.danse,sur=D.motif[Z.k],T=D.dure/D.motif.length,X=fx(TP.ax),Y=fy(TP.ay);
    const arc=(R,w,c)=>{sx.strokeStyle=c;sx.lineWidth=w;sx.beginPath();sx.arc(X,Y,R*FT,0,Math.PI);sx.stroke();};
    for(let k=0;k<D.n;k++){
      const a=TP.aura+k*D.w,b=k===D.n-1?a+D.w*2.2:a+D.w;
      if(k===sur){sx.beginPath();sx.arc(X,Y,b*FT,0,Math.PI);sx.arc(X,Y,a*FT,Math.PI,0,true);sx.closePath();sx.fillStyle='rgba(255,246,210,.22)';sx.fill();arc(a+0.15,3*LW,'rgba(255,224,140,.9)');arc(b-0.15,3*LW,'rgba(255,224,140,.9)');continue;}
      if(!Z.explose){const p=clamp(Z.st/(T*D.alerte),0,1);
        for(let q=0;q<4;q++){const u=((tReel*0.9+q/4)%1),R=a+(b-a)*u;arc(R,(2+3*p)*LW,`rgba(255,${150-Math.floor(100*p)},${60-Math.floor(30*p)},${(0.3+0.6*p)*Math.sin(u*Math.PI)})`);}}
      else{const p=clamp((Z.st-T*D.alerte)/(T*(1-D.alerte)),0,1);
        sx.beginPath();sx.arc(X,Y,b*FT,0,Math.PI);sx.arc(X,Y,a*FT,Math.PI,0,true);sx.closePath();sx.fillStyle=`rgba(255,${230-Math.floor(120*p)},150,${0.65*(1-p)*(1-p)})`;sx.fill();}
    }
  }
  /* l'orbe : son ombre au sol (Romain : « on ne sait pas exactement où elle est »), et elle qui tombe */
  const B=PH2.orbe;
  if(B&&!B.porte){const r=(0.5+0.25*(1-Math.min(1,B.z/6)))*FT,c=B.coul==='or'?'255,200,80':'255,70,50';
    sx.fillStyle='rgba(0,0,0,.35)';sx.beginPath();sx.ellipse(fx(B.x),fy(B.y),r,r*0.8,0,0,TAU);sx.fill();
    const p=clamp(B.t/P2P.orbe.vie,0,1);sx.strokeStyle=`rgba(${c},.85)`;sx.lineWidth=2.6*LW;sx.beginPath();sx.arc(fx(B.x),fy(B.y),0.75*FT,-Math.PI/2,-Math.PI/2+TAU*(1-p));sx.stroke();}
  /* la console : un cercle bleu au sol, là où il faut se tenir */
  if(PH2.etat==='chasse'){const a=PH2.sym?0.55+0.35*Math.sin(tReel*5):0.3;sx.strokeStyle=`rgba(110,230,255,${a})`;sx.lineWidth=2.6*LW;sx.setLineDash([7*LW,5*LW]);sx.beginPath();sx.arc(fx(TP.cx),fy(TP.cy),TP.cr*0.8*FT,0,TAU);sx.stroke();sx.setLineDash([]);}
  /* les lanternes, quand il porte une orbe : celle de sa couleur l'appelle */
  if(B&&B.porte){const L=B.coul==='or'?TP.lo:TP.lr,c=B.coul==='or'?'255,210,90':'255,80,60',p=(tReel*1.3)%1;sx.strokeStyle=`rgba(${c},${0.9*(1-p)})`;sx.lineWidth=3*LW;sx.beginPath();sx.arc(fx(L[0]),fy(L[1]),(0.7+p*1.2)*FT,0,TAU);sx.stroke();}
}
function p2Air(){
  /* la barre du dos de l'armure (quand on peut la frapper) */
  if(PH2.etat==='frappe'||PH2.etat==='donne'){
    const e=scr(ARMD.x,ARMD.y-0.6,6.0);if(e){const w=150,k=clamp(ARMD.hp/ARMD.max,0,1),X=clamp(e[0],w/2+10,Ws-w/2-10),Y=clamp(e[1],86,Hs-60);
      cx.fillStyle='rgba(0,0,0,.72)';cx.fillRect(X-w/2-2,Y-3,w+4,12);cx.fillStyle='#3a1210';cx.fillRect(X-w/2,Y-1,w,8);
      cx.fillStyle=ARMD.flash>0?'#fff':'#ffb040';cx.fillRect(X-w/2,Y-1,w*k,8);
      cx.font='900 11px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='bottom';cx.lineWidth=3;cx.strokeStyle='rgba(0,0,0,.8)';cx.strokeText(Math.ceil(ARMD.hp)+' / '+ARMD.max,X,Y-5);cx.fillStyle='#ffe08a';cx.fillText(Math.ceil(ARMD.hp)+' / '+ARMD.max,X,Y-5);
      if(PH2.etat==='frappe')etoiles(X,Y-24,4,22);}
  }
  /* l'orbe qu'il porte : un anneau qui se vide au-dessus de sa tête */
  const B=PH2.orbe;
  if(B&&B.porte){const e=scr(P.x,P.y,3.0);if(e){const p=clamp(B.t/P2P.orbe.vie,0,1);cx.strokeStyle='rgba(0,0,0,.6)';cx.lineWidth=5;cx.beginPath();cx.arc(e[0],e[1],13,0,TAU);cx.stroke();
    cx.strokeStyle=p>0.7?((((tReel*10)|0)%2)?'#fff':'#ff5040'):B.coul==='or'?'#ffd060':'#ff5040';cx.lineWidth=3.4;cx.beginPath();cx.arc(e[0],e[1],13,-Math.PI/2,-Math.PI/2+TAU*(1-p));cx.stroke();}}
}
function p2Interface(L){
  /* le tiers, et ce qui se passe */
  cx.font='800 12px Nunito,sans-serif';cx.textAlign='left';cx.textBaseline='top';
  cx.fillStyle='rgba(241,231,208,.85)';cx.fillText(`Tiers ${PH2.tiers} / 3`,L,32);
  cx.font='900 15px Nunito,sans-serif';cx.fillStyle=P.ombre?'#c8b6ff':nVoient>0?'#ff7a6a':'#9fe6c0';cx.fillText(P.ombre?'◐':nVoient>0?'◉':'○',L+80,30);
  const ic=PH2.etat==='chasse'?'🔥':PH2.etat==='frappe'?'🗡️':PH2.etat==='donne'?'📣':'';
  if(ic){cx.font='15px sans-serif';cx.fillText(ic,L+100,29);}
  /* l'orbe bien rapportée : ×2 et ce qu'il en reste */
  if(PH2.bonusT>0){const x=L+214,y=17,k=PH2.bonusT/P2P.orbe.bonus;cx.fillStyle='rgba(30,22,6,.85)';disque(x,y,12);cx.strokeStyle='#ffd23a';cx.lineWidth=2.4;cx.beginPath();cx.arc(x,y,12,-Math.PI/2,-Math.PI/2+TAU*k);cx.stroke();
    cx.font='900 11px Nunito,sans-serif';cx.textAlign='center';cx.textBaseline='middle';cx.fillStyle='#ffe08a';cx.fillText('×2',x,y+0.5);}
  if(PH2.flashErr>0){cx.globalAlpha=PH2.flashErr*0.35;cx.fillStyle='#ff2a10';cx.fillRect(0,0,Ws,Hs);cx.globalAlpha=1;}
  if(PH2.flashC>0){cx.globalAlpha=PH2.flashC*0.3;cx.fillStyle='#8ff0ff';cx.fillRect(0,0,Ws,Hs);cx.globalAlpha=1;}
  p2MajMort();
}

/* ---------------- la fin, la pause, le pont vers la 3D ---------------- */
function montrerVictoire(){
  etatJeu='fin';boutonsJeu(false);p2Ecrans();
  finCarte.innerHTML=`<h1>Grosbec est tombé !</h1>
  <div class="stats"><span>Durée</span><b>${duree()}</b><span>Golems tombés</span><b>${stats.tues}</b><span>Erreurs de code</span><b>${PH2.stats.erreurs}</b><span>Fois à terre</span><b>${PH2.stats.morts}</b><span>Orbes rapportées</span><b>${PH2.stats.orbes||0}</b><span>Escouades</span><b>${PH2.stats.escouades||0}</b></div>
  <div class="bas"><button class="jaune" id="fRejouer">Rejouer</button></div>`;
  finEl.classList.add('on');$('fRejouer').onclick=()=>demarrer(0,false);
}
(()=>{
  const b=$('p2reg');if(!b)return;
  const CHOIX=[30,60,90,120,180,240,0],nom=v=>v===0?'au bouton 📣':v<60?v+' s':v%60?Math.floor(v/60)+' min '+(v%60):v/60+' min';
  try{const t=localStorage.getItem('p2pisteur_devant');if(t!==null&&CHOIX.includes(+t))P2P.devant=+t;}catch(e){}
  const maj=()=>{b.textContent='Devant : '+nom(P2P.devant);};maj();
  b.onclick=()=>{P2P.devant=CHOIX[(CHOIX.indexOf(P2P.devant)+1)%CHOIX.length];try{localStorage.setItem('p2pisteur_devant',P2P.devant);}catch(e){}maj();p2Ecrans();};
})();
window.P2P_V=P2P.vague;window.P2P=P2P;
Object.assign(window.JEU,{horsSalle:(x,y,m)=>horsSalle(x,y,m),abrite:(x,y)=>abrite(x,y),PH2});
window.__p2={PH2,P2P,TP,ARMD,p2Crier,p2Taper,p2CodeBon,p2Donne,p2CodeTape,debutTiers,lancerEscouade,escVivantes,abrite,anneauDe,blesserArmure,p2OrbeBoum};

/* ===== ecrans ===== */
/* ======================= les doigts et les touches ======================= */
function loc(e){return [e.clientX/innerWidth*Ws,e.clientY/innerHeight*Hs];}
can.addEventListener('pointerdown',e=>{
  e.preventDefault();initSon();
  if(etatJeu!=='jeu'||enPause)return;
  const [x,y]=loc(e);
  if(e.clientX<innerWidth*0.5&&joy.id===null){joy.id=e.pointerId;joy.bx=x;joy.by=y;joy.vx=joy.vy=0;joy.mx=joy.my=0;joyVu=true;try{can.setPointerCapture(e.pointerId);}catch(_){}}
});
can.addEventListener('pointermove',e=>{
  if(e.pointerId!==joy.id)return;e.preventDefault();
  const [x,y]=loc(e),R=joyR();let dx=x-joy.bx,dy=y-joy.by,d=hyp(dx,dy);
  if(d>R*1.2){joy.bx+=dx/d*(d-R*1.2);joy.by+=dy/d*(d-R*1.2);dx=x-joy.bx;dy=y-joy.by;d=hyp(dx,dy);}
  const m=Math.min(1,d/R);joy.vx=d>0?dx/d*m:0;joy.vy=d>0?dy/d*m:0;
  if(m<0.14){joy.mx=joy.my=0;return;}
  const wx=dx,wy=dy/K,n=hyp(wx,wy)||1,f=Math.min(1,(m-0.14)/0.6);joy.mx=wx/n*f;joy.my=wy/n*f;
});
function finDoigt(e){if(e.pointerId===joy.id){joy.id=null;joy.mx=joy.my=joy.vx=joy.vy=0;}}
can.addEventListener('pointerup',finDoigt);can.addEventListener('pointercancel',finDoigt);can.addEventListener('lostpointercapture',finDoigt);
can.addEventListener('contextmenu',e=>e.preventDefault());
document.addEventListener('gesturestart',e=>e.preventDefault());
const BT=[null,$('b1'),$('b2'),$('b3'),$('b4')],bSaut=BT[3],bPause=$('bPause'),btnGo=$('btnGo');
const LBL=[null,$('l1'),$('l2'),$('l3'),$('l4')];
/* un bouton : l'appui compte au moment où le doigt se pose */
function bouton(n){
  const el=BT[n];
  el.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();initSon();el.classList.add('appui');tenu[n]=true;appui(n);try{el.setPointerCapture(e.pointerId);}catch(_){}});
  const fin=()=>{el.classList.remove('appui');tenu[n]=false;};
  el.addEventListener('pointerup',fin);el.addEventListener('pointercancel',fin);el.addEventListener('lostpointercapture',fin);
  el.addEventListener('contextmenu',e=>e.preventDefault());
}
for(let n=1;n<=4;n++)bouton(n);
/* les trois cartes dorées : un simple appui, comme les autres boutons */
const CT={fleche:$('cFleche'),sifflet:$('cSifflet'),cape:$('cCape')};
for(const nom of CARTES){
  const el=CT[nom];
  el.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();initSon();el.classList.add('appui');jouerCarte(nom);try{el.setPointerCapture(e.pointerId);}catch(_){}});
  const fin=()=>{el.classList.remove('appui');};
  el.addEventListener('pointerup',fin);el.addEventListener('pointercancel',fin);el.addEventListener('lostpointercapture',fin);
  el.addEventListener('contextmenu',e=>e.preventDefault());
}
/* rien à lire : un bouton refusé tremble, et le bouton qui débloque la situation clignote (le bouton d'ombre, le plus souvent) */
function animer(el,c){el.classList.remove(c);void el.offsetWidth;el.classList.add(c);}
for(const el of [...BT.slice(1),...Object.values(CT)])el.addEventListener('animationend',()=>{el.classList.remove('non');el.classList.remove('appel');});
function refuser(n,vers){animer(BT[n],'non');if(vers)animer(BT[vers],'appel');}
function refuserCarte(nom,versOmbre){animer(CT[nom],'non');if(versOmbre)animer(BT[4],'appel');}
const TOUCHES={ArrowUp:'h',KeyW:'h',KeyZ:'h',ArrowDown:'b',KeyS:'b',ArrowLeft:'g',KeyA:'g',KeyQ:'g',ArrowRight:'d',KeyD:'d'};
const TB={KeyJ:1,KeyK:2,Space:3,KeyL:4},TC={Digit1:'fleche',Digit2:'sifflet',Digit3:'cape'};
addEventListener('keydown',e=>{
  if(demo){if(e.code==='Enter'||e.code==='Space'){e.preventDefault();btnGo.click();}return;}
  if(TOUCHES[e.code]){clav[TOUCHES[e.code]]=1;joyVu=true;e.preventDefault();}
  else if(TB[e.code]){e.preventDefault();if(!e.repeat){initSon();tenu[TB[e.code]]=true;appui(TB[e.code]);}}
  else if(TC[e.code]){e.preventDefault();if(!e.repeat){initSon();jouerCarte(TC[e.code]);}}
  else if(e.code==='Escape'||e.code==='KeyP'){if(etatJeu==='jeu')enPause?reprendre():ouvrirPause();}
});
addEventListener('keyup',e=>{if(TOUCHES[e.code])clav[TOUCHES[e.code]]=0;else if(TB[e.code])tenu[TB[e.code]]=false;});
addEventListener('blur',()=>{clav.h=clav.b=clav.g=clav.d=0;for(let n=1;n<=4;n++)tenu[n]=false;});

/* ======================= les quatre boutons, leurs huit visages ======================= */
const NOMS=[null,['dague','embuscade'],['assommer','assommer'],['saut',"saut<br>d'ombre"],['ombre','bandage']];      /* le bouton 2 ne sert que dans l'ombre : à découvert il est gris */
const nb4=$('nb4');let nbVu=-1;
let etatBt='';
function majBoutons(){
  const o=P.ombre&&etatJeu==='jeu',cle=(o?'o':'d')+P.rang;
  if(cle===etatBt)return;etatBt=cle;
  for(let n=1;n<=4;n++){BT[n].classList.toggle('ombre',o);LBL[n].innerHTML=NOMS[n][o?1:0];}
  BT[2].classList.toggle('vide',!o);
  BT[1].classList.toggle('rang2',!o&&P.rang===2);BT[1].classList.toggle('rang3',!o&&P.rang===3);
}
/* les recharges (un voile qui se vide), le bouton d'ombre gris ou allumé, et le rond jaune sur le bouton qui sert maintenant */
const rcVu=[0,-1,-1,-1,-1];let btT=0,b4Etat='',anneauVu=[0,false,false,false,false];
function recharge(n,k){k=Math.round(clamp(k,0,1)*40)/40;if(k!==rcVu[n]){rcVu[n]=k;BT[n].style.setProperty('--r',k);}}
function anneau(n,on){if(anneauVu[n]!==on){anneauVu[n]=on;BT[n].classList.toggle('anneau',on);}}
const ctVu={},ctR={};
function majCartesUI(){
  for(const nom of CARTES){
    /* jouée : éteinte ; la cape en cours : elle brille ; dans l'ombre avec un golem à viser : prête ; dans l'ombre sans cible : elle attend ; à découvert : pâle */
    const el=CT[nom],o=P.ombre&&etatJeu==='jeu',e=P.capeT>0&&nom==='cape'?'c':!P.cartes[nom]?'u':o&&(nom==='cape'||P.cibles[nom])?'p':o?'t':'a';
    if(ctVu[nom]!==e){ctVu[nom]=e;el.classList.toggle('use',e==='u');el.classList.toggle('pret',e==='p');el.classList.toggle('attend',e==='t');el.classList.toggle('active',e==='c');}
    /* la cape : le voile se referme pendant ses dix secondes */
    let k=nom==='cape'&&P.capeT>0?1-P.capeT/REG.cartes.cape.dur:0;
    k=Math.round(clamp(k,0,1)*40)/40;if(ctR[nom]!==k){ctR[nom]=k;el.style.setProperty('--r',k);}
  }
}
function majRecharges(){
  majBoutons();majCartesUI();
  if(nbVu!==-2){nbVu=-2;nb4.textContent='∞';}
  if(P.ombre){
    recharge(1,0);recharge(2,0);
    recharge(3,P.cibleSO?0:Math.max(P.sautOmbreCD/REG.sautOmbre.cd,P.sautCD/REG.saut.cd));
    /* le bandage : le voile se vide pendant les trois secondes ; gris s'il n'en reste plus ou si le Pisteur n'est pas blessé */
    const soin=P.etat==='bandage',utile=P.bandages>0&&P.hp<P.max,e=soin||utile?'o':'ox';
    recharge(4,soin?1-P.t/REG.bandage.dur:0);
    if(e!==b4Etat){b4Etat=e;BT[4].classList.remove('pret');BT[4].classList.toggle('eteint',e==='ox');}
    anneau(4,utile&&!soin&&P.hp<=60&&stats.bandagesPoses<1&&!P.aPortee);anneau(1,!!P.aPortee&&stats.embuscades+stats.assommes<2);
  }else{
    recharge(1,0);recharge(2,0);recharge(3,P.sautCD/REG.saut.cd);recharge(4,P.ombreCD/REG.ombre.cd);
    /* gris tant qu'un golem le voit ; dès que plus personne ne le voit, le voile se vide en trois secondes ; puis il s'allume */
    const dispo=phase==='vague'&&nVoient===0&&P.ombreCD<=0&&!BLOQUE[P.etat],e=dispo?'p':nVoient>0||phase!=='vague'?'e':'a';
    if(e!==b4Etat){b4Etat=e;BT[4].classList.toggle('eteint',e==='e');BT[4].classList.toggle('pret',dispo);}
    anneau(4,dispo&&stats.ombres<3);anneau(1,false);
  }
}
function boutonsJeu(on){for(let n=1;n<=4;n++)BT[n].classList.toggle('on',on);for(const nom of CARTES)CT[nom].classList.toggle('on',on);bPause.classList.toggle('on',on);if(!on)for(let n=1;n<=4;n++)anneau(n,false);}

/* ======================= les écrans ======================= */
const regles=$('regles'),pauseEl=$('pause'),finEl=$('fin'),finCarte=$('finCarte');
let essai=false,fige=false;
function nettoyerMonde(){
  OBS=OBS0.map(o=>({...o}));majGrille();
  G=[];javs=[];obus=[];parts=[];file=[];leurres=[];porte[0]=porte[1]=0;alerte[0]=alerte[1]=0;alerteT[0]=alerteT[1]=0;grpVoit={};grpColere={};grpFrappe={};piste=[];pisteBase=0;nFlair=0;
  hitstop=0;sec=0;flashR=0;flashB=0;flashV=0;defaiteDans=0;finDans=0;nVoient=0;
}
function nouveauxStats(){return {cartes:0,repares:0,dechaines:0,endormis:0,siffles:0,reprises:0,tues:0,tuesEntreEux:0,degats:0,entreEux:0,recus:0,saignement:0,coups:0,esquives:0,embuscades:0,assommes:0,dagues:0,sauts:0,sautsOmbre:0,coleres:0,pares:0,flaires:0,chaines:0,boules:0,insensibles:0,
  bandagesPoses:0,bandagesPerdus:0,soins:0,ombres:0,reperages:0,semes:0,murs:0,chutes:0,tings:0,colles:0,dalles:0,javelots:0,obus:0,caram:0,bang:0,abris:0,tOmbre:0,tVu:0,par:{},vieFin:[],debut:tReel};}
function demarrer(i,garder,sauve){
  if(!demoPose){initSon();musique(true);}
  for(const el of [regles,finEl,pauseEl])el.classList.remove('on');enPause=false;essai=false;
  const st=stats;resetP();if(!garder){stats=nouveauxStats();sauves=[];}else stats=st;
  if(sauve){P.hp=sauve.hp;P.bandages=sauve.bandages;P.cartes=Object.assign({},sauve.cartes);stats.reprises++;}
  nettoyerMonde();
  etatJeu='jeu';boutonsJeu(true);etatBt='';b4Etat='';majBoutons();majCamera(10);
  dernier=performance.now();demarrerVague(i||0);
}
function ouvrirPause(){
  if(etatJeu!=='jeu')return;enPause=true;pauseEl.classList.add('on');
  $('pMesures').textContent=`Mesures (phase 2) : image ${can.width} × ${can.height} · ${fpsMoy.toFixed(0)} images par seconde · pire seconde ${pire<999?pire.toFixed(0):'—'} · finesse ${finesse} · appareil ${vitesseApp} · ${GS.cuits} images de golems`;
}
function reprendre(){enPause=false;pauseEl.classList.remove('on');regles.classList.remove('on');dernier=performance.now();}
bPause.onclick=()=>enPause?reprendre():ouvrirPause();
$('pReprendre').onclick=reprendre;
$('pSuivant').onclick=()=>{reprendre();passerVague();};
$('pVague').onclick=()=>{pauseEl.classList.remove('on');choisirVague(false);};
$('pSon').onclick=()=>{sonOn=!sonOn;couperSon();$('pSon').textContent=sonOn?'Son : oui':'Son : non';};
$('pRecommencer').onclick=()=>demarrer(0,false);
/* (version 15) ouvert depuis la salle des jeux du site : un bouton pour y revenir */
if(/[?&]depuis=salle/.test(location.search)){const b=$('pSalle');b.hidden=false;b.onclick=()=>{location.href='salle.html';};}
btnGo.onclick=()=>{if(btnGo.disabled)return;finExtrait();demarrer(0,false);};
function duree(){const s=Math.round(tReel-stats.debut);return `${Math.floor(s/60)} min ${String(s%60).padStart(2,'0')}`;}
function victoire(){finDans=1.3;son('victoire');musique(false);}
function montrerVictoire0(){
  etatJeu='fin';boutonsJeu(false);
  finCarte.innerHTML=`<h1>La garde est en miettes !</h1>
  <div class="stats"><span>Durée</span><b>${duree()}</b><span>Golems tombés</span><b>${stats.tues}</b><span>Tombés entre eux</span><b>${stats.tuesEntreEux}</b><span>Embuscades</span><b>${stats.embuscades}</b><span>Golems assommés</span><b>${stats.assommes}</b><span>Golems semés</span><b>${stats.semes}</b><span>Coups esquivés</span><b>${stats.esquives}</b><span>Vie perdue</span><b>${Math.round(stats.recus)}</b><span>Bandages posés</span><b>${stats.bandagesPoses-stats.bandagesPerdus} sur ${REG.bandage.nb}</b><span>Vie à la fin</span><b>${Math.ceil(P.hp)}</b></div>
  <div class="bas"><button class="jaune" id="fRejouer">Rejouer</button></div>`;
  finEl.classList.add('on');$('fRejouer').onclick=()=>demarrer(0,false);
}
/* De quelle vague repartir ? (Romain, 25 novembre, 22 h : « quand on meurt au stage 7, c'est trop frustrant de tout recommencer ».)
   Le jeu a gardé la vie, les bandages et les cartes qu'on avait en commençant chaque vague : on choisit, et on les retrouve.
   Chaque tuile les affiche, pour ne pas choisir à l'aveugle (vague 7 commencée avec 3 points de vie ? mieux vaut repartir de la 6).
   Pas un mot d'explication : le numéro de la vague, un cœur, un pansement, les cartes ; le rond jaune est sur celle où il est tombé. */
function choisirVague(aTerre){
  let t='';
  for(let i=0;i<VAGUES.length;i++){
    const s=sauves[i];if(!s)continue;
    const nc=CARTES.reduce((a,n)=>a+(s.cartes[n]?1:0),0);
    t+=`<button class="jaune tuile${i===vague?' anneau':''}" data-vague="${i}" aria-label="Repartir de la vague ${i+1} : ${Math.ceil(s.hp)} points de vie, ${s.bandages} bandages, ${nc} cartes"><b>Vague ${i+1}</b><span>❤ ${Math.ceil(s.hp)} · 🩹 ${s.bandages} · ✦ ${nc}</span></button>`;
  }
  finCarte.innerHTML=`<div class="tuiles">${t}</div>
  <div class="bas">${aTerre?'<button class="gris" id="fDebut">Tout recommencer</button>':'<button class="gris" id="fRetour">Retour</button>'}</div>`;
  finEl.classList.add('on');
  for(const b of finCarte.querySelectorAll('[data-vague]'))b.onclick=()=>{const i=+b.dataset.vague;demarrer(i,true,sauves[i]);};
  if(aTerre)$('fDebut').onclick=()=>demarrer(0,false);else $('fRetour').onclick=()=>{finEl.classList.remove('on');pauseEl.classList.add('on');};
}
function defaite(){
  musique(false);etatJeu='fin';boutonsJeu(false);
  choisirVague(true);
}

/* ======================= la boucle ======================= */
let dernier=performance.now(),fpsN=0,fpsT=0,fpsMoy=60,pire=999,essaisFps=0,rythmeD=null,chargeT0=0,prepare=0;
function chargement(){
  /* pendant que la barre avance : on cuit la salle, puis le Pisteur, puis les golems ; ensuite l'extrait démarre et le bouton jaune s'allume */
  const el=$('chargement').firstElementChild;
  if(prepare===0){prepare=1;el.style.width='6%';return;}
  if(prepare===1){preparerImages();prepare=2;chargeT0=tReel;PS.lancer(S0,()=>{});return;}
  if(prepare===2){
    if(PS.essentiel&&Salle.pret){prepare=3;btnGo.disabled=false;btnGo.classList.add('anneau');el.style.width='100%';regles.classList.add('pret');if(/[?&]extrait=oui/.test(location.search))lancerExtrait();}   /* (version 15, Romain, 26 novembre, 18 h : plus d'extrait avant de jouer, « juste un bouton démarrer » ; ?extrait=oui pour le revoir) */
    else el.style.width=Math.round(8+PS.avance*92)+'%';
  }
}
function pasDeJeu(dt){
  lireEntrees();majJoueur(dt);
  majPerception(dt);majGolems(dt);majProjectiles(dt);majVagues(dt);
}
function boucle(now){
  requestAnimationFrame(boucle);
  let dt=(now-dernier)/1000;dernier=now;if(!(dt>0))dt=0.016;dt=Math.min(dt,0.05);
  tReel+=dt;
  if(prepare<3)chargement();else if(etatJeu!=='jeu'||enPause){GS.precuire(6);}
  {const d=etatJeu==='jeu'&&!enPause;if(d!==rythmeD){rythmeD=d;PS.rythme(d);}}
  const actif=etatJeu==='jeu'&&!enPause&&!tourne&&!fige;
  if(actif){
    fpsN++;fpsT+=dt;
    if(fpsT>=1.5){fpsMoy=fpsN/fpsT;fpsN=0;fpsT=0;if(tReel-stats.debut>4)pire=Math.min(pire,fpsMoy);
      /* si l'appareil peine, l'image devient moins fine (la finesse 3 : le dernier recours, seulement sous 27 images par seconde) */
      if((fpsMoy<33&&finesse<2||fpsMoy<27&&finesse===2)&&essaisFps<5&&PS.complet&&!/[?&]finesse=/.test(location.search)){essaisFps++;finesse++;try{localStorage.setItem('pisteur5_finesse',finesse);}catch(e){}taille();}}
    if(GS.file)GS.precuire(2.5);
    if(demo)pasExtrait(dt);
    if(hitstop>0)hitstop-=dt;
    else{
      const pr=window.__prof,u0=pr?performance.now():0;
      pasDeJeu(dt);
      if(pr)pr.regles=(pr.regles||0)+performance.now()-u0;
    }
    majParts(dt);
    porte[0]=Math.max(0,porte[0]-dt*0.45);porte[1]=Math.max(0,porte[1]-dt*0.45);
    const d=hyp(P.x-P.lx,P.y-P.ly);P.court=d>0.004&&P.etat==='libre';P.pas+=d;P.lx=P.x;P.ly=P.y;
    btT-=dt;if(btT<=0){btT=0.08;majRecharges();}
    if(defaiteDans>0){defaiteDans-=dt;if(defaiteDans<=0)defaite();}
    if(finDans>0){finDans-=dt;if(finDans<=0)montrerVictoire();}
  }
  sec=Math.max(0,sec-dt*26);flashR=Math.max(0,flashR-dt*1.6);flashB=Math.max(0,flashB-dt*1.2);flashV=Math.max(0,flashV-dt*2.2);
  majSon(actif);
  dessiner(dt);
  if(window.V3TICK)window.V3TICK();
}

/* ======================= une scène posée à la main (les essais, et l'extrait) ======================= */
function poserScene(p,golems,opt){
  opt=opt||{};demarrer(0,false);G=[];file=[];essai=true;bandeau=null;
  if(opt.sansObstacles){OBS=OBS.filter(o=>o.fond);majGrille();}
  P.x=p[0];P.y=p[1];P.fa=p[2]||0;P.lx=P.x;P.ly=P.y;majCamera(10);
  for(const s of golems){const g=nouveauGolem(s.t,s.x,s.y,s.x,s.y,{grp:s.grp||1,poste:s.immobile?[s.x,s.y]:s.poste,a:s.fa,route:s.route});g.etat='normal';g.fa=g.reg=g.regC=s.fa||0;g.posteA=s.fa||0;
    g.cd=s.cd==null?0:s.cd;g.cdS=s.cdS==null?0:s.cdS;g.cdM=s.cdM==null?0:s.cdM;if(s.hp)g.hp=s.hp;if(s.vit!=null)g.vit=s.vit;G.push(g);}
  return G.length;
}

/* ======================= l'extrait =======================
   (Romain, 25 novembre, 23 h : « Enlève-moi tous les tutos, tous les textes qui expliquent. Au moment de jouer au mini-jeu, le seul truc
   que tu peux faire, c'est montrer une sorte d'extrait pour qu'on comprenne comment ça marche. Et pas de texte. »)
   Avant de jouer, le jeu se joue tout seul : trois petites scènes qui tournent en boucle, sans un mot et sans un son. Un doigt blanc
   se pose sur les boutons, la manette de gauche bouge : on voit ce qu'on touche et ce que ça fait. C'est le vrai jeu, avec ses vraies
   règles, joué par une suite de gestes écrite d'avance. Le bouton jaune est là dès le début : on n'est pas obligé de regarder.
     1. personne ne regarde : le bouton d'ombre, on arrive par-derrière, la tête de mort ;
     2. un golem te voit : le bouton d'ombre est gris ; un mur entre vous, trois secondes, il se rallume ;
     3. du rouge par terre : le saut, puis la dague, trois fois. */
const doigtEl=$('doigt');
function doigtSur(el,dur){const r=el.getBoundingClientRect();doigtEl.style.left=(r.left+r.width/2)+'px';doigtEl.style.top=(r.top+r.height/2)+'px';doigtEl.classList.add('pose');el.classList.add('appui');demo.doigt={el,t:dur||0.3};}
function doigtLeve(){if(demo&&demo.doigt){demo.doigt.el.classList.remove('appui');demo.doigt=null;}doigtEl.classList.remove('pose');}
/* les gestes d'une scène : chacun rend true quand il est fini (t : le temps passé dans ce geste) */
const EX={
  attendre:d=>t=>t>=d,
  toucher:n=>(t,D)=>{if(!D.fait){D.fait=true;doigtSur(BT[n],0.32);appui(n);}return t>=0.45;},
  tenir:(n,d)=>(t,D)=>{if(!D.fait){D.fait=true;doigtSur(BT[n],d);tenu[n]=true;appui(n);}if(t>=d){tenu[n]=false;return true;}return false;},
  /* marcher jusqu'à un point, en contournant les murs */
  aller:(x,y,v)=>(t,D)=>{
    const d=hyp(x-P.x,y-P.y);if(d<0.12||t>7){robot.mx=robot.my=0;return true;}
    if(!D.ch)D.ch=champ(x,y);
    let tx=x,ty=y;if(!vue(P.x,P.y,x,y,true)){const q=pasVers({x:P.x,y:P.y,r:0.33},D.ch);tx=q[0];ty=q[1];}
    const e=hyp(tx-P.x,ty-P.y)||1,k=(v||1)*Math.min(1,d/0.5+0.35);robot.mx=(tx-P.x)/e*k;robot.my=(ty-P.y)/e*k;return false;},
  /* le saut : le pouce gauche donne la direction, le doigt droit touche le bouton */
  sauter:(mx,my)=>(t,D)=>{robot.mx=mx;robot.my=my;if(t>=0.12&&!D.fait){D.fait=true;doigtSur(BT[3],0.3);appui(3);}if(t>=0.5){robot.mx=robot.my=0;return true;}return false;},
  quand:(f,max)=>t=>f()||t>=(max||6),
  faire:f=>()=>{f();return true;}
};
const EXTRAITS=[
  /* 1. l'ombre, puis l'embuscade par-derrière */
  {pose:()=>poserScene([12.5,13.4,-Math.PI/2],[{t:'chien',x:12.5,y:9.6,fa:-Math.PI/2,immobile:1,cd:99,cdS:99,cdM:99}]),
   gestes:()=>[EX.attendre(0.9),EX.toucher(4),EX.attendre(0.5),EX.quand(()=>(EX.aller(12.5,11.15)(0,demo.D),!!P.aPortee&&hyp(P.x-12.5,P.y-11.15)<0.25),6),
     EX.faire(()=>{robot.mx=robot.my=0;}),EX.attendre(0.7),EX.toucher(1),EX.attendre(1.5)]},
  /* 2. vu : le bouton d'ombre est gris. Un mur entre eux, trois secondes sans témoin, et il se rallume */
  {pose:()=>poserScene([17.6,9.5,Math.PI/2],[{t:'javelot',x:17.6,y:7.3,fa:Math.PI/2,immobile:1,cd:99,cdS:99,cdM:99,vit:0}]),
   gestes:()=>[EX.attendre(1.3),EX.toucher(4),EX.attendre(0.6),EX.aller(15.3,10.4),EX.aller(15.3,11.9),EX.aller(17.4,12.5),EX.quand(()=>P.ombreCD<=0&&nVoient===0,6),EX.attendre(0.5),EX.toucher(4),EX.attendre(1.3)]},
  /* 3. le rouge : la flèche du rôdeur se fige, un saut de côté, il s'étale ; puis la dague, trois fois */
  {pose:()=>poserScene([12.5,13.2,-Math.PI/2],[{t:'chien',x:12.5,y:9.7,fa:Math.PI/2,immobile:1,cd:99,cdS:0,cdM:99}]),
   gestes:()=>[EX.quand(()=>{const g=G[0];return !!g&&g.etat==='vise'&&g.t>=REG.chien.plaqFige+0.3;},5),EX.sauter(1,0),
     EX.quand(()=>{const g=G[0];return !g||g.etat==='etale'||g.etat==='mort';},3),
     EX.quand(()=>{const g=G[0];if(!g||!vivant(g))return true;return EX.aller(g.x+0.95,g.y,1)(0,demo.D)||hyp(P.x-g.x,P.y-g.y)<1.25;},4),
     EX.faire(()=>{robot.mx=robot.my=0;}),EX.tenir(1,2.3),EX.attendre(0.9)]}
];
function lancerExtrait(i){
  if(etatJeu==='jeu'&&!demo)return;                     /* une partie est en cours : on n'y touche pas */
  i=(i||0)%EXTRAITS.length;const E=EXTRAITS[i];
  if(demo)doigtLeve();
  demo={i,k:0,t:0,D:{},doigt:null,noir:0,gestes:null};
  robot.mx=robot.my=0;for(let n=1;n<=4;n++)tenu[n]=false;
  demoPose=true;E.pose();demoPose=false;invincible=true;sauves=[];demo.gestes=E.gestes();
  P.cartes={fleche:0,sifflet:0,cape:0};for(const nom of CARTES)CT[nom].classList.remove('on');bPause.classList.remove('on');      /* l'extrait ne montre que l'essentiel */
  regles.classList.add('on');regles.classList.add('extrait');regles.classList.remove('noir');
}
function pasExtrait(dt){
  const d=demo;
  if(d.doigt){d.doigt.t-=dt;if(d.doigt.t<=0)doigtLeve();}
  if(d.noir>0){d.noir-=dt;if(d.noir<=0)lancerExtrait(d.i+1);return;}              /* un fondu au noir entre deux scènes */
  d.t+=dt;
  if(d.gestes[d.k](d.t,d.D)){d.k++;d.t=0;d.D={};
    if(d.k>=d.gestes.length){d.k=d.gestes.length-1;d.gestes[d.k]=()=>false;d.noir=0.3;regles.classList.add('noir');robot.mx=robot.my=0;}}
}
function finExtrait(){
  if(!demo)return;
  doigtLeve();demo=null;invincible=false;robot.mx=robot.my=0;for(let n=1;n<=4;n++)tenu[n]=false;
  regles.classList.remove('extrait');regles.classList.remove('noir');pire=999;
}

/* ======================= pour les essais automatiques ======================= */
window.__pt={
  etat:()=>({etatJeu,phase,vague,enPause,fps:fpsMoy,pire,finesse,vitesseApp,taille:[can.width,can.height],tVague,prepare,nVoient,t:tReel,
    sauves:sauves.map(s=>s?{hp:s.hp,bandages:s.bandages,cartes:Object.assign({},s.cartes)}:null),leurres:leurres.filter(L=>tReel<L.t).map(L=>({x:L.x,y:L.y,grp:L.grp})),
    P:{x:P.x,y:P.y,z:P.z,hp:P.hp,max:P.max,bandages:P.bandages,cartes:Object.assign({},P.cartes),capeT:P.capeT,cibles:{fleche:P.cibles.fleche?G.indexOf(P.cibles.fleche):-1,sifflet:P.cibles.sifflet?G.indexOf(P.cibles.sifflet):-1},etat:P.etat,t:P.t,ombre:P.ombre,ombreCD:P.ombreCD,rang:P.rang,sautCD:P.sautCD,sautOmbreCD:P.sautOmbreCD,
      fa:P.fa,lentT:P.lentT,saigne:P.saigne.length,peutBouger:pPeutBouger(),aPortee:P.aPortee?G.indexOf(P.aPortee):-1},
    G:G.filter(g=>g.etat!=='mort').map(g=>({i:G.indexOf(g),type:g.type,x:g.x,y:g.y,hp:g.hp,max:g.max,etat:g.etat,t:g.t,fa:g.fa,reg:g.reg,r:g.r,mode:g.mode,voit:g.voit,hes:g.hes,sonne:g.sonne,lent:g.lentT,
      aDalle:g.aDalle,grp:g.grp,armure:!!g.T.armure,cone:g.T.cone,marge:margeEcran(g.x,g.y),su:{x:g.su.x,y:g.su.y},
      dort:!!g.dort,dechaine:!!g.dechaine,penche:!!g.penche,leurre:!!(g.leurre&&tReel<g.leurre.t),soin:g.soin?G.indexOf(g.soin):-1,rue:tReel<g.rue,
      colere:!!g.colere,fantome:!!g.fantome,furie:!!g.furie,boule:!!g.boule,enrage:!!g.enrage,va:g.va,pi:g.pi,colle:g.colle?G.indexOf(g.colle):-1,couvert:!!gardeDe(g),zone:g.zone?{k:g.zone.k,x:g.zone.x,y:g.zone.y,a:g.zone.a,L:g.zone.L,l:g.zone.l,R:g.zone.R,r:g.zone.r,r0:g.zone.r0,r1:g.zone.r1,h:g.zone.h,p:g.zone.p,fige:!!g.zone.fige,lim:g.zone.lim?Array.from(g.zone.lim):null}:null})),
    obus:obus.map(o=>({x:o.x1,y:o.y1,t:o.t,dur:o.dur,r:o.r})),javs:javs.map(j=>({x:j.x,y:j.y,a:j.a,v:j.v})),
    obs:OBS.map(o=>({k:o.k,x:o.x,y:o.y,c:o.c||0,r:o.r||0,w:o.w||0,d:o.d||0,haut:o.haut||0,fond:o.fond||0})),
    stats,extrait:demo?demo.i:-1,nFlair,piste:pisteBase+piste.length,coleres:Object.keys(grpColere).length}),
  cmd:o=>{for(const k of ['mx','my'])if(k in o)robot[k]=o[k];},
  appui:n=>{appui(n);},
  carte:nom=>jouerCarte(nom),
  reprendreVague:i=>{finExtrait();demarrer(i,true,sauves[i]);},
  tenir:(n,v)=>{tenu[n]=!!v;if(v)appui(n);},
  demarrer:i=>{finExtrait();demarrer(i||0,false);},
  suivant:()=>passerVague(),
  invincible:v=>{invincible=!!v;},
  vue:(a,b,c,d,h)=>vue(a,b,c,d,h),
  /* une scène d'essai : des golems posés où on veut, sans vague. golems : [{t,x,y,fa,grp,poste,route}] */
  scene:(p,golems,opt)=>{finExtrait();return poserScene(p,golems,opt);},
  extrait:i=>{lancerExtrait(i);},
  /* avancer le jeu à la main, sans attendre l'écran (pour mesurer les règles à pas fixes) */
  figer:v=>{fige=!!v;},
  pas:(n,dt)=>{
    dt=dt||1/60;
    for(let i=0;i<n;i++){
      tReel+=dt;if(etatJeu!=='jeu')return etatJeu;
      if(hitstop>0)hitstop-=dt;else pasDeJeu(dt);
      majParts(dt);
      if(defaiteDans>0){defaiteDans-=dt;if(defaiteDans<=0){etatJeu='aterre';return 'aterre';}}
      if(finDans>0){finDans-=dt;if(finDans<=0){etatJeu='gagne';return 'gagne';}}
    }
    return etatJeu;
  },
  margeEcran:(x,y)=>margeEcran(x,y),
  portee:(x,y,a,max)=>porteeRegard(x,y,a,max),
  dansZone:(z,x,y,m)=>dansZone(z,x,y,m||0),
  rayon:(x,y,a,max,m)=>rayon(x,y,a,max,m||0.05),
  obsEn:(x,y,m,h)=>obsEn(x,y,m,h),
  caches:()=>cachettes.map(c=>[c.x,c.y]),
  /* le chemin d'un point à un autre, en contournant les obstacles : le prochain point où aller */
  chemin:(()=>{let D=null,tx=-9,ty=-9;return (x,y,bx,by)=>{if(!D||Math.abs(bx-tx)+Math.abs(by-ty)>0.4){D=champ(bx,by);tx=bx;ty=by;}return pasVers({x,y},D);};})(),
  distances:(x,y)=>{const D=champ(x,y);return (a,b)=>D[cel(a,b)]*CEL;},
  reg:()=>REG,
  ev:s=>eval(s)
};

/* ======================= au départ ======================= */
resetP();stats=nouveauxStats();OBS=OBS0.map(o=>({...o}));majGrille();
mesurerAppareil();taille();camX=clamp(px(P.x)-Ws/2,0,Math.max(0,SW-Ws));camY=clamp(py(P.y)-Hs*0.6,58,Math.max(58,SH-Hs));
requestAnimationFrame(boucle);


}
