# La salle du Pisteur mesurée À LA MAIN (peinture redressée nuit2-droite.png, 4384 x 1872).
# Les DÉCOUPES (ce qui cache le Pisteur) sont celles que Romain a faites dans Photoshop (28 novembre, 17 h 57) :
# origine/salle-pisteur/detourages/<objet>.png (voir detourages.py), branchées objet par objet dans DETOURAGES plus bas.
# Ici : la place au sol de chaque objet (la même forme sert aux obstacles, aux ombres et à la profondeur des découpes).
#
# Les contours d'OBJETS (relevés à la main sur un gros plan quadrillé, zoom.py, en pixels DU GROS PLAN :
# (origine x, origine y, échelle, points)) ne servent plus qu'à donner la hauteur de chaque objet et à l'aperçu.
# Chaque forme au sol est mesurée sur l'image (pied avant, largeur) ou donnée en pas quand elle touche un mur.
#   rond_img   = (u du centre, v du pied avant, demi-largeur en px)            -> un cylindre
#   boite_img  = (u gauche, u droite, v du pied avant, profondeur en pas)       -> une boîte
#   boites_img = plusieurs boîtes ; boite = (x0, x1, y0, y1) en pas du jeu (contre un mur, ou mesurée à la main)
#   h          = la hauteur en pas (sinon : calculée du haut du contour au pied)
#   muret      = on le saute

def _z(o, pts):
    x0, y0, s = o
    return [(round(x0 + x / s, 1), round(y0 + y / s, 1)) for x, y in pts]

zA = (1220, 760, 1.0); zB = (1740, 1020, 1.5); zC = (2250, 720, 1.0); zD = (2180, 1240, 1.0)
zE = (2700, 330, 0.8); zF = (1100, 330, 0.8); zG = (2600, 1320, 0.9); zH = (3100, 400, 0.75); z1 = (900, 1330, 1.0)
z3 = (200, 480, 0.8); IMG = (0, 0, 1.0)

