/* Phase 3 — contre Raban (jeu/maquettes/phase3-raban) : le héros et « seul / à quatre » sont posés dans ses réglages gardés
   (« phase3-v2 ») avant qu'elle démarre ; son écran de départ (#debut) et sa fin (#fin) sont cachés ; prêt quand Monde.progres() = 1
   (tout chargé : modèles, vidéos) ; GO = demarrer(), et à quatre son propre GO jaune est touché aussitôt (c'est le même) ;
   la victoire : S.etat = 'fini' (Raban tombe), puis 3 s à sa chute avant la cinématique. (8 déc. 19 h 52) Entre les deux combats, plus de
   bouton : le film d'Odette fini, le deuxième combat part tout seul (la page le fait), au même instant sur toutes les tablettes. */
(function () {
  var P = window.E10P, finT = 0;
  P.garder('phase3-v2', { role: P.heros, mode: P.mode === 'seul' ? 'seul' : 'quatre' });
  P.css('#debut,#fin,#bAccueil,#mesures{display:none!important}');
  P.adaptateur = {
    progres: function () { return window.Monde && Monde.progres ? Monde.progres() : 0; },
    etat: function () { return window.__p3 && window.Monde && Monde.progres && Monde.progres() >= 1 ? 'pret' : 'charge'; },
    /* (8 déc., 21 h 08 : « ça bloque à 90 % ou 92 ou 99 ») ce que la page attend encore, en une ligne */
    diag: function () {
      var M = window.Monde; if (!M || !M.chargement) return window.Monde ? '' : 'la 3D ne démarre pas';
      var d = M.chargement();
      return 'films ' + d.films + '/' + d.nbFilms + ' · modèles ' + (d.modeles ? 'ok' : '…') + ' · fond ' + (d.fond ? 'ok' : '…') + ' · essai ' + (d.essai ? 'ok' : '…') +
        (d.encours.length ? ' · lit ' + d.encours.join(', ') : '') + (d.attente ? ' · ' + d.attente + ' en file' : '') + (d.relances ? ' · relancé ' + d.relances : '') + (d.erreur ? ' · ERREUR ' + d.erreur : '');
    },
    partir: function () { var p = window.__p3; p.reglages.role = P.heros; p.reglages.mode = P.mode === 'seul' ? 'seul' : 'quatre'; p.demarrer(); if (P.mode !== 'seul') p.jaune(); },
    finie: function () { var S = window.__p3 && __p3.S; if (!(S && S.etat === 'fini')) return false; if (!finT) finT = performance.now(); return performance.now() - finT > 3000 ? 'seul' : false; }
  };
})();
