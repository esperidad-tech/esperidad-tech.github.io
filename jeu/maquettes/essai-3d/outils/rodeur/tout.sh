#!/bin/sh
# refait les mouvements du rôdeur et le range dans le combat (depuis essai-3d/outils ; /tmp/rod prêt : voir LISEZ-MOI)
set -e
python3 rodeur/mouvements.py
node rodeur/construire_glb.mjs ../origine/golems/rodeur-3d/tripo.glb ../origine/golems/rodeur-3d/rodeur-pieces.glb /tmp/rod
python3 englb.py ../origine/golems/rodeur-3d/rodeur-pieces.glb ../../combat-pisteur-3d/modeles/rodeur.json
cd ../../combat-pisteur-3d && python3 construire.py | tail -2