OBJETS = {
 # ---------- les quatre piliers (le cristal compris : il cache aussi) ----------
 'pilier_av_g': dict(rond_img=(1370, 1412, 86), contour=_z(zA, [
    (82, 62), (116, 36), (124, -14), (152, -14), (164, 40), (178, 58), (196, 56), (188, 112), (192, 132), (210, 150), (205, 190),
    (198, 198), (198, 495), (205, 500), (208, 530), (222, 545), (232, 560), (235, 640), (200, 652), (100, 652), (62, 640),
    (62, 560), (75, 540), (85, 530), (88, 500), (95, 495), (95, 198), (85, 190), (80, 150), (100, 132), (95, 112)])),
 'pilier_av_d': dict(rond_img=(2937, 1430, 62), contour=[
    (2889, 924), (2890, 880), (2886, 853), (2905, 862), (2915, 830), (2935, 800), (2946, 781), (2958, 805), (2965, 840),
    (2985, 815), (2996, 828), (2998, 870), (3003, 924), (3006, 905), (3006, 960), (2996, 968), (2996, 996), (2992, 1000),
    (2992, 1250), (2996, 1252), (2998, 1304), (2999, 1430), (2874, 1430), (2874, 1304), (2878, 1252), (2889, 1250),
    (2889, 1000), (2885, 996), (2885, 968), (2880, 960), (2880, 905)]),
 'pilier_fd_g': dict(rond_img=(1468, 800, 47), contour=[
    (1427, 438), (1440, 400), (1448, 384), (1460, 372), (1471, 360), (1484, 370), (1498, 374), (1510, 400), (1515, 430),
    (1518, 445), (1518, 490), (1509, 500), (1509, 745), (1516, 755), (1516, 800), (1421, 800), (1421, 755), (1424, 745),
    (1424, 500), (1416, 490), (1416, 445)]),
 'pilier_fd_d': dict(rond_img=(2877, 798, 68), contour=[
    (2830, 432), (2838, 400), (2848, 373), (2860, 360), (2871, 350), (2884, 358), (2894, 364), (2906, 375), (2916, 386),
    (2926, 410), (2930, 427), (2942, 440), (2942, 478), (2933, 486), (2933, 727), (2945, 735), (2946, 798), (2808, 798),
    (2809, 735), (2823, 727), (2823, 486), (2814, 478), (2814, 440)]),
 # ---------- les pans de mur cassés (les gravats couchés devant ne cachent rien) ----------
 # (le tas de pierres derrière le pan de gauche, « gravats_c » : ENLEVÉ le 5 décembre au soir — Romain : « celui qui est en haut, il
 #  faudrait l'enlever » ; il n'est plus sur la peinture — retirer_tas.py — et son trou dans le plan vert est rebouché : SOL_REBOUCHE)
 'pan_g': dict(boites_img=[(1607, 1690, 957, 0.6), (1690, 2003, 930, 0.6)], contour=[
    (1607, 690), (1626, 679), (1657, 683), (1670, 697), (1697, 690), (1757, 693), (1797, 703), (1837, 723), (1857, 743),
    (1877, 717), (1930, 703), (1970, 701), (2010, 717), (2037, 750), (2053, 783), (2050, 823), (2021, 850), (2003, 870),
    (2003, 930), (1690, 930), (1683, 957), (1607, 957)]),
 'pan_d': dict(boites_img=[(2422, 2740, 1194, 0.6), (2740, 2805, 1240, 1.3)], contour=_z(zC, [
    (172, 470), (165, 420), (180, 395), (190, 380), (215, 345), (230, 340), (255, 300), (275, 295), (300, 310), (330, 305),
    (355, 295), (370, 262), (385, 255), (455, 245), (495, 240), (500, 225), (545, 215), (553, 230), (555, 520), (495, 522),
    (490, 478)])),
 # ---------- les deux petits murets sous le mannequin (on les saute) ----------
 'muret_g': dict(boite=(11.88, 12.43, 13.15, 16.32), h=0.86, muret=True, contour=_z(zB, [
    (148, 60), (234, 60), (236, 200), (210, 330), (190, 430), (186, 498), (102, 498), (100, 368), (118, 300), (135, 170)])),
 'muret_d': dict(boite_img=(2232, 2498, 1398, 0.54), h=0.95, muret=True, contour=_z(zD, [
    (52, 22), (318, 22), (320, 60), (318, 158), (55, 158), (50, 60)])),
 # ---------- les trois tonneaux, un par un ----------
 'tonneau_1': dict(boite_img=(2335, 2455, 942, 1.2), contour=_z(zC, [
    (95, 60), (120, 48), (165, 48), (190, 62), (195, 140), (190, 175), (200, 205), (205, 222), (85, 222), (90, 205), (95, 175), (85, 140)])),
 'tonneau_2': dict(boite_img=(2446, 2562, 942, 1.2), contour=_z(zC, [
    (205, 60), (230, 48), (280, 48), (302, 62), (305, 140), (300, 175), (310, 205), (312, 222), (196, 222), (200, 205), (205, 175), (198, 140)])),
 'tonneau_3': dict(boite_img=(2556, 2675, 942, 1.2), contour=_z(zC, [
    (318, 60), (340, 48), (390, 48), (412, 62), (415, 140), (410, 175), (420, 205), (425, 222), (306, 222), (312, 205), (316, 175), (310, 140)])),
 # ---------- caisses, chariot, gravats ----------
 'chariot': dict(boite_img=(2985, 3072, 1063, 0.8), contour=[
    (2996, 885), (3010, 880), (3045, 878), (3058, 890), (3058, 960), (3050, 975), (3062, 995), (3072, 1020), (3072, 1045),
    (3060, 1062), (3030, 1065), (2985, 1062), (2985, 885)]),
 'caisse_fd': dict(boite_img=(1253, 1406, 876, 1.1), contour=_z(IMG, [
    (1253, 690), (1400, 690), (1406, 705), (1406, 875), (1255, 878), (1250, 865)])),
 'caisse_av_g': dict(boite_img=(1558, 1720, 1515, 1.2), contour=_z(zA, [
    (338, 528), (350, 520), (495, 518), (500, 525), (500, 755), (338, 755)])),
 'caisse_av_d': dict(boite_img=(2605, 2768, 1511, 1.2), contour=_z(zD, [
    (425, 25), (560, 22), (585, 35), (588, 270), (430, 272), (420, 260)])),
 'caisse_coin_d': dict(boite_img=(3374, 3480, 1703, 0.9), contour=_z(zG, [
    (697, 185), (715, 175), (770, 178), (790, 195), (792, 340), (700, 345), (695, 330)])),
 'gravats': dict(boite_img=(1152, 1310, 1130, 1.0), contour=_z(zF, [
    (45, 560), (70, 540), (100, 528), (125, 535), (150, 545), (165, 570), (168, 600), (160, 630), (130, 640), (90, 640), (60, 632), (42, 600)])),
 'gravats_d': dict(boite_img=(3409, 3540, 993, 0.9), contour=_z(zH, [
    (235, 395), (250, 375), (270, 368), (290, 372), (305, 380), (320, 385), (328, 400), (330, 420), (325, 440), (295, 445), (250, 440), (232, 425)])),
 # le vase : seulement le pot (les fleurs ne cachent rien)
 'vase_d': dict(rond_img=(3575, 1040, 20), contour=_z(zH, [
    (332, 432), (372, 435), (365, 455), (368, 470), (360, 480), (340, 480), (335, 470), (338, 455)])),
 # ---------- les deux fontaines à cristal des côtés (on peut passer derrière) ----------
 # (fontaines : le pied seul, comme sur le plan vert de Romain ; le plateau rond autour se marche)
 'fontaine_g': dict(rond_img=(786, 1200, 52), contour=[
    (742, 1088), (752, 1050), (770, 1012), (782, 1035), (795, 1060), (806, 1085), (805, 1100), (795, 1120), (795, 1150),
    (840, 1160), (860, 1180), (855, 1215), (810, 1228), (745, 1226), (705, 1210), (702, 1185), (720, 1162), (752, 1150),
    (752, 1125), (737, 1110), (735, 1095)]),
 'fontaine_d': dict(rond_img=(3519, 1183, 52), contour=[
    (3500, 1065), (3515, 1030), (3530, 1000), (3542, 1025), (3555, 1055), (3570, 1072), (3560, 1092), (3545, 1105),
    (3545, 1135), (3585, 1145), (3602, 1175), (3590, 1205), (3530, 1215), (3470, 1212), (3442, 1185), (3450, 1155),
    (3490, 1138), (3500, 1110), (3485, 1095), (3480, 1075)]),
}

