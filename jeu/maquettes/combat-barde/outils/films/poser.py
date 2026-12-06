#!/usr/bin/env python3
# Les golems posés sur le sol (Romain, 6 déc., 19 h 38 : « j'ai la sensation que tous les golems ne sont pas posés sur le sol.
# Peut-être à cause de l'ombre au sol »).
#
# Mesuré : la vidéo de marche est calée sur SA première image, où le golem est encore de trois quarts (il se tourne vers nous
# ensuite, et se déplace un peu en se tournant) ; l'attaque et la mort sont calées sur l'image de face. Résultat :
# - en marchant, ses pieds étaient jusqu'à 10 % de sa hauteur AU-DESSUS du point où le jeu le pose (le porte-dalle sans sa dalle :
#   5 à 10 % tout le temps ; le mortier : 2 à 7 %) ;
# - et décalé de côté : le rôdeur marchait 25 % de sa hauteur à gauche de ce point et attaquait 25 % à droite (il sautait de côté
#   en attaquant) ; le colosse, le porte-dalle, le bélier, le mortier : pareil, 20 à 45 %.
# L'ombre, centrée sur ce point, n'était donc ni sous ses pieds ni sous son corps : il flottait.
#
# Ce script ne touche pas aux images : il réécrit seulement `src/films-data.js`.
# 1) MARCHE, DE CÔTÉ : toutes les images de marche décalées ensemble pour que le haut du corps soit au même endroit que dans la
#    pose de face au repos (la 1ʳᵉ image de l'attaque, sur laquelle l'attaque et la mort sont déjà calées).
# 2) MARCHE, EN HAUTEUR : chaque image remise les pieds sur la ligne du sol (son point le plus bas ; pour le faucheur, seulement
#    au milieu : le manche de sa faux descend jusqu'au sol sur le côté).
# 3) AU MILIEU : toutes les images de la vue décalées ensemble pour que le gros du corps de la pose de repos soit pile au-dessus
#    du point d'attache (avant : le rôdeur était dessiné 27 % de sa hauteur à côté de l'endroit où le jeu le croit, le colosse
#    20 %, le porte-dalle 26 %) ; et la demi-largeur du gros du corps, en fraction de sa hauteur (`ombre`) : la largeur de son ombre.
#
#   python3 outils/films/poser.py images/golems src/films-data.js      (après installer.py et reduire.py ; une seule fois)
import json, sys
import numpy as np
from PIL import Image

dossier, fd = sys.argv[1], sys.argv[2]
t = open(fd).read(); tete, D = t[:t.index('const FILMS')], json.loads(t[t.index('{'):t.rindex('}') + 1])

MILIEU = {'faucheur': 0.12}

def masque(sh, m):
    x, y, w, h = m[:4]; return sh[y:y + h, x:x + w] > 128

for nom, vues in D.items():
    for vue, V in vues.items():
        sh = np.array(Image.open(f'{dossier}/{nom}-{vue}.webp').convert('RGBA'))[..., 3]
        F = V['films']
        # la pose de repos, de face : la 1ʳᵉ image de l'attaque (sinon la 1ʳᵉ de ce qu'il y a)
        repos = next((F[a][0] for a in ('attaque', 'marche', 'boule') if a in F and F[a] and F[a][0]), None)
        mil = MILIEU.get(nom, 9) * V['haut']                              # (le faucheur : seulement le milieu, pas sa faux)
        def haut_du_corps(m):   # le milieu (en x, par rapport au point d'attache) du haut du corps : 55 % du haut de la silhouette
            a = masque(sh, m); ys, xs = np.where(a); y0, y1 = ys.min(), ys.max()
            return float(xs[ys <= y0 + (y1 - y0) * 0.55].mean() + m[4])
        V.pop('pieds', None)
        if 'marche' in F and 'attaque' in F:
            M = [m for m in F['marche'] if m]
            dx = haut_du_corps(repos) - float(np.median([haut_du_corps(m) for m in M]))
            avant = []
            for m in M:
                m[4] = round(m[4] + dx, 1)
                a = masque(sh, m); cols = np.arange(a.shape[1]) + m[4]; a[:, np.abs(cols) > mil] = False
                rows = np.where(a.any(1))[0]
                if not len(rows): continue
                pied = m[5] + rows.max() + 1                              # le bas des pieds, par rapport au point d'attache
                avant.append(pied / V['haut'] * 100); m[5] = round(m[5] - pied, 1)
            info = f'marche décalée de {dx / V["haut"] * 100:+.0f} % de côté ; pieds avant : ' + ' '.join(f'{p:+.0f}' for p in avant) + ' % → 0'
        else: info = ''
        # au milieu : le gros du corps de la pose de repos au-dessus du point d'attache ; sa demi-largeur
        a = masque(sh, repos); cols = np.arange(a.shape[1]) + repos[4]; a[:, np.abs(cols) > mil * 1.3] = False   # (le faucheur : sans sa faux)
        ys, xs = np.where(a)
        l, r = float(np.percentile(xs, 6)) + repos[4], float(np.percentile(xs, 94)) + repos[4]; c = (l + r) / 2
        for L in F.values():
            for m in L:
                if m: m[4] = round(m[4] - c, 1)
        V['ombre'] = round((r - l) / 2 / V['haut'], 3)
        print(f'{nom}-{vue} : recentré de {-c / V["haut"] * 100:+.0f} % ; ombre {V["ombre"]} ; {info}')
open(fd, 'w').write(tete + 'const FILMS = ' + json.dumps(D, separators=(',', ':')) + ';\n')
