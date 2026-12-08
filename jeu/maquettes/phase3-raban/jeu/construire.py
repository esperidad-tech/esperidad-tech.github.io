#!/usr/bin/env python3
# Fabrique la page de la phase 3 contre Raban dans site/ : index.html (la page, les règles, le pilote des essais, les étincelles,
# le monde 3D (src/monde.js + three.js, assemblé par esbuild), le dessin par-dessus, les écrans).   python3 construire.py
# Les modèles (*.json : les .glb en base64), la peinture (fond.jpg), les découpes (statue, fontaine, lanterne + occ.json)
# et les vidéos (zone-lanterne/statue/fontaine et leurs premières images : la grosse zone ; boule, explosion : la boule d'énergie ;
# aura : le tourbillon à ses pieds ; colonne : son aura) sont déjà dans site/ (v3/preparer_zones.py).
import os, subprocess
ici = os.path.dirname(os.path.abspath(__file__)); src = os.path.join(ici, 'src'); os.makedirs(os.path.join(ici, 'build'), exist_ok=True)
esb = os.path.join(ici, 'outils', 'node_modules', '.bin', 'esbuild')
subprocess.run([esb, os.path.join(src, 'monde.js'), '--bundle', '--format=iife', '--minify', '--outfile=' + os.path.join(ici, 'build', 'monde.js')], check=True, cwd=os.path.join(ici, 'outils'), env=dict(os.environ, NODE_PATH=os.path.join(ici, 'outils', 'node_modules')))
lire = lambda f: open(f, encoding='utf8').read()
# le dessin par-dessus : son en-tête, les fonctions reprises telles quelles de la v4 (src/dessin.js), puis le reste
import re
v4 = lire(os.path.join(src, 'dessin.js')).split('\n')
def fonc(nom):
    out, on = [], False
    for l in v4:
        if l.startswith('function ' + nom + '('): on = True
        elif on and (l.startswith('function ') or l.startswith('/* ----') or l.startswith('var ') or l.startswith('G.Dessin')): break
        if on: out.append(l)
    assert out, nom
    return '\n'.join(out)
garde = ['cl', 'bruit', 'toile', 'rond', 'rr', 'emoji', 'zigzag', 'attaque', 'spriteBouclier', 'miniGrosbec', 'iconeLieu', 'teteRonde', 'texteCri', 'barre', 'haut', 'potion']
repris = '\n'.join(fonc(n) for n in garde)
# (7 déc.) la barre de vie de Raban, plus fine et collée en haut (Raban flotte juste en dessous)
for a, b in [('ay = 12, hh = 16 * s', 'ay = 5, hh = 10 * s')]:
    assert a in repris, a; repris = repris.replace(a, b)
dessin = lire(os.path.join(src, 'dessin3d-tete.js')) + '\n/* ---- repris de la version 4 ---- */\n' + repris + '\n' + lire(os.path.join(src, 'dessin3d-corps.js'))
open(os.path.join(ici, 'build', 'dessin3d.js'), 'w', encoding='utf8').write(dessin)
s = lire(os.path.join(src, 'page.html'))
# (7 déc.) le poids de tout ce qu'il faut avant le combat (le bouton ▶ affiche « ⏳ NN % » et attend que tout soit là)
import json
site = os.path.join(ici, 'site')
besoin = [f for f in sorted(os.listdir(site)) if (f.endswith('.json') and f != 'occ.json') or f in ('fond.jpg', 'boule.mp4', 'explosion.mp4', 'impact-bouclier.mp4', 'colonne.mp4') or (f.startswith('zone-') and '-m' in f) or (f.startswith(('corbeau-', 'cristal-')) and f != 'cristal-cadre.png')]   # (v10) + les piqués du corbeau, le cristal   # (v7) seule la finesse 1920 est chargée avant le combat ; la 2880 ou la 1280 viennent après si besoin
s += '<script>window.TAILLES = ' + json.dumps({f: os.path.getsize(os.path.join(site, f)) for f in besoin}, separators=(',', ':')) + ';</script>\n'
for nom, txt in [('regles.js', lire(os.path.join(src, 'regles.js'))), ('pilote.js', lire(os.path.join(src, 'pilote.js'))), ('effets.js', lire(os.path.join(src, 'effets.js'))),
                 ('monde.js', lire(os.path.join(ici, 'build', 'monde.js'))), ('dessin3d.js', dessin), ('ecrans.js', lire(os.path.join(src, 'ecrans.js')))]:
    s += '<script>/* ===== ' + nom + ' ===== */\n' + txt + '\n</script>\n'
s += '</body>\n</html>\n'
open(os.path.join(ici, 'site', 'index.html'), 'w', encoding='utf8').write(s)
print(len(s) // 1024, 'Ko')
