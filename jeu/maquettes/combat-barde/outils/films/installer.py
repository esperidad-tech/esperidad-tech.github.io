# Range dans le jeu les planches et les mesures tirées par films.py : images/golems/<nom>-<vue>.webp et src/films-data.js.
# usage : installer.py <dossier où films.py a écrit (un sous-dossier films-<nom> par golem)> <nom> [<nom> …]
# (les golems déjà dans films-data.js et pas cités gardent leurs données)
import sys, json, shutil, os
ici = os.path.dirname(os.path.abspath(__file__)); jeu = os.path.normpath(os.path.join(ici, '..', '..'))
src, noms = sys.argv[1], sys.argv[2:]
fd = os.path.join(jeu, 'src', 'films-data.js'); t = open(fd).read()
tete, d = t[:t.index('const FILMS')], json.loads(t[t.index('{'):t.rindex('}') + 1])
for nom in noms:
    dos = os.path.join(src, 'films-' + nom); m = json.load(open(os.path.join(dos, nom + '.json')))
    ex = os.path.join(ici, nom, nom + '-extra.json')   # une vue faite à part (le cuirassé en boule : boule.py)
    if os.path.exists(ex): m.update(json.load(open(ex)))
    for vue in m:
        if not os.path.exists(os.path.join(dos, f'{nom}-{vue}.webp')): continue
        shutil.copy(os.path.join(dos, f'{nom}-{vue}.webp'), os.path.join(jeu, 'images', 'golems', f'{nom}-{vue}.webp'))
    d[nom] = m; print(nom, list(m))
open(fd, 'w').write(tete + 'const FILMS = ' + json.dumps(d, separators=(',', ':')) + ';\n')
