"""Bastien Cahot, le charretier. Débrouillard, fauché, jamais rasé ; rien n'est rangé mais il retrouve tout. Chez lui, tout a été une roue, ou le deviendra.
Sa passion : réparer les roues… et les courses de charrettes, dont il parle comme d'une grande affaire. Il a gagné une fois."""
from vie import *
ROUG, CUIR_, PAIL, BLEUC, SUIF = '#9a3f34', '#7a4a2c', '#d2b070', '#46607a', '#e6d8bd'
def roue(I, r=.5, c='miel', n=10, e=.06, fer=True, cassee=(), y=0):
    """une roue de charrette, dans le plan x-z, centre en 0 ; cassee = les rayons qui manquent"""
    m = 7; [I.tube([(math.cos(a)*r, y, math.sin(a)*r) for a in [(i+j/6*.97)/m*tau for j in range(7)]], e*.62, B, nu(I, c), 8) for i in range(m)]; I.tube([(math.cos(a)*(r+e*.55), y, math.sin(a)*(r+e*.55)) for a in [i/34*tau for i in range(34)]], e*.24, ME, nu(I, 'fer'), 6, 0, True) if fer else None; I.rond((0, y-e*1.3, 0), (0, y+e*1.3, 0), r*.17, r*.15, 14, B, ton=nu(I, c, .75, .9)); [I.rond((0, y+s*e*1.31, 0), (0, y+s*e*1.45, 0), r*.09, r*.08, 10, ME, ton=nu(I, 'fer')) for s in (-1, 1)]
    for i in range(n):
        a = i/n*tau+.1; q = .45 if i in cassee else .97; I.tube([(math.cos(a)*r*.14, y, math.sin(a)*r*.14), (math.cos(a)*r*.55*q, y, math.sin(a)*r*.55*q), (math.cos(a)*r*q, y, math.sin(a)*r*q)], [e*.42, e*.34, e*.38 if q > .9 else .004], B, nu(I, c, .9, 1.1), 7)
def roue_mur(I, r=.4, c='miel', n=10, cassee=(), peint=None): roue(I, r, c, n, .05, True, cassee, -.06); peint and [I.tube([(math.cos(a)*r*q, -.095, math.sin(a)*r*q) for a in [i/30*tau for i in range(30)]], .008, MA, C[peint], 5, 0, True) for q in (.93, 1.05)]
def table_roue(I, r=.6, h=.74):
    """la table : une grande roue à plat sur un moyeu, et une vitre de planches"""
    I.rond((0, 0, 0), (0, 0, h-.08), .1, .08, 14, B, ton=nu(I, 'chene')); [I.poutre((0, 0, .1), (math.cos(a)*.42, math.sin(a)*.42, .03), .08, .07, B, .018, ton=nu(I, 'chene')) for a in [i/4*tau+.4 for i in range(4)]]
    with I.dans(T((0, 0, h-.05)) @ R(math.pi/2, 4, 'X')): roue(I, r, 'miel', 12, .06)
    I.tour([(r*.9, h-.045), (r*.9, h-.02), (.003, h-.02)], 30, B, ton=nu(I, 'clair')); 
def lustre_roue(I, r=.52, n=8):
    with I.dans(T((0, 0, -.62)) @ R(math.pi/2, 4, 'X')): roue(I, r, 'chene', 8, .055)
    [I.tube([(math.cos(a)*r, math.sin(a)*r, -.6), (0, 0, -.05)], .008, TI, nu(I, 'lin_'), 5) for a in (.3, 2.4, 4.5)]; I.boule((0, 0, -.04), .03, TI, 1, ton=nu(I, 'lin_'))
    for i in range(n): a = i/n*tau+.1; I.rond((math.cos(a)*r, math.sin(a)*r, -.585), (math.cos(a)*r, math.sin(a)*r, -.585+.07+.03*(i % 3)), .019, .017, 9, CI, ton=C['creme']); O.flamme(I, (math.cos(a)*r, math.sin(a)*r, -.515+.03*(i % 3)), .03)
