#!/bin/sh
# faire-golem.sh <nom du script (javelot…)> <modèle de Tripo, sans .glb> [nom du fichier du jeu] (FACES=deux devant, pour dessiner les deux faces) : films → .glb → modeles/g-<nom>.json (depuis outils/)
set -e
n=$1; src=$2; sortie=${3:-$1}; d=/tmp/gol/$( [ -n "$4" ] && echo $4 || echo $src )
python3 golems/$n.py films
node golems/construire_glb.mjs ../origine/golems/tripo/$src.glb $d/$sortie.glb $d $FACES | tail -1
python3 englb.py $d/$sortie.glb ../../combat-pisteur-3d/modeles/g-$sortie.json
