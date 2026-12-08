/* Phase 1 — le combat du Barde (jeu/maquettes/combat-barde) : son écran d'accueil (#intro) est caché ; il n'a pas de chargement à lui
   (ses images sont déjà dans la tablette : la coquille les a gardées) — prêt quand la page est chargée ; GO = son bouton #bGo (la musique
   part) ; la victoire : #fin, « Grosbec a mal à la tête ! » (avec son code pour le Sage : on le laisse lire, puis ▶). */
(function () {
  var P = window.E10P, $ = P.$, t0 = performance.now(), charge = 0;
  addEventListener('load', function () { charge = performance.now(); });
  P.css('#intro{display:none!important}.e10-fini #bRejouer,.e10-fini #bDebut,.e10-fini #bSalle{display:none!important}');
  P.adaptateur = {
    progres: function () { return charge && performance.now() - charge > 800 ? 1 : Math.min(0.95, (performance.now() - t0) / 4000); },
    etat: function () { return charge && performance.now() - charge > 800 && $('bGo') ? 'pret' : 'charge'; },
    partir: function () { $('bGo').click(); },
    finie: function () { var f = $('fin'), t = $('finTitre'); return f && !f.classList.contains('cache') && t && /mal à la tête/.test(t.textContent) ? 'bouton' : false; }
  };
})();