# le mur du bas en pas du jeu (mesuré : dos 19,4, devant 19,96 ; le sol de la salle s'arrête à 20,0 dans les passages)
MUR_Y = (19.4, 19.96)
# les morceaux qui bloquent (x0, x1) en pas ; l'escalier (13,53 à 17,45) et les deux passages restent ouverts
MUR_X = [(4.41, 7.24), (7.15, 8.74), (8.70, 10.18), (11.52, 13.53), (17.45, 19.41), (21.08, 22.5), (22.43, 23.92), (23.97, 26.52)]
# les deux coins des baignoires : le bord du sol (le dessus de la marche qui descend vers nous) est à 20,75 pas (mesuré sur l'image)
COIN_Y = 20.75

# ---------- les flammes : par-dessus le Pisteur, en transparence (on voit sa tête à travers le feu) ----------
FLAMMES = {
 'flamme_g': [(960, 1440), (950, 1410), (958, 1380), (975, 1350), (990, 1322), (1000, 1345), (1015, 1360), (1030, 1395), (1028, 1425), (1022, 1440)],
 'flamme_d': [(3302, 1437), (3295, 1405), (3305, 1375), (3320, 1345), (3335, 1320), (3345, 1345), (3362, 1365), (3372, 1400), (3368, 1425), (3360, 1437)],
 'flamme_c_g': [(1848, 1515), (1846, 1495), (1855, 1475), (1865, 1462), (1874, 1478), (1884, 1495), (1882, 1515)],
 'flamme_c_d': [(2453, 1515), (2451, 1495), (2460, 1475), (2470, 1462), (2479, 1478), (2489, 1495), (2487, 1515)],
}

