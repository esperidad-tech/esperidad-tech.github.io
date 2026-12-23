"""L'étage de la taverne : chez Margot. En bas elle range pour les autres ; ici, c'est un joyeux bazar. Elle observe les visages toute la journée et les dessine le soir ; elle garde un souvenir de chaque fête du village."""
from salles import *
import objets as O, objets2 as M2, deco as D, visages as V_, trophees as Tr
def lit_clos(I, l=2.2, p=1.3, h=2.12):
    """un lit-armoire de bois sculpté ; on se glisse dedans par une grande ouverture ; le dos en y = 0"""
    c = '#6b3328'; n = 8; [I.bloc((-l/2+(i+.5)*l/n, -.02, h/2), (l/n+.002, .04, h), B, .008, ton=nu(I, c, .6, .75)) for i in range(n)]; [I.bloc((s*l/2, -p/2, h/2), (.06, p, h), B, .016, ton=nu(I, c)) for s in (-1, 1)]; [I.bloc((0, -p/2-.02, z), (l+.14, p+.12, .08), B, .02, ton=nu(I, c, .85, 1)) for z in (h, )]
    for s in (-1, 1): O.poutre_tordue(I, (s*l/2, -p, .0), (s*(l/2), -p, h), .13, .13, c, .8, 7, False)
    I.bloc((0, -p, .3), (l-.08, .06, .56), B, .016, ton=nu(I, c)); [I.bloc((s*l*.38, -p, h*.62), (l*.2, .05, h*.62), B, .014, ton=nu(I, c)) for s in (-1, 1)]; k = 12; [I.bloc((-l*.29+(i+.5)*l*.58/k, -p, h*.86+.09*(1-math.sin((i+.5)/k*math.pi))*-1+.06), (l*.58/k+.003, .05, h*.2+.16*(1-math.sin((i+.5)/k*math.pi))), B, .008, ton=nu(I, c)) for i in range(k)]
    [V_.pose_dessin(I, D.tr(G, 0, 0, 0, 1), -p-.028, T((x, 0, z))) for x, z, G in ((-l*.38, h*.62, D.coeur(.13, '#d98a5a')+D.coeur(.08, '#8f3b30')), (l*.38, h*.62, D.coeur(.13, '#d98a5a')+D.coeur(.08, '#8f3b30')), (0, .3, D.trait([(-.7, 0), (-.45, .09), (-.2, -.05), (0, .08), (.2, -.05), (.45, .09), (.7, 0)], .022, '#d98a5a', 5)+D.etoile(.07, '#e6bd55', 6)))]
    I.bloc((0, -p/2, .5), (l-.12, p-.12, .22), TI, .06, ton=C['creme']); ph = u(I, 5); K = [[I.r.choice(('#8f3b30', '#3f6a6c', '#c98a5a', '#5a4a6a', '#a9b08a')) for _ in range(9)] for _ in range(6)]
    I.nappe(lambda a, b: (-l*.3+a*(l*.72)+.05*math.sin(b*7+ph), -.1-b*(p+.34 if a > .3 else p*.86), (.64+.07*math.sin(a*11+ph)*math.sin(b*8)+.05*math.sin(a*5+b*9)) if b < .74 or a <= .3 else .64-(b-.74)*1.35), 34, 26, TI, lambda a, b: K[int(b*6)][int(a*9)] and mel(K[int(b*6)][int(a*9)], 'creme', .12+.1*((int(a*34)+int(b*26)) % 2)), tu=l, tv=p)
    for x, y, a, c2, l_ in ((-l*.38, -.38, .2, 'camo', .6), (-l*.36, -.82, -.3, '#c98a5a', .5), (-l*.22, -.62, .7, '#3f6a6c', .44)):
        with I.dans(T((x, y, .63)) @ R(a, 4, 'Z') @ R(-.5, 4, 'Y')): O.coussin(I, l_*.7, l_, .17, mel(c2, 'creme', .12))
    I.nappe(lambda a, b: (l*.29-.06-a*.26, -p-.045-.02*math.sin(a*tau*3), h*.86-b*(h*.5)), 16, 14, TI, lambda a, b: mel('#3f6a6c', 'creme', .1 if int(a*16) % 4 else .5)); I.tube([(-l*.3, -p-.05, h*.86), (l*.3, -p-.05, h*.86)], .012, B, nu(I, 'miel'), 8)
def fauteuil_tonneau(I):
    """un fauteuil taillé dans un vieux tonneau"""
    n = 22; r, h = .4, .92; L = [(k, i) for k in range(6) for i in range(n)]; H = lambda i: h if .18 < ((i/n) % 1) < .82 else .46; R_ = lambda t: r*(.9+.16*math.sin(t*math.pi)); vs = []
    for e in (0, .035):
        for k in range(6): vs += [(math.sin(i/n*tau)*(R_(k/5)-e), -math.cos(i/n*tau)*(R_(k/5)-e), .02+(H(i)-.02)*k/5) for i in range(n)]
    f = [[e*6*n+k*n+i, e*6*n+k*n+(i+1) % n, e*6*n+(k+1)*n+(i+1) % n, e*6*n+(k+1)*n+i] for e in (0, 1) for k in range(5) for i in range(n)]+[[5*n+i, 5*n+(i+1) % n, 11*n+(i+1) % n, 11*n+i] for i in range(n)]; do = [nu(I, 'chene', .8, 1.15) for _ in range(n)]; I.ajoute(vs, f, B, [do[i] for e in (0, 1) for k in range(5) for i in range(n)]+do, True)
    for z in (.1, .36): I.tour([(R_(z/.9)+.004, 0), (R_(z/.9)+.012, .0), (R_(z/.9)+.014, .035), (R_(z/.9)+.004, .035)], 24, ME, (0, 0, z), ton=nu(I, 'fer'), anneau=True)
    I.tour([(r*.9, 0), (.003, .0)], 20, B, (0, 0, .36), ton=nu(I, 'chene'))
    with I.dans(T((0, -.02, .36))): O.coussin(I, .62, .6, .18, '#8f3b30')
    with I.dans(T((0, .2, .56)) @ R(1.15, 4, 'X')): O.coussin(I, .5, .42, .16, mel('#3f6a6c', 'creme', .15))
