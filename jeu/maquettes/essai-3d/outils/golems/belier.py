# Le bélier (modèle de Tripo, ramassé, les pattes avant étendues : il gratte le sol avant de charger) : squelette, pièces dures, films.
#   python3 lire.py ../../origine/golems/tripo/belier.glb /tmp/gol/belier ; python3 belier.py peau | films
import sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from quadrupede import *
DOS = '/tmp/gol/belier'
CH = {'ag': [(0.19, 0.27, 0.05), (0.19, 0.14, 0.10), (0.22, 0.06, 0.22), (0.26, 0.0, 0.33)], 'ad': [(-0.20, 0.27, 0.08), (-0.235, 0.15, 0.16), (-0.25, 0.07, 0.29), (-0.245, 0.0, 0.40)],
      'pg': [(0.09, 0.27, -0.24), (0.075, 0.13, -0.42), (0.08, 0.0, -0.40)], 'pd': [(-0.11, 0.27, -0.22), (-0.165, 0.13, -0.335), (-0.16, 0.0, -0.30)]}
OS = [('Hips', None, (0, 0.33, -0.05)), ('Tete', 'Hips', (0, 0.34, 0.29)), ('Queue', 'Hips', (0, 0.36, -0.37)),
      ('EpauleG', 'Hips', CH['ag'][0]), ('CoudeG', 'EpauleG', CH['ag'][1]), ('MainG', 'CoudeG', CH['ag'][2]),
      ('EpauleD', 'Hips', CH['ad'][0]), ('CoudeD', 'EpauleD', CH['ad'][1]), ('MainD', 'CoudeD', CH['ad'][2]),
      ('CuisseG', 'Hips', CH['pg'][0]), ('LeftFoot', 'CuisseG', CH['pg'][1]), ('CuisseD', 'Hips', CH['pd'][0]), ('RightFoot', 'CuisseD', CH['pd'][1])]
G = Quadrupede(DOS, OS); ix = G.ix; J = G.J
G.PATTES = {'ag': ['EpauleG', 'CoudeG', 'MainG'], 'ad': ['EpauleD', 'CoudeD', 'MainD'], 'pg': ['CuisseG', 'LeftFoot'], 'pd': ['CuisseD', 'RightFoot']}
G.LIBRES = {'ht': ('Tete', 'x'), 'hl': ('Tete', 'y'), 'hr': ('Tete', 'z'), 'qt': ('Queue', 'x'), 'ql': ('Queue', 'y')}
nettoyer(G, np.load(DOS + '/lab.npy'))
def peau():
    P = G.P; x, y, z = P.T; os = np.full(len(P), ix['Hips'])
    c, k, d, noms = plus_proche(P, CH)
    for i, n in enumerate(noms):
        av = n[0] == 'a'; cote = x > 0 if n[1] == 'g' else x < 0
        zone = cote & (y < 0.30) & ((z > -0.03) & (np.abs(x) > 0.115) if av else (z < -0.15) & (np.abs(x) > 0.025))
        sel = zone & (c == i) & (d < (0.085 if av else 0.075)) & ~((y > 0.2) & (d > 0.05))
        for j, o in enumerate(G.PATTES[n]): os[sel & (k == min(j, len(G.PATTES[n]) - 1))] = ix[o]
        os[sel & (k >= len(G.PATTES[n]) - 1)] = ix[G.PATTES[n][-1]]
    os[(z > 0.295) & (y > 0.09) & ((np.abs(x) < 0.125) | (y > 0.19))] = ix['Tete']                # (la tête et ses cornes)
    os[(z < -0.375) & (y > 0.215) & (np.abs(x) < 0.14)] = ix['Queue']
    return os
G.os = peau(); G.decouper()
if __name__ == '__main__' and sys.argv[1] == 'peau':
    import os as _o; _o.makedirs(DOS + '/v', exist_ok=True); np.save(DOS + '/v/os.npy', G.os); np.save(DOS + '/v/P.npy', G.P); np.save(DOS + '/v/I.npy', G.I); print({n: int((G.os == k).sum()) for k, n in enumerate(G.nom)})

