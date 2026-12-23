"""Les têtes du village, dessinées par Margot : fusain, craie rouge, un peu de couleur. D'après les fiches des villageois du jeu (persos.js)."""
import math
import deco as D
from objets import C, nu, mel, u, B, P, TI, ME, PA, MA, EM
from mathutils import Matrix, Vector
from shapely.geometry import Polygon
FU = '#38322e'; PEAU = ('#f0d2b0', '#e8c49c', '#dcb088', '#c08a5e'); CH = dict(gris='#8c8a88', brun='#5a3826', roux='#b5562a', chatain='#7a5434', blanc='#eae6dc', noir='#2c2626', blond='#d9b060')
QUI = dict(
 grosbec=dict(p=1, c='gris', coif='degarni', nez='bec', b='favoris', cou='#7a1e3a', l=1.12), gaspard=dict(p=2, c='brun', nez='rond', b='moustache', ch='toque', cou='creme', l=1.08), melusine=dict(p=0, c='roux', coif='chignon', cou='rouge_', f=1), basile=dict(p=3, c='chatain', b='courte', ch='paille', cou='#3f5f9a', l=1.06),
 odette=dict(p=0, c='blanc', coif='chignon', lun=1, cou='#8a6aa8', f=1, ride=1), tim=dict(p=1, c='noir', coif='epis', ch='casquette', cou='rouge_', l=.9, tache=1), victor=dict(p=2, c='brun', b='courte', ch='facteur', cou='#2f4f9a'), anselme=dict(p=1, c='blanc', coif='degarni', cou='#6a4a3a', ride=1, sc=1),
 iris=dict(p=1, c='blond', coif='longs', cou='#4a8a4a', f=1, fl=1), fortune=dict(p=3, c='noir', b='frisee', ch='plume', cou='#c8302a', boucle=1), silas=dict(p=0, c='noir', b='fine', ch='kepi', cou='#3c6b40', l=.88), farinel=dict(p=1, c='blond', coif='boucles', nez='rond', ch='bonnet', cou='#d8ccb0', l=1.14, rire=1),
 bastien=dict(p=1, c='roux', coif='boucles', nez='rond', b='courte', ch='casquette', cou='#7a4a26', l=1.08), voisin=dict(p=2, c='gris', coif='degarni', nez='rond', b='moustache', lun=1, cou='#5a6a4a', ride=1, sc=1), leo=dict(p=1, c='chatain', coif='meche', ch='bonnet', cou='#c8bc9c', l=.88), margot=dict(p=2, c='brun', coif='chignon', cou='#a8302a', f=1, rire=1))