def table_fut(I, r=.34, h=.62): O.tonneau(I, r*.82, h-.03, 'rouge', False, False); I.tour([(r*1.25, 0), (r*1.28, .02), (r*1.22, .04), (.003, .042)], 20, B, (0, 0, h-.035), ton=nu(I, 'chene'))
def baignoire(I, l=1.65, p=.82, h=.62):
    """la grande cuve de bain en douves, pleine de mousse"""
    n = 30; S = lambda a, k: (math.cos(a)*l/2*k, math.sin(a)*p/2*k); vs = [(*S(i/n*tau, k), z) for k, z in ((.86, .05), (1.0, h), (.93, h), (.8, .09)) for i in range(n)]; do = [nu(I, 'miel', .75, 1.05) for _ in range(n)]; I.ajoute(vs, [[j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i] for j in range(3) for i in range(n)]+[[3*n+i for i in range(n)], list(range(n))[::-1]], B, do*3+[do[0], do[0]], True)
    for z in (.16, .46): k = .86+.14*(z-.05)/(h-.05); I.tube([(*S(i/n*tau, k+.012), z) for i in range(n)], .014, ME, nu(I, 'cuivre', .8, 1), 6, 0, True)
    [I.poutre((x*l*.3, y*p*.28, .0), (x*l*.3, y*p*.28, .07), .1, .1, B, .02, ton=nu(I, 'brun')) for x in (-1, 1) for y in (-1, 1)]; I.ajoute([(*S(i/n*tau, .92), h*.78) for i in range(n)], [list(range(n))], LI, mel('#7fb0bd', 'creme', .5)); [I.boule((math.cos(i*2.4)*l*.42*math.sqrt(i/60), math.sin(i*2.4)*p*.42*math.sqrt(i/60), h*.8), I.r.uniform(.03, .085), CI, 2, ton=nu(I, 'creme', .95, 1)) for i in range(2, 60)]
    with I.dans(T((l*.34, 0, h+.004))): O.torchon(I, .4, .5, .4) if False else None
    I.bloc((0, 0, h+.02), (.2, p+.14, .028), B, .01, ton=nu(I, 'chene')); I.bloc((.02, -.12, h+.05), (.1, .06, .035), CI, .014, ton=nu(I, 'souci', .8, .9)); I.boule((-.02, .14, h+.07), (.06, .045, .04), OS, 2, .3, ton=nu(I, 'jaune', .8, .95))
def linge_etendu(I, a, b, Q=('bas', 'chemise', 'torchon', 'jupon', 'bas', 'fichu', 'chemise')):
    """la corde à linge tendue d'un poteau à l'autre"""
    P_ = D.chute(a, b, .1, 2*len(Q)); I.tube(P_, .006, TI, C['lin_'], 5); d = (Vector(b)-Vector(a)).normalized(); w = Vector((-d.y, d.x, 0)); r = I.r
    for i, q in enumerate(Q):
        o = P_[2*i+1]; k = r.choice(('creme', '#8f3b30', '#3f6a6c', '#c98a5a', 'camo', '#5a4a6a')); ph = u(I, 5); F = lambda L_, H_, f, col: I.nappe(lambda s, t: o+d*((s-.5)*L_*f(t))+w*(.018*math.sin(s*tau*2+ph)*(.4+t))-Vector((0, 0, t*H_)), 12, 12, TI, col); [I.bloc(tuple(o+d*x+Vector((0, 0, .0))), (.014, .02, .06), B, .003, ton=nu(I, 'miel')) for x in (-.09, .09)]
        if q == 'torchon': F(.36, .5, lambda t: 1, lambda s, t: C['rouge_'] if int(s*12) in (1, 10) or int(t*12) == 10 else C['creme'])
        elif q == 'jupon': F(.42, .72, lambda t: .7+.75*t, lambda s, t: mel(k, 'creme', .15) if t < .85 else C['creme'])
        elif q == 'chemise': F(.4, .66, lambda t: 1.75 if t < .24 else 1, lambda s, t: mel('creme', k, .12))
        elif q == 'fichu': F(.5, .42, lambda t: 1-.92*t, lambda s, t: mel(k, 'creme', .1) if (int(s*12)+int(t*12)) % 5 else C['creme'])
        else: [I.tube([o+d*x-Vector((0, 0, .0)), o+d*x-Vector((0, 0, .28))+w*.01, o+d*(x+.0)-Vector((0, 0, .44)), o+d*(x+.09)-Vector((0, 0, .5))], [.04, .036, .04, .025], TI, nu(I, k), 9, 3) for x in (-.09, .06)]
def masque(I, k=0):
    """les masques des fêtes : renard, hibou, soleil, loup, coq"""
    k %= 5; c = ('#c9682e', '#7a5a3c', '#d9a441', '#6f7a86', '#a8352c')[k]; I.boule((0, -.05, 0), (.13, .055, .15), PA, 3, .03, ton=nu(I, c)); [I.boule((s*.05, -.102, .02), (.026, .012, .018), MA, 2, ton=C['noir']) for s in (-1, 1)]; f = lambda p, d, L, l, q: O.feuille(I, p, d, L, l, q, PA, (0, -1, 0), 0)
    if k in (0, 3): I.boule((0, -.12, -.055), (.045, .07, .04), PA, 2, ton=nu(I, 'creme' if k == 0 else '#9aa4ae')); I.boule((0, -.185, -.045), (.018, .014, .014), EM, 1, ton=C['noir']); [f((s*.075, -.05, .1), (s*.35, 0, 1), .13, .075, c) for s in (-1, 1)]
    elif k == 1: [f((math.cos(a)*.1, -.05, .02+math.sin(a)*.12), (math.cos(a), -.1, math.sin(a)), .11, .045, ('#7a5a3c', '#b89468', '#5a4030')[i % 3]) for i, a in enumerate([j/22*tau for j in range(22)])]; I.boule((0, -.12, -.03), (.02, .035, .032), EM, 1, ton=C['souci']); [I.tour([(.04, 0), (.05, .004), (.03, .008)], 14, PA, (0, 0, 0), ton=C['creme']) for _ in ()]
    elif k == 2: [f((math.cos(a)*.12, -.04, math.sin(a)*.14), (math.cos(a), 0, math.sin(a)), .12 if i % 2 else .08, .05, 'souci' if i % 2 else 'jaune') for i, a in enumerate([j/16*tau for j in range(16)])]; I.tube([(-.05, -.1, -.05), (0, -.107, -.075), (.05, -.1, -.05)], .006, MA, C['brun'], 6, 3)
    else: [f((.02*i-.04, -.05, .13), (.3*i-.5, 0, 1), .1, .05, 'rouge_') for i in range(5)]; f((0, -.1, -.01), (0, -.8, -.5), .1, .05, 'jaune'); [f((s*.02, -.09, -.08), (s*.2, -.1, -1), .08, .04, 'rouge_') for s in (-1, 1)]
    [I.nappe(lambda a, b, s=s: (s*(.12+.03*b+.01*math.sin(b*8))+(a-.5)*.022, -.03-.012*math.sin(b*9), .02-b*.3), 2, 9, TI, C[('rouge_', 'embleu', 'souci', 'vert', 'creme')[(k+(s > 0)) % 5]]) for s in (-1, 1)]
def vielle(I):
    """la vielle à roue des soirs de fête"""
    P_ = [(-.3, .0), (-.24, .11), (-.05, .155), (.13, .12), (.25, .1), (.29, 0), (.25, -.1), (.13, -.12), (-.05, -.155), (-.24, -.11)]; n = len(P_); I.ajoute([(x, y, z) for z in (.0, .11) for x, y in P_], [list(range(n))[::-1], [n+i for i in range(n)]]+[[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)], B, nu(I, 'miel')); I.bloc((.03, 0, .13), (.36, .075, .045), B, .012, ton=nu(I, 'rouge')); I.bloc((.4, 0, .07), (.2, .07, .06), B, .014, ton=nu(I, 'rouge')); I.rond((-.13, -.012, .1), (-.13, .012, .1), .085, .085, 20, B, ton=nu(I, 'clair')); I.tube([(-.3, 0, .06), (-.38, 0, .06), (-.38, .08, .06), (-.42, .08, .06)], .008, ME, C['laiton'], 7); I.boule((-.44, .08, .06), .02, B, 1, ton=C['noir']); [I.bloc((-.09+.032*i, -.05, .125), (.018, .035, .02), B, .004, ton=C['creme'] if i % 2 else C['noir']) for i in range(9)]
    [I.tube([(-.25, y, .115), (.38, y*.5, .105)], .0018, ME, C['laiton'], 4) for y in (-.05, .05, .065)]
