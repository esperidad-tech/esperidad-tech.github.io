#!/usr/bin/env python3
# Des planches de golems plus légères, pour la mémoire des téléphones (Romain, 5 déc., 20 h 01 : « à la fin… on passe à 2, voire
# 4 images par seconde… comme s'il y avait une accumulation… ça arrive toujours à la fin ») : à l'acte 4, les sept golems sont là
# en même temps et leurs planches, une fois décodées, pesaient ≈ 190 Mo.
#
# Reprend les planches déjà faites (pas les vidéos) : chaque image est découpée, réduite, et la planche est rangée de nouveau,
# jamais plus de 2048 points de large NI de haut (la taille sûre d'une image pour la carte graphique d'un téléphone ou d'une
# vieille tablette) ; `src/films-data.js` est réécrit (positions, points d'attache, hauteur ; l'image du coup suit).
#
#   python3 outils/films/reduire.py <images/golems> <src/films-data.js> rodeur=250 colosse=320 … [marche=11 attaque=11 mort=9]
#
# nom=haut : la nouvelle hauteur du golem dans sa planche (en points) ; marche=…, attaque=…, mort=… : garder moins d'images
# (la marche reste une boucle ; l'attaque et la mort gardent leur première et leur dernière image).
import json, math, sys
from PIL import Image

dossier, fd = sys.argv[1], sys.argv[2]
hauts, garder = {}, {}
for a in sys.argv[3:]:
    k, v = a.split('=')
    (garder if k in ('marche', 'attaque', 'mort') else hauts)[k] = int(v)
t = open(fd).read(); tete, D = t[:t.index('const FILMS')], json.loads(t[t.index('{'):t.rindex('}') + 1])
COTE = 2048

def choix(nom, n):
    m = garder.get(nom)
    if not m or m >= n: return list(range(n))
    if nom == 'marche': return [math.floor(j * n / m) for j in range(m)]          # une boucle : pas la dernière (= la première)
    return [round(j * (n - 1) / (m - 1)) for j in range(m)]

def ranger(imgs):
    imgs = sorted(imgs, key=lambda c: -c[1].size[1]); X = Y = hr = 0; pos = {}
    for cle, im in imgs:
        w, h = im.size
        if X + w + 2 > COTE: X = 0; Y += hr + 2; hr = 0
        pos[cle] = [X, Y, w, h]; X += w + 2; hr = max(hr, h)
    return pos, Y + hr, max(p[0] + p[2] for p in pos.values())

for nom, vues in D.items():
    if nom not in hauts: continue
    for vue, V in vues.items():
        planche = Image.open(f'{dossier}/{nom}-{vue}.webp').convert('RGBA')
        f = min(1.0, hauts[nom] / V['haut'])
        # les images gardées, découpées
        brutes, garde = [], {}
        for anim, L in V['films'].items():
            idx = choix(anim, len(L)) if len(L) > 1 else list(range(len(L)))
            garde[anim] = idx
            for j, i in enumerate(idx):
                m = L[i]
                if m is None: continue
                x, y, w, h = m[:4]
                brutes.append((f'{anim}{j}', planche.crop((x, y, x + w, y + h)).convert('RGBa'), m[4], m[5]))
        while True:   # réduire ; si la planche dépasse 2048 de haut, réduire encore un peu
            imgs = [(c, im.resize((max(1, round(im.size[0] * f)), max(1, round(im.size[1] * f))), Image.LANCZOS)) for c, im, _, _ in brutes]
            pos, H, Wu = ranger(imgs)
            if H <= COTE: break
            f *= math.sqrt(COTE / H) * 0.985
        atl = Image.new('RGBa', (Wu, H), (0, 0, 0, 0))
        for c, im in imgs: atl.paste(im, tuple(pos[c][:2]))
        avant = planche.size
        atl.convert('RGBA').save(f'{dossier}/{nom}-{vue}.webp', 'WEBP', quality=84, method=6)
        att = {c: (ox, oy) for c, _, ox, oy in brutes}
        films = {}
        for anim, L in V['films'].items():
            films[anim] = [None if L[i] is None else pos[f'{anim}{j}'] + [round(att[f'{anim}{j}'][0] * f, 1), round(att[f'{anim}{j}'][1] * f, 1)]
                           for j, i in enumerate(garde[anim])]
        coup = {}
        for anim, k in V.get('coup', {}).items():
            idx = garde.get(anim, [])
            coup[anim] = min(range(len(idx)), key=lambda j: abs(idx[j] - k)) if idx else k
        V['films'] = films; V['haut'] = round(V['haut'] * f, 1)
        if 'coup' in V: V['coup'] = coup
        print(f'{nom}-{vue} : {avant[0]}×{avant[1]} → {Wu}×{H} ({round(avant[0] * avant[1] / 1e6, 1)} → {round(Wu * H / 1e6, 1)} Mpx), '
              f'hauteur {V["haut"]}, images {sum(len(v) for v in films.values())}')
open(fd, 'w').write(tete + 'const FILMS = ' + json.dumps(D, separators=(',', ':')) + ';\n')
