# LES SEPT GOLEMS ANIMÉS ICI (anime.py) : le souffleur, le porte-pieux, le Colosse d'acier, et les quatre boss (le Glouton, le
# Frileux, le Singe, le Sauteur). Pour chacun : son squelette posé sur son image Higgsfield (outils/films/golems/<nom>.png, fond
# vert, vu un peu de dessus, de face), puis ses gestes. Les points sont ceux de l'image d'origine (1024 × 1024).
# usage : python3 outils/golems/golems_ici.py [type …]     (sans rien : tous) ; puis python3 construire-combat.py
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anime import *
sin, cos, pi = math.sin, math.cos, math.pi


# ---------- des retouches ----------
def pierre_nue(im):
    # le Colosse « sans armure » : son acier bleu redevient de la pierre claire (l'or reste)
    hsv = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV).astype(np.float32); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = np.clip((s - 25) / 35, 0, 1) * np.clip(1.3 - np.abs(h - 112) / 20, 0, 1)
    h2 = np.where(m > 0, 9, h); s2 = s * (1 - m) + 52 * m; v2 = v * (1 - m) + np.clip(v * 1.5 + 62, 0, 255) * m
    out = im.copy(); hh = np.dstack([h * (1 - m) + h2 * m, s2, v2]).clip(0, 255).astype(np.uint8); hh[..., 0] = np.where(m > 0.5, 9, hsv[..., 0]).astype(np.uint8)
    out[..., :3] = cv2.cvtColor(hh, cv2.COLOR_HSV2BGR); return out


def brulant(im):
    # le Frileux qui a chaud : sa glace bleue devient une braise orange (ce qui est déjà rouge reste)
    f = im[..., :3].astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    froid = np.clip((b - r + 6) / 40, 0, 1)[..., None]
    chaud = np.dstack([r * 0.42, g * 0.60 + 8, b * 1.02 + 18])
    out = im.copy(); out[..., :3] = (f * (1 - froid) + chaud * froid).clip(0, 255).astype(np.uint8); return out