def tambour(I, r=.21, h=.3): n = 18; I.tour([(r, .0), (r, h)], n, B, ton=[nu(I, '#8f3b30' if i % 2 else '#d9b56a', .9, 1.05) for i in range(n)]+[C['creme']]*(n+2)); [I.tour([(r+.002, 0), (r+.016, .004), (r+.016, .035), (r+.002, .038)], 24, B, (0, 0, z), ton=nu(I, 'chene'), anneau=True) for z in (0, h-.04)]; I.tour([(r*.99, 0), (.003, .006)], 22, CU, (0, 0, h), ton=nu(I, 'creme')); [I.tube([(math.cos(i/9*tau)*(r+.012), math.sin(i/9*tau)*(r+.012), .03), (math.cos((i+.5)/9*tau)*(r+.012), math.sin((i+.5)/9*tau)*(r+.012), h-.03), (math.cos((i+1)/9*tau)*(r+.012), math.sin((i+1)/9*tau)*(r+.012), .03)], .005, TI, C['creme'], 4) for i in range(9)]; [I.tube([(-.12, y, h+.02), (.12, -y*.4, h+.022)], [.007, .009], B, nu(I, 'miel'), 7) for y in (-.05, .06)]
def malle_fetes(I, l=1.15, p=.58, h=.5):
    """la malle ouverte des fêtes : guirlandes, lanternes de papier, couronnes de carton"""
    c = '#3f5f5c'; [I.bloc((0, s*(p/2-.015), h/2), (l, .03, h), B, .012, ton=nu(I, c)) for s in (-1, 1)]; [I.bloc((s*(l/2-.015), 0, h/2), (.03, p, h), B, .012, ton=nu(I, c)) for s in (-1, 1)]; I.bloc((0, 0, .04), (l-.04, p-.04, .05), B, .01, ton=nu(I, c, .6, .7)); [I.tube([(s*l*.3, -p/2-.01, .02), (s*l*.3, -p/2-.01, h)], .02, CU, nu(I, 'cuirf'), 7) for s in (-1, 1)]
    with I.dans(T((0, p/2, h)) @ R(-1.3, 4, 'X')): [I.bloc((0, -p*(i+.5)/5, .03+.06*math.sin((i+.5)/5*math.pi)), (l+.02, p/5+.012, .035), B, .012, ton=nu(I, c, .85, 1.05)) for i in range(5)]
    I.bloc((0, 0, h*.62), (l-.08, p-.08, .1), TI, .04, ton=nu(I, '#8f3b30')); D.fanions(I, (-l*.4, -.1, h+.05), (l*.35, .05, h+.06), 7, .02, ('jaune', 'rouge_', '#3f6a6c', 'creme'), .12, .12) if False else None
    for x, y, r_, k in ((-.33, .03, .12, 'souci'), (-.08, -.08, .1, 'rouge_'), (.14, .08, .13, '#3f6a6c')): I.tour([(r_*.5, 0), (r_, r_*.8), (r_, r_*1.1), (r_*.5, r_*1.9)], 12, PA, (x, y, h*.62), ton=[nu(I, mel(k, 'creme', .1 if i % 2 else .6)) for _ in range(3) for i in range(12)]+[C['noir']]*14, irr=.03)
    n = 7; I.ajoute([(.38+math.cos(i/14*tau)*.1, -.05+math.sin(i/14*tau)*.1, h*.68+(.13 if i % 2 else .06)) for i in range(14)]+[(.38+math.cos(i/14*tau)*.1, -.05+math.sin(i/14*tau)*.1, h*.64) for i in range(14)], [[i, (i+1) % 14, 14+(i+1) % 14, 14+i] for i in range(14)], PA, nu(I, 'jaune')); D.guirlande(I, (-l*.45, -p/2-.015, h+.0), (l*.1, -p/2-.02, h-.0), .16, ('rouge_', 'jaune', 'creme'), 'sauge', .04)
def gros_chien(I, c='#8a6a4a'):
    """son vieux chien, qui dort de tout son long"""
    b = lambda p, r_, n=3: I.boule(p, r_, TI, n, .03, ton=nu(I, c, .9, 1.05)); b((0, 0, .15), (.4, .2, .16)); b((-.28, -.02, .16), (.2, .19, .15)); b((.44, -.06, .13), (.14, .12, .11)); b((.57, -.1, .09), (.09, .07, .06)); I.boule((.65, -.115, .105), (.022, .022, .018), EM, 1, ton=C['noir']); [I.boule((.42, -.06+s*.12, .13), (.075, .025, .1), TI, 2, ton=nu(I, c, .55, .65)) for s in (-1, 1)]; [I.tube([(x, -.12, .07), (x+.14, -.25, .045), (x+.28, -.27, .04)], [.06, .045, .045], TI, nu(I, c), 9, 2) for x in (-.36, .2)]; I.tube([(-.46, .04, .12), (-.6, .12, .06), (-.66, .26, .035)], [.045, .035, .012], TI, nu(I, c), 8, 3); I.nappe(lambda s, t: (-.12+(s-.5)*.44, math.cos(t*math.pi)*-.212, .152+math.sin(t*math.pi)*.176), 6, 12, TI, lambda s, t: C['#8f3b30'] if (int(s*6)+int(t*12)) % 2 else C['creme']) if False else None; [I.tube([(.56, -.1+s*.045, .135), (.585, -.115+s*.05, .13)], .004, MA, C['noir'], 5) for s in (-1, 1)]