def fauteuil_charrette(I):
    """le fauteuil : un vieux banc de charrette, deux roues pour accoudoirs, une couverture de cheval"""
    I.bloc((0, 0, .4), (.72, .62, .08), B, .02, ton=nu(I, ROUG)); I.bloc((0, .3, .78), (.76, .06, .7), B, .02, (-.14, 0, 0), ton=nu(I, ROUG)); [I.poutre((s*.3, y, 0), (s*.3, y, .38), .07, .07, B, .016, ton=nu(I, 'chene')) for s in (-1, 1) for y in (-.25, .25)]
    for s in (-1, 1):
        with I.dans(T((s*.42, 0, .42)) @ R(math.pi/2, 4, 'Z')): roue(I, .3, 'gris', 8, .045)
    I.nappe(lambda a, b: ((a-.5)*.62, -.33+.0*b+(.64*min(1, b*1.7) if b < .6 else .6+.09*(b-.6)*1.6), .455+.012*ns(a*5, b*6) if b < .6 else .455+(b-.6)*1.75), 14, 24, TI, lambda a, b: C[SUIF] if int(b*14) % 4 == 0 else C[BLEUC] if int(b*14) % 4 == 2 else nu(I, '#a8794a'))
def etabli_charron(I):
    """le travail en cours : la roue couchée sur son tréteau, trois rayons neufs qui attendent"""
    [I.poutre((math.cos(a)*.32, math.sin(a)*.32, 0), (math.cos(a)*.16, math.sin(a)*.16, .55), .08, .08, B, .018, ton=nu(I, 'gris')) for a in (.5, 2.6, 4.7)]
    with I.dans(T((0, 0, .62)) @ R(math.pi/2+.06, 4, 'X')): roue(I, .58, 'clair', 12, .065, False, (2, 3, 7))
    [I.tube([(-.2+.09*i, -.3, .72), (-.05+.09*i, .3, .725)], .022, B, nu(I, 'miel', 1, 1.15), 8) for i in range(3)]; pose(I, O.marteau, .3, .12, .72, .34, .07, 'miel', rz=.7) if False else I.tube([(.25, -.1, .71), (.42, .22, .71)], .014, B, nu(I, 'miel'), 7); I.bloc((.43, .24, .72), (.12, .07, .07), B, .012, (0, 0, .5), ton=nu(I, 'gris')); [I.nappe(lambda a, b: (x+math.cos(a*7)*.025*(1+b*.2), y+math.sin(a*7)*.025, .004+.014*b), 12, 2, B, nu(I, 'clair', 1, 1.15)) for x, y in [(u(I, .6), u(I, .6)) for _ in range(18)]]
def harnais(I, l=1.2):
    """les colliers, les brides et les grelots"""
    I.bloc((0, -.015, 0), (l, .03, .1), B, .012, ton=nu(I, 'gris'))
    for i, x in enumerate((-l*.36, 0, l*.36)): I.tube([(x, -.02, .0), (x, -.1, .0), (x, -.11, .03)], .013, B, nu(I, 'chene'), 7, 1); c = nu(I, (CUIR_, '#5a3424', '#8a5a34')[i]); I.tube([(x+math.sin(a)*(.15-.03*math.cos(a)), -.08, -.24-math.cos(a)*-.23*1.0) for a in [j/22*tau for j in range(22)]], .034 if i != 1 else .016, CU, c, 9, 0, True); [I.boule((x+math.sin(a)*.17, -.12, -.24+math.cos(a)*.25), .017, ME, 2, ton=C['laiton']) for a in (2.2, 2.7, 3.14, 3.6, 4.1)] if i != 1 else [I.tube([(x-.12, -.08, -.12), (x+.12, -.08, -.12)], .012, CU, c, 6), I.tube([(x-.13, -.08, -.32), (x+.13, -.08, -.32)], .012, CU, c, 6)]
def maquette_charrette(I, c=ROUG, k=1.0, num=1):
    """une petite charrette de course, son numéro peint"""
    I.bloc((0, 0, .09*k), (.11*k, .22*k, .07*k), B, .008, ton=nu(I, c)); I.bloc((0, .01*k, .115*k), (.08*k, .18*k, .05*k), MA, .004, ton=C['sombre'])
    for s in (-1, 1):
        for y, r in ((.05, .065), (-.07, .05)):
            with I.dans(T((s*.075*k, y*k, r*k)) @ R(math.pi/2, 4, 'Z')): I.tube([(math.cos(a)*r*k, 0, math.sin(a)*r*k) for a in [i/14*tau for i in range(14)]], .008*k, B, nu(I, 'miel'), 5, 0, True); [I.tube([(math.cos(a)*r*k, 0, math.sin(a)*r*k), (-math.cos(a)*r*k, 0, -math.sin(a)*r*k)], .004*k, B, nu(I, 'miel'), 4) for a in (0, .8, 1.6, 2.4)]
    [I.tube([(s*.03*k, -.11*k, .08*k), (s*.025*k, -.24*k, .07*k)], .005*k, B, nu(I, 'chene'), 5) for s in (-1, 1)]; V_.pose_dessin(I, D.rond(0, 0, .02*k, SUIF, 12)+[([(-.003*k, -.012*k), (.004*k, -.012*k), (.004*k, .012*k), (-.003*k, .012*k)], 'noir')], -.057*k, T((0, .02*k, .09*k)) @ R(math.pi/2, 4, 'Z'))
