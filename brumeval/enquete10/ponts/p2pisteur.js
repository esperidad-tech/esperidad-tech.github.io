/* Phase 2 — le Pisteur dans le temple (jeu/maquettes/phase2-pisteur) : le même départ que son combat de la phase 1 (#chargement, #btnGo) ;
   à quatre ou tout seul (PH2.aQuatre, gardé par la page sous « p2pisteur_aquatre ») ; la victoire : PH2.fini (Grosbec tombe), puis on laisse
   4,5 s à sa chute avant la cinématique. */
(function () {
  var P = window.E10P, $ = P.$, finT = 0;
  try { localStorage.setItem('p2pisteur_aquatre', P.mode === 'seul' ? '0' : '1'); } catch (e) {}
  P.css('#regles,#p2mode,#p2reg,#pSalle,#pMesures,#fin{display:none!important}');
  P.adaptateur = {
    progres: function () { var b = $('btnGo'); if (b && !b.disabled) return 1; var c = $('chargement'), i = c && c.firstElementChild; return i ? Math.min(0.99, (parseFloat(i.style.width) || 0) / 100) : 0; },
    etat: function () { var b = $('btnGo'); return b && !b.disabled ? 'pret' : 'charge'; },
    partir: function () { if (window.PH2) PH2.aQuatre = P.mode !== 'seul'; $('btnGo').click(); },
    /* (Romain, 19 h 52) Grosbec vaincu : sa page le fait tomber (secousse, éclair) ; 1,2 s après, on coupe sur la cinématique, qui commence
       sur les explosions de l'armure */
    finie: function () { if (!(window.PH2 && PH2.fini)) return false; if (!finT) finT = performance.now(); return performance.now() - finT > 1200 ? 'coupe' : false; }
  };
})();
