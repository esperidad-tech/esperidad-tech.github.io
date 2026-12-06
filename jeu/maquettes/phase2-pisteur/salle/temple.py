# Le temple de la phase 2 du Pisteur (enquête 10) : la salle PROVISOIRE, construite par Claude (6 décembre).
# Romain, 6 décembre, 14 h 17 : « une salle vraiment différente, avec au milieu Elyra et Raban ; sur un des côtés, la console ;
# en haut de la salle, Grosbec de dos ; c'est plus un temple un peu blanc, très luxueux. » Elle sera remplacée par sa peinture
# Higgsfield quand il aura des crédits : même caméra que la salle de la phase 1 (même cadre, même perspective).
#
# Ce fichier décrit la salle UNE fois : le modèle 3D (modele.py, Blender) et les fichiers du jeu (generer.py) en partent.
# Coordonnées de la salle (comme la salle du Pisteur de la phase 1) : x vers la droite, y vers nous, z vers le haut, en pas.
# Dans Blender : (x, -y, z). Le jeu du combat : X = x + 2.

# ---------- la caméra : exactement celle de la salle de la phase 1 (essai-3d/site/pisteur/salle.json) ----------
W, H = 4384, 1872
F, CX, CY = 4452.0, 2215.1, -1785.9
CH, XOFF, DMAX = 31.0, 15.9, 60.3
D0, D1, BIAIS = 30.0, 75.0, 0.15

def D_sol(v):            # la distance (le long de la vue) du sol vu par la ligne v de l'image
    return CH * F / (v - CY)
def pix(x, y, z=0.0):    # un point de la salle -> l'image (pixels)
    D = DMAX - y
    return (x - XOFF) * F / D + CX, CY + (CH - z) * F / D
def jeu(u, v, z=0.0):    # un pixel -> le point du sol (à la hauteur z)
    D = (CH - z) * F / (v - CY)
    return (u - CX) * D / F + XOFF, DMAX - D

# ---------- la salle ----------
SALLE = dict(x0=-1.6, x1=33.4, y0=0.0, y1=22.3)       # (le sol où l'on marche : du mur du fond, y = 0, jusqu'au bas de l'image)
MUR_EP = 1.2                                           # (l'épaisseur des murs)
GROSBEC = dict(x=15.9, y=-0.35, porte=(12.65, 19.15))  # (Grosbec de dos, dans la grande porte du temple ; la porte : de x 12,65 à 19,15)
AURA_R = 4.3                                           # (l'aura de feu autour de lui : on ne peut pas l'approcher)
PORTES = [dict(x=7.62, larg=1.85, haut=5.4), dict(x=24.18, larg=1.85, haut=5.4)]   # (les deux portes des gardes, au fond ; 6 déc., 17 h : là où la peinture Higgsfield les a mises)
CRISTAL = dict(x=15.9, y=12.8, r=1.72)                 # (le cristal de Raban sur son socle, au milieu ; un peu vers nous : plus haut dans la salle, il cachait le dos de Grosbec)
ELYRA = dict(x=18.35, y=12.8, r=0.55)                  # (Elyra, à droite du cristal, tournée vers lui ; elle le soigne)
CONSOLE = dict(x0=-1.39, x1=-0.04, y0=8.3, y1=10.15, h=1.05, ici=(0.95, 9.3), r=1.35)   # (la console, contre le mur de gauche ; « ici » : où l'on se tient pour taper ; 6 déc., 17 h : recalée sur la peinture Higgsfield)
LANTERNES = dict(or_=(0.75, 16.0), rouge=(31.05, 16.0))                                # (les deux lanternes des orbes : dorée à gauche, rouge à droite)
NICHE = dict(x0=13.6, x1=18.2, y0=19.7, ep=0.4, depart=(15.9, 21.3))                     # (l'abri du Pisteur, en bas au milieu, là où il est entré : une balustrade qu'il saute ; les golems n'y entrent pas)

# ---------- les objets : leur place au sol, leur hauteur, s'ils se sautent ----------
# k : la sorte ; forme : ('rond', x, y, r) ou ('boite', x0, x1, y0, y1) ; h : la hauteur ; saute : on le saute (sinon il cache et arrête tout)
OBJETS = []
def obj(nom, k, forme, h, saute, **o):
    OBJETS.append(dict(nom=nom, k=k, forme=forme, h=h, saute=saute, **o))
for i, (x, y) in enumerate([(6.8, 5.0), (6.8, 11.0), (6.8, 17.0), (25.0, 5.0), (25.0, 11.0), (25.0, 17.0)]):
    obj(f'colonne_{i}', 'pilier', ('rond', x, y, 0.62), 9.0, False)
obj('cristal', 'cristal', ('rond', CRISTAL['x'], CRISTAL['y'], CRISTAL['r']), 4.6, False)
obj('elyra', 'elyra', ('rond', ELYRA['x'], ELYRA['y'], ELYRA['r']), 2.0, False)
obj('statue_g', 'statue', ('boite', 1.7, 3.3, 2.9, 4.5), 3.7, False)
obj('statue_d', 'statue', ('boite', 28.5, 30.1, 2.9, 4.5), 3.7, False)
obj('paravent_g', 'pan', ('boite', 9.2, 12.4, 16.6, 17.1), 2.9, False)
obj('paravent_d', 'pan', ('boite', 19.4, 22.6, 16.6, 17.1), 2.9, False)
obj('banc_g', 'banc', ('boite', 2.6, 5.0, 12.6, 13.3), 0.55, True)
obj('banc_d', 'banc', ('boite', 26.8, 29.2, 12.6, 13.3), 0.55, True)
obj('vasque_g', 'vasque', ('rond', 11.2, 6.2, 0.62), 0.95, True)
obj('vasque_d', 'vasque', ('rond', 20.6, 6.2, 0.62), 0.95, True)
obj('vasque_bg', 'vasque', ('rond', 3.4, 20.2, 0.62), 0.95, True)
obj('brasero_g', 'brasero', ('rond', 9.4, 2.4, 0.42), 1.75, False)
obj('brasero_d', 'brasero', ('rond', 22.4, 2.4, 0.42), 1.75, False)
obj('brasero_bg', 'brasero', ('rond', 12.0, 19.3, 0.42), 1.75, False)
obj('brasero_bd', 'brasero', ('rond', 19.8, 19.3, 0.42), 1.75, False)
obj('console', 'console', ('boite', CONSOLE['x0'], CONSOLE['x1'], CONSOLE['y0'], CONSOLE['y1']), CONSOLE['h'], False)
obj('lanterne_or', 'lanterne', ('rond', LANTERNES['or_'][0], LANTERNES['or_'][1], 0.5), 2.85, False)
obj('lanterne_rouge', 'lanterne', ('rond', LANTERNES['rouge'][0], LANTERNES['rouge'][1], 0.5), 2.85, False)
obj('niche_haut', 'balustrade', ('boite', NICHE['x0'], NICHE['x1'], NICHE['y0'], NICHE['y0'] + NICHE['ep']), 0.95, True)
obj('niche_g', 'balustrade', ('boite', NICHE['x0'], NICHE['x0'] + NICHE['ep'], NICHE['y0'], SALLE['y1'] + 0.4), 0.95, True)
obj('niche_d', 'balustrade', ('boite', NICHE['x1'] - NICHE['ep'], NICHE['x1'], NICHE['y0'], SALLE['y1'] + 0.4), 0.95, True)

# ---------- les braseros (flammes) et les lueurs qui respirent (le décor animé) ----------
FLAMMES = [o for o in OBJETS if o['k'] == 'brasero']
