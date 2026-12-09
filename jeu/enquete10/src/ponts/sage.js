/* Phase 1 — le Sage contre Grosbec, dans le temple (jeu/maquettes/combat-sage/temple) : son écran de départ (#ovStart) est caché ;
   prêt quand son bouton #bStart n'est plus grisé (le temple, Grosbec, ses films, les héros : pret() de la page) ; GO = #bStart ;
   la victoire : #ovEnd « Tu as tenu 10 minutes ! ».

   (Romain, 9 déc., 18 h 47 : « Pour le sage aussi, il me semble qu'il y en a. Des textes explicatifs, tu peux enlever tout. Sauf pour
   les sorts, bien sûr, enfin les choix des sorts, à chaque fois qu'on prend un parchemin. Ça, c'était bien, tu peux le laisser […]
   Enlève-moi aussi tous les textes écrits de Grosbec ») — assembler.py retouche trois endroits de la page pour l'enquête 10 :
   - say() (le petit cadre de texte en haut du jeu) demande à E10_TEXTE : il ne reste que le sort qu'on vient de choisir sur un
     parchemin (son nom, ce qu'il fait — marqué par __e10carte juste avant), et le résultat d'un code tapé (un ami arrive, le code ne
     marche pas, la victoire des deux amis) ; toucher une carte ou une rune d'or montre toujours ce qu'elle fait (c'est demandé) ;
   - « Rune pas reconnue… », « Plus d'encre… » ne s'écrivent plus (E10_SANS_TEXTES) ;
   - les mots de Grosbec écrits au-dessus de lui (« ÉCRASEZ-LES ! », « PRENDS ÇA ! »…) non plus. Ses cris, eux, restent. */
(function () {
  var P = window.E10P, $ = P.$, t0 = performance.now();
  P.css('#ovStart{display:none!important}.e10-fini #bAgain{display:none!important}');
  window.E10_SANS_TEXTES = true;
  window.E10_TEXTE = function (m) {
    if (window.__e10carte) { window.__e10carte = 0; return true; }   // (le sort choisi sur un parchemin)
    return /vient t’aider|Ce code ne marche pas|Tes deux amis ont gagné/.test(String(m));
  };
  function bouton() { var b = $('bStart'); return !!(b && !b.disabled); }
  function la() { return bouton() && (document.readyState === 'complete' || performance.now() - t0 > 15000); }   // (une image qui traîne ne retient pas tout pour toujours)
  P.adaptateur = {
    progres: function () {
      if (la()) return 1;
      try { return Math.min(0.99, ((Temple.pret ? 1 : 0) + (GB.ok ? 1 : 0) + Math.min(5, Films.prets()) / 5 + Math.min(3, Heros.prets()) / 3) / 4); }
      catch (e) { return Math.min(0.95, (performance.now() - t0) / 8000); }
    },
    etat: function () { return la() ? 'pret' : 'charge'; },
    diag: function () { try { return 'temple ' + (Temple.pret ? 'ok' : '…') + ' · Grosbec ' + (GB.ok ? 'ok' : '…') + ' · films ' + Films.prets() + ' · héros ' + Heros.prets() + ' · page ' + document.readyState; } catch (e) { return 'page ' + document.readyState; } },
    partir: function () { $('bStart').click(); },
    finie: function () { var o = $('ovEnd'), t = $('endTitle'); return o && !o.hidden && t && /tenu/i.test(t.textContent) ? 'bouton' : false; }
  };
})();