def penderie(I, l=1.5, h=1.75):
    """la penderie sans portes, qui déborde"""
    c = 'gris'; [I.poutre((s*l/2, y, .001), (s*l/2+u(I, .02), y, h), .07, .07, B, .014, ton=nu(I, c)) for s in (-1, 1) for y in (-.06, -.5)]; O.planche(I, -l/2-.04, l/2+.04, -.56, 0, h+.03, .035, c, 2); I.bloc((0, -.28, .16), (l-.05, .46, .03), B, .01, ton=nu(I, c)); I.tube([(-l/2, -.28, h-.12), (0, -.28, h-.135), (l/2, -.28, h-.12)], .018, B, nu(I, 'miel'), 8, 3); r = I.r
    for i in range(9):
        x = -l*.43+l*.86*i/8+u(I, .02); k = mel(('#8f3b30', '#3f6a6c', '#c98a5a', '#5a4a6a', 'camo', '#7a3a4a', '#6f7f5a', '#b5714a', '#4a4a58')[i], 'creme', .08); L_ = r.uniform(.75, 1.2); ph = u(I, 5); a0 = u(I, .25); I.nappe(lambda s, t: (x+.028*math.sin(s*tau*1.5+ph)*(.5+t)+a0*.1*t, -.28+(s-.5)*(.36+.1*t)*(.75 if t < .12 else 1), h-.15-.05*abs(s-.5)*(t < .1)-t*L_), 12, 14, TI, lambda s, t: C['creme'] if int(t*14) in (12,) and i % 2 else k)
    [O.panier(I, .15, .2, False, 'miel') for _ in ()]; 
    for i, x in enumerate((-.5, -.12, .28, .56)):
        with I.dans(T((x*l*.8, -.28, .18)) @ R(u(I, .4), 4, 'Z')): (O.sabots(I) if i % 2 == 0 else [I.tube([(s*.05, .05, .2), (s*.05, .04, .05), (s*.05, -.07, .035)], [.045, .042, .035], CU, nu(I, ('cuir', '#5a2f28')[i % 2]), 9, 3) for s in (-1, 1)])
    for x, k in ((-.45, 0), (.0, 1), (.42, 2)):
        with I.dans(T((x*l*.8, -.28, h+.05))): (I.tour([(.19, 0), (.2, .008), (.11, .018), (.1, .1), (.05, .125), (.003, .13)], 20, TI, ton=nu(I, '#7a3a4a'), irr=.06) if k == 0 else boite(I, .38, .32, .2, 'rouge') if k == 1 else I.tour([(.15, 0), (.17, .05), (.16, .16), (.003, .17)], 18, OS, ton=nu(I, 'miel')))
def chopes_du_monde(S, y0, y1, zs):
    """sa collection : une chope par voyageur, jamais deux pareilles, pendues à des chevilles"""
    I = S.I; r = I.r; m = mur_de(S, 'd')
    for z in zs:
        with I.dans(m['M'] @ T((-(y0+y1)/2, -.024, S.P.z+z))), I.obj('ratelier a chopes'): L = y1-y0; I.bloc((0, -.025, 0), (L, .045, .13), B, .016, ton=nu(I, r.choice(('chene', 'sombre', 'rouge')))); n = int(L/.19); [I.rond((-L/2+.1+(L-.2)*i/(n-1), -.045, .0), (-L/2+.1+(L-.2)*i/(n-1), -.13, .03), .011, .013, 7, B, ton=nu(I, 'miel')) for i in range(n)]
        for i in range(n):
            with I.dans(m['M'] @ T((-(y0+y1)/2-L/2+.1+(L-.2)*i/(n-1), -.13, S.P.z+z-.035)) @ R(u(I, .3), 4, 'Y')), I.obj('chope'): chope_unique(I)
def chope_unique(I):
    """pendue par son anse ; la forme, la taille et les couleurs changent à chaque fois"""
    r = I.r; q = O.unique(I, 'chope de voyageur', f=('droite', 'ronde', 'evasee', 'tour'), c=('gres', 'creme', 'embrun', 'emvert', 'embleu', '#8f3b30', '#3f6a6c', 'laiton', '#6f7a86', '#c98a5a'), d=('bande', 'points', 'zigzag', 'coeur', 'rien', 'deux'), h=(.09, .11, .13)); h, R_ = q['h'], .042; pr = {'droite':(1, 1, 1), 'ronde':(.8, 1.2, .85), 'evasee':(.75, .9, 1.2), 'tour':(1.15, .95, .85)}[q['f']]; m = ME if q['c'] in ('laiton', '#6f7a86') else EM; c2 = r.choice(('creme', 'embleu', 'rouge_', 'souci')) if q['c'] != 'creme' else r.choice(('embleu', 'rouge_', 'emvert'))
    with I.dans(T((0, 0, -.055)) @ R(math.pi/2, 4, 'Y') @ T((0, 0, -h/2))):
        w = lambda t: R_*(pr[0]*(1-t)**2+2*pr[1]*t*(1-t)+pr[2]*t*t); n = 16; I.tour([(w(t), .002+h*t) for t in (0, .2, .4, .6, .8, 1)]+[(w(1)*.88, h), (w(.1)*.85, .012)], n, m, ton=[nu(I, c2 if q['d'] == 'bande' and k == 2 or q['d'] == 'deux' and k in (1, 3) or q['d'] == 'zigzag' and (i+k) % 4 == 0 and k < 5 or q['d'] == 'points' and i % 3 == 0 and k in (1, 3) else q['c'], .95, 1.05) for k in range(7) for i in range(n)]+[C[q['c']]]*(n+2), lisse=True); I.tube([(-w(.8), 0, h*.8), (-w(.5)-.035, 0, h*.72), (-w(.5)-.036, 0, h*.35), (-w(.25), 0, h*.24)], .0075, m, nu(I, q['c'], .85, 1), 7, 3)
