/* Phase 1 — le Sage contre Grosbec, dans le temple (jeu/maquettes/combat-sage/temple) : son écran de départ (#ovStart) est caché ;
   prêt quand son bouton #bStart n'est plus grisé (le temple, Grosbec, ses films, les héros : pret() de la page) ; GO = #bStart ;
   la victoire : #ovEnd « Tu as tenu 10 minutes ! ». */
(function () {
  var P = window.E10P, $ = P.$, t0 = performance.now();
  P.css('#ovStart{display:none!important}.e10-fini #bAgain{display:none!important}');
  P.adaptateur = {
    progres: function () {
      var b = $('bStart'); if (b && !b.disabled && document.readyState === 'complete') return 1;
      try { return Math.min(0.99, ((Temple.pret ? 1 : 0) + (GB.ok ? 1 : 0) + Math.min(5, Films.prets()) / 5 + Math.min(3, Heros.prets()) / 3) / 4); }
      catch (e) { return Math.min(0.95, (performance.now() - t0) / 8000); }
    },
    etat: function () { var b = $('bStart'); return b && !b.disabled && document.readyState === 'complete' ? 'pret' : 'charge'; },
    partir: function () { $('bStart').click(); },
    finie: function () { var o = $('ovEnd'), t = $('endTitle'); return o && !o.hidden && t && /tenu/i.test(t.textContent) ? 'bouton' : false; }
  };
})();