def fermer_yeux(yeux):
    def f(rgb, a):
        m = np.zeros(a.shape, np.uint8)
        for (x, y, rx, ry) in yeux: cv2.ellipse(m, (x, y), (rx, ry), 0, 0, 360, 255, -1)
        out = cv2.inpaint(rgb, m, 7, cv2.INPAINT_TELEA)
        for (x, y, rx, ry) in yeux: cv2.ellipse(out, (x, y - 2), (rx - 4, ry // 2), 0, 20, 160, (52, 40, 48), 5, cv2.LINE_AA)
        return out, a
    return f


def effacer(polys):
    def f(rgb, a):
        a = a.copy(); m = np.zeros(a.shape, np.uint8)
        for p in polys: cv2.fillPoly(m, [np.array(p, np.int32)], 255)
        m = cv2.GaussianBlur(m, (0, 0), 1.5); a = (a.astype(np.float32) * (1 - m / 255.0)).astype(np.uint8); return rgb, a
    return f


# ====================================================================================================================
def colosse():
    G = Golem('colosse', 'colosse-acier.png', [
        ('bassin', None, 'os', [(510, 640), (510, 560)], [(510, 640, 80, 30)]),
        ('torse', 'bassin', 'os', [(505, 560), (505, 330)], [(505, 420, 150, 110)]),
        ('tete', 'torse', 'os', [(500, 300), (500, 200)], [(500, 240, 55, 70)]),
        ('coilG', 'torse', 'os', [(395, 175), (400, 50)], None),
        ('coilD', 'torse', 'os', [(645, 165), (650, 45)], None),
        ('brasG', 'torse', 'os', [(260, 300), (170, 520), (190, 720)], [(240, 300, 90, 80)]),
        ('brasD', 'torse', 'os', [(780, 300), (850, 500), (800, 760)], [(790, 300, 90, 80)]),
        ('piedG', None, 'pied', [(390, 870), (380, 950)], [(380, 920, 70, 35)]),
        ('jambeG', 'bassin', 'jambe:piedG', [(410, 650), (400, 760), (390, 870)], None),
        ('piedD', None, 'pied', [(630, 830), (640, 890)], [(640, 870, 60, 30)]),
        ('jambeD', 'bassin', 'jambe:piedD', [(600, 650), (620, 760), (630, 830)], None),
    ], tete=175, h_jeu=88)
    coils = lambda u: {'coilG': dict(rot=5 * sin(4 * pi * u + 1)), 'coilD': dict(rot=5 * sin(4 * pi * u + 1.7))}
    M = marche(G, lever=0.085, bob=0.024, balance=0.028, roulis=2.2, bras=4.5, plus=coils)
    arme = {'bassin': dict(ty=0.025, rot=-2), 'torse': dict(rot=-6, ty=-0.012), 'tete': dict(rot=-5),
            'brasD': dict(rot=-78, sl=0.94), 'brasG': dict(rot=10), 'coilG': dict(rot=-8), 'coilD': dict(rot=-10)}
    coup = {'bassin': dict(ty=0.04, rot=2), 'torse': dict(rot=7, ty=0.02, s=1.05), 'tete': dict(rot=4, ty=0.012, s=1.05),
            'brasD': dict(rot=16, sl=0.8, s=1.2), 'brasG': dict(rot=-6), 'coilG': dict(rot=9), 'coilD': dict(rot=12)}
    A = attaque(G, arme, coup, plus=lambda j, w, k: {'bassin': dict(tx=0.006 * k * (1 if j % 2 else -1))})
    finir(G, {'marche': M, 'attaque': A}, coup={'attaque': 5}, variantes={'-nu': (pierre_nue, {'marche': [0, 2, 3, 5, 6, 8, 9, 11], 'attaque': [0, 2, 4, 5, 6, 8, 10, 11]})})


def souffleur():
    G = Golem('souffleur', 'souffleur.png', [
        ('bassin', None, 'os', [(540, 690), (540, 620)], [(540, 690, 70, 28)]),
        ('torse', 'bassin', 'os', [(545, 620), (570, 400)], [(580, 440, 130, 80)]),
        ('tete', 'torse', 'os', [(600, 350), (605, 260)], [(605, 300, 58, 58)]),
        ('soufflet', 'torse', 'os', [(480, 270), (440, 80)], [(445, 150, 110, 95)]),
        ('cor', 'torse', 'os', [(520, 470), (630, 570)], [(610, 560, 72, 72)]),
        ('brasG', 'torse', 'os', [(355, 380), (290, 530), (300, 690)], [(355, 360, 70, 60)]),
        ('brasD', 'torse', 'os', [(795, 350), (850, 520), (790, 660)], [(790, 340, 60, 55)]),
        ('piedG', None, 'pied', [(440, 870), (440, 950)], [(440, 920, 55, 35)]),
        ('jambeG', 'bassin', 'jambe:piedG', [(480, 720), (450, 800), (440, 870)], None),
        ('piedD', None, 'pied', [(640, 770), (650, 820)], [(645, 800, 50, 28)]),
        ('jambeD', 'bassin', 'jambe:piedD', [(600, 700), (630, 740), (640, 770)], None),
    ], tete=160, h_jeu=45)
    plus = lambda u: {'soufflet': dict(rot=3 * sin(4 * pi * u + 0.8), sl=1 + 0.04 * sin(4 * pi * u)), 'cor': dict(rot=3 * sin(2 * pi * u - 0.9))}
    M = marche(G, lever=0.10, bob=0.03, balance=0.03, roulis=2.6, bras=6, plus=plus)
    # il gonfle (le torse enfle, le soufflet s'ouvre, le cor se lève), puis il souffle (il se penche, le soufflet s'écrase, le cor vibre)
    arme = {'bassin': dict(ty=0.012), 'torse': dict(s=1.07, rot=-5), 'tete': dict(rot=-6, ty=-0.012), 'soufflet': dict(sl=1.28, sp=1.06, rot=-4),
            'cor': dict(rot=-16), 'brasG': dict(rot=7), 'brasD': dict(rot=-7)}
    coup = {'bassin': dict(ty=0.03), 'torse': dict(s=0.95, rot=6, ty=0.012), 'tete': dict(rot=5, ty=0.02, s=1.06), 'soufflet': dict(sl=0.7, sp=1.08, rot=5),
            'cor': dict(rot=7, s=1.28), 'brasG': dict(rot=-5), 'brasD': dict(rot=5)}
    A = attaque(G, arme, coup, c=6, plus=lambda j, w, k: {'cor': dict(rot=3.5 * k * (1 if j % 2 else -1)), 'torse': dict(tx=0.005 * k * (1 if j % 2 else -1))})
    finir(G, {'marche': M, 'attaque': A}, coup={'attaque': 6})


OS_PORTEUR = [
    ('bassin', None, 'os', [(535, 740), (535, 680)], [(535, 750, 75, 28)]),
    ('torse', 'bassin', 'os', [(540, 680), (545, 480)], [(545, 560, 140, 90), (350, 445, 72, 62)]),
    ('tete', 'torse', 'os', [(560, 440), (560, 350)], [(568, 395, 60, 58)]),
    ('hotte', 'torse', 'os', [(520, 330), (520, 100)], [(520, 200, 185, 140)]),
    ('brasG', 'torse', 'os', [(325, 505), (290, 610), (340, 690)], None),
    ('marteau', 'brasG', 'os', [(350, 690), (160, 870)], [(165, 870, 98, 92)]),
    ('brasD', 'torse', 'os', [(755, 495), (830, 640), (760, 800)], [(750, 480, 60, 55)]),
    ('piedG', None, 'pied', [(445, 940), (440, 1000)], [(440, 975, 55, 35)]),
    ('jambeG', 'bassin', 'jambe:piedG', [(470, 780), (450, 860), (445, 940)], None),
    ('piedD', None, 'pied', [(640, 860), (640, 910)], [(640, 890, 50, 28)]),
    ('jambeD', 'bassin', 'jambe:piedD', [(605, 780), (630, 820), (640, 860)], None),
]
def vider_hotte(rgb, a):
    # la hotte vide : les pieux qui dépassent sont effacés ; ceux qu'on voit dedans, repeints de la couleur de l'osier
    haut = np.array([(300, 0), (760, 0), (760, 200), (716, 192), (690, 173), (640, 161), (560, 153), (480, 151), (400, 153), (352, 163), (340, 174), (300, 174)], np.int32)
    dedans = np.array([(350, 165), (400, 155), (480, 152), (560, 154), (640, 162), (692, 175), (704, 204), (640, 208), (520, 211), (400, 208), (350, 200)], np.int32)
    m = np.zeros(a.shape, np.uint8); cv2.fillPoly(m, [haut], 255); m = cv2.GaussianBlur(m, (0, 0), 1.2)
    a = (a.astype(np.float32) * (1 - m / 255.0)).astype(np.uint8)
    md = np.zeros(a.shape, np.uint8); cv2.fillPoly(md, [dedans], 255)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_BGR2HSV); gris = ((hsv[..., 1] < 70) & (md > 0)).astype(np.uint8) * 255
    gris = cv2.dilate(gris, np.ones((5, 5), np.uint8)) & md
    return cv2.inpaint(rgb, gris, 6, cv2.INPAINT_TELEA), a


def porteur():
    G = Golem('porteur', 'porteur.png', OS_PORTEUR, tete=250, h_jeu=48)
    Gv = Golem('porteur', 'porteur.png', OS_PORTEUR, tete=250, h_jeu=48, prepare=vider_hotte, comme=G)   # sa hotte vide
    plus = lambda u: {'hotte': dict(rot=3.5 * sin(2 * pi * u - 0.7), ty=0.006 * sin(4 * pi * u + 1)), 'marteau': dict(rot=5 * sin(2 * pi * u - 1.2))}
    # le marteau : levé de côté, bien haut ; puis abattu
    arme = {'bassin': dict(ty=0.015), 'torse': dict(rot=5, ty=-0.01), 'tete': dict(rot=4), 'hotte': dict(rot=-4),
            'brasG': dict(rot=62), 'marteau': dict(rot=42), 'brasD': dict(rot=-8)}
    coup = {'bassin': dict(ty=0.04), 'torse': dict(rot=-7, ty=0.015, s=1.04), 'tete': dict(rot=-4, ty=0.012), 'hotte': dict(rot=6, ty=0.01),
            'brasG': dict(rot=-20, s=1.12), 'marteau': dict(rot=-16), 'brasD': dict(rot=6)}
    films = {}; coups = {}
    for suf, g in (('', G), ('-vide', Gv)):
        films['marche' + suf] = marche(g, lever=0.10, bob=0.03, balance=0.03, roulis=2.6, bras=5, plus=plus)
        films['attaque' + suf] = attaque(g, arme, coup, c=5, plus=lambda j, w, k: {'bassin': dict(tx=0.005 * k * (1 if j % 2 else -1))})
        coups['attaque' + suf] = 5
    finir(G, films, coup=coups)


OS_GLOUTON = [
    ('bassin', None, 'os', [(510, 810), (510, 740)], [(510, 830, 130, 30)]),
    ('ventre', 'bassin', 'os', [(510, 770), (510, 430)], [(505, 440, 170, 30)], [[(330, 430), (800, 430)], [(262, 520), (250, 690), (300, 800)], [(762, 520), (772, 690), (722, 800)]]),
    ('bouche', 'ventre', 'os', [(505, 650), (505, 560)], [(505, 650, 118, 52)]),
    ('tete', 'ventre', 'os', [(530, 340), (530, 150)], [(535, 220, 118, 105), (530, 110, 60, 40)]),
    ('brasG', 'ventre', 'os', [(310, 430), (220, 500), (160, 540)], [(160, 540, 45, 45)]),
    ('fourchette', 'brasG', 'os', [(160, 540), (95, 130)], [(95, 180, 48, 80), (175, 760, 22, 200)]),
    ('brasD', 'ventre', 'os', [(820, 430), (900, 640), (880, 840)], [(830, 410, 60, 50)]),
    ('piedG', None, 'pied', [(340, 910), (320, 960)], [(330, 940, 70, 28)]),
    ('jambeG', 'bassin', 'jambe:piedG', [(390, 850), (340, 910)], None),
    ('piedD', None, 'pied', [(690, 905), (710, 955)], [(700, 935, 70, 28)]),
    ('jambeD', 'bassin', 'jambe:piedD', [(640, 850), (690, 905)], None),
]


def glouton():
    G = Golem('glouton', 'glouton.png', OS_GLOUTON, tete=95, h_jeu=84, sigmas={'bouche': 0.075})
    Gz = Golem('glouton', 'glouton.png', OS_GLOUTON, tete=95, h_jeu=84, prepare=fermer_yeux([(482, 196, 36, 19), (592, 196, 36, 19)]), comme=G, sigmas={'bouche': 0.075})
    # il se dandine : son ventre ballotte, sa fourchette suit avec du retard
    plus = lambda u: {'ventre': dict(sp=1 + 0.022 * sin(4 * pi * u + 1.2), sl=1 - 0.018 * sin(4 * pi * u + 1.2)), 'bouche': dict(sl=1 + 0.05 * sin(4 * pi * u)),
                      'fourchette': dict(rot=3.5 * sin(2 * pi * u - 1.0))}
    M = marche(G, lever=0.065, bob=0.022, balance=0.036, roulis=3.4, bras=4, tete=0.7, plus=plus)
    arme = {'bassin': dict(ty=0.012), 'ventre': dict(rot=4, s=1.02), 'tete': dict(rot=5), 'brasG': dict(ty=-0.06, rot=10), 'fourchette': dict(rot=-14), 'brasD': dict(rot=-8),
            'bouche': dict(sl=1.1)}
    coup = {'bassin': dict(ty=0.03), 'ventre': dict(rot=-5, s=1.05, ty=0.012), 'tete': dict(rot=-4, ty=0.012), 'brasG': dict(ty=0.07, rot=-8, s=1.12), 'fourchette': dict(rot=26),
            'brasD': dict(rot=7), 'bouche': dict(sl=0.8)}
    A = attaque(G, arme, coup, c=5)
    # il mange : sa grande bouche claque ; il digère : la bouche fermée, le ventre rond ; il dort : les yeux fermés, il s'affaisse
    mange = boucle(G, lambda u: {'bouche': dict(sl=0.62 - 0.4 * cos(2 * pi * u), sp=1 + 0.03 * cos(2 * pi * u)), 'tete': dict(rot=3 * sin(2 * pi * u), ty=0.008 * (1 - cos(2 * pi * u))),
                                 'ventre': dict(ty=0.006 * (1 - cos(2 * pi * u))), 'fourchette': dict(rot=5 * sin(2 * pi * u + 1))}, n=6)
    digere = boucle(G, lambda u: {'bouche': dict(sl=0.26, sp=0.96), 'ventre': dict(s=1.07 + 0.02 * sin(2 * pi * u), ty=-0.004), 'tete': dict(rot=2 * sin(2 * pi * u), ty=0.006),
                                  'brasD': dict(rot=-5 + 2 * sin(2 * pi * u)), 'bassin': dict(ty=0.008)}, n=6)
    dort = boucle(Gz, lambda u: {'bouche': dict(sl=0.2, sp=0.95), 'ventre': dict(s=1.04 + 0.025 * sin(2 * pi * u), rot=3), 'tete': dict(rot=11, ty=0.03 + 0.006 * sin(2 * pi * u)),
                                 'brasG': dict(rot=-4), 'fourchette': dict(rot=9), 'brasD': dict(rot=5), 'bassin': dict(ty=0.022)}, n=6)
    finir(G, {'marche': M, 'attaque': A, 'mange': mange, 'digere': digere, 'dort': dort}, coup={'attaque': 5})


def frileux():
    G = Golem('frileux', 'frileux.png', [
        ('bassin', None, 'os', [(530, 615), (530, 545)], [(530, 620, 80, 28)]),
        ('torse', 'bassin', 'os', [(530, 560), (550, 280), (380, 220), (720, 250)], [(520, 400, 235, 92)]),
        ('tete', 'torse', 'os', [(600, 262), (615, 120)], [(615, 180, 62, 82)]),
        ('piedG', None, 'pied', [(340, 895), (300, 950)], [(320, 930, 60, 30)]),
        ('jambeG', 'bassin', 'jambe:piedG', [(450, 640), (400, 760), (340, 895)], None),
        ('piedD', None, 'pied', [(600, 835), (600, 890)], [(600, 865, 55, 28)]),
        ('jambeD', 'bassin', 'jambe:piedD', [(600, 650), (640, 730), (600, 835)], None),
    ], tete=95, h_jeu=86)
    # il grelotte tout le temps : un tremblement serré du corps et de la tête (trois allers-retours par boucle)
    grelot = lambda u, a=1.0: {'bassin': dict(tx=0.006 * a * sin(6 * pi * u)), 'torse': dict(rot=1.3 * a * sin(6 * pi * u + 0.5), sp=1 - 0.014 * a * (0.5 + 0.5 * sin(4 * pi * u))),
                               'tete': dict(rot=-1.8 * a * sin(6 * pi * u + 1.1), tx=0.004 * a * sin(6 * pi * u + 2))}
    attente = boucle(G, lambda u: grelot(u), n=8)
    M = marche(G, lever=0.07, bob=0.02, balance=0.022, roulis=1.8, bras=0, tete=0.4, plus=lambda u: grelot(u, 0.8))
    arme = {'bassin': dict(ty=0.02), 'torse': dict(rot=-12, ty=-0.012), 'tete': dict(rot=-10, ty=-0.016)}
    coup = {'bassin': dict(ty=0.045), 'torse': dict(rot=14, ty=0.05, s=1.1), 'tete': dict(rot=8, ty=0.045, s=1.2)}   # un coup de tête
    A = attaque(G, arme, coup, c=5)
    # (quand il a chaud : le jeu le repeint lui-même en braise, par-dessus — pas d'images en double)
    finir(G, {'marche': M, 'attaque': A, 'attente': attente}, coup={'attaque': 5}, extra={'cadence': {'attente': 2.6}})


def sauteur():
    G = Golem('sauteur', 'sauteur.png', [
        ('bassin', None, 'os', [(480, 560), (480, 300)], [(480, 400, 165, 175)]),
        ('antG', 'bassin', 'os', [(515, 200), (480, 120), (455, 55)], None),
        ('antD', 'bassin', 'os', [(575, 185), (620, 110), (655, 60)], None),
        ('brasG', 'bassin', 'os', [(305, 435), (250, 530), (200, 600)], None),
        ('brasD', 'bassin', 'os', [(775, 335), (830, 480), (870, 600)], [(770, 300, 70, 60)]),
        ('piedG', None, 'pied', [(310, 815), (290, 880)], [(330, 862, 118, 44)]),
        ('ressortG', 'bassin', 'jambe:piedG', [(370, 600), (340, 700), (310, 815)], None),
        ('piedD', None, 'pied', [(760, 875), (770, 950)], [(775, 930, 100, 50)]),
        ('ressortD', 'bassin', 'jambe:piedD', [(690, 620), (725, 740), (760, 875)], None),
    ], tete=185, h_jeu=84, sigmas={'antG': 0.02, 'antD': 0.02})
    # ses ressorts : de tout tassés (0) à tout détendus (1) ; le corps descend et s'écrase, puis monte et s'étire ; les bras et les
    # antennes suivent
    def saut(x):
        e = x * 2 - 1      # −1 tassé … +1 détendu
        return {'bassin': dict(ty=-0.115 * e - 0.01, sl=1 + 0.035 * e, sp=1 - 0.035 * e), 'brasG': dict(rot=16 * e + 4), 'brasD': dict(rot=-16 * e - 4),
                'antG': dict(rot=-13 * e), 'antD': dict(rot=13 * e)}
    S = [G.rendre(saut(j / 7)) for j in range(8)]
    arme = fusion(saut(0.0), {'brasG': dict(rot=38), 'brasD': dict(rot=-38)})
    coup = fusion(saut(1.0), {'bassin': dict(s=1.07), 'brasG': dict(rot=-44, s=1.15), 'brasD': dict(rot=44, s=1.15)})
    A = attaque(G, arme, coup, c=5)
    finir(G, {'saut': S, 'attaque': A}, coup={'attaque': 5}, alias={'marche': 'saut'})


def singe():
    G = Golem('singe', 'singe.png', [
        ('bassin', None, 'os', [(520, 650), (500, 570)], [(520, 660, 90, 40)]),
        ('torse', 'bassin', 'os', [(500, 600), (470, 380), (310, 400), (680, 360)], [(470, 470, 150, 90)]),
        ('tete', 'torse', 'os', [(440, 385), (430, 150)], [(430, 250, 105, 135)]),
        ('poingG', None, 'pied', [(170, 770), (150, 900)], [(150, 860, 78, 88)]),
        ('brasG', 'torse', 'jambe:poingG', [(290, 435), (190, 600), (170, 770)], [(285, 420, 55, 50)]),
        ('poingD', None, 'pied', [(690, 800), (680, 950)], [(690, 900, 108, 98)]),
        ('brasD', 'torse', 'jambe:poingD', [(705, 400), (800, 600), (690, 800)], [(700, 350, 85, 70)]),
        ('piedG', None, 'pied', [(420, 790), (410, 830)], [(410, 815, 60, 28)]),
        ('jambeG', 'bassin', 'jambe:piedG', [(470, 690), (420, 790)], None),
        ('queue1', 'bassin', 'os', [(830, 800), (950, 640), (955, 480)], None),
        ('queue2', 'queue1', 'os', [(955, 480), (905, 250), (872, 130), (960, 190)], None),
    ], tete=110, h_jeu=80, sigmas={'queue1': 0.02, 'queue2': 0.02})
    queue = lambda u, a=1.0: {'queue1': dict(rot=a * (2.5 + 2.5 * sin(2 * pi * u - 1.0))), 'queue2': dict(rot=a * (4 + 4 * sin(2 * pi * u - 2.2)))}
    # il marche sur ses poings : un poing se lève, puis l'autre ; le petit pied suit le poing d'en face
    M = marche(G, lever=0.085, bob=0.024, balance=0.026, roulis=2.8, tete=0.6, pieds=('poing', 'poing'),
               plus=lambda u: fusion(queue(u), {'piedG': dict(ty=-0.04 * max(0, -sin(2 * pi * u)))}))
    # il se dresse, les deux poings en l'air ; puis il les abat
    arme = {'bassin': dict(ty=-0.03), 'torse': dict(rot=-5, ty=-0.045, s=1.04), 'tete': dict(rot=-7), 'poingG': dict(ty=-0.24, tx=-0.05, rot=22), 'poingD': dict(ty=-0.27, tx=0.05, rot=-22),
            'queue1': dict(rot=3), 'queue2': dict(rot=5)}
    coup = {'bassin': dict(ty=0.02), 'torse': dict(rot=4, ty=0.04, s=1.04), 'tete': dict(rot=5, ty=0.03, s=1.08), 'poingG': dict(ty=0.012, s=1.14), 'poingD': dict(ty=0.012, s=1.14),
            'queue1': dict(rot=7), 'queue2': dict(rot=12)}
    A = attaque(G, arme, coup, c=5, plus=lambda j, w, k: {'bassin': dict(tx=0.006 * k * (1 if j % 2 else -1))})
    # il se balance à une liane (le jeu le fait tourner) : il s'étire, ses pieds et sa chaîne ballottent
    B = boucle(G, lambda u: fusion(queue(u, 1.5), {'torse': dict(sl=1.05, rot=3 * sin(2 * pi * u)), 'tete': dict(rot=-5 * sin(2 * pi * u - 0.5)),
                                                    'poingG': dict(ty=-0.05, tx=0.02 * sin(2 * pi * u)), 'poingD': dict(ty=-0.05, tx=0.02 * sin(2 * pi * u)),
                                                    'piedG': dict(tx=0.05 * sin(2 * pi * u - 0.9), ty=-0.02), 'bassin': dict(tx=0.02 * sin(2 * pi * u - 0.4))}), n=8)
    finir(G, {'marche': M, 'attaque': A, 'balance': B}, coup={'attaque': 5})


LUMIERE_GROSBEC = dict(haut=0.97, bas=0.8, gamma=1.05, teinte=[0.93, 0.95, 1.0])   # (la même dans outils/films/grosbec/grosbec.py)


def grosbec():
    # GROSBEC QUI ATTEND (6 déc.) : sa vidéo d'attente le cadrait de trop près (les pieds hors de l'image, d'où ses sauts de taille).
    # Il attend maintenant animé à partir de son image de départ — celle d'où partent toutes ses vidéos de gestes : il respire,
    # sa tête bouge un peu, ses lanternes et sa cape balancent. Mêmes mesures que ses gestes (outils/films/grosbec/grosbec.py) :
    # 360 points du sommet du casque aux pieds, posé au milieu de ses pieds.
    G = Golem('grosbec', os.path.join('..', 'grosbec', 'vue-face.png'), [
        ('bassin', None, 'os', [(450, 640), (450, 580)], [(450, 620, 150, 45)]),
        ('torse', 'bassin', 'os', [(450, 580), (450, 300)], [(450, 430, 180, 110), (250, 330, 60, 50), (650, 330, 60, 50)]),
        ('tete', 'torse', 'os', [(450, 275), (450, 60)], [(450, 150, 108, 118)]),
        ('lantG', 'torse', 'os', [(235, 250), (225, 95)], [(225, 175, 58, 84)]),
        ('lantD', 'torse', 'os', [(660, 250), (665, 95)], [(662, 175, 58, 84)]),
        ('capeG', 'torse', 'os', [(255, 520), (220, 700), (160, 880), (115, 990)], None),
        ('capeD', 'torse', 'os', [(645, 520), (690, 700), (750, 880), (790, 1000)], None),
        ('capeM', 'bassin', 'os', [(410, 800), (400, 1000)], [(420, 900, 55, 105)]),
        ('brasG', 'torse', 'os', [(235, 380), (170, 500), (140, 720)], None),
        ('brasD', 'torse', 'os', [(665, 380), (730, 500), (760, 720)], None),
        ('piedG', None, 'pied', [(240, 1100), (220, 1165)], [(225, 1140, 92, 44)]),
        ('jambeG', 'bassin', 'jambe:piedG', [(350, 790), (280, 890), (240, 1100)], None),
        ('piedD', None, 'pied', [(655, 1100), (680, 1165)], [(675, 1140, 92, 44)]),
        ('jambeD', 'bassin', 'jambe:piedD', [(550, 790), (620, 890), (655, 1100)], None),
    ], tete=28, sol=1181, centre=457.5, h_jeu=150, sigmas={'capeG': 0.022, 'capeD': 0.022})
    def repos(u):
        b = sin(2 * pi * u)
        return {'bassin': dict(tx=0.004 * sin(2 * pi * u - 0.3), ty=0.003 * (1 - cos(2 * pi * u))),
                'torse': dict(s=1 + 0.011 * b, ty=-0.004 * b), 'tete': dict(rot=1.5 * sin(2 * pi * u - 0.8) + 0.8 * sin(4 * pi * u), ty=-0.003 * b),
                'lantG': dict(rot=2.0 * sin(2 * pi * u - 1.2)), 'lantD': dict(rot=2.0 * sin(2 * pi * u - 1.5)),
                'brasG': dict(rot=1.4 * b + 0.5), 'brasD': dict(rot=-1.4 * b - 0.5),
                'capeG': dict(rot=2.4 * sin(2 * pi * u - 1.6)), 'capeD': dict(rot=2.4 * sin(2 * pi * u - 2.1)), 'capeM': dict(rot=3 * sin(2 * pi * u - 1.0))}
    # (6 déc. au matin, Romain : « on sent qu'il est de mauvaise qualité ») : 360 points de haut (autant que le jeu en affiche sur un
    # téléphone), la lumière de Grosbec (un peu plus claire que celle des golems : il est entre ses lanternes) — les mêmes que ses gestes
    finir(G, {'attente': boucle(G, repos, n=20)}, lumiere=LUMIERE_GROSBEC, net_=2.4)


TOUS = dict(grosbec=grosbec, colosse=colosse, souffleur=souffleur, porteur=porteur, glouton=glouton, frileux=frileux, sauteur=sauteur, singe=singe)
if __name__ == '__main__':
    for t in (sys.argv[1:] or list(TOUS)):
        t0 = time.time(); TOUS[t](); print('   ', round(time.time() - t0), 's')