def ov(x, z, a, b, c, n=22, a0=0, a1=math.tau): return [([(x+math.cos(a0+i/n*(a1-a0))*a, z+math.sin(a0+i/n*(a1-a0))*b) for i in range(n)], c)]
def tete(k):
    """un portrait, dans un carré de côté 1 (de -.5 à .5) : le trait est un peu de travers, comme fait à la main"""
    q = QUI[k]; l = .2*q.get('l', 1); h = .245; p = PEAU[q['p']]; c = CH[q['c']]; T = lambda P_, w=.012, n=5: D.trait(P_, w, FU, n, w*.55); f = q.get('f'); co = q.get('coif'); ch = q.get('ch'); L = []
    L += [([(-.34, -.5), (.34, -.5), (.27, -.33), (.09, -.25), (-.09, -.25), (-.27, -.33)], q['cou'])]+T([(-.34, -.5), (-.27, -.33), (-.09, -.25)], .014)+T([(.34, -.5), (.27, -.33), (.09, -.25)], .014)+[([(-.075, -.3), (.075, -.3), (.075, -.15), (-.075, -.15)], mel(p, 'brun', .18))]
    if co == 'longs': L += ov(0, -.02, l*1.42, h*1.28, c)
    if co == 'chignon': L += ov(0, h*1.05, .1, .09, c)+T([(-.1, h*1.05), (0, h*1.05+.09), (.1, h*1.05)], .01)
    if co in ('boucles',): L += sum((ov(math.cos(a)*l*1.05, .05+math.sin(a)*h*.95, .07, .07, c, 10) for a in [i*.42-.15 for i in range(9)]), [])
    elif co != 'degarni': L += ov(0, .03, l*1.1, h*1.08, c)
    for s in (-1, 1): L += ov(s*l*1.0, -.01, .035, .05, p, 12)
    L += ov(0, 0, l, h, p, 26)
    if co == 'degarni': L += sum((ov(s*l*.98, .02+.05*i, .045, .045, c, 10) for s in (-1, 1) for i in range(3)), [])
    elif not ch: L += [([(-l*1.02, .08), (-l*.9, h*.75), (0, h*1.08), (l*.9, h*.75), (l*1.02, .08), (l*.6, h*.62), (0, h*.72), (-l*.6, h*.6)], c)]+T([(-l*.9, h*.55), (-l*.3, h*.78), (l*.5, h*.62), (l*.95, h*.4)], .009)
    L += T([(-l*.98, .06), (-l*.94, -.08), (-l*.55, -h*.86), (0, -h*1.0), (l*.55, -h*.86), (l*.94, -.08), (l*.98, .06)], .013)
    for s in (-1, 1): e = s*l*.42; L += ov(e, .025, .034, .03, 'creme', 12)+ov(e+.004, .022, .016, .018, FU, 10)+T([(e-.04, .05), (e, .062), (e+.04, .045)], .01)+(D.trait([(e-.05, .1), (e, .118), (e+.05, .098)], .02 if q.get('sc') else .012, CH['blanc'] if q.get('sc') else c, 4))+ov(s*l*.55, -.07, .035, .025, mel(p, 'rouge_', .35), 10)
    n = q.get('nez'); L += (ov(0, -.045, .038, .034, mel(p, 'rouge_', .18), 12)+T([(-.034, -.06), (0, -.08), (.034, -.06)], .01)) if n == 'rond' else ([([(-.012, .03), (.06, -.075), (.0, -.085), (-.02, -.05)], mel(p, 'brun', .15))]+T([(-.005, .04), (.045, -.03), (.062, -.075), (.005, -.088)], .012)) if n == 'bec' else T([(.0, .02), (.018, -.05), (-.012, -.062)], .01)
    b = q.get('b')
    if b == 'courte': L += [([(-l*.93, -.05), (-l*.55, -h*.9), (0, -h*1.06), (l*.55, -h*.9), (l*.93, -.05), (l*.6, -.09), (.07, -.1), (0, -.085), (-.07, -.1), (-l*.6, -.09)], c)]
    if b == 'frisee': L += sum((ov(math.cos(a)*l*.8, -.05+math.sin(a)*h*.86, .055, .055, c, 10) for a in [math.pi+.1+i*.3 for i in range(10)]), [])+[([(-.09, -.08), (.09, -.08), (.07, -.105), (-.07, -.105)], c)]
    if b == 'fine': L += D.trait([(-.06, -.1), (0, -.092), (.06, -.1)], .012, c, 4)+D.trait([(0, -.16), (0, -.23)], .02, c, 2)
    if b == 'moustache': L += D.petale(0, -.095, .11, .045, -.2, c)+D.petale(0, -.095, .11, .045, math.pi+.2, c)
    if b == 'favoris': L += sum(([([(s*l*.98, .06), (s*l*1.06, -.06), (s*l*.72, -.15), (s*l*.7, .0)], c)] for s in (-1, 1)), [])
    bz = -.135 if b != 'frisee' else -.12; L += ([([(-.055, bz), (.055, bz), (.03, bz-.045), (-.03, bz-.045)], '#8a3a34')]+T([(-.06, bz+.004), (0, bz-.004), (.06, bz+.004)], .008)) if q.get('rire') else D.trait([(-.05, bz+.006), (0, bz-.008), (.055, bz+.012)], .014 if f else .011, '#a8453e' if f else FU, 5)
    if q.get('ride'): L += T([(-.06, .16), (0, .168), (.06, .158)], .006)+T([(-l*.72, -.02), (-l*.66, -.05)], .006, 1)+T([(l*.72, -.02), (l*.66, -.05)], .006, 1)
    if q.get('lun'): L += sum((D.trait([(s*l*.42+math.cos(i/12*math.tau)*.058, .022+math.sin(i/12*math.tau)*.055) for i in range(13)], .009, '#8a6a3a', 1) for s in (-1, 1)), [])+D.trait([(-.03, .03), (.03, .03)], .009, '#8a6a3a', 1)
    if q.get('boucle'): L += D.trait([(l*1.05+math.cos(i/8*math.tau)*.024, -.07+math.sin(i/8*math.tau)*.026) for i in range(9)], .009, 'laiton', 1)
    if q.get('tache'): L += ov(-.08, -.1, .03, .014, '#5a5450', 8)+ov(.1, .1, .022, .012, '#5a5450', 8)
    if co == 'epis' or co == 'meche': L += sum(([([(x-.035, .19), (x+.035, .19), (x+.01, .1)], c)] for x in (-.11, -.04, .03, .1)), [])
    if ch == 'toque': L += [([(-l*.95, .15), (l*.95, .15), (l*.9, .25), (-l*.9, .25)], 'creme')]+ov(-.11, .34, .11, .1, 'creme', 14)+ov(.11, .34, .11, .1, 'creme', 14)+ov(0, .38, .12, .1, 'creme', 14)+T([(-l*.95, .15), (0, .135), (l*.95, .15)], .011)+T([(-.2, .33), (-.12, .43), (0, .47), (.12, .43), (.2, .33)], .01)
    if ch == 'paille': L += ov(0, .15, l*1.85, .055, '#d9b45a', 20)+[([(-l*.8, .16), (l*.8, .16), (l*.62, .36), (-l*.62, .36)], '#d9b45a'), ([(-l*.8, .17), (l*.8, .17), (l*.77, .21), (-l*.77, .21)], '#a8453e')]+T([(-l*1.85, .15), (0, .092), (l*1.85, .15)], .01)
    if ch == 'casquette': L += [([(-l*1.05, .13), (l*1.05, .13), (l*.95, .27), (l*.3, .34), (-l*.6, .33), (-l*1.0, .25)], '#6b6258'), ([(-l*.9, .14), (l*.9, .14), (l*1.2, .09), (l*.2, .085), (-l*.8, .1)], '#4c453e')]+T([(-l*1.05, .13), (-l*1.0, .25), (-l*.5, .335), (l*.3, .34), (l*.95, .27), (l*1.05, .13)], .01)
    if ch in ('facteur', 'kepi'): k_ = '#2f4a86' if ch == 'facteur' else '#3c5a3c'; L += [([(-l*.95, .14), (l*.95, .14), (l*(1.15 if ch == 'facteur' else .85), .33), (-l*(1.15 if ch == 'facteur' else .85), .33)], k_), ([(-l*.95, .14), (l*.95, .14), (l*.95, .18), (-l*.95, .18)], '#d9b45a'), ([(-l*.8, .14), (l*.8, .14), (l*.5, .085), (-l*.5, .085)], FU)]+ov(0, .25, .03, .03, 'laiton', 10)
    if ch == 'bonnet': L += [([(-l*1.02, .12), (l*1.02, .12), (l*.92, .3), (l*.3, .4), (-l*.5, .39), (-l*.95, .28)], 'creme'), ([(-l*1.05, .11), (l*1.05, .11), (l*1.05, .17), (-l*1.05, .17)], '#cfc4a8')]+T([(-l*1.0, .15), (-l*.95, .28), (-l*.5, .39), (l*.3, .4), (l*.92, .3), (l*1.0, .15)], .01)
    if ch == 'plume': L += ov(0, .15, l*1.6, .05, '#8a2f28', 18)+[([(-l*.85, .15), (l*.85, .15), (l*.6, .34), (-l*.7, .36)], '#a8362c')]+D.petale(l*.5, .2, .3, .07, 1.05, '#4f8a6a')+D.trait([(l*.5, .2), (l*1.2, .45)], .007, FU, 2)
    if q.get('fl'): L += D.tr(D.fleur(.045, 'lavande', 'jaune', 6), -.14, .2)+D.tr(D.fleur(.05, 'camo', 'souci', 6), -.05, .245)+D.tr(D.fleur(.045, '#c8658a', 'jaune', 6), .05, .24)
    return L