# ---------- ce qui touche les murs : sa place au sol (pas du jeu) ; les comptoirs et les cages allongés vers nous le 28 novembre au soir,
#            jusqu'au pied de la découpe de Romain (on marchait dedans) ----------
CONTRE_MUR = {
 'coin_fd_g': (-1.8, 0.9, 0.2, 3.8), 'fontaine_fd_g': (0.86, 2.95, 0.2, 3.0), 'comptoir_g': (3.4, 7.7, 0.2, 2.85),
 'colonne_fd_g': (7.7, 8.85, 0.2, 1.0), 'comptoir_c': (13.27, 17.94, 0.2, 1.82), 'comptoir_d': (25.1, 27.52, 0.2, 2.8), 'fontaine_fd_d': (27.7, 29.99, 0.2, 2.7),
 'coin_fd_d': (30.9, 33.6, 0.2, 3.2), 'tonneaux_fd_d': (29.3, 33.6, 3.2, 4.36),
 'bric_caisse_h': (-1.8, 1.84, 3.8, 4.9), 'bric_roue': (-1.8, 0.6, 4.9, 6.3), 'bric_tonneaux': (-1.8, 2.45, 6.3, 7.78),
 'jardiniere_g': (-1.8, -0.38, 7.5, 8.34), 'bric_caisses': (-1.8, 2.0, 8.34, 9.86), 'pilastre_g': (-1.8, -0.35, 11.4, 12.6),
 'cage_g': (-1.8, 1.1, 14.9, 16.75), 'baignoire_g': (-1.8, 1.05, 17.0, 20.0),
 'jardinieres_d': (29.2, 33.6, 6.5, 7.75), 'pilastre_d': (32.26, 33.6, 11.4, 12.6), 'cage_d': (30.28, 33.6, 14.5, 16.3),
 'baignoire_d': (29.9, 33.6, 17.0, 20.0),
}

# ---------- les découpes de Romain (Photoshop) : chaque calque -> les formes au sol qui donnent sa profondeur ----------
# Un pixel découpé prend la profondeur où le rayon de la caméra touche la forme de son objet (la plus proche s'il y en a
# plusieurs) ; s'il la manque (une pointe de cristal, un bord), il prend celle du pixel touché juste en dessous de lui.
# 'mur' = le devant du mur du bas (y = 19,96) ; 'coin_g' / 'coin_d' = le bord du sol des deux coins (y = COIN_Y).
DETOURAGES = {
 'pilier_av_g': ['pilier_av_g'], 'pilier_av_d': ['pilier_av_d'], 'pilier_fd_d': ['pilier_fd_d'],
 'pilier_fd_g_caisse': ['pilier_fd_g', 'caisse_fd'],
 'pan_g': ['pan_g'], 'pan_d': ['pan_d'],
 'muret_g': ['muret_g'], 'muret_d': ['muret_d'],
 'tonneaux': ['tonneau_1', 'tonneau_2', 'tonneau_3'], 'chariot': ['chariot'],
 'caisse_av_g': ['caisse_av_g'], 'caisse_av_d': ['caisse_av_d'],
 'gravats': ['gravats'], 'gravats_d_vase': ['gravats_d', 'vase_d'],
 'fontaine_g': ['fontaine_g'], 'fontaine_d': ['fontaine_d'],
 'comptoir_g': ['comptoir_g', 'colonne_fd_g'], 'comptoir_d': ['comptoir_d'], 'tonneaux_fd_d': ['tonneaux_fd_d'],
 'bric_a_brac': ['bric_caisse_h', 'bric_roue', 'bric_tonneaux', 'bric_caisses'], 'cage_d': ['cage_d'], 'cage_g': ['cage_g'],
 'mur_bas_gauche': ['mur', 'coin_g', 'baignoire_g'],
 'mur_bas_droite': ['mur', 'coin_d', 'baignoire_d', 'caisse_coin_d'],
}
# les fleurs des jardinières : Romain a découpé leur haut ; la jardinière va de là jusqu'au mur (elle cache tout entière)
JARDINIERES = {'fleurs_jardiniere_g': 'mur_bas_gauche', 'fleurs_jardiniere_d': 'mur_bas_droite'}

