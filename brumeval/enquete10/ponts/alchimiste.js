/* Phase 1 — les Pièges de l'Alchimiste (jeu/maquettes/combat-alchimiste/pieges-alchimiste.html) : son écran de règles (#regles) est
   caché ; son bouton #btn-go dit « Chargement… 45 % » puis « Commencer » ; GO = #btn-go ; la victoire : #fin « Gagné ! ». */
(function () {
  var P = window.E10P, $ = P.$;
  P.css('#regles{display:none!important}.e10-fini #btn-rejouer,.e10-fini #btn-salle-fin{display:none!important}' +
    '#btn-voir-regles{display:none!important}');   // (9 déc. : la pause du ⏸ — Reprendre, Recommencer ; pas les règles, cachées ici)
  function pret() { var b = $('btn-go'); return !!(b && !b.disabled && !/Charg/.test(b.textContent)); }
  P.adaptateur = {
    progres: function () { if (pret()) return 1; var b = $('btn-go'), m = b && /(\d+)\s*%/.exec(b.textContent); return m ? Math.min(0.99, +m[1] / 100) : 0; },
    etat: function () { return pret() ? 'pret' : 'charge'; },
    partir: function () { $('btn-go').click(); },
    finie: function () { var f = $('fin'), t = $('fin-titre'); return f && !f.hidden && t && /Gagn/.test(t.textContent) ? 'bouton' : false; }
  };
})();