def chambre(U, b, I):
    I.T = Matrix.Identity(4); r = I.r; S = Salle(I, b, U); w, d, H = b['wi'], b['dsi'], b['H2']; S.w, S.d, S.H = w, d, H; X, Y = w/2, d/2; z0 = U.z
    U.zones = [rect(5.24, X, 2.9, Y)]; U.cibles = [(5.7, 3.0), (3.1, .3), (-1.6, .2), (-3.0, 1.3), (-3.0, 2.4), (3.6, -2.2), (-1.9, -2.2)]
    prune, terre, canard, rose = '#6d4452', '#a4573c', '#3f6365', '#bd7f63'
    murs(S, rose, 1, True, (), {'g':prune, 'v':lambda x: prune if x < -4.6 else canard if x < -.3 else terre, 'a':lambda x: rose if x < 0 else canard, 'd':terre}, None)
    pan_de_bois(S, 'v', [-4.6, -.3, 2.2, 4.35]); pan_de_bois(S, 'a', [-4.35, -2.15, 0, 2.15, 4.35], croix=False); pan_de_bois(S, 'g', [-1.7, .95, 4.2]); pan_de_bois(S, 'd', [-3.7, -1.35, 1.35, 3.7]); plinthes(S, 'sombre', .19)
    # ---- la charpente : quatre poteaux tordus, deux poutres, un plafond de planches brutes
    with I.obj('#plafond de la chambre'):
        q = 24
        for i in range(q):
            x = -X
            while x < X-.01: l_ = min(r.uniform(1.5, 3.2), X-x); l_ = X-x if X-x-l_ < .5 else l_; I.bloc((x+l_/2, -Y+(i+.5)*2*Y/q, z0+H-.05), (l_, 2*Y/q+.004, .024), B, .005, ton=nu(I, '#8a5a40', .75, 1.1), main=.4); x += l_
    with I.dans(T((0, 0, z0))), I.obj('#solives peintes'): [O.poutre_tordue(I, (x, -Y-.02, H-.14), (x, Y+.02, H-.14), .14, .15, 'brun', .8) for x in [-X+.09+(w-.18)*i/12 for i in range(13)]]; [O.poutre_tordue(I, (-X, y, H-.32), (X, y, H-.32), .24, .24, 'brun', 1) for y in (-1.5, 1.6)]
    for x, y in ((-2.15, -1.5), (2.15, -1.5), (-2.15, 1.6), (2.15, 1.6)):
        with I.dans(T((0, 0, z0))), I.obj('#poteau du milieu'): O.poutre_tordue(I, (x, y, 0), (x+u(I, .05), y, H-.42), .2, .2, 'brun', 1.2); [I.poutre((x+q_*.02, y, H-.95), (x+q_*.48, y, H-.44), .1, .1, B, .02, ton=nu(I, 'brun')) for q_ in (-1, 1)]
        U.bloque(rect(x-.12, x+.12, y-.12, y+.12), 0, H, 'poteau')
    # ---- LE GRAND TABLEAU : la tête de tout le village, au fond, et la table à dessin devant
    S(V_.grand_tableau, -2.7, Y-.045, 1.38, 0, 3.05, 1.72); hd = S.sol(O.table_u, -1.1, 2.75, 14, 1.35, .72, .8, 1.3, .7, .77, nom='table a dessin')
    M_ = T((-1.1, 2.75, z0+hd+.004)) @ R(math.radians(14), 4, 'Z')
    with I.dans(M_ @ T((-.12, -.02, .0)) @ R(-math.pi/2+.0, 4, 'X')), I.obj('portrait en cours'): I.ajoute([(-.26, 0, -.3), (.26, 0, -.3), (.27, 0, .3), (-.25, 0, .3)], [[0, 1, 2, 3]], PA, C['papier']); V_.pose_dessin(I, D.tr(V_.tete('gaspard'), 0, 0, 0, .52), -.0015, None, .0005)
    with I.dans(M_), I.obj('fusains'): [I.rond((.22+.03*i, -.2+u(I, .05), .006), (.25+.03*i, -.08+u(I, .05), .006), .0055, .0045, 6, MA, ton=nu(I, ('charbon', '#8f3b30', 'charbon', 'creme', '#7a4a30')[i % 5])) for i in range(9)]; [I.bloc((.48+u(I, .02), .1+u(I, .02), .002+.002*i), (.24, .3, .0015), PA, .0004, (0, 0, u(I, .3)), ton=nu(I, ('papier', 'kraft')[i % 2])) for i in range(9)]
    for f, x, y, a, *k in ((O.bougie, -.52, .2, 0, .14, .02), (O.chope, -.5, -.16, 30, 'gres', 'brun'), (O.assiette, .38, -.22, 0, .1, 'creme', 'embleu')): v = R(math.radians(14), 4, 'Z') @ Vector((x, y, 0)); S(f, -1.1+v.x, 2.75+v.y, hd+.004, a, *k)
    S.sol(O.chaise_u, -2.0, 2.5, 100, .46, .46, .95, nom='chaise'); S.lum += [((-1.6, 3.3, 1.9), 26, (1, .76, .48)), ((-1.62, 2.95, 1.1), 5, (1, .7, .4))]; S(O.lanterne, -1.6, 3.3, H-.22, 0, .34, .11, .12)
    S.sol(O.escabeau, -.35, Y-.5, -20, .46, .6, .76, 'sombre', nom='escabeau'); S(D.pinceaux, -.36, Y-.4, .76, 0, 5) if False else S(O.pile_livres, -.36, Y-.42, .765, 20, 2); etageres(S, -4.0, Y-.03, 0, .55, .62, .3, (['rouleaux'], ['boites', 'gres']), [.05, .34], 'chene', 'marine', montants=1) if False else None
    # ---- LE LIT CLOS, dans le coin prune
    S.sol(lit_clos, -X+.04, 3.05, 90, 2.3, 1.4, 2.2, 2.2, 1.3, 2.08, dy=-.7, nom='lit clos'); S.sol(O.coffre, -4.35, 3.05, 90, 1.1, .44, .42, 1.05, .42, .38, False, 'chene', nom='coffre marchepied'); S(O.sabots, -4.32, 2.15, .003, 60); S(D.tapis_tisse, -3.75, 2.6, .004, 0, .62, 1.6, 'rayures', (prune, 'creme', '#c98a5a', canard)); S.lum.append(((-5.4, 3.1, 1.5), 7, (1, .7, .42)))
    # ---- LE COIN DU FEU TIÈDE : le fauteuil-tonneau, le fût, le chien
    S.sol(fauteuil_tonneau, -4.55, -.75, 118, .86, .86, .95, nom='fauteuil tonneau'); S.sol(table_fut, -5.2, 1.18, 0, .86, .86, .63, .32, .6, nom='table fut'); [S(f, -5.2+x, 1.18+y, .612, a, *k) for f, x, y, a, *k in ((O.cruche, -.16, .12, 60, .08, .2, 'embrun'), (chope_debout, .12, .1, 0), (O.cartes, -.02, -.14, 30), (O.bougie, .22, -.1, 0, .12, .02))]; S(gros_chien, -3.75, .35, .012, 70); S(D.peau, -3.7, .3, .004, 75, 1.7, 1.15, '#8d8070', '#5d5348')
    S.lum.append(((-4.3, .1, 1.7), 22, (1, .72, .42))); S(O.lanterne, -4.3, .1, H-.22, 0, .32, .1, .16)
    etal(S, 'g', -1.35, -.6, 1.5, [(chope_debout,)], y=-.14) if False else None; mural(S, 'g', 1.38, 1.75, Tr.bois_de_cerf, .5)
    # ---- LE BAIN et la corde à linge, devant à gauche
    S.sol(baignoire, -4.75, -3.45, 8, 1.75, .95, .7, nom='baignoire'); S.sol(O.seau, -3.65, -3.05, 0, .36, .36, .42, .16, .28, nom='seau'); S.sol(O.tabouret_u, -5.7, -2.35, 0, .38, .38, .5, .18, .46, nom='tabouret'); S(linge_plie, -5.7, -2.35, .475, 20) if False else None
    with I.dans(T((0, 0, z0))), I.obj('linge etendu'): linge_etendu(I, (-6.05, -2.05, 2.02), (-2.28, -1.62, 2.02))
    S.sol(O.panier, -2.75, -2.4, 0, .56, .56, .45, .26, .34, False, 'miel', nom='panier a linge')
    with I.dans(T((-2.75, -2.4, z0+.33))), I.obj('linge du panier'): [I.boule((math.cos(k*2.4)*.12, math.sin(k*2.4)*.12, .03+.03*(k % 2)), (.12, .1, .07), TI, 2, .35, ton=nu(I, mel(('creme', '#8f3b30', '#3f6a6c', '#c98a5a', 'camo')[k % 5], 'creme', .15))) for k in range(7)]
    # ---- LA TABLE DES COPAINS : la partie de cartes jamais rangée
    tablee(S, .1, -3.0, 0, 1.25, 1.25, 'c c', rond=True); S.sol(O.tabouret_u, -.95, -3.1, 0, .34, .34, .46, nom='tabouret'); S.sol(O.tabouret_u, 1.12, -2.85, 0, .34, .34, .46, nom='tabouret'); S(O.des, .45, -3.0, .775, 0); S(D.tapis_rond, .1, -3.0, .004, 0, 1.35, (canard, 'creme', '#8f3b30', 'creme', '#c98a5a')); S.lum.append(((.1, -3.0, 1.75), 24, (1, .74, .44))); S(O.lanterne, .1, -3.0, H-.22, 0, .36, .12, .1)
    # ---- LA MUSIQUE ET LES FÊTES : la malle, les masques, la vielle, les tambours
    S.sol(malle_fetes, 3.25, -Y+.42, 180, 1.2, .62, .95, nom='malle des fetes'); S.sol(tambour, 4.35, -Y+.36, 0, .46, .46, .34, nom='tambour'); S.sol(tambour, 4.72, -Y+.82, 0, .4, .4, .3, .18, .24, nom='tambour'); S.sol(O.banc_u, 2.55, -3.35, 90, 1.0, .34, .46, .98, .44, nom='banc'); S(vielle, 2.55, -3.35, .452, 75)
    for k, (nom, x, z) in enumerate((('a', 2.05, 1.72), ('a', 4.33, 1.75), ('a', 4.33, 1.28), ('d', -3.5, 1.88), ('d', -3.95, 1.5), ('d', -4.4, 1.85), ('a', 2.3, 1.25))): mural(S, nom, x, z, masque, k, rz=u(I, .08)) if (nom, x) != ('a', 2.05) else mural(S, 'a', 2.32, 1.72, masque, k)
    S.sol(penderie, X-.03, -3.95+.6, -90, 1.6, .62, 1.85, 1.5, 1.72, dy=-.3, nom='penderie') if False else S.sol(penderie, X-.03, -1.0+.05, -90, 1.6, .62, 1.85, 1.5, 1.72, dy=-.3, nom='penderie')
    # ---- LES CHOPES DU MONDE, et sa réserve personnelle dessous
    chopes_du_monde(S, .15, 1.75, (1.95, 1.62, 1.29)); 
    for y, c in ((.42, 'rouge'), (1.05, 'chene')): S.sol(O.tonneau, X-.42, y, 0, .58, .58, .8, .28, .74, c, nom='tonneau')
    S(O.planche_a_pain, X-.42, .42, .765, 20); S(O.fromage, X-.38, 1.05, .765, 40) if hasattr(O, 'fromage') else None
    # ---- en haut de l'escalier : le banc aux bottes, les manteaux, les souvenirs
    S.sol(O.banc_u, 3.8, 3.18, 0, 1.3, .34, .46, 1.25, .44, nom='banc'); S(O.sabots, 3.45, 3.12, .003, 170); S(O.sabots, 3.95, 3.15, .003, 200); S(O.livre_ouvert, 4.1, 3.18, .455, 10, .26, .18, 'papier', O.lignes)
    S(D.tapis_tisse, .9, -.35, .004, 90, 1.5, 2.6, 'losanges', (terre, 'creme', canard, '#c98a5a')); S.sol(gros_pouf, .15, -.45, 0, .7, .7, .4, nom='pouf'); S.sol(gros_pouf, 1.72, -.5, 0, .6, .6, .36, .27, .32, canard, nom='pouf'); S.sol(O.table_u, .95, -.55, 0, .7, .5, .42, .66, .46, .4, nom='table basse'); [S(f, .95+x, -.55+y, .41, a, *k) for f, x, y, a, *k in ((O.theiere, -.15, .05, 20, 'laiton', .07), (chope_debout, .1, -.08, 0), (chope_debout, .2, .1, 90))]
    S.sol(D.balais, 2.75, Y-.4, 0, .4, .4, 1.5, .17, .34, 4, nom='seau a balais') if False else S.sol(D.balais, 2.75, 2.95, 0, .4, .4, 1.5, .17, .34, 4, nom='seau a balais')
    for nom, x, z, f, *k in (('v', .2, 1.65, O.cadre, .36, .28), ('v', .02, 1.15, O.assiette_murale, .15, 'lapin'), ('d', -4.4, 1.25, O.assiette_murale, .15, 'poisson'), ('a', -2.15+.0, 1.0, O.cadre, .01, .01), ('g', -1.35, 1.6, O.cadre, .4, .5, 'portrait'), ('g', -.85, 1.75, O.cadre, .26, .22)):
        if k != [.01, .01]: mural(S, nom, x, z, f, *k, rz=u(I, .05))
    for nom, x in (('a', -5.42), ('a', -3.25), ('a', -1.08), ('a', 1.08), ('a', 3.25), ('a', 5.42), ('g', -3.1), ('d', -2.6), ('d', 2.6), ('v', 1.08), ('v', 3.25), ('v', 5.42), ('v', -1.08)):
        if nom == 'v' and x < 0: continue
        mural(S, nom, x, 1.98, rideau_raye, .82, 1.1, y=-.075)
    for x, y, a in ((2.15, .1, 0), (-.2, .4, 30), (3.9, -2.3, 60)): S(O.lustre, x, y, H-.22, a, .3, 4, .22) if x > 3 else S(O.lanterne, x, y, H-.22, 0, .32, .1, .14); S.lum.append(((x, y, H-.85), 20, (1, .74, .45)))
    with I.dans(T((0, 0, z0))), I.obj('fanions'): D.fanions(I, (-2.0, 1.42, H-.45), (2.0, 1.42, H-.45), 14, .2, ('#b98a72', '#8a9a98', 'creme', '#a06a5a', '#9a8a70'), .18, .22)
    # ---- LE THÉÂTRE DE MARIONNETTES, entre deux poteaux : elle y joue les histoires du village aux enfants
    S.sol(castelet, 1.15, -1.6, 180, 1.55, .6, 2.1, nom='castelet'); S.lum.append(((1.15, -.75, 1.7), 9, (1, .74, .45)))
    with I.dans(T((-1.0, -1.5, z0+H-.54))), I.obj('marionnettes pendues'):
        for i, q_ in enumerate(('silas', 'melusine', 'farinel', 'bastien')):
            x = -.66+.44*i; h_ = .38+.1*(i % 2); I.tube([(x, 0, .02), (x, 0, -h_)], .003, TI, C['lin_'], 4); pose(I, marionnette, x, 0, -h_-.44, q_)
    # ---- LA SÉPARATION : un long meuble bas, plein des deux côtés, entre l'atelier et le salon
    for s_ in (0, 180): etageres(S, -.0, 1.6 if s_ == 0 else 1.6, s_, 3.7, 1.02, .28, (['livres', 'boites', 'chopes'], ['livres', 'vides', 'rouleaux', 'gres']), [.07, .54], 'chene', 'marine' if s_ else 'rouge', montants=4)
    for x, f, *k in ((-1.6, O.pot_plante, .1, .15, 'embrun', 'feuille', 'souci'), (-1.2, O.pile_livres, 4), (-.75, tambour, .13, .17), (-.25, marionnette, 'gaspard'), (.1, O.sabliers if hasattr(O, 'sabliers') else M2.sabliers), (.5, boite, .34, .24, .17, 'vert'), (.95, O.pot, .1, .26, '#8f3b30', 'creme'), (1.35, O.sphere if False else marionnette, 'tim'), (1.65, O.lampe)): S(f, x, 1.6, 1.035, r.uniform(-20, 20), *k)
    # ---- SON PETIT BAR devant les chopes, et LE COIN DES RECETTES : elle essaie ses bières
    S.sol(petit_bar, 4.4, .95, 90, 1.75, .6, 1.02, nom='petit bar'); [S(f, 4.4+x, .95+y, .985, a, *k) for f, x, y, a, *k in ((O.cruche, .05, -.6, 60, .09, .25, '#3f6a6c'), (chope_debout, -.1, -.3, 0), (chope_debout, .1, -.12, 60), (O.bougie, .02, .12, 0, .16, .022), (O.flacon, .1, .4, 0, .045, .28, 'ambre'), (O.flacon, -.04, .52, 0, .04, .24, 'bouteille'), (O.planche_a_pain, -.08, .74, 80))]
    [S.sol(O.tabouret_u, 3.83, y, 0, .34, .34, .66, .16, .66, nom='tabouret') for y in (.45, 1.15)]
    S.sol(cuve, 3.35, 2.25, 0, .8, .8, .75, .36, .68, nom='petite cuve'); [S.sol(sac, x, y, 0, .4, .4, .45, .18, .4, k_, nom='sac') for x, y, k_ in ((2.62, 2.2, 'jaune'), (4.0, 2.5, '#a9b57e'), (4.35, 2.12, 'racine'))]; S.sol(O.table_u, 4.95, 2.35, 90, .95, .5, .8, .9, .48, .78, nom='table des recettes'); [S(f, 4.95+x, 2.35+y, .786, a, *k) for f, x, y, a, *k in ((M2.matras, .08, -.32, 0, .06, .22, 'ambre'), (O.livre_ouvert, -.06, -.05, 80, .3, .22, 'papier', O.lignes), (O.balance, .08, .27, 90, .32, .3))]
    # ---- le bazar : des dessins punaisés sur les poteaux, un manteau jeté, des piles
    for x, y, a, q_, z in ((-2.15, 1.6, 0, 'iris', 1.5), (-2.15, 1.6, 90, 'anselme', 1.25), (2.15, 1.6, 0, 'victor', 1.45), (2.15, 1.6, -90, 'basile', 1.2), (-2.15, -1.5, 180, 'fortune', 1.45), (2.15, -1.5, 180, 'odette', 1.5), (2.15, -1.5, 90, 'leo', 1.15)):
        with I.dans(T((x, y, z0+z)) @ R(math.radians(a), 4, 'Z') @ T((0, -.128, 0)) @ R(u(I, .12), 4, 'Y')), I.obj('dessin punaise'): I.ajoute([(-.1, 0, -.13), (.1, 0, -.125), (.105, 0, .13), (-.1, 0, .135)], [[0, 1, 2, 3]], PA, nu(I, r.choice(('papier', 'kraft', 'creme')), .9, 1)); V_.pose_dessin(I, D.tr(V_.tete(q_), 0, 0, 0, .21), -.001, None, .0003); I.boule((0, -.008, .115), (.008, .007, .008), EM, 1, ton=C['rouge_'])
    with I.dans(T((-2.1, 2.36, z0+.98)) @ R(math.radians(70), 4, 'Z')), I.obj('cape'): O.manteau(I, .44, .8, prune, '#c98a5a')
    S(O.pile_livres, .55, 3.7, .003, 12, 8); S(O.pile_livres, .95, 3.95, .003, 40, 5) if False else None; S.sol(O.panier, .1, 3.75, 0, .5, .5, .6, .22, .3, False, 'racine', nom='panier de rouleaux')
    with I.dans(T((.1, 3.75, z0))), I.obj('rouleaux'): [I.rond((math.cos(k*2.4)*.12*math.sqrt(k/10), math.sin(k*2.4)*.12*math.sqrt(k/10), .06), (math.cos(k*2.4)*.17*math.sqrt(k/10), math.sin(k*2.4)*.17*math.sqrt(k/10), .5+.08*(k % 3)), .032, .032, 11, PA, ton=nu(I, ('kraft', 'papier', 'parchemin')[k % 3])) for k in range(10)]
    S(D.tapis_tisse, 3.4, .75, .004, 6, 1.1, 1.7, 'fleurs', (prune, '#c98a5a', 'creme', 'souci')); S(D.tapis_tisse, -2.6, 1.05, .004, -8, .8, 1.4, 'etoiles', (canard, 'creme', 'creme', '#c98a5a')) if False else None; S(D.tapis_tisse, -.6, 2.85, .004, 84, .9, 1.9, 'rayures', (terre, 'creme', prune, '#8a9a6a'))
    S(gros_pouf, 5.35, -3.2, .003, 0, .33, .3, prune); S(O.coussin, 5.3, -3.25, .3, 30, .5, .46, .18, '#c98a5a'); S.lum += [((4.7, -3.6, 1.8), 16, (1, .74, .45)), ((4.3, 1.0, 1.9), 20, (1, .74, .45)), ((-2.0, -3.2, 1.9), 14, (1, .74, .45)), ((1.1, 2.6, 1.9), 14, (1, .76, .48))]
    S.fini(); return S.lum
