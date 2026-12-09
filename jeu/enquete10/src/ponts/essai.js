/* Phase 2 — ceux de devant (le Barde, le Sage, l'Alchimiste) contre l'armure de Grosbec : l'essai en vraie 3D (jeu/maquettes/essai-3d).
   Le héros est choisi tout de suite (choisir(), comme son premier écran) ; « à quatre / seul » : P2.aQuatre (gardé par la page sous
   « brumeval_p2_aquatre ») ; ses boutons d'essai sont cachés. Le chargement est son écran de départ (DEP : l'armure, les films, les sons),
   ouvert sans toucher ; son écran à lui est caché, la coquille montre le sien. La fin : les explosions de l'armure, puis la coupe.

   (Romain, 9 déc., 18 h 47 : « quand j'appuie sur Go, c'est pas instantané […] ce que tu peux faire, c'est déjà lancer le jeu et ensuite
   tu viens coller ce message dessus […] dès qu'on appuie, au moins, il y ait 0 seconde d'attente »)
   Avant, tout se faisait DANS le toucher de GO : les films débloqués (une vingtaine, lancés et arrêtés d'un coup), le son réveillé, le
   combat fabriqué (ses réglages, sa vie, ses barres). Maintenant :
   - les films sont essayés SANS toucher pendant le chargement (la plupart des appareils le permettent pour un film muet) et prennent leur
     première image un par un ; si l'appareil refuse (iPhone ou iPad en mode économie d'énergie), l'état est « toucher » : la coquille
     montre d'abord un bouton jaune ▶, ce toucher les débloque (preparer), puis l'écran GO ;
   - quand tout est prêt, le combat est LANCÉ derrière l'écran GO, retenu (armer : demarrerCombat(…, enAttente) de l'essai) ;
   - GO (partir) ne fait plus que lâcher : partirCombat() — l'heure commune, la musique et « Approchez… » partent de ce toucher. */
