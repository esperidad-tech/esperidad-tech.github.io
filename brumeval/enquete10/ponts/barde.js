/* Phase 1 — le combat du Barde (jeu/maquettes/combat-barde) : son écran d'accueil (#intro) est caché ; il n'a pas de chargement à lui
   (ses images sont déjà dans la tablette : la coquille les a gardées) — prêt quand la page est chargée ; GO = son bouton #bGo (la musique
   part) ; la victoire : #fin, « Grosbec a mal à la tête ! » (avec son code pour le Sage : on le laisse lire, puis ▶).

   (Romain, 9 déc., 18 h 47 : « j'aimerais qu'on enlève tout ce qui est écriture de tutoriel dans tous les jeux. Je pense surtout à la
   phase 1, au jeu du Barde. Tu m'enlèves tous les messages explicatifs […] Enlève-moi aussi tous les textes écrits de Grosbec. Comme ça
   fera un peu de place […] à l'enquête 10, ils connaissent tous les jeux ») — E10_TEXTE : la page lui montre chaque texte qu'elle veut
   écrire au-dessus du jeu (sa fonction texte(), retouchée par assembler.py) ; il ne laisse passer que les petits mots de réaction du jeu
   (Parfait !, Fausse note !, −1 cœur, Acte II, le titre de la chanson, MÉGA REFRAIN !, le décompte…). Tout le reste ne s'écrit plus :
   les conseils (un golem, un bouton nouveau, la décharge de lumière, la relance), ce qui explique un geste raté (« Trop loin… »,
   « Personne à repousser »…), les petites phrases, et tout ce que dit Grosbec par écrit. Sa voix, elle, reste. */
(function () {
  var P = window.E10P, $ = P.$, t0 = performance.now(), charge = 0;
  addEventListener('load', function () { charge = performance.now(); });
  P.css('#intro{display:none!important}.e10-fini #bRejouer,.e10-fini #bDebut,.e10-fini #bSalle{display:none!important}');
  var GARDE = /^(Parfait !|Bien|Bong !|En boule !|Figé !|Renvoyés? !|Fausse note !|MÉGA REFRAIN !|ENCORE UNE FOIS !|Ça monte…|En plein dans le casque !|Bien joué !|La musique est relancée !|La musique est plus forte que tout !|LE TUBE DE L’ÉTÉ !|LE TUBE DE L'ÉTÉ !|Le solo !|♪.*|\d|Acte [IVX]+|[−+-]\d.*|« (La taverne|La forge|La chevauchée|La tempête|Le tube de l['’]été) »)$/;
  window.E10_TEXTE = function (txt) { return GARDE.test(String(txt)); };
  function la() {   // (la page est là : son « load », ou — si une image traîne — son bouton prêt depuis un moment)
    if (!charge && document.readyState === 'complete') charge = performance.now();
    if (!charge && $('bGo') && performance.now() - t0 > 12000) charge = performance.now() - 800;
    return charge && performance.now() - charge >= 800;
  }
  P.adaptateur = {
    progres: function () { return la() ? 1 : Math.min(0.95, (performance.now() - t0) / 4000); },
    etat: function () { return la() && $('bGo') ? 'pret' : 'charge'; },
    diag: function () { return 'page ' + document.readyState + ($('bGo') ? '' : ' · pas de bouton'); },
    partir: function () { $('bGo').click(); },
    finie: function () { var f = $('fin'), t = $('finTitre'); return f && !f.classList.contains('cache') && t && /mal à la tête/.test(t.textContent) ? 'bouton' : false; }
  };
})();