# ---------------- ses films ----------------
# (6 décembre, Romain : « le bélier se déplace de façon assez moche. Si tu peux le réanimer, que ce soit un peu plus sympa. » Refait : ses
#  pieds se posent et ne glissent plus — quadrupede.py, « des pattes qui visent » ; un trot lourd pour marcher, un vrai galop pour charger.)
PAT = {'ag': CH['ag'][3], 'ad': CH['ad'][3], 'pg': CH['pg'][2], 'pd': CH['pd'][2]}          # le bout de chaque pied
PIEDS = {'ag': 0.20, 'ad': 0.20, 'pg': -0.30, 'pd': -0.30}                                  # où il pose ses pieds quand il est debout (z)
SEM = None   # (les points du dessous de chaque pied : calculés après le découpage, plus bas)
SENS = {'ag': 1, 'ad': 1, 'pg': 1, 'pd': 1}; PLIS = {'ag': 55, 'ad': 55}                    # coudes et jarrets vers l'arrière ; le poignet se replie quand la patte avant est en l'air
def avec(base, **k): d = dict(base); d.update(k); return d
SEM = semelles(G)
CORPS = dict(bt=-7, by=0.012, ht=5)                                                         # debout : l'avant un peu relevé, la tête un peu basse
def plante(q, **cibles):   # les quatre pieds posés à leur place (ou à la place donnée : patte=(y, z))
    for c in G.PATTES:
        y, z = cibles.get(c, (0.0, PIEDS[c])); viser(G, c, PAT[c], q, (PAT[c][0], y + 0.012, z), SENS[c], cibles.get(c + '_pli', 0.0), SEM[c])
    return q
S_MARCHE, T_MARCHE = 0.42, 0.52   # (à sa taille de 1,5 : 1,07 pas du jeu par tour — à sa vitesse, deux tours et demi par seconde)
def corps_trot(u):   # un trot enlevé : entre deux appuis il est en l'air ; le corps retombe sur chaque paire de pattes, roule un peu d'une épaule sur l'autre ; la tête encaisse, la queue bat
    w = 2 * np.pi * u; s = np.sin(w); d = np.cos(2 * w - 1.3)
    return avec(CORPS, by=0.016 - 0.017 * d, bt=-7 + 1.8 * np.sin(2 * w + 0.4), br=3.0 * s, bl=3.2 * np.sin(w + 0.5), bx=0.008 * s, ht=5 - 3.5 * np.sin(2 * w - 0.2), hl=-4 * s, hr=-2.5 * s, qt=10 * np.sin(2 * w + 1.2), ql=14 * np.sin(w + 0.8))
def marche(u): return allure(G, u, S_MARCHE, 0.42, {'ag': 0.0, 'pd': 0.04, 'ad': 0.5, 'pg': 0.54}, 0.06, corps_trot, PIEDS, PAT, SENS, PLIS, semelle=SEM)
def repos():
    def f(u):
        w = 2 * np.pi * u; return plante(avec(CORPS, by=0.012 + 0.004 * np.sin(w), bt=-7 + 0.8 * np.sin(w), ht=5 + 3 * np.sin(w + 0.6), hl=7 * np.sin(w + 2), qt=6 * np.sin(2 * w), ql=14 * np.sin(w + 1)))
    return G.film_boucle(f, 2.8)
def gratte():   # ramassé, la tête basse, prêt à foncer : sa patte avant droite se lève, racle le sol vers l'arrière, deux fois par tour ; la queue fouette
    def f(u):
        w = 2 * np.pi * u; k = (2 * u) % 1.0
        if k < 0.4: e = ss(k / 0.4); y = 0.07 * np.sin(np.pi * e); z = 0.14 + 0.20 * e; pli = 50 * np.sin(np.pi * e)      # elle se lève et part en avant
        else: e = (k - 0.4) / 0.6; y = 0.0; z = 0.34 - 0.20 * ss(e); pli = 0.0                                               # elle racle vers l'arrière
        q = avec(CORPS, bt=2 + 1.5 * np.sin(2 * w), by=-0.03 + 0.006 * np.sin(2 * w), bz=-0.02 + 0.012 * np.sin(2 * w + 1), ht=14 + 5 * np.sin(2 * w), hl=3 * np.sin(w), qt=-14 + 8 * np.sin(4 * w), ql=18 * np.sin(2 * w))
        return plante(q, ad=(y, z), ad_pli=pli)
    return G.film_boucle(f, 0.9)