(function () {
  var P = window.E10P, $ = P.$, ouvert = 0, toucheT = 0, armeT = 0, essais = 0, dernierEssai = 0, baseT = 0;
  var mtn = function () { return performance.now(); };
  try { localStorage.setItem('brumeval_p2_aquatre', P.mode === 'seul' ? '0' : '1'); } catch (e) {}
  P.css('#choix,#depart,#fin,#autre,#bFissure,#bCristaux,#bEnchaine,#bVague,#bCoup,#bRepare,#bMainG,#bMainF,#bOrbe,#bParle,#bCombat,#bMode,#bPortes,#ips,' +
        '#menu .rang,#mVie,#mPisteur,#mArret{display:none!important}');
  var heros = /^(barde|sage|alchimiste)$/.test(P.heros) ? P.heros : 'barde';
  P.quand(function () { if ($('choix') && window.choisir) choisir(heros); });
  var iv = setInterval(function () {   // (dès que l'essai est là : son écran de départ, sans toucher)
    var E = window.__essai; if (!E || !E.DEP) return;
    if (!E.DEP.ouvert && !E.P2.actif) { try { E.ouvrirDepart(1, true); ouvert = mtn(); } catch (e) { P.note('ouvrirDepart : ' + e); } }
    if (E.DEP.ouvert || E.P2.actif) clearInterval(iv);
  }, 200);
  function D() { return window.__essai && __essai.DEP; }
  function films() { try { return __essai.filmsDuCombat().filter(function (V) { return V && V.el && V.el.src; }); } catch (e) { return []; } }
  /* sans toucher : chaque film qui vient d'avoir son adresse est essayé (ils arrivent au fil du chargement), une fois par seconde au
     plus ; un film REFUSÉ par l'appareil n'est réessayé que deux fois — après, c'est qu'il veut un toucher */
  var refusVus = 0;
  function tenterFilms() {
    var t = mtn(); if (toucheT || t - dernierEssai < 1100) return;
    var L = films(), neufs = L.filter(function (V) { return V.el.__debloque === undefined; }).length, refuses = L.filter(function (V) { return V.el.__debloque === false; }).length;
    if (!neufs && (!refuses || refusVus >= 2)) return;
    dernierEssai = t; essais++; if (!neufs) refusVus++;
    try { __essai.debloquerFilms(true); } catch (e) {}
  }
  P.adaptateur = {
    patience: 45000,   // (les sons, les dessins préparés : la barre peut rester un moment sans bouger)
    progres: function () { var d = D(); if (window.__essai && __essai.P2.actif) return 1; return d && d.ouvert ? (d.tout ? 1 : Math.min(0.99, (d.part || 0) / 100)) : 0; },
    etat: function () {
      var E = window.__essai, d = D(); if (!E || !d) return 'charge';
      if (E.P2.actif) return 'pret';   // (lancé derrière l'écran GO, retenu)
      if (!d.ouvert) return 'charge';
      tenterFilms();
      var depuis = (mtn() - ouvert) / 1000;
      if (!((d.baseOk && d.sonsOk && d.chaud) || (d.baseOk && depuis > 40))) return 'charge';   // (l'armure et ses morceaux : obligatoires ; un son ou un dessin qui manque encore au bout de 40 s : on part sans)
      if (d.tout || d.filmsOk) return 'pret';
      if (!baseT) baseT = mtn();
      var L = films(), refuses = L.filter(function (V) { return V.el.__debloque === false; }).length, neufs = L.filter(function (V) { return V.el.__debloque === undefined; }).length;
      if (refuses && !toucheT) return refusVus >= 2 && mtn() - dernierEssai > 600 ? 'toucher' : 'charge';   // (l'appareil veut un toucher pour ses films : le bouton jaune ▶ d'abord)
      if (neufs && !toucheT) return 'charge';   // (un film vient d'arriver : il est essayé au prochain tour)
      return mtn() - Math.max(baseT, toucheT) > 8000 ? 'pret' : 'charge';   // (débloqués : ils prennent leur première image, un par un — 8 s au plus)
    },
    diag: function () { var d = D(); if (!d) return 'l’essai ne démarre pas'; var m = d.manque || {}; return 'base ' + (m.base || '?') + ' · films ' + (m.films || '?') + ' · sons ' + (m.sons || '?') + ' · dessins ' + (m.chaud ? 'ok' : '…') + (essais ? ' · essais ' + essais : ''); },
    preparer: function () { toucheT = mtn(); try { __essai.debloquerFilms(true); } catch (e) {} },   // (dans le toucher du premier écran)
    armer: function () {
      var E = window.__essai; E.DEP.ouvert = false; E.DEP.part2 = false; try { E.dessinerDepart(); } catch (e) {}
      if (E.partirCombat && E.demarrerCombat(E.DEP.tiers || 1, true, true)) armeT = mtn();
    },
    arme: function () { return !!armeT && mtn() - armeT > 500; },   // (une demi-seconde : ses barres posées, ses premières images dessinées)
    partir: function () {
      var E = window.__essai;
      try { E.sonInit(); } catch (e) {}
      if (E.P2.actif && E.P2.attente) E.partirCombat();   // (il n'y a plus qu'à lâcher)
      else if (!E.P2.actif) { E.DEP.ouvert = false; E.DEP.part2 = false; E.DEP.goT = mtn(); try { E.dessinerDepart(); } catch (e) {} E.demarrerCombat(E.DEP.tiers || 1, true); }   // (pas lancé d'avance : comme avant)
      if (films().some(function (V) { return !V.el.__debloque; })) { try { E.debloquerFilms(true); } catch (e) {} }   // (un film encore refusé : ce toucher le débloque)
    },
    /* (Romain, 19 h 52) la fin : les explosions de l'armure (essai : P2.phase 'explose') ; sur la grosse (P2.coupe), on coupe aussitôt */
    finie: function () { var E = window.__essai; return E && E.P2 && (E.P2.coupe || E.P2.fini) ? 'coupe' : false; }
  };
})();
