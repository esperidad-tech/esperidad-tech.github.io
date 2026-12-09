/* Phase 1 — les Pièges de l'Alchimiste (jeu/maquettes/combat-alchimiste/pieges-alchimiste.html) : son écran de règles (#regles) est
   caché ; son bouton #btn-go dit « Chargement… 45 % » puis « Commencer » ; GO = #btn-go ; la victoire : #fin « Gagné ! ».

   (Romain, 9 déc., 18 h 47 : « Dans le jeu de l'alchimiste, je crois qu'il y en a aussi. Tu m'enlèves tous les trucs explicatifs.
   Enlève-moi aussi tous les textes écrits de Grosbec. Comme ça fera un peu de place ») — ici :
   - le bandeau de texte en haut du jeu (#msg : les conseils, « Grosbec : « … » », ce qui vient d'arriver) est caché ;
   - E10_SANS_TEXTES (lu par la page, retouchée par assembler.py) : plus de bulle de Grosbec (« ALLEZ ! », « GRRR ! »), plus de
     « tes fioles ne vont pas plus loin » sur le muret, plus de « Nouveau combo dans le carnet ! ».
   Il reste : le nom de la vague qui arrive, les gros mots de réaction (« SON ARMURE TOMBE ! »), les chiffres, les noms sous les fioles
   d'or. Les cris de Grosbec, eux, restent. */
(function () {
  var P = window.E10P, $ = P.$;
  window.E10_SANS_TEXTES = true;
  P.css('#regles{display:none!important}.e10-fini #btn-rejouer,.e10-fini #btn-salle-fin{display:none!important}' +
    '#btn-voir-regles{display:none!important}' +   // (9 déc. : la pause du ⏸ — Reprendre, Recommencer ; pas les règles, cachées ici)
    '#msg{display:none!important}');
  function pret() { var b = $('btn-go'); return !!(b && !b.disabled && !/Charg/.test(b.textContent)); }
  P.adaptateur = {
    progres: function () { if (pret()) return 1; var b = $('btn-go'), m = b && /(\d+)\s*%/.exec(b.textContent); return m ? Math.min(0.99, +m[1] / 100) : 0; },
    etat: function () { return pret() ? 'pret' : 'charge'; },
    diag: function () { var b = $('btn-go'); return b ? 'bouton « ' + b.textContent.trim().slice(0, 30) + ' »' : 'pas de bouton'; },
    partir: function () { $('btn-go').click(); },
    finie: function () { var f = $('fin'), t = $('fin-titre'); return f && !f.hidden && t && /Gagn/.test(t.textContent) ? 'bouton' : false; }
  };
})();
