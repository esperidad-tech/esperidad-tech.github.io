/* Phase 3 — contre Raban (jeu/maquettes/phase3-raban) : le héros et « seul / à quatre » sont posés dans ses réglages gardés
   (« phase3-v2 ») avant qu'elle démarre ; son écran de départ (#debut) et sa fin (#fin) sont cachés ; prêt quand Monde.progres() = 1
   (tout chargé : modèles, vidéos) ; la victoire : S.etat = 'fini' (Raban tombe), puis 3 s à sa chute avant la cinématique. Entre les deux
   combats (22 h 35, Romain) : l'œil qui se ferme, la cinématique d'Odette, puis de nouveau le GO jaune de la page (tous ensemble, au
   « 3, 2, 1… GO ! »).

   (Romain, 9 déc., 18 h 47 : « déjà lancer le jeu et ensuite tu viens coller ce message dessus […] il y ait 0 seconde d'attente »)
   Avant, le toucher de GO faisait tout : demarrer() (la partie fabriquée, le groupe construit, les dessins remis à neuf), puis, à quatre,
   le GO jaune de la page touché aussitôt. Maintenant, quand la page est prête, demarrer() est appelé DERRIÈRE l'écran GO (armer) : à
   quatre, la page s'arrête d'elle-même sur son GO jaune, le combat dessiné derrière, figé (c'est déjà sa façon de faire) ; tout seul, on
   la fige de la même façon. GO ne fait plus que toucher ce GO jaune (jaune()) : il ouvre le son et lâche — et cale l'horloge sur ce toucher. */
(function () {
  var P = window.E10P, finT = 0, armeT = 0;
  P.garder('phase3-v2', { role: P.heros, mode: P.mode === 'seul' ? 'seul' : 'quatre' });
  P.css('#debut,#fin,#bAccueil,#mesures{display:none!important}.e10-avant #jaune{visibility:hidden!important}');   // (son GO jaune du départ : caché sous celui de l'enquête — il revient entre ses deux combats)
  function regler() { var p = window.__p3; p.reglages.role = P.heros; p.reglages.mode = P.mode === 'seul' ? 'seul' : 'quatre'; return p; }
  P.adaptateur = {
    patience: 30000,
    progres: function () { return window.Monde && Monde.progres ? Monde.progres() : 0; },
    etat: function () { return window.__p3 && window.Monde && Monde.progres && Monde.progres() >= 1 ? 'pret' : 'charge'; },
    /* (8 déc., 21 h 08 : « ça bloque à 90 % ou 92 ou 99 ») ce que la page attend encore, en une ligne */
    diag: function () {
      var M = window.Monde; if (!M || !M.chargement) return window.Monde ? '' : 'la 3D ne démarre pas';
      var d = M.chargement();
      return 'films ' + d.films + '/' + d.nbFilms + ' · modèles ' + (d.modeles ? 'ok' : '…') + ' · fond ' + (d.fond ? 'ok' : '…') + ' · essai ' + (d.essai ? 'ok' : '…') +
        (d.encours.length ? ' · lit ' + d.encours.join(', ') : '') + (d.attente ? ' · ' + d.attente + ' en file' : '') + (d.relances ? ' · relancé ' + d.relances : '') + (d.erreur ? ' · ERREUR ' + d.erreur : '');
    },
    armer: function () {
      var p = regler(); p.demarrer();
      if (P.mode === 'seul') p.fige = true;   // (tout seul, la page partirait tout de suite : retenue, comme à quatre)
      armeT = performance.now();
    },
    arme: function () { return !!armeT && performance.now() - armeT > 600; },
    partir: function () {
      var p = regler();
      if (!armeT) { p.demarrer(); if (P.mode !== 'seul') p.jaune(); return; }   // (pas lancée d'avance : comme avant)
      p.jaune();   // (son GO jaune : le son s'ouvre, elle n'est plus figée ; à quatre, elle cale son horloge)
      if (P.mode === 'seul') { p.fige = false; p.caler(); }   // (tout seul : l'horloge repart de ce toucher, pas du moment où elle a été lancée)
    },
    finie: function () { var S = window.__p3 && __p3.S; if (!(S && S.etat === 'fini')) return false; if (!finT) finT = performance.now(); return performance.now() - finT > 3000 ? 'seul' : false; }
  };
})();
