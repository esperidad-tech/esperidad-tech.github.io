/* Phase 2 — ceux de devant (le Barde, le Sage, l'Alchimiste) contre l'armure de Grosbec : l'essai en vraie 3D (jeu/maquettes/essai-3d).
   Le héros est choisi tout de suite (choisir(), comme son premier écran) ; « à quatre / seul » : P2.aQuatre (gardé par la page sous
   « brumeval_p2_aquatre ») ; ses boutons d'essai sont cachés. Le chargement est son écran de départ (DEP : l'armure, les films, les sons),
   ouvert sans toucher ; son écran à lui est caché, la coquille montre le sien. Si la tablette refuse de préparer les films sans toucher
   (iPad, Safari, mode économie d'énergie), c'est le toucher du GO qui les débloque (22 h 35 : plus de « Je suis prêt ! » avant, Romain
   devait toucher deux fois). GO : le combat part tout de suite, à l'heure du GO. La fin : les explosions de l'armure, puis la coupe. */
(function () {
  var P = window.E10P, $ = P.$, finT = 0, touche = 0, ouvert = 0;
  try { localStorage.setItem('brumeval_p2_aquatre', P.mode === 'seul' ? '0' : '1'); } catch (e) {}
  P.css('#choix,#depart,#fin,#autre,#bFissure,#bCristaux,#bEnchaine,#bVague,#bCoup,#bRepare,#bMainG,#bMainF,#bOrbe,#bParle,#bCombat,#bMode,#bPortes,#ips,' +
        '#menu .rang,#mVie,#mPisteur,#mArret{display:none!important}');
  var heros = /^(barde|sage|alchimiste)$/.test(P.heros) ? P.heros : 'barde';
  P.quand(function () { if ($('choix') && window.choisir) choisir(heros); });
  var iv = setInterval(function () {   // (dès que l'essai est là : son écran de départ, sans toucher)
    var E = window.__essai; if (!E || !E.DEP) return;
    if (!E.DEP.ouvert && !E.P2.actif) { try { E.ouvrirDepart(1, true); ouvert = performance.now(); } catch (e) { P.note('ouvrirDepart : ' + e); } }
    if (E.DEP.ouvert) clearInterval(iv);
  }, 200);
  function D() { return window.__essai && __essai.DEP; }
  P.adaptateur = {
    progres: function () { var d = D(); return d && d.ouvert ? (d.tout ? 1 : Math.min(0.99, (d.part || 0) / 100)) : 0; },
    etat: function () {
      var d = D(); if (!d || !d.ouvert) return 'charge';
      if (d.tout) return 'pret';
      var presque = d.baseOk && d.sonsOk && d.chaud, depuis = (performance.now() - ouvert) / 1000;
      /* (Romain, 8 déc., 22 h 35 : « quand j'appuie sur Go, il y a une sorte de mini chargement et on revient sur la page de Go. Du coup, il faut
         réappuyer une deuxième fois. Mais ça, c'est la catastrophe […] il faut juste appuyer une seule fois sur Go et tout se lance
         immédiatement ») Plus de « Je suis prêt ! » : sur une tablette qui attend un toucher pour ses films, c'est le toucher du GO lui-même
         qui les débloque (partir : debloquerFilms) ; le combat part aussitôt, un film pas encore prêt part quand il sert (en général, une
         seconde plus tard, bien avant la première attaque qui en a besoin). */
      if (presque) return 'pret';
      if (d.baseOk && depuis > 40) return 'pret';
      return 'charge';
    },
    preparer: function () { touche = performance.now(); var E = window.__essai; try { E.sonInit(); } catch (e) {} E.debloquerFilms(true); },
    /* (Romain, 19 h 52 : « même après le go, même après tous les chargements, il y a eu quand même un ralentissement […] il faut que ça soit
       absolument instantané ») GO = le combat part TOUT DE SUITE, à l'heure du toucher. Avant : lancerDepart() attendait encore jusqu'à 4 s
       qu'un film ait son image (sur téléphone, un film qui ne venait pas = 4 s figé après GO). Un film pas encore prêt partira quand il sert. */
    partir: function () {
      var E = window.__essai, t = performance.now();
      try { E.sonInit(); } catch (e) {} try { E.debloquerFilms(true); } catch (e) {}
      E.DEP.ouvert = false; E.DEP.part2 = false; E.DEP.goT = t; try { E.dessinerDepart(); } catch (e) {}
      E.demarrerCombat(E.DEP.tiers || 1, true);
    },
    /* (Romain, 19 h 52) la fin : les explosions de l'armure (essai : P2.phase 'explose') ; sur la grosse (P2.coupe), on coupe aussitôt */
    finie: function () { var E = window.__essai; return E && E.P2 && (E.P2.coupe || E.P2.fini) ? 'coupe' : false; }
  };
})();
