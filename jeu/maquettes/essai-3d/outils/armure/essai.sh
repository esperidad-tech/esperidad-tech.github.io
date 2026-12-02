#!/bin/bash
# essai.sh <nom> [--vite] : assemble l'armure d'après le plan, écrit le fichier 3D dans /tmp/arm/<nom>/armure.glb
set -e
G=/home/claude/brumeval/brumeval-sources/jeu/maquettes/essai-3d/origine/glb
cd /tmp/arm && python3 outils/assembler.py plan/plan.json squelette.json /tmp/arm/$1 $2 $3 $4 | tail -${LIGNES:-3}
cd /tmp/essai3d && node monter.mjs $G/armure.glb /tmp/arm/$1 /tmp/arm/$1/armure.glb | tail -1