def piste(I, l=1.75, p=.95):
    """LA PISTE : le circuit de la course, sur une grande planche, avec ses virages, son pont et ses quatre charrettes"""
    I.bloc((0, 0, .025), (l, p, .05), B, .015, ton=nu(I, 'chene')); f = lambda a: ((.36*l+.05*math.sin(3*a))*math.cos(a), (.34*p+.03*math.cos(2*a))*math.sin(a)+.05*math.sin(2*a)); I.nappe(lambda a, b: ((a-.5)*l*.97, (b-.5)*p*.95, .053), 34, 20, TI, lambda a, b: mel('#7f9a5a', '#94aa68', .5+ns(a*8, b*6))); n = 60; P_ = [f(i/n*tau) for i in range(n)]
    N_ = [(lambda t: (-t[1], t[0]))(((P_[(i+1) % n][0]-P_[i-1][0])/math.hypot(P_[(i+1) % n][0]-P_[i-1][0], P_[(i+1) % n][1]-P_[i-1][1]), (P_[(i+1) % n][1]-P_[i-1][1])/math.hypot(P_[(i+1) % n][0]-P_[i-1][0], P_[(i+1) % n][1]-P_[i-1][1]))) for i in range(n)]; w = .07; I.ajoute([(P_[i][0]+s*N_[i][0]*w, P_[i][1]+s*N_[i][1]*w, .058) for i in range(n) for s in (-1, 1)], [[2*i+1, 2*((i+1) % n)+1, 2*((i+1) % n), 2*i] for i in range(n)], MA, nu(I, '#b5946a')); [I.boule((P_[i][0]+s*N_[i][0]*(w+.012), P_[i][1]+s*N_[i][1]*(w+.012), .062), .009, EM, 1, ton=C['rouge_' if (i//2) % 2 else 'creme']) for i in range(0, n, 1) for s in (-1, 1)]
    for i, (c, k) in enumerate(((ROUG, 3), (BLEUC, 7), ('#d9a23c', 12), ('#5f8a5a', 20))): x, y = P_[k]; q = math.atan2(N_[k][1], N_[k][0]); pose(I, maquette_charrette, x+N_[k][0]*.025*(-1)**i, y+N_[k][1]*.025*(-1)**i, .058, c, .55, rz=q-math.pi/2+math.pi/2)
    x, y = P_[0]; [I.rond((x+s*.1, y, .05), (x+s*.1, y, .27), .008, .007, 7, B, ton=nu(I, 'miel')) for s in (-1, 1)]; I.nappe(lambda a, b: (x-.1+.2*a, y, .27-.05*b), 8, 2, TI, lambda a, b: C['noir'] if (int(a*8)+int(b*2)) % 2 else C['creme']); [I.tour([(.035, 0), (.0, .1)], 7, MA, (x_, y_, .055), ton=nu(I, '#4f7a44')) for x_, y_ in ((-.05, .05), (.06, -.03), (-.12, -.02), (-.78, .38), (.78, -.36), (.76, .38), (-.8, -.35))]
def coupe(I): I.tour([(.07, 0), (.075, .02), (.025, .04), (.02, .09), (.07, .13), (.09, .2), (.095, .24), (.085, .24), (.07, .16), (.003, .12)], 20, ME, ton=C['laiton']); [I.tube([(s*.085, 0, .22), (s*.14, 0, .21), (s*.13, 0, .15), (s*.065, 0, .13)], .008, ME, C['laiton'], 6, 2) for s in (-1, 1)]; V_.pose_dessin(I, D.etoile(.03, ROUG, 5), -.088, T((0, 0, .19)))
import objets3 as O3
def charrettes_en_cours(I):
    """les petites charrettes qu'il taille le soir pour les enfants du village : trois finies, une en morceaux"""
    [pose(I, O3.charrette_jouet, x, y, 0, k, rz=a) for x, y, k, a in ((-.62, .12, 1.25, .2), (-.3, .2, 1.0, -.3), (.62, .16, 1.35, .15))]; [I.rond((x, y, .002), (x, y, .018), .05, .05, 14, B, ton=nu(I, '#a98a62')) for x, y in ((-.02, -.05), (.1, -.12), (.07, .06))]; I.bloc((.3, -.1, .012), (.24, .13, .02), B, .005, (0, 0, .3), ton=nu(I, '#8f6d49')); pose(I, O.couteau, .1, -.3, 0, rz=1.2); [I.boule((u(I, .5), -.1+u(I, .22), .004), (.022, .008, .004), MA, 1, .1, ton=nu(I, '#d0b483')) for _ in range(26)]; pose(I, O3.bete_bois, -.62, -.22, 0, 1.2, 0, rz=.6); pose(I, O.bougie, .82, .28, 0, .13, .02)
def salle(b, I):
    S, A, X, Y, H = debut(b, I, 'bastien', 1.4, [(-.3, -.5), (.2, 1.2), (-1.3, 1.4)]); r = I.r
    coque(S, ('planches', '#8a6d4c'), '#3f2e22', '#a5805a', {'v':'#4f6b80', 'g':'#a5805a', 'd':'#8f4a3a', 'a':'#4f6b80'}, '#5a4030', .7, '#4f3a2a', '#97784e', (-1.2, 1.2), .95, 3, .14, solives=('#5f4a36', '#6a5038', '#574230'))
    frises(S, 'avgd', .7, lambda I, L: D.filet(I, L, 0, .03, PAIL, v=.012)); frises(S, 'avgd', 2.2, suite((roue_dessin(.085, PAIL), D.tr(roue_dessin(.055, SUIF), 0, -.03), D.tr(D.fer_cheval(.05, PAIL), 0, 0)), .33)); frises(S, 'avgd', .38, suite((D.trait([(-.12, -.02), (-.05, .015), (.02, -.015), (.1, .02)], .016, PAIL, 3), D.trait([(-.1, .02), (0, -.02), (.12, .015)], .016, PAIL, 3)), .3))
    S.contre('g', .1, cheminee_u, 1.6, .82, H, 1.5, H-.06, .74, '#a8937a', '#3f2e22', n='#cheminee'); S.monte(-X+1.15, .1, .8, 30, (1, .5, .2))
    S.sol(etabli_charron, 1.6, .55, 0, 1.3, 1.3, .85, nom='roue en reparation'); S.sol(table_roue, -.55, -1.35, 0, 1.25, 1.25, .8, nom='table roue'); [S(f, -.55+x, -1.35+y, .725, a, *k) for f, x, y, a, *k in ((O3.osselets, -.22, .1, 0), (O.des, .1, -.2, 0), (O.chope, .3, .1, 60, 'gres', 'embleu', .04, .09), (O.pain, .05, .25, 30), (O.bougie, .0, .0, 0, .12, .02))]; S.sol(O.tabouret_u, -1.42, -1.55, 0, .36, .36, .5, nom='tabouret'); S.sol(O.tabouret_u, -.35, -2.3, 0, .36, .36, .5, nom='tabouret')
    S.contre('v', -.0, O.table_u, 1.9, 1.05, .72, 1.85, 1.0, .68, centre=True, n='table des charrettes'); S(charrettes_en_cours, 0, Y-.56, .69, 0); S.monte(0, Y-.9, 1.6, 10, W_); S.contre('v', -2.38, lit_u, 1.15, 1.85, 1.1, 1.05, 1.78, (BLEUC, SUIF, ROUG), centre=True, n='lit'); S(tas_linge, -1.45, 1.15, .004, 0, .3, (BLEUC, SUIF, CUIR_, ROUG), 6)
    S.sol(fauteuil_charrette, -1.05, .65, 60, .98, .9, 1.15, nom='fauteuil de charrette') if False else S.contre('d', -1.45, O.coffre, 1.1, .5, .5, 1.05, .46, .44, True, 'gris', centre=True); S.sol(fauteuil_charrette, 2.35, 2.05, -40, .98, .85, 1.15, nom='fauteuil de charrette'); S(lustre_roue, .5, -.45, H-.22, 0, .5); S.lum.append(((.5, -.45, H-1.2), 26, W_))
    for (nom, t), z, rr, c, n, k, p_ in ((('a', .2), 1.55, .5, 'miel', 12, (3,), 'rouge_'), (('d', 1.35), 1.6, .42, 'gris', 10, (), None), (('g', 1.75), 1.6, .46, 'chene', 10, (1, 6), 'souci'), (('d', -1.3), 1.65, .36, 'clair', 8, (), 'embleu'), (('v', 0), 1.75, .4, 'rouge', 10, (), 'creme'), (('a', -2.45), 1.6, .36, 'miel', 8, (2, 3, 4), None), (('g', -1.2), 1.7, .28, 'brun', 8, (), None)): S.place([(nom, t)], (z, 1.45, 1.75), roue_mur, 2*rr+.1, rr+.05, rr+.05, rr, c, n, k, p_)
    S.place([('g', -2.6), ('a', 2.6), ('d', 2.3)], (1.85, 1.75), harnais, 1.15, .62, .1, 1.1); menage_u(S, 'a', 2.55); S.rideaux((SUIF, BLEUC)); PT = [(O3.charrette_jouet, .16, .9), (O3.bete_bois, .1, 1.1, 0), (O3.gourde, .11), (O3.toupie, .06), (O.fer, .1, .7), (O.chope, .08, 'gres', 'embleu', .04, .09), (O.pot, .09, .07, .16, 'gres', None), (O.bougie, .07, .1, .02), (O.pain, .13, .2, .05), (O.sachet, .07, .05, .1), (O.pile_bols, .1, 3, .07), (M2.lingots, .01) if False else (O.rouleau, .18, .3, .025, 'rouge_')]
    S.bords(('boites', 'gres', 'paniers', 'vides', 'bocaux'), PT, ('etagere', 'etagere', 'armoire'), ('coffre', 'tonneaux', 'banc', 'commode'), cols=(BLEUC, ROUG, SUIF)); S.comble(('gres', 'boites', 'paniers', 'vides'), maxi=22); S.coins([(tas_rayons, .7, .4, 1.3), (tas_linge, .5, .45, .2, .22, (CUIR_, SUIF, BLEUC)), (O.panier, .42, .42, .3, .18, .22, True, 'racine'), (roue_appuyee, 1.0, .3, 1.0), (O.sabots, .3, .3, .12), (roue_appuyee, .8, .3, .85, .36, 'gris', (2,))])
    S.milieu([(O3.quilles, .85, .9, .4), (roue_debout, .75, .3, .8), (O.seau, .36, .36, .35, .14, .26, True), (tas_rayons, .7, .4, .6, True)], .5); S.pend([(O.casserole, .4, .12), (ail, .5, 7), (corde_roulee, .4, .12), (panier_pendu, .5, .14, .12), (corde_roulee, .4, .1, 'cuir')], 10)
    S(D.peau, .2, .75, .004, 100, 1.35, 1.0, '#6a4a34', '#c9b48f') if False else S(tapis_u, .15, .55, .004, 0, .95, 1.35, (ROUG, SUIF, BLEUC, PAIL)); lampes(S, ((-1.7, 1.6, 18), (2.1, -.6, 18), (1.7, 1.5, 18)), .085, .28); S.jour(8); return rends(S, A)
def roue_dessin(r, c): return [([(math.cos(a0)*r, math.sin(a0)*r), (math.cos(a1)*r, math.sin(a1)*r), (math.cos(a1)*r*.8, math.sin(a1)*r*.8), (math.cos(a0)*r*.8, math.sin(a0)*r*.8)], c) for a0, a1 in ((i/14*tau, (i+1)/14*tau) for i in range(14))]+sum((D.trait([(0, 0), (math.cos(a)*r*.85, math.sin(a)*r*.85)], r*.12, c, 1) for a in [i/6*tau for i in range(6)]), [])+D.rond(0, 0, r*.2, c, 8)
def roue_appuyee(I, r=.45, c='chene', k=(4, 5)):
    with I.dans(T((0, .02, r+.04)) @ R(-.16, 4, 'X')): roue(I, r, c, 10, .055, True, k)
def roue_debout(I):
    [I.bloc((s*.2, 0, .04), (.08, .28, .08), B, .015, ton=nu(I, 'gris')) for s in (-1, 1)]
    with I.dans(T((0, 0, .4))): roue(I, .33, 'rouge', 8, .05)
def tas_rayons(I, couche=False): [I.tube([(-.3+.0*i, u(I, .14), .025+.045*(i//5)), (.3, u(I, .14), .025+.045*(i//5))], .021, B, nu(I, ('clair', 'miel', 'gris')[i % 3]), 7) for i in range(14)] if couche else [I.tube([(-.28+.05*i, -.12+u(I, .05), .0), (-.26+.05*i+u(I, .03), .16, 1.1+u(I, .08))], .021, B, nu(I, ('clair', 'miel', 'gris')[i % 3]), 7) for i in range(11)]
