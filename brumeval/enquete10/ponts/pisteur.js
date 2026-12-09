/* Phase 1 — le combat du Pisteur en 3D (jeu/maquettes/combat-pisteur-3d) : son écran de règles (#regles) est caché ; son chargement
   (la barre #chargement), son bouton jaune (#btnGo) qui s'allume quand tout est prêt ; la victoire : #fin « La garde est en miettes ! ». */
(function () {
  var P = window.E10P, $ = P.$;
  P.css('#regles,#pSalle,#pMesures{display:none!important}.e10-fini #finCarte button{display:none!important}');
  P.adaptateur = {
    progres: function () { var b = $('btnGo'); if (b && !b.disabled) return 1; var c = $('chargement'), i = c && c.firstElementChild; return i ? Math.min(0.99, (parseFloat(i.style.width) || 0) / 100) : 0; },
    etat: function () { var b = $('btnGo'); return b && !b.disabled ? 'pret' : 'charge'; },
    patience: 30000,
    diag: function () { var c = $('chargement'), i = c && c.firstElementChild; return 'barre ' + (i ? i.style.width || '0' : '?') + ' · page ' + document.readyState; },
    partir: function () { $('btnGo').click(); },
    finie: function () { var f = $('fin'), c = $('finCarte'); return f && f.classList.contains('on') && c && /miettes/i.test(c.textContent) ? 'bouton' : false; }
  };
})();