# ---------- 5 décembre au soir (Romain, à la voix) ----------
# « Il y a des tas de débris qui sont un peu en trop. Celui qui est en haut, il faudrait l'enlever. » → la peinture sans ce tas
# (retirer_tas.py), et son trou dans le plan vert redevient du sol.
# « Les massifs de fleurs, il faudrait pouvoir marcher dessus… tout le monde. » → les deux jardinières du bas ne sont plus ni un
# obstacle ni un saut : on marche dedans, le Pisteur comme les golems. Elles gardent leur profondeur : les fleurs cachent les pieds.
PEINTURE = 'nuit2-droite-sans-tas.png'
SOL_REBOUCHE = ['gravats_pan_g']
MARCHABLES = ['fleurs_jardiniere_g', 'fleurs_jardiniere_d']

# ---------- le saut (Romain, 28 novembre, 18 h 06) : « il peut sauter absolument tous les objets, sauf les 4 pylônes et les 2 grands murs » ----------
NON_SAUTABLES = {'pilier_av_g', 'pilier_av_d', 'pilier_fd_g', 'pilier_fd_d', 'pan_g', 'pan_d'}
# (contre les murs, ce qui fait partie du mur ne se saute pas non plus : les coins du fond, les pilastres, la colonne du fond)
MURS_CONTRE = {'coin_fd_g', 'coin_fd_d', 'pilastre_g', 'pilastre_d', 'colonne_fd_g'}
# la hauteur de ce qui touche les murs (en pas, à l'œil sur la peinture) : pour sauter assez haut et pour la profondeur des découpes
HAUT_CONTRE_MUR = {'comptoir_g': 1.1, 'comptoir_c': 1.1, 'comptoir_d': 1.1, 'fontaine_fd_g': 1.8, 'fontaine_fd_d': 1.8,
                   'tonneaux_fd_d': 1.2, 'bric_caisse_h': 1.6, 'bric_roue': 1.6, 'bric_tonneaux': 1.3, 'bric_caisses': 1.2,
                   'jardiniere_g': 0.8, 'jardinieres_d': 0.8, 'cage_g': 2.0, 'cage_d': 2.0, 'baignoire_g': 1.2, 'baignoire_d': 1.2}

# ---------- la salle : le sol (en pas du jeu) ----------
SALLE = dict(x0=-1.8, x1=33.6, y0=0.2, y1=20.0,
             coins=dict(y1=20.65, g=4.41, d=26.52),          # les deux coins des baignoires vont plus loin vers nous
             escalier=dict(x0=13.53, x1=17.45, haut=18.93, bas=19.94, marches=5, fond=-1.0, y_max=20.3))

# ---------- les animations ----------
EAUX = [(1115, 548, 85, 40), (3220, 535, 70, 36), (784, 1178, 70, 36), (3527, 1172, 58, 26)]      # (u, v, demi-largeur, demi-hauteur)
CRISTAUX = [(1360, 815, 75, 0x4ab4ff), (1471, 400, 60, 0x2fd8e6), (2944, 850, 72, 0x9a7cff), (2875, 390, 62, 0xa45cff),
            (772, 1050, 40, 0x7fe6ff), (3528, 1035, 40, 0x7fe6ff)]                                     # (u, v, rayon, couleur)