T_CHARGE, S_CHARGE = 0.36, 1.7   # (il fonce à 12 pas par seconde : 4,3 pas du jeu par foulée de 0,36 s ; ses pieds ne touchent le sol qu'un instant)
def corps_galop(u):   # il se détend (l'arrière pousse, l'avant se lève), plane, retombe sur l'avant (la croupe monte), se ramasse
    w = 2 * np.pi * u
    return dict(bt=1 + 9 * np.sin(w - 0.25), by=0.02 + 0.03 * np.sin(w + 1.15), bz=0.012 * np.sin(w + 2.6), ht=17 - 7 * np.sin(w - 0.25), qt=-28 + 8 * np.sin(w + 1), ql=4 * np.sin(w))
def charge(u): return allure(G, u, S_CHARGE, 0.12, {'pg': 0.0, 'pd': 0.05, 'ag': 0.46, 'ad': 0.52}, 0.10, corps_galop, {'ag': 0.24, 'ad': 0.24, 'pg': -0.27, 'pd': -0.27}, PAT, SENS, {'ag': 75, 'ad': 75}, semelle=SEM)
def tete():   # 0,38 s d'élan (il recule sur ses pattes, la tête rentrée), puis le coup de tête : tout le corps part en avant, la tête remonte ; ses pieds ne bougent pas
    cles = [(0, CORPS), (0.2, avec(CORPS, bz=-0.07, by=-0.01, bt=-3, ht=22)), (0.33, avec(CORPS, bz=-0.085, by=-0.015, bt=-2, ht=26)),
            (0.4, avec(CORPS, bz=0.10, by=0.0, bt=-13, ht=-22)), (0.5, avec(CORPS, bz=0.115, by=0.0, bt=-14, ht=-26)), (0.7, avec(CORPS, bz=0.04, ht=-6)), (0.9, CORPS)]
    return G.film_cles(cles, 0.9, couche=lambda t, q: plante(q))
def coup():
    cles = [(0, CORPS), (0.08, avec(CORPS, bz=-0.045, bt=-12, ht=-12, br=5, hl=14)), (0.22, avec(CORPS, bz=-0.02, bt=-10, ht=-4, br=2)), (0.42, CORPS)]
    return G.film_cles(cles, 0.42, couche=lambda t, q: plante(q))
def mort():   # (plus joué dans le jeu depuis le 6 décembre : à sa mort il tombe en morceaux) ses pattes lâchent, il s'affaisse
    cles = [(0, CORPS), (0.18, avec(CORPS, bz=-0.03, bt=-12, ht=-14, br=4)), (0.6, avec(CORPS, by=-0.07, bt=-2, ht=14, br=-6)), (1.0, avec(CORPS, by=-0.13, bt=2, ht=20, br=-10)), (1.4, avec(CORPS, by=-0.135, bt=2, ht=20, br=-10))]
    return G.film_cles(cles, 1.4, couche=lambda t, q: plante(q))
FILMS = {'repos': (repos, 2.8), 'marche': (lambda: G.film_boucle(marche, T_MARCHE), T_MARCHE), 'gratte': (gratte, 0.9), 'charge': (lambda: G.film_boucle(charge, T_CHARGE), T_CHARGE),
         'tete': (tete, 0.9), 'coup': (coup, 0.42), 'mort': (mort, 1.4)}
if __name__ == '__main__' and sys.argv[1] == 'films':
    G.ecrire({n: (f(), T) for n, (f, T) in FILMS.items()}, DOS); print('films écrits', list(FILMS))
