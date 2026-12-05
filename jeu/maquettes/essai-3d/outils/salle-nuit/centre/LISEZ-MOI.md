# La zone du CENTRE du coup de poing (5 décembre)

Romain a donné deux vidéos Higgsfield (gardées dans `origine/nuit/romain/`) :

- `coup-de-poing-centre-1-fissures-9e37fa25.mp4` (A, 1920 × 1080, 106 images) : la place calme, l'étincelle, les fissures qui s'ouvrent, la colonne de lumière qui jaillit et qui tient ;
- `coup-de-poing-centre-2-explosion-a4ae969b.mp4` (B, 2206 × 946, 106 images) : la colonne au plus fort, toute la place éclairée, puis elle retombe et les braises s'éteignent.

Sa demande (13 h 06) : recaler au pixel près sur la peinture (« quitte à redimensionner un petit peu la vidéo »), monter les deux bout à bout avec « des accélérés au bon moment », à peu près la durée des vidéos de gauche et de droite, fluide, sans « bugs bizarres » ; « ça touche uniquement la zone centrale ».

## Les outils, dans l'ordre

```bash
mkdir -p /tmp/centre/A /tmp/centre/B
ffmpeg -i origine/nuit/romain/coup-de-poing-centre-1-fissures-9e37fa25.mp4  /tmp/centre/A/f%03d.png
ffmpeg -i origine/nuit/romain/coup-de-poing-centre-2-explosion-a4ae969b.mp4 /tmp/centre/B/f%03d.png

# 1. le calage sur la peinture du jeu (site/nuit/fond.jpg, à 2192 × 936) ; FOND=… pour une autre peinture
python3 caler_centre.py /tmp/centre/A /tmp/centre/B /tmp/centre/cal
python3 mesure_calage.py /tmp/centre/cal/calme-A.png      # (contrôle : l'écart qui reste, carreau par carreau)

# 2. le montage : le raccord entre les deux vidéos et la courbe des vitesses (CLES, en tête du fichier)
python3 monter_centre.py /tmp/centre/cal /tmp/centre/montage

# 3. le film du jeu (.mp4, .webm, l'image de départ, l'image du plus fort)
bash encoder_coup.sh /tmp/centre/montage /tmp/centre/sortie/coup-c 63
cp /tmp/centre/sortie/coup-c* ../../../site/nuit/

# 4. la zone (les éruptions : leurs pieds sont notés dans PIEDS, en tête du fichier), le pied de la colonne, la teinte, les temps
#    → site/nuit/coup.json (zones.centre)
python3 zone_centre.py ../../.. /tmp/centre/montage --ecrire --temps 0.19 1.6 2.62 4.0 1.3
#                                                     (fissures, explosion, pic, fin, fenêtre où l'on est touché)

# 5. dans le jeu
python3 ../../essai_centre.py photos      # (le coup, moment par moment : /tmp/v6/centre-NN.png)
python3 ../../essai_centre.py zone        # (dans la zone → touché ; ailleurs → rien)
python3 ../../essai_centre.py vite        # (la même règle sur trois coups, petite image : 2 minutes)
```

## Ce qui est mesuré

- Calage : il reste 0,30 pixel d'écart au milieu pour A (9 points sur 10 sous 0,79) et 0,26 pour B (9 sur 10 sous 0,82). A ne couvre que 88 % de la largeur de la peinture : ses bords sont complétés avec la peinture (la lumière n'y arrive pas dans cette vidéo).
- Montage : 96 images, 4,0 s à 24 images par seconde (gauche : 3,9 s ; droite : 4,0 s). Les vitesses : voir le tableau du README de l'essai.
- La vitesse ne descend jamais sous 1 (pas d'image répétée). Dans un accéléré, chaque image du film est la moyenne des images qu'elle recouvre (un flou de mouvement), calculée en lumière vraie.

## La zone (refaite à 14 h 42 selon les mots de Romain)

« Les fissures, c'est pas ça qui fait voler le personnage. Je pense que c'est vraiment plus les éruptions. […] tu prends les éruptions,
tu élargis un petit peu […] fais en sorte que ça soit juste la zone un peu à l'arrière qui soit touchée. »

- Les éruptions = la grande colonne et les neuf jets de lumière autour. Leurs pieds sont relevés à la main sur les images du montage
  (`PIEDS`) ; un rond de 1 m autour de chaque jet, de 2,8 m autour de la colonne ; la zone est l'enveloppe de ces ronds.
- 1987 cases (la première version, qui suivait les fissures et montait jusqu'aux marches : 4231). Le fond de la place, du côté de
  Grosbec, est épargné.
- Si le montage change (autres images), revoir `PIEDS` : `captures/coup-centre-eruptions.jpg` montre où ils sont.

## Ce qui est inventé

- La fenêtre où l'on est touché : 1,3 s après le jaillissement (0,6 s à gauche et à droite), parce que la colonne tient plus longtemps au centre.
- Les endroits des accélérés (Romain : « ça va à peu près, c'est pas parfait, parfait, mais ça ira »).
