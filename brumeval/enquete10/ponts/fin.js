/* La toute fin — Raban dans vos têtes (jeu/maquettes/fin-raban). (Romain, 8 déc., 22 h 35 : « il y a une maquette pour la fin du combat.
   Mets-la moi, tu me la mets à la fin. ») Elle vient après la cinématique 3 (la boule d'énergie qui entre dans nos têtes), à la place de
   l'écran noir. La page est prise en « 📱 Ma tablette », avec le héros de l'enquête (même à quatre ou tout seul : une tablette = un héros ;
   sa vue « 4 tablettes ici » ne sert qu'aux essais) ; son accueil, son chargement et son écran GO sont cachés : la coquille montre son
   pourcentage, puis le GO de toutes les phases (« Attends tes amis ! 3, 2, 1… GO ! ») ; GO = son bouton GO (le son s'ouvre dans le toucher,
   la suite écrite part à l'heure du GO, la même sur les quatre tablettes). Pas de fin : c'est la fin. */
(function () {
  var P = window.E10P, $ = P.$;
  var h = /^(pisteur|barde|sage|alchimiste)$/.test(P.heros) ? P.heros : 'pisteur';
  P.garder('fin-raban-choix', { heros: h, mode: 'une' });
  P.css('#accueil,#chargement,#dernierGo,#bEffacer,#depart{display:none!important}');
  var lance = false;
  P.quand(function () { var b = $('bJouer'); if (b && !lance) { lance = true; b.disabled = false; b.click(); } });   // (le chargement de ses sons, sans toucher : décodés même son ouverte)
  P.adaptateur = {
    progres: function () { var g = $('dernierGo'); if (g && g.classList.contains('on')) return 1; var b = $('cBarre'); return b ? Math.min(0.99, (parseFloat(b.style.width) || 0) / 100) : 0; },
    etat: function () { var g = $('dernierGo'); return g && g.classList.contains('on') ? 'pret' : 'charge'; },
    diag: function () { var n = $('nombre'); return 'sons ' + (n ? n.textContent : '?'); },
    partir: function () { $('bGo').click(); },
    finie: function () { return false; }
  };
})();