def marionnette(I, qui='gaspard'):
    """une marionnette à gaine : la tête d'un villageois, sa robe de tissu ; posée debout"""
    q = V_.QUI[qui]; h = .26; n = 16; k = mel(q['cou'], 'creme', .06); ph = u(I, 4); I.tour([(.115, 0), (.1, h*.3), (.07, h*.65), (.04, h*.95), (.028, h)], n, TI, ton=[nu(I, C['creme'] if j == 0 else k, .92, 1.06) for j in range(4) for i in range(n)]+[C['creme']]*(n+2), irr=.12); c = CH_(q['c']); z = h+.07; I.boule((0, 0, z), (.064, .06, .076), B, 3, ton=nu(I, V_.PEAU[q['p']], .95, 1)); I.boule((0, -.066, z-.006), (.013, .017, .013), B, 2, ton=nu(I, mel(V_.PEAU[q['p']], 'rouge_', .25)))
    [I.boule((s*.023, -.056, z+.016), (.0075, .005, .009), EM, 1, ton=C['noir']) for s in (-1, 1)]; [I.boule((s*.036, -.05, z-.018), (.012, .006, .009), MA, 1, ton=mel(V_.PEAU[q['p']], 'rouge_', .5)) for s in (-1, 1)]; I.tube([(-.02, -.057, z-.03), (0, -.061, z-.037), (.02, -.057, z-.03)], .003, MA, C['#8a3a34'], 5, 2); [I.tube([(s*.05, -.01, h*.86), (s*.12, -.05, h*.7)], [.024, .02], TI, nu(I, k), 8) for s in (-1, 1)]; [I.boule((s*.13, -.055, h*.68), .017, B, 1, ton=nu(I, V_.PEAU[q['p']])) for s in (-1, 1)]
    if q.get('coif') != 'degarni': I.boule((0, .014, z+.018), (.07, .062, .074), TI, 2, .06, ton=nu(I, c))
    else: [I.boule((s*.058, .012, z), (.02, .035, .035), TI, 1, .1, ton=nu(I, c)) for s in (-1, 1)]
    if q.get('coif') == 'chignon': I.boule((0, .01, z+.1), .032, TI, 2, ton=nu(I, c))
    if q.get('b') in ('courte', 'frisee'): I.boule((0, -.026, z-.044), (.055, .045, .04), TI, 2, .12, ton=nu(I, c))
    if q.get('b') == 'moustache': [I.boule((s*.02, -.064, z-.02), (.021, .01, .008), TI, 1, ton=nu(I, c)) for s in (-1, 1)]
    ch = q.get('ch')
    if ch == 'toque': I.tour([(.062, 0), (.062, .03), (.08, .055), (.076, .085), (.04, .1), (.003, .102)], 16, TI, (0, 0, z+.045), ton=C['creme'], irr=.08)
    elif ch in ('paille', 'plume'): I.tour([(.12, 0), (.122, .006), (.062, .012), (.055, .055), (.003, .06)], 18, OS if ch == 'paille' else TI, (0, 0, z+.045), ton=nu(I, 'jaune' if ch == 'paille' else '#a8362c', .8, .95))
    elif ch in ('kepi', 'facteur', 'casquette', 'bonnet'): I.tour([(.07, 0), (.071, .02), (.068, .05), (.04, .062), (.003, .064)], 16, TI, (0, 0, z+.032), ton=nu(I, {'kepi':'#3c5a3c', 'facteur':'#2f4a86', 'casquette':'#6b6258', 'bonnet':'creme'}[ch])); I.boule((0, -.066, z+.036), (.045, .03, .006), TI, 1, ton=C['noir']) if ch != 'bonnet' else None
