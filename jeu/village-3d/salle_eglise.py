"""L'église du village. Pas riche, mais tout le monde y a mis la main : une voûte peinte en ciel de nuit, et des bancs taillés par chacun, avec son signe sculpté au bout. On sait toujours qui manque.
Dans le clocher vit Anselme, le sonneur, un peu sourd et très doux. Sa passion : les cloches. Il les connaît toutes par leur prénom, et il les écoute avec les pieds."""
from vie import *
import clocher as CL
import objets3 as O3
import interieurs as N, crypte as K
from chats import tete_dessin
from salle_ferme import grelot
NUIE, ORE, CREE, BOR, VERTE, ROSEE, BLEUE = '#2b3560', '#e0b250', '#f1e6cf', '#8f3340', '#4f7f68', '#d58a8a', '#4f7fa5'
def SIGNES():
    """un signe par habitant : le banc de chacun se reconnaît de loin"""
    croissant = D.tr(D.lune(.09, CREE), 0, 0); cle = D.rond(0, .055, .035, ORE, 12)+D.rond(0, .055, .017, BOR, 10)+D.trait([(0, .02), (0, -.09)], .016, ORE, 1)+D.trait([(0, -.085), (.04, -.085)], .014, ORE, 1)+D.trait([(0, -.055), (.03, -.055)], .014, ORE, 1); note = D.rond(-.03, -.055, .03, CREE, 10)+D.trait([(-.004, -.05), (-.004, .08), (.05, .055)], .014, CREE, 1); empreinte = D.rond(0, -.03, .038, CREE, 12)+sum((D.rond(x, z, .016, CREE, 8) for x, z in ((-.05, .02), (-.02, .05), (.02, .05), (.05, .02))), []); lettre = [([(-.08, -.05), (.08, -.05), (.08, .05), (-.08, .05)], CREE)]+D.trait([(-.08, .05), (0, -.01), (.08, .05)], .008, BOR, 1); livre = [([(-.085, -.05), (0, -.035), (0, .06), (-.085, .045)], CREE), ([(.085, -.05), (0, -.035), (0, .06), (.085, .045)], '#e0cfa8')]
    maison = [([(-.06, -.07), (.06, -.07), (.06, .02), (-.06, .02)], CREE), ([(-.08, .02), (.08, .02), (0, .09)], ORE)]; aiguille = D.trait([(-.06, -.06), (.06, .06)], .01, CREE, 1)+D.trait([(.06, .06), (.03, .08), (-.02, .04), (.0, -.02), (-.05, -.02)], .006, ROSEE, 4); potion = [([(-.02, .08), (.02, .08), (.02, .02), (.06, -.06), (-.06, -.06), (-.02, .02)], '#8fd0c0')]+D.rond(0, -.03, .014, CREE, 8); roue_ = D.rond(0, 0, .075, ORE, 16)+D.rond(0, 0, .055, BOR, 14)+sum((D.trait([(0, 0), (math.cos(a)*.065, math.sin(a)*.065)], .012, ORE, 1) for a in [i/6*tau for i in range(6)]), [])
    return [('Gaspard', D.tr(D.epi(.18, ORE), 0, -.09), BOR), ('Odette', D.tr(tete_dessin('caramel', .5), 0, 0) if False else D.etoile(.07, CREE, 8, .5), '#6a5a86'), ('Margot', D.tr(D.chaudron(.15) if False else D.chope(.14, ORE), 0, -.07), VERTE), ('Iris', D.tr(D.lavande(.2, '#a58fd0', 'sauge'), 0, -.1), CREE), ('Victor', lettre, BLEUE), ('Mélusine', aiguille, '#5a4a70'), ('Prune', livre, '#b5603f'), ('Bastien', roue_, BOR), ('Silas', cle, BOR), ('Basile', D.tr(D.brin(.18, '#8fc070'), 0, -.09), '#4a5f40'), ('le Pisteur', empreinte, '#4f5f3f'), ('l Alchimiste', potion, '#4a3f6a'), ('le Barde', note, '#a5523a'), ('le Sage', croissant, NUIE), ('la mairie', maison, '#3f5f6a'), ('tout le monde', D.coeur(.07, ROSEE), CREE)]