def chat_dessin(): T = lambda P_, w=.012, n=4: D.trait(P_, w, FU, n, w*.5); return ov(0, -.05, .23, .2, '#d98a42')+[([(s*.21, .04), (s*.19, .28), (s*.05, .14)], '#d98a42') for s in (-1, 1)]+sum((ov(s*.085, -.02, .04, .046, '#cfe08a', 12)+ov(s*.085, -.02, .014, .038, FU, 8) for s in (-1, 1)), [])+[([(-.025, -.09), (.025, -.09), (0, -.12)], '#a8453e')]+T([(0, -.12), (-.05, -.16), (-.09, -.14)])+T([(0, -.12), (.05, -.16), (.09, -.14)])+sum((T([(s*.09, -.1-.02*i), (s*.3, -.07-.045*i)], .007, 1) for s in (-1, 1) for i in range(3)), [])+T([(-.05, .13), (-.04, .08)], .012, 1)+T([(.0, .14), (.0, .08)], .012, 1)+T([(.05, .13), (.04, .08)], .012, 1)
def pose_dessin(I, dessin, y=-.01, M=None, pas=.0006):
    """un dessin posé à plat, vu de -y ; chaque couche passe juste devant celle qu'elle recouvre"""
    mis = []
    with I.dans(M or Matrix.Identity(4)):
        for pts, c in dessin:
            p = Polygon(pts); p = p if p.is_valid else p.buffer(0); bb = p.bounds; k = 0
            for b2, p2, k2 in mis:
                if k2 >= k and bb[0] < b2[2] and b2[0] < bb[2] and bb[1] < b2[3] and b2[1] < bb[3] and p.intersection(p2).area > 1e-6: k = k2+1
            mis.append((bb, p, k)); I.ajoute([(x, y-k*pas, z) for x, z in pts], [list(range(len(pts)))], MA, nu(I, c, .95, 1.05))
