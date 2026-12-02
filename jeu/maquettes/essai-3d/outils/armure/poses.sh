#!/bin/bash
# poses.sh <dossier de l'armure> [vues] : l'armure dans ses mouvements les plus durs (bras levés, genou à terre…), pour voir ce qui se touche
G=/home/claude/brumeval/brumeval-sources/jeu/maquettes/essai-3d/origine/glb; V=${2:-face,gauche,tq}
D=$1; cd /tmp/arm
for p in "sort armure-sort-recale 0.45" "parle armure-parle 12.6" "coup armure-coup 1.55" "coup2 armure-coup 2.35" "pied armure-pied-recale 0.6" "attente armure 0.5"; do set -- $p
  python3 atelier/photos.py /tmp/arm/$D/pose-$1.jpg 0,1.6,0 1.9 $V n=$D/armure.glb --pose n=$G/$2.glb@$3 2>&1 | grep -E "erreurs" | grep -v 404
done