def CH_(k): return V_.CH[k]
def castelet(I, l=1.5, h=2.05):
    """le petit théâtre : le bois peint, le rideau rouge, trois marionnettes en scène ; on le regarde de -y"""
    c, c2 = '#3f5f5c', '#d9b56a'; p = .5; [I.poutre((s*(l/2-.03), y, .001), (s*(l/2-.03)+u(I, .012), y, h-.25), .06, .06, B, .014, ton=nu(I, c)) for s in (-1, 1) for y in (-p/2, p/2)]; n = 7; [I.bloc((-l/2+.05+(i+.5)*(l-.1)/n, -p/2, .5), ((l-.1)/n+.002, .03, .96), B, .008, ton=nu(I, c, .85, 1.1)) for i in range(n)]; I.bloc((0, -p/2-.05, 1.0), (l+.08, .22, .045), B, .014, ton=nu(I, c2, .85, 1)); [I.bloc((s*(l/2-.02), 0, .55), (.025, p-.06, 1.05), B, .008, ton=nu(I, c, .8, 1)) for s in (-1, 1)]
    k = 15; [I.bloc((-l/2+(i+.5)*l/k, -p/2-.01, h-.2+.075*math.sin((i+.5)/k*math.pi)*2), (l/k+.003, .035, .26+.15*math.sin((i+.5)/k*math.pi)), B, .008, ton=nu(I, c, .9, 1.1)) for i in range(k)]; V_.pose_dessin(I, D.tr(D.soleil(.13, 'souci', 'jaune', 14), 0, h-.06)+D.tr(D.etoile(.05, c2, 5), -.38, h-.15)+D.tr(D.etoile(.05, c2, 5), .38, h-.15)+D.tr(D.lune(.07, 'creme'), -.58, h-.2)+D.tr(D.etoile(.04, 'creme', 6), .6, h-.2), -p/2-.032); V_.pose_dessin(I, sum((D.tr(D.etoile(.06, (c2, 'creme')[(i+j) % 2], 5 if j % 2 else 6), -.54+.27*i, .25+.25*j+.06*(i % 2)) for i in range(5) for j in range(3)), []), -p/2-.0185)
    I.nappe(lambda a, b: ((a-.5)*(l-.1), p/2-.02+.015*math.sin(a*30), h-.3-b*(h-1.3)), 30, 6, TI, lambda a, b: C['#33475a']); ph = u(I, 3)
    for s in (-1, 1): I.nappe(lambda a, b, s=s: (s*(l/2-.05-a*(.3-.17*math.sin(min(1, b/.7)*math.pi/2))), -p/2+.05-.022*math.sin(a*tau*3+ph), h-.3-b*(h-1.33)), 20, 16, TI, lambda a, b: C[c2] if int(b*16) == 15 else nu(I, '#9c2f2a', .85, 1.05))
    I.nappe(lambda a, b: ((a-.5)*(l-.08), -p/2+.02-.012*math.sin(a*tau*8), h-.28-b*(.12+.05*abs(math.sin(a*math.pi*6)))), 48, 4, TI, lambda a, b: C[c2] if b > .74 else C['#9c2f2a'])
    for x, q in ((-.34, 'grosbec'), (.0, 'odette'), (.33, 'victor')): pose(I, marionnette, x, -.06+.05*abs(x), 1.025, q, rz=-x*.5)
