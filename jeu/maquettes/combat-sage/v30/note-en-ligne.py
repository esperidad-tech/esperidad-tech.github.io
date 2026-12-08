#!/usr/bin/env python3
# À lancer APRÈS chaque mise en ligne de temple/ sur l'artefact : note les empreintes de ce qui est en ligne (v30/en-ligne.json).
# construire.py s'en sert pour dire quels fichiers ont changé et doivent être remis en ligne (la page ET les images).
# Avec un argument (le fichier JSON rendu par la liste des fichiers de l'artefact : [{"path":…, "sha256":…}, …]), il vérifie d'abord
# que l'artefact a bien les mêmes fichiers que temple/.
import json, os, sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = json.load(open(D + '/temple/empreintes.json'))
if len(sys.argv) > 1:
    L = json.load(open(sys.argv[1])); L = L.get('files', L); art = {f['path']: f['sha256'] for f in L}
    faux = sorted(k for k in set(E) | set(art) if E.get(k) != art.get(k))
    if faux: sys.exit('PAS PAREIL que l\'artefact : ' + ', '.join(faux))
    print('l\'artefact a bien les %d fichiers de temple/' % len(E))
json.dump(E, open(D + '/v30/en-ligne.json', 'w'), indent=0, sort_keys=True); print('v30/en-ligne.json noté :', len(E), 'fichiers')
