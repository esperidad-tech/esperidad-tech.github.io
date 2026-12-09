# L'appli Brumeval (iPhone, iPad ; Android plus tard) — commencée le 9 décembre 2026, 23 h 22

Romain, 21 h 50 : « on change de format […] format jeu, comme les applications de jeu […] On quitte le format navigateur » ; 21 h 51 :
« comme je compte vendre le jeu, à la fin, je voudrais que ça soit stable. Vraiment très stable » ; 23 h 22 : « Ok, vas-y, crée-moi
l'application » (après « la version d'essai gratuite de l'enquête 10 pour ton iPhone »).

**Ce que c'est** : le MÊME jeu (l'enquête 10 telle qu'elle est en ligne, `brumeval/enquete10` de `main`), mis dans une appli avec
Capacitor 9 (une vue web d'iPhone, le même moteur que Safari). Tous les fichiers (403 Mo) sont DANS l'appli : plus aucun
téléchargement, plus de « boîte » du navigateur ni de « service worker ».

## Ce qui change par rapport au site (tout est dans `preparer.py` et `web/appli.js` ; le site n'est jamais touché)
- La coquille ne télécharge plus rien : `demarrer()` ouvre la phase tout de suite ; le pourcentage est celui de la page (0 → 100 %).
- La phase 3 lit ses films DIRECTEMENT depuis le téléphone (`video.src = "zone-fontaine-l.mp4"`), au lieu de les garder en entier en
  mémoire (33 films, 155 Mo, en « blob ») : probablement ce qui faisait lâcher l'iPhone. Le code de la page est compacté : la retouche
  retrouve les morceaux par leur forme (si la page change trop, `preparer.py` s'arrête et le dit).
- Les polices sont dans l'appli (`polices/`, licence OFL) : plus rien n'est demandé à Google.
- `appli.js` (dans la coquille et dans chaque page, après le pont) : (1) un fichier rendu « sans statut » par l'appli (sons, films :
  voir `WebViewAssetHandler.swift` de Capacitor, qui répond par une simple `URLResponse` pour ces fichiers) compte comme bien reçu ;
  (2) au retour d'une pause, les sons qui marchaient sont relancés (iOS les « interrompt »), et les films qui jouaient ; au premier
  toucher après le retour, on réessaie ; (3) dans la coquille, l'écran est tourné tout seul dans le sens du jeu en cours (couché :
  Pisteur phase 1, phases 2 et 3 ; debout, sur téléphone seulement : Barde et Alchimiste phase 1 ; libre ailleurs), avec le module
  `@capacitor/screen-orientation`.
- L'appli : barre d'état cachée, barre du bas discrète, écran qui ne s'éteint pas (`ios/App/App/App.swift`), plein écran sur iPad
  (`UIRequiresFullScreen`), icône et écran de démarrage tirés de l'icône du jeu (`images/`).
- Dans l'appli, les films peuvent démarrer sans toucher (réglage de Capacitor : `mediaTypesRequiringUserActionForPlayback = []`).

## Fabriquer l'appli
Pas de Mac chez Romain : elle est fabriquée sur un Mac de GitHub (`.github/workflows/appli-ios.yml`, à la racine de la branche
`brumeval-sources`) à chaque envoi qui touche `jeu/appli/`. Le résultat est le fichier **Brumeval.ipa (non signé)**, dans les fichiers
de l'exécution (« Artifacts » : Brumeval-iPhone, gardé 30 jours). Une session Claude peut lire l'exécution et télécharger le fichier
(`gh api repos/esperidad-tech/esperidad-tech.github.io/actions/artifacts/<id>/zip`) ; elle ne peut pas créer de « release ».
Sur une session : Capacitor 9 demande Node 24 (`npm install --no-save node@24.23.0`, puis `PATH=$(pwd)/node_modules/.bin:$PATH`).
Essai sans appli, dans Chrome : `python3 preparer.py ../enquete10/site www`, puis servir `www` (comme le site) — `E10_APPLI` est vrai.

## L'installer sur l'iPhone de Romain (sans payer)
Avec un compte Apple gratuit et Sideloadly (logiciel gratuit pour Windows, pas d'Apple) : l'appli marche **7 jours**, puis il faut la
remettre depuis l'ordinateur ; 3 applis de ce genre au plus par appareil ; un compte gratuit sert à 3 appareils par semaine.
Conseillé : un deuxième compte Apple, fait juste pour ça. Sur l'iPhone : Réglages → Général → VPN et gestion de l'appareil → faire
confiance au compte ; et le « mode développeur » (Réglages → Confidentialité et sécurité), puis redémarrer.
Avec le compte payant (99 $ par an) : l'appli tient un an, la famille l'installe par un lien (TestFlight) ; obligatoire pour vendre.

## Pas encore fait / pas vérifié
- Rien n'a été essayé sur un vrai iPhone (seulement dans Chrome sur la machine). En particulier : les sons après une pause, le sens de
  l'écran, les films de la phase 3 lus depuis le téléphone.
- Android (le même projet : `npx cap add android`, puis un `.apk` sans compte).
- Les autres enquêtes (1 à 9, le jeu principal) ne sont pas dans l'appli.
