# Le combat du Pisteur en 3D (enquête 10, phase 1) — 2 décembre

Demande de Romain (28 novembre, puis « Ok attaque la suite », 2 décembre, 0 h 51) : les golems d'Elyra dans la salle peinte du Pisteur,
avec **toutes les règles du combat du Pisteur** (validé par Romain le 26 novembre : vagues, bandes remplacées, colères, colosse, bandages,
ombre, cartes dorées…) **et les zones rouges**.

En ligne, page à part (pas l'essai principal) : https://claude.ai/artifact/LGe7KZ5EuYhc7imbQyw8P2

## Comment c'est fait

- **Les règles ne changent pas** : ce sont les fichiers du combat 2D (`../combat-pisteur/src` : `base`, `son`, `pisteur`, `golems`,
  `vagues`, `ecrans`), recopiés par `construire.py` avec quelques retouches, toutes écrites dans `construire.py` :
  la taille de la salle (37,8 × 22,6 pas), les rondes des golems et les postes du mortier (la salle 2D posée sur la peinture :
  `essai-3d/outils/salle-pisteur/generer.py`, section 10 bis → `essai-3d/site/pisteur/monde.json` et `champs.png`), les deux portes
  peintes (les renforts en sortent), le point de départ du Pisteur (celui de l'essai), et deux fonctions déplacées dans `src/vue.js`.
- **La salle** (`src/monde3d.js`, `src/grille3d.js`) : les murs = le bord du plan vert de Romain ; les obstacles = les trous de son vert
  (un champ de distances au dixième de pas, recopié dans la page). Le Pisteur marche **au pixel près** sur son vert (comme dans l'essai :
  `pisteur/sol.png`) ; en l'air, il passe tout ce qui se saute (pas les 4 piliers ni les 2 grands murs). Les golems trouvent leur chemin
  sur une grille de cases d'un demi-pas, loin des murs et des obstacles. Un mur ou un objet arrête les regards.
- **« Un golem que le joueur n'a pas sous les yeux ne voit pas le Pisteur »** : l'écran est celui de la caméra 3D, posée autour du
  Pisteur immobile (`V3.surEcran`, dans `essai-3d/src/main.js`).
- **Ce qu'on voit** :
  - la salle, le Pisteur et ses gestes : le moteur de l'essai en vraie 3D (`essai-3d/src/main.js`, mode `window.COMBAT`) ; le jeu le mène
    (`src/rendu3d.js` : `COMBAT.piloter`) : marcher, courir, accroupi dans l'ombre (la silhouette violette), dague en trois temps,
    embuscade, assommer, saut, saut d'ombre, bandage, plaqué au sol ;
  - les golems : les modèles d'Elyra du combat du Barde (`../combat-barde-3d/site`) — rôdeur, porte-dalle (sa dalle en main), faucheur
    (sa faux), bélier, colosse ; le mortier = **le frondeur** (Romain), sans squelette pour l'instant (il glisse et se penche) ;
    **le javelot, le cuirassé et le réparateur attendent le choix de Romain** (images envoyées le 2 décembre : A ou B pour chacun) ;
    en attendant : un faucheur bleuté avec un javelot, un colosse plus petit couleur acier, un rôdeur vert ;
  - leurs mouvements : la marche au pas de leurs pieds, le coup dont l'élan suit la zone rouge qui se remplit (le coup part quand elle se
    fige), touché, mort (le corps tombe, s'enfonce et s'efface) ; l'éclat blanc quand il est frappé ; le fantôme du faucheur en
    transparence ; derrière un mur, une silhouette pâle là où on l'a vu en dernier ;
  - **les zones rouges**, les regards, la piste flairée, les anneaux du bandage et de la cape : le dessin vu de haut du jeu 2D
    (`src/vue.js`, `dessinerSol`), posé sur le sol peint ; ce qui est devant (piliers, caisses, blocs…) le cache ;
  - au-dessus des têtes (canevas `#jeu` par-dessus la 3D) : vies, étoiles, « ! », « ? », tête de mort, bouclier du garde, marques
    des cartes, textes, l'interface et les boutons du jeu 2D, inchangés ;
  - ce qui vole : les javelots, les obus du mortier (en 3D) ; la dalle plantée ; les portes des renforts (l'œil rouge, puis elles s'ouvrent).

## Construire, essayer

```
python3 construire.py          # → site/ (index.html, jeu.js, combat3d.js + les fichiers recopiés de essai-3d/site et combat-barde-3d/site)
cd ../essai-3d && python3 outils/serveur_csp.py ../combat-pisteur-3d/site 8767
```
`site/*.json` et `site/pisteur/` sont des copies (pas dans git) : `construire.py` les refait. Le frondeur allégé :
`modeles/frondeur.json` (`essai-3d/outils/alleger.mjs` puis `englb.py`, depuis `essai-3d/origine/golems/glb/frondeur-base.glb`).

Le robot du combat 2D (`../combat-pisteur/tests/robot.js`) joue aussi cette page (`__sim`) : le 2 décembre, partie entière gagnée en
invincible (8 vagues, 10 min) ; sans invincible, il tombe à la vague 3, comme dans le jeu 2D (vagues 3 et 4) : la salle peinte ne rend
pas le combat plus dur ni plus facile pour lui.

## Pas fait / ouvert

- les trois golems qui attendent son choix (puis leurs modèles 3D et leurs mouvements, Higgsfield) ; le squelette et les gestes du frondeur ;
- les côtés de l'escalier comme cachette (Romain, 28 novembre) : ils arrêtent déjà le regard (ce sont des murs du plan vert) ; à voir avec lui ;
- un vrai téléphone, une vraie tablette (22 Mo à charger ; les golems n'ont qu'une tache d'ombre, pas d'ombre portée, pour alléger) ;
- les polices Cinzel et Nunito ne se chargent pas dans la page Claude (comme le combat 2D).