def petit_bar(I, l=1.7, h=.98):
    """deux tonneaux et une planche de vieux chêne encore bordée d'écorce"""
    [pose(I, O.tonneau, s*l*.3, 0, 0, .25, h-.06, k) for s, k in ((-1, 'rouge'), (1, 'chene'))]; n = 16; pr = [(-l/2+l*i/n, -.27+.035*math.sin(i*1.3)+u(I, .012)) for i in range(n+1)]; ar = [(-l/2+l*i/n, .25+.03*math.sin(i*1.7+2)+u(I, .012)) for i in range(n+1)]; vs = [(x, y, z) for z in (h-.055, h) for x, y in pr+ar[::-1]]; m = 2*(n+1); I.ajoute(vs, [list(range(m))[::-1], [m+i for i in range(m)]]+[[i, (i+1) % m, m+(i+1) % m, m+i] for i in range(m)], B, [nu(I, 'miel'), nu(I, 'miel')]+[nu(I, 'sombre', .8, 1) for _ in range(m)])
def chope_debout(I):
    with I.dans(T((0, 0, .0)) @ R(-math.pi/2, 4, 'Y') @ T((0, 0, .055))): chope_unique(I) if False else None
    O.chope(I, I.r.choice(('gres', 'embrun', '#8f3b30', '#3f6a6c')), I.r.choice(('creme', 'souci', 'embleu')), I.r.uniform(.036, .043), I.r.uniform(.085, .11))
def gros_pouf(I, r=.32, h=.36, c='#8f3b30'): n = 14; I.tour([(r*.75, .002), (r, h*.3), (r*1.02, h*.62), (r*.7, h*.96), (.003, h)], n, TI, ton=[nu(I, mel(c, 'creme', .08 if i % 2 else .3)) for _ in range(4) for i in range(n)]+[C[c]]*(n+2), irr=.05)
def rideau_raye(I, l=.9, h=1.1):
    """de gros rideaux de laine rayée, l'un tiré, l'autre pas : c'est chez Margot"""
    c1, c2 = I.r.choice((('#8f3b30', '#c98a5a'), ('#3f6a6c', '#cfc0a0'), ('#5a4a6a', '#b98a72'), ('#7a3a4a', '#d9b56a'), ('#6f7f5a', '#cfc0a0'))); I.tube([(-l/2-.12, -.075, 0), (0, -.075, -.01), (l/2+.12, -.075, 0)], .013, B, nu(I, 'brun'), 8, 2)
    for s, W in ((-1, I.r.uniform(.16, .4)), (1, I.r.uniform(.14, .3))): ph = u(I, 5); I.nappe(lambda a, b: (s*(l/2+.05-a*W*(1+.12*b)), -.078-.024*math.sin(a*tau*2.6+ph)*(.7+.3*b), .015-b*h*(1 if s < 0 else .97)), 20, 18, TI, lambda a, b: C[c2] if int(b*18) % 5 in (1, 2) else C[c1], tu=.3, tv=h)