def banc_eglise(I, k=0, l=2.95, cote=1):
    """un banc d'église : l'assise usée, le dossier ajouré, et au bout, le signe peint de sa famille"""
    nom, dess, c = SG[k % 16]; b = ('#8a5f3a', '#7a4f30', '#9a6d42', '#6f4a2e')[k % 4]; h = .92+.05*(k % 3); I.bloc((0, -.04, .45), (l, .4, .05), B, .018, ton=nu(I, b)); I.poutre((-l/2+.03, .15, .74), (l/2-.03, .15, .74), .035, .2 if k % 2 else .13, B, .014, ton=nu(I, b)); None if k % 2 else I.poutre((-l/2+.03, .15, .58), (l/2-.03, .15, .58), .03, .06, B, .012, ton=nu(I, b)); I.poutre((-l/2+.03, .17, h-.03), (l/2-.03, .17, h-.03), .07, .06, B, .02, ton=nu(I, b)); I.bloc((0, .27, .68), (l-.06, .16, .025), B, .008, (.15, 0, 0), ton=nu(I, b))
    for s in (-1, 1):
        x = s*l/2; q = [(-.27, 0), (.24, 0), (.24, h-.1), (.2, h+.02), (.12, h+.05), (.04, h-.02), (.02, .68), (-.06, .6), (-.26, .56), (-.29, .48)]; n = len(q); I.ajoute([(x-.03, y, z) for y, z in q]+[(x+.03, y, z) for y, z in q], [list(range(n)) if False else list(range(n))[::-1], [n+i for i in range(n)]]+[[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)], B, nu(I, c if s == cote else b))
    s = cote; M = T((s*(l/2+.031), -.02, .3)) @ R(s*math.pi/2, 4, 'Z'); V_.pose_dessin(I, D.rond(0, 0, .15, mel(b, 'noir', .3), 20)+D.trait([(math.cos(a)*.15, math.sin(a)*.15) for a in [i/24*tau for i in range(25)]], .012, '#a98a62', 1)+[(p_, '#4b3524' if i_ % 2 else '#b08f64') if len(dess) > 1 and c_ in (BOR,) else (p_, '#b08f64') for i_, (p_, c_) in enumerate(D.tr(dess, 0, 0, 0, 1.25))], -.004, M)          # taillé dans le bois, jamais peint
    if k % 3 == 0: pose(I, O.coussin, u(I, l*.3), -.04, .48, .42, .34, .08, (BOR, VERTE, BLEUE)[(k//3) % 3])
    if k % 4 == 1: pose(I, O.livre_couche, u(I, l*.3), .27, .695)
SG = None
def tuyaux(I, l=2.1, h=3.7):
    """L'ORGUE : des tuyaux de bois peint, du plus gros au plus fin, et ses volets"""
    I.bloc((0, -.4, .55), (l, .72, 1.1), B, .03, ton=nu(I, BOR)); I.bloc((0, -.62, .86), (l*.72, .42, .06), B, .015, ton=nu(I, '#6a4630')); n = 26; [I.bloc((-l*.33+l*.66*(i+.5)/n, -.72, .9), (l*.66/n-.003, .18, .02), EM, .002, ton=C[CREE]) for i in range(n)]; [I.bloc((-l*.33+l*.66*(i+1)/n, -.685, .915), (l*.66/n*.5, .11, .02), EM, .002, ton=C['noir']) for i in range(n-1) if i % 7 not in (2, 6)]; I.bloc((0, -.62, .1), (l*.7, .3, .05), B, .012, ton=nu(I, 'chene')); I.nappe(lambda a, b: ((a-.5)*.6, -.58+.09*b, .99+.34*b), 6, 4, PA, C['parchemin']); m = 15
    for i in range(m): x = -l*.46+l*.92*(i+.5)/m; q = abs(i-(m-1)/2)/((m-1)/2); H_ = 1.35+(h-1.9)*(1-.62*q**1.2)*(.96+.04*(i % 2)); r = .062-.018*(1-q); c = (ORE, CREE, VERTE, ORE, BLEUE)[i % 5]; I.rond((x, -.42-.04*(i % 2), 1.1), (x, -.42-.04*(i % 2), 1.32), r*.4, r, 14, ME, ton=nu(I, 'laiton')); I.rond((x, -.42-.04*(i % 2), 1.32), (x, -.42-.04*(i % 2), 1.12+H_), r, r, 14, EM, ton=nu(I, c)); I.bloc((x, -.42-.04*(i % 2)-r, 1.36), (r*1.1, .02, .035), MA, .004, ton=C['noir']); I.tour([(r*1.12, 0), (r*1.12, .03)], 14, ME, (x, -.42-.04*(i % 2), 1.08+H_), ton=nu(I, 'laiton'))
    [I.bloc((s*(l/2+.02), -.3, 2.1), (.07, .5, 2.2), B, .02, ton=nu(I, BOR)) for s in (-1, 1)]; I.nappe(lambda a, b: ((a-.5)*(l+.12), -.56, 2.35+.75*math.sin(a*math.pi)+.0*b+.14*b), 24, 3, B, nu(I, BOR)); V_.pose_dessin(I, sum((D.tr(D.etoile(.05, ORE, 5), x*l, .62) for x in (-.4, -.2, 0, .2, .4)), [])+D.trait([(-l*.45, .4), (l*.45, .4)], .015, ORE, 1), -.775)
def autel(I, l=2.3):
    """l'autel : une grosse table de pierre sur deux blocs, une nappe de lin, un pain, un gobelet de bois, des cierges, du blé"""
    [pierre(I, T((s*l*.33, 0, .43)), .42, .66, .86, .06, nu(I, '#a89a84')) for s in (-1, 1)]; pierre(I, T((0, 0, .93)), l, .86, .16, .04, nu(I, '#b3a48b')); I.nappe(lambda a, b: ((a-.5)*l*.62, (b-.5)*1.1, 1.018-(.0 if abs(b-.5) < .39 else (abs(b-.5)-.39)*2.6)+.003*math.sin(a*30)), 22, 24, TI, lambda a, b: nu(I, '#a88f6c') if min(b, 1-b) < .03 else nu(I, '#d8ccb4', .97, 1.02)); [pose(I, K.cierge, x, .12, 1.015, h_, .032) for x, h_ in ((-.98, .3), (-.84, .18), (.86, .24), (1.0, .36))]
    pose(I, O.miche, -.2, -.05, 1.025, .12); I.tour([(.05, 0), (.03, .03), (.028, .07), (.055, .12), (.06, .16), (.05, .16), (.003, .09)], 14, B, (.14, .0, 1.022), ton=nu(I, '#7a5a3d'), irr=.03); pose(I, O.livre_ouvert, .42, -.06, 1.022, .34, .24, 'papier', O.lignes); I.tube([(-.62, 0, 1.03), (-.5, .06, 1.05), (-.32, .14, 1.06)], .02, OS, nu(I, '#c2a35f'), 6, 2)
def bouquet_e(I): O.pot(I, .07, .17, 'creme', 'embleu'); [I.tube([(0, 0, .12), (x, y, z-.02)], .004, MA, nu(I, 'feuillef'), 4) or V_.pose_dessin(I, D.tr(D.fleur(.045, c, ORE), 0, 0), 0, T((x, y-.02, z))) for x, y, z, c in [(u(I, .14), u(I, .08), .3+u(I, .08), (BOR, CREE, ROSEE, BLEUE)[i % 4]) for i in range(11)]]; [O.feuille(I, (u(I, .1), u(I, .06), .22), (u(I, 1), u(I, .6), .7), .1, .04) for _ in range(9)]
def retable(I, l=2.6, h=2.5):
    """la grande croix : deux poutres assemblées à la hache ; et de chaque côté, un saint taillé dans une planche"""
    O.poutre_tordue(I, (0, -.1, .1), (.02, -.1, 2.75), .2, .16, '#5d4430', .8, 8, True); O.poutre_tordue(I, (-.72, -.13, 1.95), (.72, -.13, 1.98), .17, .13, '#5d4430', .8, 6, True); [I.rond((x, -.19, 1.96+z), (x, -.22, 1.96+z), .017, .017, 8, ME, ton=nu(I, '#4a4540')) for x, z in ((-.05, .04), (.06, -.04))]
    I.tube([(-.62, -.21, 1.86), (-.3, -.24, 1.72), (0, -.24, 1.68), (.3, -.24, 1.73), (.62, -.21, 1.88)], .026, OS, nu(I, '#8f8a52'), 7, 3)
    for s in (-1, 1): pose(I, planche_saint, s*1.05, 0, 1.35, 0 if s < 0 else 1)
def chaire(I):
    """la chaire : une caisse de planches sur un gros poteau, et son échelle de meunier"""
    I.tour([(.2, 0), (.17, .12), (.14, .9), (.22, 1.05)], 12, B, ton=nu(I, '#5d4430'), irr=.06); I.bloc((0, 0, 1.08), (1.02, 1.02, .07), B, .016, ton=nu(I, '#6a4d35')); z0, h = 1.1, .95
    for a in range(4):
        with I.dans(R(a*math.pi/2, 4, 'Z')):
            [O.poutre_tordue(I, (-.48, -.48, z0), (-.48, -.48, z0+h), .08, .08, '#5d4430', .5, 5, False)]
            if a != 2: [I.bloc((-.36+.18*i, -.48, z0+h*.46), (.172, .035, h*.86), B, .009, (0, u(I, .012), 0), ton=nu(I, '#7a5a3d')) for i in range(5)]; O.poutre_tordue(I, (-.52, -.49, z0+h), (.52, -.49, z0+h), .1, .07, '#6a4d35', .6, 5, False)
    [I.poutre((s*.3, .52, 1.1), (s*.3, 1.25, 0), .06, .09, B, .014, ton=nu(I, '#7a5a3d')) for s in (-1, 1)]; [I.bloc((0, .52+.73*(k+.5)/5, 1.1-1.1*(k+.5)/5), (.6, .2, .035), B, .01, ton=nu(I, '#8f6d49')) for k in range(5)]; I.bloc((0, -.5, z0+h+.06), (.5, .3, .03), B, .01, (.35, 0, 0), ton=nu(I, '#8f6d49')); pose(I, O.livre_ouvert, 0, -.5, z0+h+.09, .36, .24, 'papier', O.lignes)
def fonts(I): I.tour([(.32, 0), (.34, .05), (.2, .12), (.15, .4), (.2, .62), (.42, .78), (.45, .92), (.4, .94), (.36, .86), (.003, .82)], 22, P, ton=nu(I, 'pierre')); I.tour([(.38, .885), (.003, .886)], 20, LI, ton=C['#8fb9c4']); [I.boule((math.cos(a)*.44, math.sin(a)*.44, .84), .035, P, 1, ton=nu(I, 'pierre')) for a in [i/10*tau for i in range(10)]]
def creche(I):
    """la crèche : l'étable de carton, et tous les villageois en santons"""
    O.table_u(I, 1.5, .8, .74, False, 1.3); I.nappe(lambda a, b: ((a-.5)*1.5, (b-.5)*.84, .76+.03*ns(a*5, b*4)+.02), 24, 14, MA, nu(I, '#7f8f5a', .85, 1.1)); I.bloc((.25, .18, 1.0), (.62, .3, .02), B, .004, ton=nu(I, 'chene')) if False else None; [I.poutre((x, y, .78), (x, y, 1.12), .03, .03, B, .006, ton=nu(I, 'brun')) for x in (-.28, .28) for y in (.02, .3)]; [I.bloc((s*.17, .16, 1.17), (.4, .4, .022), B, .006, (0, s*.5, 0), ton=nu(I, '#a5834f')) for s in (-1, 1)]; I.bloc((0, .31, .95), (.56, .015, .34), B, .004, ton=nu(I, 'brun')); V_.pose_dessin(I, D.etoile(.07, ORE, 5), 0, T((0, -.05, 1.32))); I.tube([(0, -.04, 1.24), (0, -.04, 1.3)], .004, ME, C['laiton'], 4)
    I.boule((0, .1, .815), (.06, .035, .02), MA, 1, ton=nu(I, 'jaune')); I.boule((0, .1, .84), (.022, .014, .014), EM, 1, ton=C[CREE])
    for i, (x, y, c) in enumerate([(-.12, .1, BLEUE), (.12, .12, '#8a5a3a')]+[(-.62+.105*j, -.16-.09*(j % 3)+.12*(abs(j-5.5)/5.5), (BOR, VERTE, ORE, '#6a5a86', CREE, ROSEE, BLEUE, '#4a5f40', '#a5523a', '#5a4a70', '#3f5f6a', '#b5603f')[j]) for j in range(12)]): z = .79; q = .85+.3*((i*7) % 5)/5; I.tour([(.03, 0), (.034, .01), (.018, .075*q), (.012, .09*q), (.003, .092*q)], 10, EM, (x, y, z), ton=nu(I, c)); I.boule((x, y, z+.105*q), .0165, EM, 2, ton=C['#eac9a8']); (I.tour([(.026, .0), (.013, .006), (.012, .022), (.003, .024)], 9, EM, (x, y, z+.115*q), ton=nu(I, ('miel', 'noir', BOR)[i % 3])) if i % 2 else I.boule((x, y+.004, z+.112*q), (.0175, .017, .013), EM, 1, ton=nu(I, ('#7a4a34', '#d9d5cc', '#3a302c')[i % 3])))
    [I.tour([(.05, 0), (.03, .07), (.035, .07), (.003, .17)], 9, B, (x, y, .78), ton=nu(I, '#3f5f45')) for x, y in ((-.62, .28), (-.5, .33), (.6, .3), (.48, .34), (.66, .1))]
def banniere(I, k=0, l=.62, h=1.5):
    """les deux bannières de procession : du lin, une bande de laine cousue, un dessin tout simple"""
    I.tube([(-l*.62, -.05, 0), (l*.62, -.05, .0)], .016, B, nu(I, '#6a4d35'), 7); I.tube([(-l*.5, -.05, 0), (0, -.01, .16), (l*.5, -.05, 0)], .006, TI, nu(I, '#b9a47e'), 5); c = ('#cdbb95', '#b9a47e')[k % 2]; I.nappe(lambda a, b: ((a-.5)*l, -.05-.014*math.sin(a*15), -h*b*(1-.12*abs(a-.5)*2*(b > .8))), 22, 26, TI, lambda a, b: nu(I, '#7a4a3a') if min(a, 1-a) < .07 or b > .95 else nu(I, c, .96, 1.03)); V_.pose_dessin(I, D.tr(D.epi(.42, '#7a4a3a'), 0, -h*.68) if k % 2 else D.tr(cloche_d(.13, '#7a4a3a'), 0, -h*.45), -.068)
def bateau_voeu(I, k=0, L=.7):
    """un bateau de vœu : taillé par un pêcheur qui est revenu"""
    [I.tube([(s*.2, 0, 0), (s*.2, 0, -L)], .003, TI, C['lin_'], 3) for s in (-1, 1)]; pose(I, O3.barque, 0, 0, -L-.14, .8, ('#8f6d49', '#7a5a3d', '#9b7b55')[k % 3]); I.rond((0, 0, -L-.05), (0, 0, -L+.42), .013, .009, 7, B, ton=nu(I, '#7a5a3d')); I.nappe(lambda a, b: (-.2+.4*a, .02*math.sin(b*3), -L+.38-.34*b), 6, 6, TI, nu(I, '#cdbb95'))
def voute(S, lx, ly, H, w=10, rise=4.5):
    """la voûte de planches brutes, noircies par les cierges, avec ses nervures de bois"""
    I = S.I; zt = lambda x: H+rise*(1-abs(x)/(w/2))-.4; xc = 1.7; zc = zt(xc); prof = [(-lx/2, H-.35), (-lx/2, zt(lx/2)), (-xc, zc), (xc, zc), (lx/2, zt(lx/2)), (lx/2, H-.35)]
    with I.obj('#voute'):
        for (x0, z0), (x1, z1) in zip(prof, prof[1:]):
            d = math.hypot(x1-x0, z1-z0); m = max(1, round(d/.3)); vert = abs(x1-x0) < .01
            for j in range(m):
                y = -ly/2
                while y < ly/2-.02:
                    l = min(I.r.uniform(1.6, 3.4), ly/2-y); a, b = j/m+.004, (j+1)/m-.004; P_ = [(x0+(x1-x0)*t, yy, z0+(z1-z0)*t) for yy, t in ((y+.004, a), (y+l-.004, a), (y+l-.004, b), (y+.004, b))]; I.ajoute(P_, [[0, 1, 2, 3]], B, nu(I, CREE if vert else mel('#6f5a43', '#59462f', .5+.5*ns(y*.3, x0+j)), .9, 1.1)); y += l
    with I.obj('#charpente'):
        for k in range(6):
            y = -ly/2+.12+(ly-.24)*k/5
            for (x0, z0), (x1, z1) in zip(prof[1:], prof[2:-1]): O.poutre_tordue(I, (x0, y, z0-.05), (x1, y, z1-.05), .2, .17, '#6a4630', .5)
            if 0 < k < 5: O.poutre_tordue(I, (-lx/2, y, H-.02), (lx/2, y, H-.02), .22, .24, '#6a4630', .7); I.tour([(.07, 0), (.09, .06), (.05, .14), (.09, .3), (.05, .42), (.07, .5)], 12, B, (0, y, H+.1), ton=nu(I, ORE)); [O.poutre_tordue(I, (s*lx/2, y, H-1.0), (s*(lx/2-1.0), y, H-.1), .15, .16, '#6a4630', .6) for s in (-1, 1)]; O.poutre_tordue(I, (0, y, H+.55), (0, y, zc-.1), .13, .13, '#6a4630', .5); L_ = []; [L_.extend(D.tr(q_, -lx/2+.9+.42*i, 0)) for i in range(int((lx-1.6)/.42)) for q_ in ((D.fleur(.055, (BOR, CREE, BLEUE)[i % 3], ORE),)[0:1])]; [V_.pose_dessin(I, L_, -.118, T((0, y, H-.03)) @ (R(math.pi, 4, 'Z') if s else Matrix.Identity(4))) for s in (0, 1)]
        for s in (-1, 1): O.poutre_tordue(I, (s*xc, -ly/2, zc-.06), (s*xc, ly/2, zc-.06), .16, .15, '#6a4630', .4)
    return prof
def fermer(S, lx, ly, prof, H):
    """les deux bouts de la nef, au-dessus des murs"""
    I = S.I
    haut = lambda x: next((z0+(z1-z0)*(x-x0)/(x1-x0) for (x0, z0), (x1, z1) in zip(prof[1:], prof[2:-1]) if x0-1e-6 <= x <= x1+1e-6), H)
    with I.obj('#pignons'):
        for s in (-1, 1):
            x = -lx/2
            while x < lx/2-.02:
                w = min(I.r.uniform(.18, .34), lx/2-x); m = x+w/2; h = min(haut(x+.005), haut(x+w-.005))+.12; y_ = s*(ly/2+.03+I.r.uniform(0, .012)); c_ = nu(I, '#6a563f', .8, 1.12); q_ = math.sqrt(max(0, 1.24**2-min(abs(x), abs(x+w), abs(m))**2)) if s > 0 else 0
                [I.bloc((m, y_, (a_+b_)/2), (w-.008, .05, b_-a_), B, .008, ton=c_) for a_, b_ in (((H-.06, 6.38-q_), (6.38+q_, h)) if q_ > .05 else ((H-.06, h),)) if b_-a_ > .05]; x += w
            if s > 0: I.tube([(math.cos(i/40*tau)*1.25, ly/2-.01, 6.38+math.sin(i/40*tau)*1.25) for i in range(40)], 1, P, nu(I, '#a59a88'), sect=[(-.09, -.05), (.09, -.05), (.09, .06), (-.09, .06)], ferme=True, plat=(0, 1, 0))
            I.bloc((0, s*(ly/2-.02), H-.02), (lx, .1, .16), B, .03, ton=nu(I, '#5a4030'))
        I.bloc((0, -ly/2-.42, -.06), (2.25, 1.15, .12), P, .02, ton=nu(I, '#a59a88', .85, .95))          # le seuil entre la tour et la nef
    return
def rose_murale(I, r=.95):
    """la rose de verre du chœur, allumée par le couchant"""
    n = 12; cs = (BLEUE, BOR, ORE, VERTE); em = lambda c, k=.8: tuple(v*k for v in C[c])
    for i in range(n):
        a0, a1 = i/n*tau+.03, (i+1)/n*tau-.03
        for q0, q1, c in ((.26, .58, cs[i % 4]), (.62, .95, cs[(i+2) % 4])): P_ = [(math.cos(a)*q*r, -.02, math.sin(a)*q*r) for a, q in [(a0+(a1-a0)*k/4, q1) for k in range(5)]+[(a0+(a1-a0)*k/4, q0) for k in range(4, -1, -1)]]; I.ajoute(P_, [list(range(10)), list(range(10))[::-1]], 'Luit bleu', em(c, .62))
    I.rond((0, 0, 0), (0, -.02, 0), r*.23, r*.23, 20, 'Luit bleu', ton=em(ORE, .8)); [I.tube([(math.cos(a)*r*q, -.03, math.sin(a)*r*q) for a in [i/36*tau for i in range(36)]], e, P, nu(I, 'pierre'), 8, 0, True) for q, e in ((1.0, .07), (.6, .028), (.245, .028))]; [I.tube([(math.cos(a)*r*.25, -.03, math.sin(a)*r*.25), (math.cos(a)*r, -.03, math.sin(a)*r)], .02, P, nu(I, 'pierre'), 6) for a in [i/n*tau for i in range(n)]]
PL = 'Mur peint' if False else MA
def planche_saint(I, k=0, l=.52, h=1.25):
    """un saint taillé dans une planche épaisse, usé par les mains : on ne sait plus bien lequel"""
    c = ('#7d5c3e', '#8f6d49', '#6a4d35')[k % 3]; f = ('#a08058', '#b08f64', '#8f6d49')[k % 3]; I.bloc((0, -.03, 0), (l, .05, h), B, .02, (0, u(I, .012), 0), ton=nu(I, c)); q = nu(I, f); I.boule((0, -.075, h*.3), (.075, .045, .095), B, 3, .05, ton=q); I.tube([(math.cos(a)*.13, -.058, h*.31+math.sin(a)*.14) for a in [i/18*tau for i in range(18)]], .011, B, q, 6, 0, True); I.tour([(.17, -h*.42), (.15, -h*.2), (.11, h*.08), (.07, h*.2)], 12, B, (0, -.045, 0), ton=q, irr=.04)
    [I.tube([(s*.1, -.08, h*.13), (s*.14, -.13, -.02), (s*.03, -.17, h*.04)], [.036, .032, .024], B, q, 8, 2) for s in (-1, 1)]; [I.boule((s*.028, -.117, h*.315), .008, B, 1, ton=nu(I, '#4b3524')) for s in (-1, 1)]; [I.tube([(x, -.21, -h*.38), (x*.8, -.19, h*.02)], .005, B, nu(I, c), 4) for x in (-.09, -.03, .035, .1)]
    if k % 3 == 0: I.tube([(.2, -.1, -h*.42), (.19, -.1, h*.36), (.13, -.1, h*.42)], .014, B, nu(I, '#5d4430'), 7, 2)
    if k % 3 == 1: I.boule((0, -.21, h*.03), (.06, .05, .045), B, 2, .06, ton=nu(I, '#8f6d49'))
    if k % 3 == 2: [I.tube([(.02*j, -.2, h*.02), (.05*j, -.21, h*.2)], .006, OS, nu(I, '#c2a35f'), 4) for j in (-2, -1, 0, 1, 2)]
def saint_debout(I, k=1):
    """le même genre de saint, sur un bout de colonne, avec des cierges et des fleurs des champs à ses pieds"""
    pierre(I, T((0, 0, .3)), .52, .42, .6, .06, nu(I, '#a89a84')); pose(I, planche_saint, 0, .1, 1.24, k); [pose(I, K.cierge, x, -.13, .6, h, .021) for x, h in ((-.18, .12), (.17, .07), (.06, .04))]; [I.tube([(-.05+.02*i, -.16, .61), (-.1+.03*i, -.19, .65)], .004, OS, nu(I, '#a8a05a'), 4) for i in range(6)]
EXV = ('jambe', 'coeur', 'sabot', 'barque', 'fer', 'planchette', 'bequille', 'epis', 'main', 'mouton')
def ex_voto(I, k=0):
    """un merci accroché au mur : une jambe de cire, un cœur de bois, le sabot d'un enfant guéri, une barque…"""
    q = EXV[k % 10]; ci = nu(I, '#cbb083'); I.tube([(0, 0, .13), (0, -.035, .135)], .006, ME, nu(I, '#4a4540'), 5); fil = lambda z: I.tube([(-.02, -.03, z), (0, -.03, .135), (.02, -.03, z)], .0025, TI, nu(I, '#b9a47e'), 3)
    if q == 'jambe': fil(.09); I.tube([(0, -.04, .1), (.004, -.045, 0), (0, -.04, -.1), (0, -.06, -.125), (0, -.095, -.13)], [.034, .029, .02, .021, .015], CI, ci, 10, 2)
    if q == 'main': fil(.08); I.boule((0, -.04, -.01), (.042, .016, .05), CI, 2, ton=ci); [I.tube([(x, -.04, .02), (x*1.25, -.04, .085-.25*abs(x))], [.01, .007], CI, ci, 7) for x in (-.03, -.01, .012, .032)]; I.tube([(.035, -.04, -.03), (.065, -.04, .005)], [.011, .008], CI, ci, 7)
    if q == 'coeur': fil(.07); [I.boule((s*.032, -.035, .035), (.042, .018, .042), B, 2, ton=nu(I, '#8a5a44')) for s in (-1, 1)]; I.tour([(.004, -.075), (.055, .005), (.07, .03), (.002, .04)], 12, B, (0, -.035, 0), ton=nu(I, '#8a5a44'))
    if q == 'sabot': fil(.06); I.boule((0, -.045, -.0), (.035, .035, .075), B, 2, .04, ton=nu(I, '#a07f55')); I.boule((0, -.068, .035), (.022, .02, .026), MA, 1, ton=nu(I, '#3f2e20'))
    if q == 'barque': fil(.05); pose(I, O3.barque, 0, -.05, -.0, .26)
    if q == 'fer': I.tube([(math.cos(a)*.065, -.02, math.sin(a)*.075+.03) for a in [-.95+i/12*(math.pi+1.9) for i in range(13)]], .011, ME, nu(I, '#6b6661'), 6, 0)
    if q == 'planchette': I.bloc((0, -.014, 0), (.24, .024, .17), B, .008, (0, u(I, .06), 0), ton=nu(I, '#9b7b55')); [I.bloc((u(I, .01), -.028, .045-.03*j), (.17-.03*(j % 2), .003, .006), MA, .001, ton=C['#3f2d1f']) for j in range(4)]
    if q == 'bequille': I.tube([(.03, -.04, -.62), (0, -.035, .1)], .014, B, nu(I, '#8f6d49'), 7); I.tube([(-.08, -.035, .11), (.08, -.035, .1)], .017, B, nu(I, '#7a5a3d'), 7)
    if q == 'epis': [I.tube([(0, -.03, .12), (x*.5, -.04, .0), (x, -.045, -.12)], [.003, .003, .009], OS, nu(I, '#c2a35f'), 5, 1) for x in (-.06, -.035, -.012, .012, .035, .06)]
    if q == 'mouton': fil(.05); pose(I, O3.bete_bois, 0, -.05, -.07, .85, 2, rz=math.pi/2)
def tronc(I):
    """le tronc des pauvres : un bout de poutre creusé, cerclé de fer, une fente"""
    O.poutre_tordue(I, (0, 0, 0), (0, 0, .95), .3, .28, '#5d4430', .5, 6, True); [I.bloc((0, 0, z), (.34, .32, .045), ME, .006, ton=nu(I, '#4f4a45')) for z in (.62, .86)]; I.bloc((0, -.02, .958), (.09, .014, .01), MA, .002, ton=C['#1c1512']); I.boule((0, -.17, .74), (.035, .025, .045), ME, 2, ton=nu(I, '#5f5a54'))
def benitier_pied(I):
    """le bénitier : une pierre creusée posée sur une autre, et un rameau de buis pour asperger"""
    pierre(I, T((0, 0, .32)), .34, .32, .64, .06, nu(I, '#a08f78')); I.tour([(.16, .62), (.27, .74), (.31, .88), (.27, .9), (.22, .83), (.003, .8)], 18, P, ton=nu(I, '#b3a48b'), irr=.05); I.tour([(.235, .85), (.003, .851)], 16, LI, ton=(.1, .13, .12)); I.tube([(.1, -.05, .84), (.24, -.12, 1.0)], .005, B, nu(I, '#5f4a36'), 5); [O.feuille(I, (.2+u(I, .05), -.1+u(I, .04), .97+u(I, .04)), (u(I, 1), u(I, 1), .5), .045, .025, 'feuillef') for _ in range(12)]
def croix_procession(I): I.tube([(0, 0, 0), (.01, .08, 1.95)], .017, B, nu(I, '#6a4d35'), 8); O.poutre_tordue(I, (0, .075, 1.75), (.0, .085, 2.35), .05, .04, '#5d4430', .4, 5, False); O.poutre_tordue(I, (-.19, .08, 2.12), (.19, .08, 2.12), .05, .04, '#5d4430', .4, 5, False)
def rameaux(I): O.panier(I, .19, .24, True, 'racine'); [I.tube([(u(I, .06), u(I, .06), .1), (u(I, .16), u(I, .16), .5+u(I, .1))], .005, B, nu(I, '#6f5f42'), 4) for _ in range(9)]; [O.feuille(I, (u(I, .15), u(I, .15), .32+u(I, .14)), (u(I, 1), u(I, 1), .7), .07, .03, ('feuillef', 'sauge')[i % 2]) for i in range(46)]
def lutrin_bois(I): O.poutre_tordue(I, (0, 0, .05), (0, 0, 1.05), .08, .08, '#5d4430', .6, 5, True); [I.poutre((0, 0, .06), (math.cos(a)*.3, math.sin(a)*.3, .03), .06, .05, B, .012, ton=nu(I, '#6a4d35')) for a in (.5, 2.6, 4.7)]; I.bloc((0, -.03, 1.1), (.52, .36, .035), B, .012, (.5, 0, 0), ton=nu(I, '#7a5a3d')); pose_livre(I)
def planche_cloche(I): I.bloc((0, -.013, 0), (.34, .026, .42), B, .014, ton=nu(I, '#9b7b55')); V_.pose_dessin(I, D.tr(cloche_d(.13, '#4b3524'), 0, 0), -.0265)
def mur_batons(I): O3.batons(I, .8, .55)
def pose_livre(I):
    with I.dans(T((0, -.05, 1.125)) @ R(.5, 4, 'X')): O.livre_ouvert(I, .42, .3, 'papier', O.lignes)
def applique(I, k=0):
    """un bras de bois fiché dans le mur, une à trois chandelles, la suie au-dessus"""
    n = 1+k % 3; I.bloc((0, -.012, .0), (.1, .024, .3), B, .012, ton=nu(I, '#6a4d35')); I.poutre((0, -.02, -.1), (0, -.17, -.005), .035, .035, B, .01, ton=nu(I, '#7a5a3d')); I.bloc((0, -.14, .01), (.1+.1*n, .13, .028), B, .012, (0, u(I, .03), 0), ton=nu(I, '#7a5a3d'))
    for i in range(n): x = (i-(n-1)/2)*.1; pose(I, K.cierge, x, -.14+u(I, .02), .022, I.r.uniform(.05, .17), .02); I.tour([(.035, 0), (.028, .008), (.003, .012)], 9, CI, (x, -.14, .022), ton=nu(I, '#d8c9a0'), irr=.2)
def niche_bois(I, k=0):
    """un petit abri de planches cloué au mur, un saint grand comme la main dedans, des fleurs sèches"""
    b = ('#7a5a3d', '#8f6d49', '#6a4d35')[k % 3]; I.bloc((0, -.01, 0), (.34, .02, .5), B, .01, ton=nu(I, b, .7, .8)); [I.bloc((s_*.165, -.08, -.02), (.026, .15, .46), B, .01, (0, u(I, .02), 0), ton=nu(I, b)) for s_ in (-1, 1)]; I.bloc((0, -.09, -.255), (.42, .19, .03), B, .012, ton=nu(I, b)); [I.bloc((s_*.105, -.09, .285), (.27, .2, .024), B, .01, (0, s_*.62, 0), ton=nu(I, b, .8, .95)) for s_ in (-1, 1)]
    q = nu(I, ('#b08f64', '#a08058', '#c2a273')[k % 3]); I.tour([(.055, 0), (.05, .1), (.035, .19), (.02, .22)], 11, B, (0, -.075, -.24), ton=q, irr=.05); I.boule((0, -.078, .01), (.03, .028, .038), B, 2, .05, ton=q); [I.tube([(s_*.035, -.08, -.05), (s_*.045, -.11, -.1), (0, -.125, -.09)], .011, B, q, 6, 1) for s_ in (-1, 1)]; pose(I, K.cierge, .11, -.12, -.24, .06, .014)
    [I.tube([(-.11+.012*i, -.12, -.24), (-.13+.02*i, -.13, -.13+u(I, .02))], .003, OS, nu(I, '#a8a05a'), 3) or I.boule((-.13+.02*i, -.13, -.125+u(I, .02)), .009, FE, 1, ton=nu(I, ('#b89a55', '#a5806a', '#8f7a9a')[i % 3])) for i in range(4)]
def croix_rameaux(I, k=0): c = ('#7a5a3d', '#5d4430', '#8f7a5a')[k % 3]; I.tube([(0, -.03, -.24), (.012, -.035, 0), (-.006, -.03, .22)], .017, B, nu(I, c), 7, 2); I.tube([(-.13, -.045, .06), (0, -.05, .075), (.14, -.045, .07)], .015, B, nu(I, c), 7, 2); [I.tube([(-.03, -.06, .045+.012*j), (.03, -.065, .1-.012*j)], .004, TI, nu(I, 'lin_'), 4) for j in range(4)]; [O.feuille(I, (u(I, .1), -.06, .07+u(I, .05)), (u(I, 1), -.3, u(I, 1)), .05, .02, 'feuillef') for _ in range(7)] if k % 2 else None
def couronne_epis(I): [I.tube([(math.cos(a)*.13, -.03+u(I, .01), math.sin(a)*.13), (math.cos(a+.35)*.145, -.035+u(I, .012), math.sin(a+.35)*.145), (math.cos(a+.6)*(.16+u(I, .012)), -.04, math.sin(a+.6)*(.16+u(I, .012)))], [.004, .004, .011], OS, nu(I, '#bf9f5c'), 4, 1) for a in [i/34*tau for i in range(34)]]; I.tube([(-.05, -.05, -.14), (0, -.06, -.13), (.05, -.05, -.24)], .006, TI, nu(I, '#b9a47e'), 4, 2)
def chapelets(I, k=0):
    I.bloc((0, -.012, 0), (.42, .024, .06), B, .01, ton=nu(I, '#6a4d35'))
    for i in range(3):
        x, L, c = -.14+.14*i, .2+.07*((i+k) % 3), ('#7a4f34', '#a98a62', '#4f3a2a')[(i+k) % 3]; I.tube([(x, -.02, .0), (x, -.06, .012)], .009, B, nu(I, '#8f6d49'), 6); [I.boule((x+math.sin(t*tau)*.035*math.sin(t*math.pi), -.05-.006*(q % 2), .0-L*(1-abs(2*t-1))), .0085, B, 1, ton=nu(I, c)) for q, t in enumerate([i_/22 for i_ in range(1, 22)])]; [I.bloc((x, -.053, .0-L-.04+dz), sz, B, .003, ton=nu(I, c)) for dz, sz in ((0, (.01, .008, .05)), (.008, (.03, .008, .01)))]
def planche_chemin(I, n=1):
    """une planchette gravée au couteau : une croix, un homme penché, des coches pour compter"""
    I.bloc((0, -.016, 0), (.3, .03, .34), B, .014, (0, u(I, .035), 0), ton=nu(I, ('#9b7b55', '#8f6d49', '#a98a62')[n % 3])); a = .15+.12*(n % 5); L = D.trait([(-.06, -.09), (-.06+.17*math.sin(a), -.09+.2*math.cos(a))], .014, '#4b3524', 1)+D.trait([(-.09+.12*math.sin(a), -.0+.04), (.03+.12*math.sin(a), .0+.07)], .013, '#4b3524', 1)+D.trait([(.05, -.1), (.03, -.04), (-.01+.02*(n % 3), .01)], .018, '#4b3524', 3)+D.rond(-.02+.02*(n % 3), .035, .018, '#4b3524', 10); L += sum((D.trait([(-.1+.02*j, .125), (-.1+.02*j, .148)], .006, '#4b3524', 1) for j in range(min(n, 10))), []); V_.pose_dessin(I, L, -.0325)
def dalle_gravee(I, k=0):
    """une pierre tombale usée par les pas"""
    I.bloc((0, 0, .004), (.8, 1.75, .02), P, .014, ton=nu(I, ('#8f8676', '#968a78')[k % 2])); L = D.trait([(0, -.7), (0, .62)], .035, '#6f675a', 1)+D.trait([(-.2, .3), (.2, .3)], .035, '#6f675a', 1)+D.trait([(-.34, -.8), (.34, -.8), (.34, .8), (-.34, .8), (-.34, -.8)], .014, '#6f675a', 1); V_.pose_dessin(I, L, 0, T((0, 0, .0146)) @ R(-math.pi/2, 4, 'X'), .0003)
def gerbe_pendue(I, L=.6): I.tube([(0, 0, .02), (0, 0, -.12)], .006, TI, nu(I, 'lin_'), 4); [I.tube([(math.cos(a)*.03, math.sin(a)*.03, -.1), (math.cos(a)*.05, math.sin(a)*.05, -.2), (math.cos(a)*q, math.sin(a)*q, -L-u(I, .05))], [.004, .004, .011], OS, nu(I, '#bf9f5c'), 4, 1) for a, q in [(i*2.4, .03+.09*math.sqrt(i/26)) for i in range(26)]]; I.tube([(math.cos(a)*.05, math.sin(a)*.05, -.19) for a in [i/10*tau for i in range(10)]], .009, TI, nu(I, '#8a5a44'), 5, 0, True)
def salle(b, I):
    global SG
    SG = SIGNES(); w, d = b['w'], b['d']; nef = d-5.4; yc = (d-nef)/2; ep = .4; lx, ly = w-2*ep, nef-2*ep; H = 4.8; fx = [-6.2, -3.1, 0, 3.1, 6.2]; fm = [-4.65, -1.55, 1.55, 4.65]; r = I.r; M = T((0, yc, 0)); I.T = M.copy(); L = []
    Ob = {k:[(y, 1.33, 1.42, 3.06) for y in fx] for k in 'gd'}; Ob['a'] = [(0, -.2, 2.2, 3.35)]; A = N.Piece(I, 'Nef', rect(-lx/2, lx/2, -ly/2, ly/2), N.murs_rect(lx, ly, Ob), 0, H, [], 'nef'); q = {'id':'eglise', 'wi':lx, 'di':ly, 'H':H, 'cc':None}; S = Vie(I, q, A); X, Y = S.X, S.Y
    A.zones = [rect(-.75, .75, -Y, Y-2.6), rect(-1.1, 1.1, -Y, -Y+1.2)]; A.cibles = [(0, -Y+.7), (0, 0), (0, Y-2.9), (-2.4, -Y+1.9), (3.4, Y-1.6)]
    with I.obj('#sol'): salles.dalles(I, lx, ly, '#a59a88', .8)
    prof = voute(S, lx, ly, H); fermer(S, lx, ly, prof, H); S.H = H; murs(S, CREE, 2, True, (), {'v':'#c9d3cf', 'g':CREE, 'd':CREE, 'a':'#e6d3b0'}, '#8a5a4a', 1.25); plinthes(S, '#4a382e', .2)
    frises(S, 'avgd', 1.25, lambda I, L: D.filet(I, L, 0, .05, ORE)); frises(S, 'avgd', .55, suite((D.losange(.2, .3, ORE)+D.losange(.12, .2, BOR), D.tr(D.fleur(.07, CREE, ORE), 0, 0)), .36)); frises(S, 'avgd', 4.3, suite((D.etoile(.08, ORE, 5), D.rond(0, 0, .02, BOR, 8), D.tr(D.fleur(.07, BOR, ORE), 0, 0), D.rond(0, 0, .02, BLEUE, 8)), .27))
    S.sol(autel, 0, Y-1.35, 0, 2.4, .95, 1.6, nom='autel'); S.acc('v', 0, 1.0, retable, 2.7, 0, 2.9); S.contre('v', -2.55, saint_debout, .7, .6, 2.1, 1, centre=True); S.sol(lutrin_bois, -2.1, Y-2.7, 25, .6, .6, 1.3, nom='lutrin'); S.contre('v', -3.75, O.coffre, 1.1, .52, .5, 1.05, .48, .44, False, 'sombre', centre=True); S.sol(croix_procession, -4.35 if X > 4.5 else -X+.3, Y-1.0, 0, .25, .25, 2.4, nom='croix de procession'); S.sol(chaire, 3.0, Y-1.55 if False else Y-2.9, 0, 1.4, 1.3, 3.4, nom='chaire') if False else S.sol(chaire, 2.35, Y-3.15, 0, 1.3, 1.3, 3.4, nom='chaire', dy=0)
    S.contre('v', 3.35, creche, 1.6, .9, 1.4, centre=True); S.sol(fonts, -2.4, -Y+1.15, 0, .95, .95, 1.0, nom='fonts baptismaux'); [S.sol(K.candelabre, x, y, 0, .6, .6, 1.7, 1.5, 5, nom='candelabre') for x, y in ((-1.6, Y-1.95), (1.6, Y-1.95))]; S.sol(porte_cierges, 2.3, -Y+1.0, 0, 1.3, .55, 1.3); S.sol(benitier_pied, 1.42, -Y+.42, 0, .62, .62, .95, nom='benitier'); S.sol(tronc, -1.42, -Y+.36, 0, .36, .34, 1.0, nom='tronc des pauvres'); S.lum += [((2.3, -Y+1.0, 1.6), 12, W_), ((-1.75, Y-1.4, 2.0), 14, W_), ((1.75, Y-1.4, 2.0), 14, W_)]
    k = 0
    for i in range(8):
        for s in (-1, 1): S.sol(banc_eglise, s*(.92+1.475), -4.9+1.17*i, 0, 2.95, .72, 1.05, k, 2.95, -s, nom='banc de '+SG[k][0], ok=('escalier',)); k += 1
    S.contre('g', Y-2.6, statue_dame, .8, .75, 2.4, centre=True); S.sol(K.benitier, 1.45 if False else -1.5, -Y+.32, 0, .4, .4, 1.1, nom='benitier') if False else None; [S.acc(n, t, 3.75, banniere, .8, 1.6, .1, j) for j, (n, t) in enumerate((('g', fm[2]), ('d', fm[2])))]; [S.acc(n, t, 2.35, planche_saint, .56, .66, .66, k) for n, t, k in (('d', fm[0], 2), ('g', fm[0], 0))]; [S.acc(n, t+(q % 4-1.5)*.36, 1.75+.42*(q//4)+.05*(q % 2), ex_voto, .3, .2 if (q*3+j*5) % 10 != 6 else .66, .16, q*3+j*5) for j, (n, t) in enumerate((('g', fm[1]), ('d', fm[1]))) for q in range(8)]
    for i, (n, t) in enumerate([(n, y) for y in fx[::2] for n in 'gd']): x, y, _ = S.pos(n, t, .55); L.append(((x, y, 2.9), 15, ((.72, .8, .92), (.95, .88, .7))[i % 2]))
    menage_u(S, 'a', 4.0); PT = [(K.cierge, .06, .2, .028), (O.sachet, .07, .05, .11), (O.pot, .09, .07, .17, 'gres', None), (O3.bete_bois, .1, 1.1, 2), (O.bougie, .07, .12, .02)]; S.bords(('livres', 'boites'), PT, ('armoire',), ('coffre', 'banc', 'commode'), motif=D.etoile(.13, ORE, 8, .4), cols=(BOR, VERTE, BLEUE), noms='agd', maxi=6); S.noms = 'agdv'; S.garnir([(ex_voto, .3, .66 if k % 10 == 6 else .2, .16, (1.7, 2.1, 2.5), k) for k in range(22)]+[(crochet_c, .3, .5, .1, (2.0,)) for _ in range(6)], 500, maxi=26); S.garnir([(planche_chemin, .4, .2, .2, (1.75, 2.05), k+1) for k in range(12)]+[(niche_bois, .5, .32, .4, (1.8, 2.5, 2.9), k) for k in range(7)]+[(applique, .45, .14, .3, (1.7, 2.45), k) for k in range(10)]+[(croix_rameaux, .34, .28, .26, (1.75, 2.6, 3.1), k) for k in range(8)]+[(couronne_epis, .4, .28, .2, (2.2, 2.9, 3.3)) for _ in range(6)]+[(chapelets, .5, .45, .08, (1.9, 2.3), k) for k in range(5)]+[(crochet_u, .3, .5, .08, (2.0, 2.4), 'herbes') for _ in range(6)], 900, maxi=54); S.coins([(O.sabots, .3, .3, .12), (rameaux, .5, .5, .6), (O.panier, .42, .42, .3, .18, .22, True, 'miel')])
    [S(dalle_gravee, x, y, .004, a_, k_) for k_, (x, y, a_) in enumerate(((0, -3.1, 1), (0, 1.0, -1)))]
    with I.obj('gerbes et herbes pendues'):
        for k_ in range(1, 5):
            y_ = -ly/2+.12+(ly-.24)*k_/5
            for x_ in (-3.6, -1.5, 1.35, 3.5): pose(I, gerbe_pendue, x_+u(I, .25), y_, H-.13, I.r.uniform(.45, .7)) if (k_+int(x_)) % 2 else pose(I, O.bouquet_pendu, x_+u(I, .25), y_, H-.13, I.r.choice(('thym', 'sauge', 'lavande', 'souci')), I.r.uniform(.35, .5))
    with I.obj('paille du choeur'): pose(I, O3.paille_sol, 0, Y-2.2, .006, 6.5, 1.5, 200, .012)
    for y in (-4.4, 0, 4.4): S(roue_cierges, 0, y, H-.15, 20, .82, 10, 1.15); L.append(((0, y, H-1.75), 46, W_))
    [S(bateau_voeu, x, y, H-.12, a, k, .55) for k, (x, y, a) in enumerate(((-2.4, -3.05, 12), (2.5, 3.0, 170), (2.3, -6.1, 25)))]; S.fini(); L += [(p, e*.9, c) for p, e, c in S.lum]; L += [((0, Y-1.6, 5.4), 26, (1, .84, .62)), ((0, 0, 6.8), 22, (.8, .8, .85)), ((0, -5, 6.8), 16, (.8, .8, .85))]
    L = [(tuple(M @ Vector(p)), e, c) for p, e, c in L]; R_ = [A]; ty, ti = -d/2+2.75, 4.3; MT = T((0, ty, 0)); LT = []
    # ------------------------------------------------------ le clocher, en bas
    I.T = MT.copy(); P0 = N.Piece(I, 'Clocher, en bas', rect(-ti/2, ti/2, -ti/2, ti/2), N.murs_rect(ti, ti, {'a':[(0, -.1, 1.7, 2.8)], 'v':[(0, -.2, 2.2, 3.35)]}), 0, 4.6, [], 'cb'); S = Vie(I, {'id':'eglise', 'wi':ti, 'di':ti, 'H':4.6, 'cc':None}, P0); S.noms = 'gd'; P0.zones = [rect(-1.15, .85, -2.15, 2.15)]; P0.cibles = [(0, -1.5), (0, 1.5)]; h1 = CL.H1
    with I.obj('#sol'): salles.dalles(I, ti, ti, '#a59a88', .7)
    murs(S, '#e6d3b0', 2, True, (), {'g':'#c98f5f', 'd':'#c98f5f'}, '#7a4a3c', 1.1); plinthes(S, '#4a382e', .2); frises(S, 'avgd', 1.1, lambda I, L: D.filet(I, L, 0, .045, ORE)); frises(S, 'gd', .5, suite((D.tr(cloche_d(.09, ORE), 0, 0), D.rond(0, 0, .02, CREE, 8)), .2)); CL.dedans(I); P0.bloque(rect(-ti/2, -1.2, -ti/2, ti/2), 0, 4.7, 'escalier')
    S.occ += [('v', -ti/2, ti/2, 0, 5), ('g', -ti/2, ti/2, 0, 5)]
    with I.obj('cordes des cloches'):
        for x, y, c in ((1.62, .1, BOR),): I.tube([(x, y, 4.75), (x, y, 2.5), (x, y, 1.0), (x+.03, y, .75)], .013, TI, nu(I, 'lin_'), 7, 2); I.tube([(x, y, 2.3), (x, y, 1.9), (x, y, 1.45)], [.022, .036, .022], TI, lambda *_: C[c], 10, 4) if False else [I.boule((x, y, 1.42+.055*j), (.032, .032, .033), TI, 1, ton=nu(I, c if j % 4 < 2 else CREE)) for j in range(15)]; I.boule((x+.03, y, .72), .035, TI, 1, ton=nu(I, 'lin_'))
    P0.bloque(rect(1.4, 1.85, -.15, .35), .3, 4.6, 'cordes'); S.place([('d', -1.3)], (1.7,), mur_batons, .9, .45, .3); S.contre('d', 1.35, O.banc_u, 1.1, .4, .5, 1.05, .46, centre=True, n='banc'); PT = [(K.cierge, .06, .16, .028), (O.sachet, .07, .05, .11), (O.bougie, .07, .12, .02)]; S.bords(('livres', 'boites'), PT, ('etagere',), ('coffre', 'commode'), noms='gd', cols=(BOR, CREE, BLEUE)); S.garnir([(crochet_u, .28, .62, .06, (1.9, 2.3)) for _ in range(6)]+[(planche_pleine, .6, .2, .34, (1.6, 2.1), .55, .18, ('livres', 'boites')) for _ in range(3)]+[(cadre_e, .5, .3, .3, (1.7, 2.3), k) for k in range(3)], 300); menage_u(S, 'g', -.35) if False else None; S(O.lanterne, 0, -.2, h1-.3, 0, .4, .13, .7); S.lum.append(((0, -.2, 3.1), 30, W_)); S.fini(); LT += [((x, y, z), e, c) for (x, y, z), e, c in S.lum]; R_.append(P0)
    # ------------------------------------------------------ chez Anselme
    h2 = CL.H2; hp = h2-h1-.3; P1 = N.Piece(I, 'Clocher, chez Anselme', rect(-ti/2, ti/2, -ti/2, ti/2), N.murs_rect(ti, ti, {'g':[(0, 5.58-h1, .6, .95)], 'd':[(0, 8.28-h1, .6, .95)], 'a':[(0, 5.5-h1, 2.4, 2.4)]}), h1+.005, hp, [], 'ca'); S = Vie(I, {'id':'eglise', 'wi':ti, 'di':ti, 'H':hp, 'cc':None}, P1); X = Y = ti/2; P1.zones = [rect(.5, 2.15, 1.2, 2.15), rect(-1.0, 1.2, -1.2, 1.15)]; P1.cibles = [(1.0, 1.65), (.1, 0)]
    murs(S, '#7f9aa5', 1, True, (), {'g':'#7f9aa5', 'v':'#c98a72', 'd':'#c98a72', 'a':'#7f9aa5'}, '#5a3f48', .62); plinthes(S, '#4a382e', .14); P1.bloque(rect(-2.15, .55, 1.2, 2.15), 0, 3.4, 'escalier'); P1.bloque(rect(-2.15, -1.15, .3, 1.2), 0, 3.4, 'trou'); P1.bloque(rect(1.2, 2.15, -.9, 1.2), 0, 3.4, 'escalier'); S.occ += [('v', -X, X, 0, 6), ('g', .2, Y, 0, 6), ('d', -1.2, Y, 0, 6), ('a', -X, X, 2.6, 6)]; frises(S, 'avgd', .62, lambda I, L: D.filet(I, L, 0, .03, ORE)); frises(S, 'avgd', .34, suite((D.tr(cloche_d(.07, ORE), 0, 0), D.rond(0, 0, .016, CREE, 7)), .17)); frises(S, 'vgd', 2.75, suite((D.tr(cloche_d(.06, CREE), 0, 0), D.etoile(.035, ORE, 5), D.tr(cloche_d(.05, ORE), 0, 0), D.etoile(.025, CREE, 5)), .19))
    with I.obj('cordes des cloches'): None
    S.contre('v', .75, lit_u, .01, .01, .01) if False else S.sol(lit_u, -X+.56, -1.1, 0, 1.05, 2.0, 1.1, .95, 1.9, (BLEUE, CREE, BOR), nom='lit d Anselme'); S.occ += [('g', -Y, .05, 0, .8), ('a', -X, -1.05, 0, .8)]; S.acc('g', -1.15, 2.35, mur_cloches, 1.75, .95, .35); S.contre('a', -.35, O.table_u, 1.2, .62, .82, 1.1, .56, .78, centre=True, n='table d Anselme') ; S(O3.bougie_heures, -.55, -Y+.3, .792, 0, .22); S(bertille, -.15, -Y+.36, .792, 0); S.sol(fauteuil_u, .25, -1.15, 170, .8, .8, 1.3, BOR, CREE, nom='fauteuil') if False else S.sol(O.chaise_u, -.25, -Y+1.05, 180, .46, .46, .95, nom='chaise'); S.contre('a', 1.0, commode_u, 1.0, .46, .8, .95, .76, .42, BLEUE); [S(cornet, .75+.25*i, -Y+.25, .77, 20*i, i) for i in range(3)]
    S.contre('g', -.95, etagere_a, .8, .3, 1.9) if S.libre_mur('g', -.95, .8, 0, 1.9) else None; PT = [(O.pain, .13, .2, .05), (O.bougie, .07, .12, .02), (O3.corne, .16, .2), (O.chope, .08, 'creme', BLEUE, .038, .08)]; S.bords(('livres', 'gres', 'boites'), PT, ('etagere',), ('coffre', 'commode'), cols=(BOR, CREE, BLEUE)); S.comble(('livres', 'gres', 'boites'), maxi=10, hauts=(1.5, 1.9), zc=(1.5, 1.8, 2.1)); S.coins([(O.sabots, .3, .3, .12), (tas_linge, .45, .4, .2, .2, (BOR, CREE, BLEUE)), (bac_champ, .55, .4, .4)]); S(tapis_u, .1, .1, .004, 0, 1.1, 1.5, (BOR, CREE, BLEUE, ORE)); S(O.lanterne, .1, -.5, 3.05, 0, .32, .1, .45); S.lum.append(((.1, -.5, 2.0), 22, W_)); S.jour(6); S.fini(); LT += [((x, y, z+h1), e, c) for (x, y, z), e, c in S.lum]; R_.append(P1)
    # ------------------------------------------------------ les trois cloches
    LT.append(((0, .6, 9.6), 18, (1, .85, .6))); I.T = Matrix.Identity(4); return [(p, e*.8, c) for p, e, c in L]+[(tuple(MT @ Vector(p)), e*.8, c) for p, e, c in LT], R_
def cloche_d(r=.09, c=ORE): return [([(-r, -r*.8), (r, -r*.8), (r*.72, -r*.45), (r*.55, r*.5), (r*.25, r*.85), (-r*.25, r*.85), (-r*.55, r*.5), (-r*.72, -r*.45)], c)]+D.rond(0, -r*.98, r*.2, c, 8)
def grande_cloche(I, k=1.0, c='laiton', cc=BOR):
    """une cloche : ses anses, sa frise d'étoiles, son battant ; z = 0 sous la poutre"""
    z = -.95*k; I.tour([(.54*k, 0), (.55*k, .03*k), (.47*k, .1*k), (.37*k, .32*k), (.31*k, .6*k), (.26*k, .74*k), (.12*k, .84*k), (.003, .85*k)], 28, ME, (0, 0, z), ton=nu(I, c)); I.tour([(.51*k, .01*k), (.34*k, .33*k), (.28*k, .62*k), (.003, .74*k)], 22, ME, (0, 0, z), ton=nu(I, c, .5, .6)); [I.tube([(math.cos(a)*q, math.sin(a)*q, z+zz*k) for a in [i/32*tau for i in range(32)]], .012*k, ME, nu(I, c, .8, .95), 6, 0, True) for zz, q in ((.13, .455*k), (.55, .325*k), (.66, .297*k))]; [I.tube([(s*.07*k, 0, z+.82*k), (s*.09*k, 0, z+.93*k), (0, 0, z+.96*k)], .025*k, ME, nu(I, c), 7, 3) for s in (-1, 1)]
    for i in range(10): a = i/10*tau; V_.pose_dessin(I, D.etoile(.045*k, cc, 5), 0, T((math.cos(a)*.345*k, math.sin(a)*.345*k, z+.42*k)) @ R(a+math.pi/2, 4, 'Z') @ R(-.12, 4, 'X'), .001) 
    I.tube([(0, 0, z+.75*k), (0, 0, z-.02*k)], .02*k, ME, C['fer'], 7); I.boule((0, 0, z-.03*k), .07*k, ME, 2, ton=nu(I, 'fer')); I.nappe(lambda a, b: (.0+(b-.5)*.03+.02*k, -.02, z-.1*k-.35*k*a), 6, 2, TI, nu(I, cc))
def plancher_c(I, ti, z, c):
    """un plancher de clocher : ses planches dessus, ses solives peintes dessous, sa trappe dans le coin"""
    with I.obj('#plancher du clocher'):
        [I.bloc(((x0+x1)/2, (y0+y1)/2, z-.075), (x1-x0, y1-y0, .02), B, .001, ton=nu(I, '#3a2a20')) for x0, x1, y0, y1 in ((-ti/2, ti/2, -ti/2, ti/2-1.3), (-ti/2+1.16, ti/2, ti/2-1.3, ti/2))]      # rien ne se voit entre les planches
        y = -ti/2
        while y < ti/2-.01: h_ = min(I.r.uniform(.17, .28), ti/2-y); h_ = ti/2-y if ti/2-y-h_ < .09 else h_; a = -ti/2+(1.15 if y+h_ > ti/2-1.28 else 0); I.bloc(((a+ti/2)/2, y+h_/2, z-.03), (ti/2-a, h_-.004, .06), B, .008, ton=nu(I, '#94705a', .8, 1.12)); y += h_
        [O.poutre_tordue(I, (-ti/2, yy, z-.15), (ti/2, yy, z-.15), .15, .17, q, .6) for yy, q in ((-1.7, '#6a4630'), (-.95, c), (-.2, '#6a4630'), (.6, c))]; O.poutre_tordue(I, (-ti/2+1.2, .75, z-.15), (-ti/2+1.2, ti/2, z-.15), .12, .15, '#6a4630', .5); O.poutre_tordue(I, (.6, .6, z-.15), (.6, ti/2, z-.15), .12, .15, '#6a4630', .5)
def echelle_c(I, ti, z0, z1):
    with I.obj('echelle du clocher'): [I.poutre((-ti/2+.55+q, ti/2-1.2, z0), (-ti/2+.55+q, ti/2-.3, z1+.95), .06, .08, B, .014, ton=nu(I, 'miel')) for q in (-.29, .29)]; m = int((z1-z0+.85)/.29); [I.rond((-ti/2+.27, ti/2-1.2+.9*k/m, z0+(z1-z0+.95)*k/m), (-ti/2+.83, ti/2-1.2+.9*k/m, z0+(z1-z0+.95)*k/m), .021, .021, 8, B, ton=nu(I, 'chene')) for k in range(1, m)]
def long_tapis(I, l, L): I.bloc((0, 0, 0), (l, L, .018), TI, .004, ton=nu(I, BOR)); [I.bloc((s*l*.44, 0, .002), (.05, L*.995, .018), TI, .001, ton=C[ORE]) for s in (-1, 1)]; n = int(L/.6); [V_.pose_dessin(I, D.losange(.34, .3, ORE)+D.losange(.22, .19, (NUIE, VERTE)[i % 2])+D.etoile(.04, CREE, 5), 0, T((0, -L/2+L*(i+.5)/n, .0105)) @ R(-math.pi/2, 4, 'X'), .0004) for i in range(n)]
def roue_cierges(I, r=.8, n=10, ch=1.1):
    """un lustre : une vraie roue de charrette peinte, dix cierges, des rubans"""
    z = -ch; [I.tube([(math.cos(a)*r*q, math.sin(a)*r*q, z) for a in [i/36*tau for i in range(36)]], e, B, nu(I, c), 8, 0, True) for q, e, c in ((1, .045, '#8a5f3a'), (.24, .05, BOR))]; [I.poutre((math.cos(a)*r*.24, math.sin(a)*r*.24, z), (math.cos(a)*r, math.sin(a)*r, z), .05, .045, B, .012, ton=nu(I, ('#8a5f3a', BOR)[i % 2])) for i, a in enumerate([i/8*tau for i in range(8)])]; [I.tube([(0, 0, 0), (math.cos(a)*r*.92, math.sin(a)*r*.92, z)], .008, ME, C['fer'], 5) for a in (.4, 2.5, 4.6)]
    for i in range(n): a = i/n*tau; x, y = math.cos(a)*r, math.sin(a)*r; I.tour([(.05, 0), (.055, .012), (.02, .015)], 12, ME, (x, y, z+.04), ton=C['laiton']); pose(I, K.cierge, x, y, z+.05, .15+.03*(i % 3), .024, 3); I.nappe(lambda a_, b_: (x*1.03+(b_-.5)*.025, y*1.03, z-.04-.2*a_), 4, 2, TI, nu(I, (BOR, ORE, CREE, BLEUE)[i % 4]))
def porte_cierges(I):
    [I.poutre((s*.52, y, 0), (s*.52, y*.7, .95 if y > 0 else .7), .05, .05, B, .012, ton=nu(I, '#6a4630')) for s in (-1, 1) for y in (-.18, .18)]
    for j in range(3): y, z = -.17+.17*j, .72+.14*j; I.bloc((0, y, z), (1.15, .15, .04), B, .01, ton=nu(I, '#6a4630')); [pose(I, K.cierge, -.5+.125*i+.03*(j % 2), y, z+.02, I.r.uniform(.05, .2), .02, 3, (i*3+j) % 5 != 0) for i in range(9)]
def statue_dame(I):
    """la dame à la lanterne, taillée dans un seul tronc, un peu de travers"""
    I.tour([(.3, 0), (.32, .05), (.28, .5), (.32, .55), (.003, .56)], 16, P, ton=nu(I, 'pierre')); z = .55; I.nappe(lambda a, b: (math.cos(b*tau)*(.25-.13*a+.018*math.sin(b*50)*(1-a)), math.sin(b*tau)*(.2-.09*a+.018*math.sin(b*50)*(1-a)), z+1.05*a), 16, 60, B, nu(I, BLEUE)); I.boule((0, 0, z+1.2), (.1, .1, .125), B, 3, ton=nu(I, '#e6c3a0')); I.nappe(lambda a, b: (math.cos(.9+b*4.5)*(.125+.03*a)*1.0, .02-math.sin(.9+b*4.5)*(-.12-.04*a)*1.0 if False else .02+(-math.sin(.9+b*4.5))*-(.12+.04*a), z+1.34-.55*a), 10, 24, B, nu(I, CREE)); [I.boule((s*.036, -.092, z+1.22), .009, EM, 1, ton=C['#4a3a34']) for s in (-1, 1)]; I.tube([(-.02, -.1, z+1.155), (0, -.103, z+1.15), (.02, -.1, z+1.155)], .005, EM, C[BOR], 4, 2)
    I.tube([(.12, 0, z+.98), (.22, -.14, z+.8), (.2, -.3, z+.92)], [.05, .045, .035], B, nu(I, BLEUE), 10, 3); I.tube([(-.12, 0, z+.98), (-.2, -.12, z+.78), (-.06, -.18, z+.72)], [.05, .045, .035], B, nu(I, BLEUE), 10, 3); pose(I, O.lanterne, .2, -.31, z+.92, .24, .065, .05); [pose(I, K.cierge, x, y, .565, h, .02) for x, y, h in ((-.2, -.2, .12), (.2, -.2, .08), (-.24, .02, .1))]; [V_.pose_dessin(I, D.etoile(.03, ORE, 5), 0, T((math.cos(a)*(.24-.12*t)*1.02, math.sin(a)*(.2-.08*t)*1.06, z+1.05*t)) @ R(a+math.pi/2, 4, 'Z'), .002) for a, t in ((-1.2, .2), (-1.8, .35), (-1.4, .5), (-.8, .4), (-2.3, .15), (-2.0, .6))]
def cadre_e(I, k=0): cadre_u(I, .34+.04*(k % 3), .4)
def crochet_c(I): I.tour([(.02, 0)], 3, B) if False else None; I.tube([(0, 0, 0), (0, -.09, -.01), (0, -.1, .05)], .01, ME, C['fer'], 6, 2); pose(I, K.cierge, 0, -.1, .05, .14, .024)
def tableau_annonces(I, l=.95, h=.8): I.bloc((0, -.015, 0), (l, .03, h), B, .012, ton=nu(I, '#6a4630')); I.bloc((0, -.032, 0), (l-.1, .008, h-.1), MA, .002, ton=nu(I, '#c9a070')); [I.bloc((x, -.04-.001*i, z), (a, .002, c), PA, .001, (0, u(I, .12), 0), ton=C[q]) or [I.bloc((x, -.0425-.001*i, z+c*.3-.03*j), (a*.7, .001, .006), PA, .0003, ton=C['#7a6a5a']) for j in range(int(c/.05))] or I.boule((x, -.046, z+c*.42), .009, EM, 1, ton=C[(BOR, BLEUE, VERTE)[i % 3]]) for i, (x, z, a, c, q) in enumerate(((-.28, .14, .2, .26, 'papier'), (-.02, .17, .22, .2, 'creme'), (.26, .1, .22, .3, 'parchemin'), (-.22, -.18, .26, .2, 'creme'), (.1, -.16, .2, .26, 'papier'), (.32, -.22, .14, .16, 'creme')))]
def mur_cloches(I, l=1.7):
    """LE MUR DES PETITES CLOCHES : vingt-deux, chacune son prénom sur une étiquette"""
    k = 0
    for j, n in enumerate((7, 8, 7)):
        z = -.3*j+.1; I.bloc((0, -.03, z), (l, .05, .05), B, .012, ton=nu(I, '#6a4630'))
        for i in range(n): x = -l/2+l/n*(i+.5); r = .034+.013*((i*5+j*3) % 4); pose(I, grelot, x, -.08, z-.0, r, ('laiton', 'cuivre', '#c9a86a', '#9aa5a8')[(i+j) % 4], 0, (BOR, BLEUE, VERTE, ORE, ROSEE)[(i*2+j) % 5]); I.bloc((x, -.057, z), (.06, .003, .022), PA, .001, ton=C['creme']); k += 1
def bertille(I): I.tour([(.13, 0), (.14, .03), (.11, .05), (.003, .055)], 16, TI, ton=nu(I, BOR)); I.tour([(.06, .05), (.062, .06), (.045, .11), (.03, .15), (.003, .16)], 16, ME, ton=nu(I, 'laiton')); I.tube([(0, 0, .155), (0, 0, .24)], .012, B, nu(I, 'chene'), 8); I.boule((0, 0, .245), .018, B, 1, ton=nu(I, 'chene'))
def cornet(I, k=0): c = ('laiton', 'cuivre', '#d9cfb8')[k % 3]; I.tube([(-.09, 0, .03), (0, 0, .035), (.05, 0, .05), (.1, 0, .08)], [.008, .014, .028, .055], ME, nu(I, c), 14, 3)
def reveil(I): I.rond((0, .03, .1), (0, -.03, .1), .075, .075, 20, ME, ton=nu(I, BOR)); I.rond((0, -.031, .1), (0, -.034, .1), .062, .062, 20, PA, ton=C['creme']); [I.tube([(0, -.037, .1), p], .003, ME, C['noir'], 4) for p in ((.03, -.037, .12), (-.005, -.037, .145))]; [I.boule((s*.045, 0, .185), (.028, .028, .02), ME, 2, ton=nu(I, 'laiton')) for s in (-1, 1)]; [I.tube([(s*.04, 0, .04), (s*.055, 0, 0)], .007, ME, nu(I, 'laiton'), 5) for s in (-1, 1)]
def portrait_cloche(I, k=0): I.bloc((0, -.012, 0), (.34, .02, .4), B, .005, ton=nu(I, 'sombre')); V_.pose_dessin(I, [([(-.14, -.17), (.14, -.17), (.14, .17), (-.14, .17)], ('#c9d3b0', '#d9b0a0', '#a9bfd0')[k % 3])]+D.tr(cloche_d(.1, (ORE, '#b9764a', '#c9a86a')[k % 3]), 0, .01)+D.trait([(-.06, -.13), (.06, -.13)], .008, BOR, 1), -.023); [I.bloc(q, s_, B, .01, ton=nu(I, ORE)) for q, s_ in (((0, -.026, .2), (.38, .035, .045)), ((0, -.026, -.2), (.38, .035, .045)), ((.17, -.026, 0), (.045, .035, .4)), ((-.17, -.026, 0), (.045, .035, .4)))]
def etagere_a(I): salles.O.rayonnage(I, .75, 1.85, .26) if False else planche_pleine(I, .7, .2, ('livres',))
def bac_champ(I): K.bac_champignons(I, .5, .34, .15, 26)