def grand_tableau(I, l=3.05, h=1.75):
    """le grand tableau de Margot : la tête de chaque habitant, sur des bouts de papier de toutes les sortes, punaisés comme ça vient"""
    r = I.r
    n = 9; [I.bloc((-l/2+(i+.5)*l/n, -.02, 0), (l/n+.002, .028, h), B, .006, ton=nu(I, '#4a3a32', .85, 1.1)) for i in range(n)]; [I.bloc((0, -.045, s*(h/2)), (l+.16, .07, .1), B, .022, ton=nu(I, 'rouge')) for s in (-1, 1)]; [I.bloc((s*l/2, -.045, 0), (.1, .07, h), B, .022, ton=nu(I, 'rouge')) for s in (-1, 1)]; noms = ['grosbec', 'gaspard', 'melusine', 'victor', 'odette', 'chat', 'anselme', 'iris', 'fortune', 'tim', 'basile', 'farinel', 'silas', 'bastien', 'voisin', 'leo', 'margot']
    cases = [(i, j) for j in range(3) for i in range(6)]; k = 0
    for (i, j), nom in zip(cases, noms):
        x = -l/2+.27+(l-.54)*i/5+u(I, .025); z = h/2-.3-(h-.6)*j/2+u(I, .02); a = u(I, .1); s = r.uniform(.4, .46)*(.8 if nom == 'margot' else 1); M = Matrix.Translation((x, -.036-.0012*(k % 3), z)) @ Matrix.Rotation(a, 4, 'Y'); k += 1
        with I.dans(M):
            pap = r.choice(('papier', 'parchemin', 'kraft', 'creme', '#cfc8b8')); W = [(-.52+u(I, .02), -.55), (-.1, -.56+u(I, .02)), (.52, -.545+u(I, .02)), (.53+u(I, .02), 0), (.515, .56), (0, .565+u(I, .02)), (-.52, .555), (-.53+u(I, .02), .1)]; I.ajoute([(x_*s, 0, z_*s) for x_, z_ in W], [list(range(len(W)))], PA, nu(I, pap, .9, 1)); pose_dessin(I, D.tr(chat_dessin() if nom == 'chat' else tete(nom), 0, .0, 0, s*.98), -.0012, None, .00045)
            I.boule((0, -.012, .52*s), (.011, .009, .011), EM, 1, ton=C[r.choice(('rouge_', 'laiton', 'embleu', 'vert'))])
