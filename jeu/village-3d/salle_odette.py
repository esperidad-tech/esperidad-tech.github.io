"""Odette Ronron, la grand-mère aux sept chats. Elle ne dort presque jamais, sait tout, note tout. Ce n'est pas elle qui a sept chats : ce sont sept chats qui ont une maison.
Toute la pièce est leur monde : un village rien que pour eux monte du sol au plafond, avec sept maisonnettes, des passerelles, un pont de corde.
Son passé : elle a été chercheuse. Derrière le paravent aux chats, elle cherche toujours : les vieux signes, les pierres gravées, un coffre à sept serrures."""
from vie import *
from chats import chat, le, tete_dessin, SEPT
from crypte import RUNES
ROSE, PRUNE, EAU = '#c98f86', '#6b4560', '#8fb0a2'
def patte(r=.05, c=PRUNE, six=False): return D.rond(0, -.2*r, .55*r, c, 12)+sum((D.rond(math.cos(a)*r, math.sin(a)*r*.95, .24*r, c, 8) for a in ([.35+.485*i for i in range(6)] if six else [.45+.75*i for i in range(4)])), [])
def napperon(I, r=.16, c='creme'):
    n = 48; I.nappe(lambda a, b: (math.cos(a*tau)*r*b*(1+.09*abs(math.sin(a*tau*6))*(b > .9)), math.sin(a*tau)*r*b*(1+.09*abs(math.sin(a*tau*6))*(b > .9)), .003), n, 6, TI, lambda a, b: mel(c, ROSE, .45) if int(b*6) == 3 or (int(b*6) == 5 and int(a*n) % 4 == 0) else C[c])
def panier_chat(I, r=.24, c=ROSE):
    """un lit de chat : l'osier, le coussin tricoté"""
    I.tour([(r*.8, .001), (r*.98, .03), (r*1.02, .14), (r*.93, .15), (r*.86, .05), (.003, .04)], 26, OS, ton=nu(I, ('miel', 'racine')[I.r.randint(0, 1)])); I.nappe(lambda a, b: (math.cos(a*tau)*r*.86*b, math.sin(a*tau)*r*.86*b, .07+.03*math.sin(b*2.6)), 28, 7, TI, lambda a, b: mel(c, 'creme', .5) if (int(a*28)+int(b*7)) % 4 == 0 else C[c])
def fusain(L, pal=('#2f241b', '#4f3a28', '#7a5a3c', '#a88559', '#cdb48a')):
    """un dessin ramené au charbon, à la terre et au blanc de chaux : cinq tons, pas un de plus"""
    def q(c): t = C[c] if isinstance(c, str) else c; v = (.3*t[0]+.6*t[1]+.1*t[2])**.45; return pal[min(4, int(v*5.2))]
    return [(p, q(c)) for p, c in L]
def gamelles(I, n=7):
    """sept gamelles en rang, un nom sur chacune, sur leur tapis tricoté"""
    l = n*.17+.06; I.nappe(lambda a, b: ((a-.5)*l, (b-.5)*.26, .006), 40, 8, TI, lambda a, b: nu(I, '#7a5a42') if min(b, 1-b) < .13 or (int(a*40) % 6 == 0) else nu(I, '#c9b78e'))
    for i in range(n): x = (i-(n-1)/2)*.17; c = ('#a5714e', '#8a7f6c', '#c9b78e', '#6f5a48', '#b08d58', '#8a5a40', '#7d7a58')[i % 7]; I.tour([(.048, .008), (.066, .012), (.058, .045), (.05, .046), (.04, .022), (.003, .02)], 16, EM, (x, .0, 0), ton=nu(I, c)); I.tour([(.042, 0), (.003, .004)], 12, LI if i % 3 else MA, (x, 0, .032), ton=C['creme'] if i % 3 else nu(I, 'racine')); I.bloc((x, -.062, .028), (.05, .003, .014), PA, .001, (.2, 0, 0), ton=C['papier'])
def canne(I):
    """la canne aux sept chats, offerte par Mélusine : un pommeau en tête de chat, sept petites bagues"""
    I.tube([(0, -.22, .001), (.0, -.12, .5), (0, -.05, .98)], [.012, .014, .017], B, nu(I, 'sombre'), 9, 2); [I.tour([(.018, 0), (.023, .008), (.018, .018)], 10, ME, (0, -.2+.017*i*1.05, .3+.085*i), ton=nu(I, ('laiton', 'cuivre')[i % 2])) for i in range(7)]; I.boule((0, -.045, 1.02), (.036, .034, .032), ME, 2, ton=C['laiton']); [I.rond((s*.02, -.045, 1.04), (s*.026, -.045, 1.07), .011, .001, 5, ME, ton=C['laiton']) for s in (-1, 1)]
def arbre_a_chats(I, h=1.9):
    """l'arbre à chats : un vrai tronc avec ses branches, des plateaux tricotés, une cabane, un hamac"""
    I.bloc((0, 0, .03), (.75, .6, .06), B, .02, ton=nu(I, 'chene')); I.tube([(0, .03, .05), (.03, .02, h*.4), (-.03, .03, h*.8), (0, .03, h)], [.1, .085, .07, .05], B, nu(I, 'gris'), 12, 3); [I.tube([(math.cos(i*1.1)*.1, .03+math.sin(i*1.1)*.1, .3+.02*i) for i in range(18)], .013, TI, nu(I, 'lin_'), 6, 2)]
    for x, y, z, r_, c in ((-.27, -.05, .62, .2, ROSE), (.28, -.02, 1.02, .19, EAU), (-.22, 0, 1.42, .19, PRUNE), (.05, .0, h+.02, .2, 'creme')): I.tube([(x*.1, .02, z-.14), (x*.7, y, z-.03)], [.045, .035], B, nu(I, 'gris'), 9, 2) if z < h else None; I.rond((x, y, z-.02), (x, y, z+.02), r_, r_, 22, B, ton=nu(I, 'clair')); I.nappe(lambda a, b: (x+math.cos(a*tau)*r_*.93*b, y+math.sin(a*tau)*r_*.93*b, z+.024+.012*math.sin(b*2.8)), 24, 5, TI, lambda a, b: mel(c, 'creme', .4) if int(b*5) % 2 else C[c])
    [I.tube([(.3, -.2, .98), (.3, -.22, .78)], .003, TI, C['rouge_'], 4), I.boule((.3, -.22, .75), .032, TI, 2, .05, ton=C['rouge_'])]
def tricot_geant(I, l=1.1, L=1.75, cols=(ROSE, 'creme', PRUNE, EAU)):
    """la couverture en cours, qui descend du fauteuil jusqu'au milieu de la pièce"""
    I.nappe(lambda a, b: ((a-.5)*l*(1+.03*ns(b*4)), (b-.5)*L, .012+.012*abs(ns(a*4, b*6))), 26, 60, TI, lambda a, b: mel(cols[int(b*12) % 4], 'creme', .22*((int(a*26)+int(b*60)) % 2)))
def carnets(I, l=1.0, n=26):
    """ses carnets, un par saison, tous étiquetés, rubans qui dépassent"""
    x = -l/2
    for i in range(n):
        e = I.r.uniform(.022, .042)
        if x+e > l/2: break
        h = I.r.choice((.2, .22, .24)); c = nu(I, (ROSE, PRUNE, EAU, 'kraft', '#7a5a4a', 'marine')[i % 6], .85, 1.1); I.bloc((x+e/2, -.09, h/2+.001), (e-.003, .16, h), PA, .004, ton=c); I.bloc((x+e/2, -.171, h*.62), (e*.7, .002, .045), PA, .0005, ton=C['papier']); I.tube([(x+e/2, -.165, .01), (x+e/2+u(I, .01), -.18, -.05)], .0025, TI, C[('rouge_', 'embleu', 'souci')[i % 3]], 4) if i % 3 == 0 else None; x += e
def observatoire(I):
    """son poste d'observation, sous la fenêtre : la longue-vue, le carnet ouvert, la tasse"""
    [I.tube([(0, 0, .16), (math.cos(a)*.07, math.sin(a)*.07, .001)], .006, ME, nu(I, 'laiton'), 6) for a in (.5, 2.6, 4.7)]; I.rond((0, .1, .13), (0, -.02, .165), .02, .024, 14, ME, ton=nu(I, 'cuivre')); I.rond((0, -.02, .165), (0, -.13, .2), .026, .032, 14, ME, ton=nu(I, 'laiton'))

NOMS = ('moustache', 'biscotte', 'pompon', 'caramel', 'mistigri', 'noisette', 'grisette'); TOITS = ('#8a3f34', '#5a7f8a', '#7a4a63', '#b9803a', '#46505f', '#6a7f4f', '#a86a5a'); MURS_ = ('#d9c7a4', '#e3b9a4', '#c9d3c4', '#ecd9a8', '#c3b3cf', '#dcb98a', '#b9cad3')
def signe(n, k=.1, c='#4a3f38', w=.13): return sum((D.trait([(x*k, z*k) for x, z in p], w*k, c, 1) for p in RUNES[list(RUNES)[n % len(RUNES)]]), [])
def maison_chat(I, k=0, l=.44, h=.36, p=.4):
    """une maisonnette de chat : sept toits, sept couleurs, une porte ronde, une fenêtre éclairée, le nom dessiné d'une patte"""
    c, t = nu(I, MURS_[k]), nu(I, TOITS[k]); y0 = -p; r = .105
    if k in (0, 1, 3, 5): I.bloc((0, -p/2, h/2), (l, p, h), MA, .025, ton=c); [I.poutre((s*l*.47, y0-.006, 0), (s*l*.47, y0-.006, h), .035, .03, B, .008, ton=nu(I, 'chene')) for s in (-1, 1)]; I.poutre((-l*.5, y0-.006, h-.015), (l*.5, y0-.006, h-.015), .035, .03, B, .008, ton=nu(I, 'chene'))
    if k in (2, 6): I.tour([(l*.5, 0), (l*.52, h*.5), (l*.47, h)], 18, MA, (0, -p/2, 0), ton=c, irr=.03)
    if k == 4: I.rond((0, -p+.02, l*.45), (0, -.02, l*.45), l*.45, l*.45, 20, B, ton=nu(I, 'chene')); [I.rond((0, y, l*.45), (0, y-.03, l*.45), l*.462, l*.462, 20, ME, ton=nu(I, 'fer')) for y in (-.06, -p+.08)]; h = l*.7
    if k in (0,): [I.bloc((x, -p/2, h+.03), (.07, p, .06), MA, .01, ton=c) for x in (-l*.42, -l*.14, l*.14, l*.42)]; [I.tour([(.075, 0), (.08, h*1.35), (.095, h*1.36), (.095, h*1.5)], 12, MA, (s*l*.5, -p+.06, 0), ton=nu(I, c)) or I.tour([(.115, 0), (.0, .24)], 12, B, (s*l*.5, -p+.06, h*1.5), ton=t) for s in (-1, 1)]; I.tube([(l*.5, -p+.06, h*1.5+.22), (l*.5, -p+.06, h*1.5+.36)], .005, B, nu(I, 'miel'), 5); I.ajoute([(l*.5, -p+.06, h*1.5+.35), (l*.5+.13, -p+.06, h*1.5+.31), (l*.5, -p+.06, h*1.5+.26)], [[0, 1, 2], [2, 1, 0]], TI, C['rouge_'])
    if k in (1, 3, 5): e = l*(.42, .42, .5)[(1, 3, 5).index(k)]; [I.nappe(lambda a, b: (s*(l*.6)*(1-b), -p-.05+(p+.08)*a, h-.03+e*b+.02*math.sin(b*math.pi)*(1 if k == 3 else -1)), 8, 8, OS if k == 3 else B, lambda a, b: nu(I, '#cda75a' if k == 3 else t, .85, 1.12)) for s in (-1, 1)]; I.ajoute([(-l*.5, -p, h-.01), (l*.5, -p, h-.01), (0, -p, h+e*.8)], [[0, 1, 2]], MA, c); I.tube([(0, -p-.06, h-.03+e), (0, .02, h-.03+e)], .025, B, t, 8, 1); I.bloc((l*.24, -p*.4, h+e*.72), (.07, .07, .2), MA, .01, ton=nu(I, '#a89a8c'))
    if k == 2: I.tour([(l*.68, -.02), (l*.66, .05), (l*.45, .17), (l*.2, .235), (.002, .25)], 24, TI, (0, -p/2, h), ton=t, irr=.02); [I.boule((math.cos(a)*l*q, -p/2+math.sin(a)*l*q, h+z), (.032, .032, .012), TI, 1, ton=C['creme']) for a, q, z in ((4.0, .5, .13), (5.2, .5, .13), (4.6, .3, .205), (3.2, .5, .13), (6.0, .48, .135))]
    if k == 6: I.tour([(l*.66, -.02), (l*.3, .22), (.002, .46)], 16, B, (0, -p/2, h), ton=t, irr=.03); I.boule((0, -p/2, h+.47), .025, ME, 1, ton=C['laiton'])
    if k == 4: [I.poutre((s*l*.3, y, -.0), (s*l*.36, y, .1), .05, .05, B, .01, ton=nu(I, 'chene')) for s in (-1, 1) for y in (-.08, -p+.08)]
    zp = l*.42 if k == 4 else .125; I.rond((0, y0-.012, zp), (0, y0-.028, zp), r*1.22, r*1.22, 20, B, ton=nu(I, 'miel')); I.rond((0, y0-.028, zp), (0, y0-.03, zp), r, r, 20, MA, ton=C['#2a211e']); I.tube([(math.cos(a)*r*1.1, y0-.03, zp+math.sin(a)*r*1.1) for a in [i/20*tau for i in range(20)]], .013, B, nu(I, 'miel'), 6, 0, True)
    if k != 4 and k != 2: x = l*.32; I.bloc((x if k else 0, y0-.006, h*.77 if k else h*.82), (.085, .012, .085), B, .006, ton=nu(I, 'chene')); I.bloc((x if k else 0, y0-.013, h*.77 if k else h*.82), (.064, .004, .064), EM, .003, ton=C['#f2c25a'])
    with I.dans(T((-l*.3 if k not in (0,) else -l*.27, y0-.02, h*.8 if k != 4 else l*.92))): I.rond((0, 0, 0), (0, -.012, 0), .045, .045, 14, B, ton=nu(I, 'clair')); V_.pose_dessin(I, D.tr(patte(.022, TOITS[k], k == 0), 0, .004), -.013)
def poteau_griffes(I, x, y, z0, z1, r=.05): I.tube([(x, y, z0), (x+u(I, .02), y, (z0+z1)/2), (x, y, z1)], [r, r*.92, r*.9], B, nu(I, 'gris'), 10, 2); m = int((z1-z0)*.6/.022); I.tube([(x+math.cos(i*.9)*r*1.12, y+math.sin(i*.9)*r*1.12, z0+(z1-z0)*.2+i*.0034) for i in range(int((z1-z0)*.55/.0034))], .011, TI, nu(I, 'lin_'), 5, 1)
def village_des_chats(I, L=2.55, p=.62):
    """LE VILLAGE DES CHATS : du plancher au plafond, une colline de plateaux, sept maisonnettes, des escaliers, des ponts, un ascenseur en panier, une fontaine, des lanternes"""
    N_ = [(-.92, .30, .72, .60), (.02, .22, .86, .62), (.95, .42, .66, .56), (-.42, .92, .74, .56), (.56, 1.02, .74, .56), (-.98, 1.42, .58, .46), (.98, 1.60, .60, .46), (.0, 1.62, .84, .5)]
    for x, y, h in ((-1.2, -.1, 1.42), (-.62, -.5, .92), (-.05, -.52, .92), (.3, -.5, 1.02), (.9, -.5, 1.02), (1.2, -.12, 1.6), (-.3, -.1, 1.62), (.3, -.1, 1.62), (-.72, -.1, 1.42), (.72, -.1, 1.6)): poteau_griffes(I, x, y, .001, h-.02, .042+.012*(h > 1.5))
    for x, z, l, d in N_:
        n = 4; [I.bloc((x+u(I, .015), -d+d*(i+.5)/n, z-.02), (l+u(I, .04), d/n-.006, .045), B, .013, (0, u(I, .012), 0), ton=nu(I, ('miel', 'clair', 'chene')[int(z*10) % 3])) for i in range(n)]; I.nappe(lambda a, b: (x+(a-.5)*l*.9, -d*.98+b*d*.34, z+.006+.004*ns(a*9, b*5)), 22, 7, TI, lambda a, b: C['#7f9a62'] if (int(a*22)+int(b*7)) % 3 else C['#93ab70'])
        [I.poutre((x+s*l*.34, -.02, z-.24), (x+s*l*.34, -d*.7, z-.045), .04, .035, B, .01, ton=nu(I, 'chene')) for s in (-1, 1)]
    for (i, dx), k in zip(((7, .0), (0, .0), (1, -.0), (3, -.05), (2, .02), (4, .06), (6, .04)), (0, 1, 2, 3, 4, 5, 6)): x, z, l, d = N_[i]; pose(I, maison_chat, x+dx, -.03, z+.004, k, (.5, .36, .44, .42, .4, .44, .4)[k], (.36, .27, .3, .3, .3, .3, .32)[k], (.33, .32, .36, .34, .34, .34, .32)[k], rz=u(I, .06))
    esc = lambda x0, y0, z0, x1, y1, z1, n: [I.bloc((x0+(x1-x0)*(i+.5)/n, y0+(y1-y0)*(i+.5)/n, z0+(z1-z0)*(i+1)/n-.015), (.17, .17, .028), B, .008, (0, 0, u(I, .15)), ton=nu(I, ('miel', 'clair', 'rouge')[i % 3])) for i in range(n)]+[I.tube([(x0+s*.0, y0-.1, z0+.02), (x1, y1-.1, z1+.0)], .012, B, nu(I, 'chene'), 6) for s in (1,)]
    esc(-.44, -.7, .0, -.72, -.7, .3, 3) if False else None; esc(-.5, -.5, .24, -.72, -.5, .92, 6); esc(.52, -.52, .24, .32, -.52, 1.0, 7); esc(-.8, -.44, .94, -1.05, -.38, 1.42, 5); esc(.95, -.44, 1.04, 1.12, -.38, 1.6, 6); esc(-.12, -.46, .95, -.22, -.44, 1.6, 6)
    for (xa, za), (xb, zb), y in (((-.68, 1.44), (-.42, 1.63), -.36), ((.42, 1.63), (.68, 1.61), -.36), ((-.05, .94), (.2, 1.03), -.4)): m = 7; [I.bloc((xa+(xb-xa)*(i+.5)/m, y, za+(zb-za)*(i+.5)/m-.05*math.sin((i+.5)/m*math.pi)), (abs(xb-xa)/m*.8, .16, .016), B, .005, ton=nu(I, 'miel')) for i in range(m)]; [I.tube([(xa+(xb-xa)*i/m, y+s*.08, za+(zb-za)*i/m+.1-.06*math.sin(i/m*math.pi)) for i in range(m+1)], .006, TI, nu(I, 'lin_'), 5) for s in (-1, 1)]
    # l'ascenseur, la fontaine au lait, les lanternes, la lessive, le fanion, les jouets qui pendent
    I.tube([(1.2, -.62, 1.98), (1.2, -.62, .62)], .006, TI, nu(I, 'lin_'), 5); I.poutre((1.18, -.1, 1.98), (1.2, -.68, 2.0), .045, .045, B, .012, ton=nu(I, 'chene')); pose(I, O.panier, 1.2, -.62, .4, .13, .13, False, 'racine'); [I.tube([(1.2+math.cos(a)*.13, -.62+math.sin(a)*.13, .53), (1.2, -.62, .66)], .004, TI, nu(I, 'lin_'), 4) for a in (0, 2.1, 4.2)]; I.rond((1.2, -.64, 1.98), (1.2, -.6, 1.98), .045, .045, 14, B, ton=nu(I, 'miel'))
    pose(I, lambda I: (I.tour([(.13, 0), (.14, .05), (.12, .05), (.11, .02), (.003, .02)], 18, P, ton=nu(I, '#a59a92')), I.tour([(.108, .04), (.003, .041)], 16, LI, ton=C['creme']), I.tour([(.03, .02), (.022, .12), (.05, .14), (.045, .15), (.003, .14)], 12, P, ton=nu(I, '#a59a92'))), .3, -.52, .23)
    for x, y, z in ((-.62, -.55, .3), (.4, -.56, .22), (.66, -.5, .42), (-.12, -.5, .92), (.88, -.5, 1.02), (.36, -.44, 1.62), (-.4, -.44, 1.62)): I.tube([(x, y, z), (x, y, z+.2), (x+.03, y, z+.23), (x+.06, y, z+.21)], .007, ME, nu(I, 'fer'), 6, 1); I.boule((x+.06, y, z+.175), (.022, .022, .03), EM, 2, ton=C['#ffd27a'])
    P_ = D.chute((-1.22, -.5, 1.36), (-.62, -.54, 1.32), .06, 12); I.tube(P_, .003, TI, C['creme'], 4); [I.nappe(lambda a, b: (P_[i][0]+(a-.5)*.055, P_[i][1], P_[i][2]-.09*b), 4, 4, TI, nu(I, c)) for i, c in ((2, ROSE), (4, 'creme'), (6, EAU), (8, PRUNE), (10, 'souci'))]
    for x, y, z, L_, c in ((-.2, -.58, .87, .26, 'rouge_'), (.72, -.56, .97, .3, 'souci'), (-1.0, -.5, 1.38, .3, 'embleu'), (.12, -.52, 1.56, .24, ROSE)): I.tube([(x, y, z), (x, y, z-L_)], .003, TI, C['creme'], 4); (I.boule((x, y, z-L_), .035, TI, 2, .1, ton=C[c]) if c != 'souci' else poisson(I, x, y, z-L_, .06))
def poisson(I, x, y, z, k=.06, c='embleu'):
    I.boule((x, y, z), (k, k*.35, k*.5), TI, 2, ton=nu(I, c)); I.ajoute([(x+k*.8, y, z), (x+k*1.6, y, z+k*.5), (x+k*1.6, y, z-k*.5)], [[0, 1, 2], [2, 1, 0]], TI, nu(I, c)); I.boule((x-k*.55, y-k*.3, z+k*.12), k*.12, EM, 1, ton=C['noir'])
def passerelle(I, l=1.4, pente=0, p=.24, c=ROSE):
    """une passerelle de chat, au mur : ses consoles, son tapis tricoté, son garde-corps de ficelle"""
    n = max(2, int(l/.55)); f = lambda x: pente*(x/l+.5); [I.poutre((x, 0, f(x)-.17), (x, -p*.8, f(x)-.03), .035, .035, B, .01, ton=nu(I, 'chene')) for x in [-l/2+l*(i+.5)/n for i in range(n)]]; m = int(l/.13); [I.bloc((-l/2+l*(i+.5)/m, -p/2, f(-l/2+l*(i+.5)/m)-.012), (l/m-.008, p+u(I, .015), .026), B, .007, ton=nu(I, ('miel', 'clair')[i % 2])) for i in range(m)]
    I.nappe(lambda a, b: ((a-.5)*l*.98, -p*.5+(b-.5)*p*.62, f((a-.5)*l)+.006), 40, 5, TI, lambda a, b: C[c] if int(a*20) % 2 else C['creme']); q = max(3, int(l/.3)); [I.tube([(-l/2+l*i/(q-1)*.98+.01, -p+.01, f(-l/2+l*i/(q-1))), (-l/2+l*i/(q-1)*.98+.01, -p+.01, f(-l/2+l*i/(q-1))+.13)], .008, B, nu(I, 'miel'), 6) for i in range(q)]; [I.tube([(-l/2+l*(i+j*.5)/(q-1), -p+.01, f(-l/2+l*(i+j*.5)/(q-1))+.12-(.035 if j else 0)) for j in (0, 1, 2)], .005, TI, nu(I, 'lin_'), 5, 2) for i in range(q-1)]
def pont_de_corde(I, a, b, f=.16, l=.2):
    """le pont de corde qui traverse le plafond, pour aller du village à la porte sans toucher terre"""
    P_ = D.chute(a, b, f, 34); d = (Vector(b)-Vector(a)); an = math.atan2(d.y, d.x); n = Vector((-math.sin(an), math.cos(an), 0))
    for i in range(34):
        p = (Vector(P_[i])+Vector(P_[i+1]))/2
        with I.dans(T(p) @ R(an, 4, 'Z')): I.bloc((0, 0, 0), (.085, l, .018), B, .006, (0, 0, u(I, .06)), ton=nu(I, ('miel', 'clair', 'chene')[i % 3]))
    for s in (-1, 1): I.tube([tuple(Vector(p)+n*s*l*.52+Vector((0, 0, -.008))) for p in P_], .009, TI, nu(I, 'lin_'), 6); I.tube([tuple(Vector(p)+n*s*l*.56+Vector((0, 0, .15))) for p in P_], .007, TI, nu(I, 'lin_'), 5); [I.tube([tuple(Vector(P_[i])+n*s*l*.52), tuple(Vector(P_[i])+n*s*l*.56+Vector((0, 0, .15)))], .004, TI, nu(I, 'lin_'), 4) for i in range(0, 35, 3)]
    [I.tube([tuple(Vector(P_[i])+n*s*l*.56+Vector((0, 0, .15))), tuple(Vector(P_[i])+n*s*l*.3+Vector((0, 0, .62)))], .005, TI, nu(I, 'lin_'), 4) for i in (8, 17, 26) for s in (-1, 1)]
def chatiere(I): I.rond((0, .004, .15), (0, -.02, .15), .16, .16, 24, B, ton=nu(I, 'miel')); I.rond((0, -.02, .15), (0, -.026, .15), .13, .13, 24, B, ton=nu(I, PRUNE)); V_.pose_dessin(I, D.tr(patte(.055, 'creme'), 0, .16), -.027); I.bloc((0, -.03, .285), (.1, .02, .02), ME, .004, ton=nu(I, 'laiton'))
def portrait_ancien(I, nom='caramel', l=.34, h=.42, ovale=False, c='miel'):
    """un portrait d'ancêtre… sauf que c'est un chat : col de dentelle, médaille ou chapeau"""
    f = ('#4a5a4f', '#5a3f4a', '#3f4f63', '#6a5236')[NOMS.index(nom) % 4]
    if ovale: I.tube([(math.cos(a)*l*.5, -.02, math.sin(a)*h*.5) for a in [i/26*tau for i in range(26)]], .028, B, nu(I, c), 8, 0, True); fond = V_.ov(0, 0, l*.5, h*.5, f, 26)
    else: [I.poutre(((sx*l/2-(.03 if sx < 0 else -.03))*1, -.02, sz*h/2), ((-sx*0+(-sx)*l/2*0+(l/2+.03 if sx < 0 else -l/2-.03)), -.02, sz*h/2), .05, .04, B, .012, ton=nu(I, c)) for sx, sz in ((-1, -1), (1, 1))]; [I.poutre((s*l/2, -.02, -h/2), (s*l/2, -.02, h/2), .05, .04, B, .012, ton=nu(I, c)) for s in (-1, 1)]; fond = [([(-l/2, -h/2), (l/2, -h/2), (l/2, h/2), (-l/2, h/2)], f)]
    k = l*2.1; j = NOMS.index(nom); L = fond+V_.ov(0, -h*.44, l*.36, h*.2, SEPT[nom][0], 18)+V_.ov(0, -h*.3, l*.24, h*.07, 'creme', 14)+(D.rond(0, -h*.36, .02, 'laiton', 10) if j % 2 else D.trait([(-.035, -h*.33), (.035, -h*.39)], .02, 'rouge_', 1)+D.trait([(-.035, -h*.39), (.035, -h*.33)], .02, 'rouge_', 1))+D.tr(tete_dessin(nom, k), 0, h*.03)
    L += [([(-l*.24, h*.24), (l*.24, h*.24), (l*.24, h*.27), (-l*.24, h*.27)], '#2a2426'), ([(-l*.14, h*.27), (l*.14, h*.27), (l*.15, h*.44), (-l*.15, h*.44)], '#2a2426'), ([(-l*.142, h*.28), (l*.142, h*.28), (l*.144, h*.31), (-l*.144, h*.31)], 'rouge_')] if j in (0, 5) else [([(-l*.16, h*.22), (l*.16, h*.22), (l*.2, h*.36), (l*.08, h*.28), (0, h*.39), (-l*.08, h*.28), (-l*.2, h*.36)], 'laiton')] if j == 2 else []
    V_.pose_dessin(I, L, -.012)
def tapis_chat(I, r=.95):
    """le grand tapis rond : une tête de chat, avec ses deux oreilles qui dépassent"""
    [I.ajoute([(s*r*.92, r*.42, .008), (s*r*.86, r*1.3, .009), (s*r*.22, r*.96, .008)], [[0, 1, 2] if s > 0 else [2, 1, 0]], TI, C['#b9774a']) or I.ajoute([(s*r*.8, r*.6, .011), (s*r*.77, r*1.13, .012), (s*r*.38, r*.92, .011)], [[0, 1, 2] if s > 0 else [2, 1, 0]], TI, C[ROSE]) for s in (-1, 1)]
    I.nappe(lambda a, b: (math.cos(a*tau)*r*b, math.sin(a*tau)*r*b, .013+.002*math.sin(b*60)), 60, 18, TI, lambda a, b: C['#a5643a'] if b > .94 else C['#c9885a'] if int(b*18) % 2 else C['#c07f52'])
    with I.dans(T((0, 0, .017)) @ R(-math.pi/2, 4, 'X')): V_.pose_dessin(I, D.tr([q for q in tete_dessin('caramel', r*5.2)[4:]], 0, -.05*r), 0)
def fauteuil_de_moustache(I, c=PRUNE):
    """le trône de Moustache : un coussin géant sous un petit dais, à son nom"""
    I.tour([(.36, .001), (.43, .1), (.42, .2), (.36, .235), (.2, .2), (.003, .19)], 26, TI, ton=nu(I, c), irr=.03); [I.tube([(math.cos(a)*.42, math.sin(a)*.42, .14) for a in [i/30*tau for i in range(30)]], .012, TI, C['laiton'], 6, 0, True)]; [I.tube([(s*.36, .28, .0), (s*.36, .3, 1.05)], .022, B, nu(I, 'miel'), 8, 2) or I.boule((s*.36, .3, 1.08), .035, ME, 1, ton=C['laiton']) for s in (-1, 1)]; I.nappe(lambda a, b: ((a-.5)*.76, .3-.42*b*(1-.1*b), 1.03-.16*b-.05*math.sin(a*math.pi)+.0), 20, 8, TI, lambda a, b: C['creme'] if int(a*10) % 2 else C[ROSE]); [I.boule((-.36+.72*i/8, -.1, .86-.05*math.sin(i/8*math.pi)), .018, TI, 1, ton=C['laiton']) for i in range(9)]; I.nappe(lambda a, b: ((a-.5)*.7, .305, 1.0-.75*b), 12, 6, TI, nu(I, c, .7, .8)); V_.pose_dessin(I, D.tr(patte(.09, 'creme', True), 0, .72), .295)
# ------------------------------------------------------------------ la chercheuse
def pierre_gravee(I, n=0, l=.16, h=.2): 
    pierre(I, T((0, 0, h/2)), l, .07, h, .02, nu(I, ('#8f8a84', '#a39a8c', '#7f848a')[n % 3]), bosse=.3) if False else I.bloc((0, 0, h/2), (l, .07, h), P, .022, (0, u(I, .06), 0), ton=nu(I, ('#8f8a84', '#a39a8c', '#7f848a')[n % 3])); V_.pose_dessin(I, D.tr(signe(n, l*.62, '#2f2b28'), 0, h*.5), -.0365)
def decalque(I, n=0, l=.24, h=.3):
    """un signe relevé au fusain sur une feuille"""
    with I.dans(R(u(I, .1), 4, 'Y')): V_.pose_dessin(I, [([(-l/2, -h/2), (l/2, -h/2), (l/2+u(I, .01), h/2), (-l/2, h/2)], ('parchemin', 'papier', 'creme')[n % 3])]+V_.ov(0, .01, l*.4, h*.34, ('#8a8378', '#a39b8e')[n % 2], 14)+D.tr(signe(n, l*.6, ('parchemin', 'papier', 'creme')[n % 3], .16), 0, .01), -.005); I.boule((0, -.01, h/2-.02), .008, EM, 1, ton=C['rouge_'])
def panneau_enquete(I, l=1.3, h=.95, n0=0):
    """toute une vie de recherche : le plan du village, les signes relevés, les fils rouges, une plume noire, et beaucoup de points d'interrogation"""
    I.bloc((0, -.008, 0), (l, .016, h), B, .006, ton=nu(I, '#8a6a48')); V_.pose_dessin(I, D.tr([([(-.2, -.15), (.2, -.15), (.2, .15), (-.2, .15)], 'parchemin')]+D.trait([(-.19, -.05), (-.05, .0), (.05, -.06), (.19, -.02)], .018, '#8fb3bd', 4)+sum((D.tr([([(-.014, 0), (.014, 0), (.014, .016), (-.014, .016)], '#8a5a3a'), ([(-.02, .015), (.02, .015), (0, .034)], '#7a3a30')], x, z) for x, z in ((-.12, .05), (-.05, .08), (.02, .04), (.08, .09), (.13, .04), (.0, .1))), [])+D.trait([(.1, -.12), (.14, -.08)], .008, 'rouge_', 1)+D.trait([(.1, -.08), (.14, -.12)], .008, 'rouge_', 1), 0, .04), -.02)
    P_ = [(-l*.36, h*.27), (-l*.37, -h*.2), (l*.36, h*.28), (l*.37, -h*.16), (-.05, h*.36), (.05, -h*.33), (-l*.18, -h*.34), (l*.2, -h*.35)]
    for i, (x, z) in enumerate(P_): (pose(I, decalque, x, -.018, z, i+n0, .17+.03*(i % 2), .21) if i % 4 != 3 else V_.pose_dessin(I, D.tr([([(-.08, -.05), (.08, -.05), (.08, .05), (-.08, .05)], 'creme')]+sum((D.trait([(-.065, q), (.05+u(I, .01), q)], .006, '#4a4038', 1) for q in (.03, .012, -.006, -.024)), []), x, z, .1), -.022))
    [I.tube([(P_[a][0], -.034, P_[a][1]+.08*(a < 4)), (P_[b][0], -.036, P_[b][1]+.08*(b < 4))], .0028, TI, C['rouge_'], 4) for a, b in ((0, 2), (0, 5), (1, 4), (4, 3), (2, 6), (1, 7))]; I.tube([(P_[4][0], -.034, P_[4][1]), (.08, -.034, .03)], .0028, TI, C['rouge_'], 4)
    I.nappe(lambda a, b: (l*.2+(b-.5)*.05*math.sin(a*math.pi)**.5+.05*a, -.03-.01*a, -.02-.26*a+.0), 14, 4, PA, C['#1f1c22'])
    for x, z, k in ((-.24, .2, 1.0), (.27, .02, .8)): V_.pose_dessin(I, D.tr(D.trait([(-.03, .03), (0, .055), (.03, .03), (.005, -.005), (0, -.03)], .012, 'rouge_', 3)+D.rond(0, -.055, .009, 'rouge_', 8), x, z, 0, k), -.024)
def paravent(I, h=1.72, l=.46):
    """le paravent : devant, trois chats peints au clair de lune ; derrière, son enquête, que personne ne voit de la porte"""
    x, y, a = -.6, 0, .38
    for i in range(3):
        s = 1 if i % 2 == 0 else -1; dx, dy = math.cos(a*s)*l, math.sin(a*s)*l; cx, cy = x+dx/2, y+dy/2
        with I.dans(T((cx, cy, 0)) @ R(a*s, 4, 'Z')):
            [I.poutre((q*(l/2-.02), 0, .001), (q*(l/2-.02), 0, h-.03+.0), .04, .035, B, .01, ton=nu(I, 'sombre')) for q in (-1, 1)]; I.bloc((0, 0, h*.52), (l-.05, .014, h*.9), TI, .003, ton=nu(I, '#8f7a5c')); I.tube([(-(l/2-.02), 0, h-.04), (0, 0, h+.09), (l/2-.02, 0, h-.04)], .02, B, nu(I, 'sombre'), 8, 4); [I.poutre((-l/2+.02, 0, z), (l/2-.02, 0, z), .035, .03, B, .01, ton=nu(I, 'sombre')) for z in (.1, h-.06)]
            nm = ('mistigri', 'pompon', 'noisette')[i]; c = SEPT[nm][0]; L = D.tr(D.rond(0, 0, .11, '#f2e2b0', 20) if i == 1 else D.etoile(.03, '#f2e2b0', 5), .02, h*.82)+sum((D.etoile(.013, '#f2e2b0', 4) if False else D.tr(D.etoile(.014, '#f2e2b0', 4), q_, z_) for q_, z_ in ((-.13, h*.7), (.13, h*.62), (-.05, h*.9), (.14, h*.88))), []); L += [([(-l*.42, .16), (l*.42, .16), (l*.42, .34+.05*i), (0, .42), (-l*.42, .36)], '#26304a')]+V_.ov(0, .56, .11, .2, c, 18)+D.trait([(.08, .42), (.17, .5), (.15, .68)], .035, c, 4)+D.tr(tete_dessin(nm, .62), 0, .82); V_.pose_dessin(I, fusain(L), -.009)
            with I.dans(R(math.pi, 4, 'Z')): V_.pose_dessin(I, [([(-l*.42, .2), (l*.42, .2), (l*.42, h*.9), (-l*.42, h*.9)], '#8a7458')], -.009); [pose(I, decalque, (-.09, .09, -.05, .1)[j]+u(I, .02), -.01, .45+.33*j+u(I, .04), i*4+j, .17, .22) for j in range(4)]; I.tube([(-.09, -.024, .5), (.09, -.024, .85), (-.05, -.024, 1.15), (.1, -.024, 1.5)], .0028, TI, C['rouge_'], 4)
        x += dx; y += dy
def armoire_secrete(I, l=1.15, h=2.15, p=.42):
    """l'armoire secrète : ses portes imitent une bibliothèque ; ouvertes, on voit ce qu'elle a rapporté de ses recherches"""
    c = '#5a3a2e'; I.bloc((0, -.012, h/2), (l, .024, h), B, .005, ton=C['#3a2a3a']); [I.bloc((s*(l/2-.02), -p/2, h/2), (.045, p, h), B, .01, ton=nu(I, c)) for s in (-1, 1)]; Z = (.05, .48, .88, 1.24, 1.62); [I.bloc((0, -p/2, z), (l-.05, p-.03, .03), B, .007, ton=nu(I, c, 1.1, 1.25)) for z in Z]; I.bloc((0, -p/2, h), (l+.08, p+.06, .07), B, .018, ton=nu(I, c)); q = Z
    [pose(I, pierre_gravee, x, -p*.55, q[0]+.016, n, w, hh, rz=u(I, .3)) for x, n, w, hh in ((-.36, 0, .24, .3), (-.05, 3, .2, .24), (.27, 5, .28, .33))]; [pose(I, O.rouleau, x, -p*.5, q[1]+.03+.055*j, .34, .026, ('rouge_', None, 'embleu')[(i+j) % 3], rz=math.pi/2+u(I, .08)) for j in range(3) for i, x in enumerate([-.44+.07*t+.035*j for t in range(5-j)])]
    pose(I, lambda I: (I.tour([(.085, 0), (.09, .02), (.075, .03), (.003, .03)], 20, B, ton=nu(I, 'sombre')), I.nappe(lambda a, b: (math.sin(b*math.pi)*.055*(a-.5)*2*(1-.3*b), -.012*math.sin(a*math.pi*3), .04+.17*b), 14, 14, PA, lambda a, b: C['#f0c75a'] if abs(a-.5) > .05 else C['#b9862a']), I.tour([(.08, .03), (.082, .19), (.05, .255), (.002, .27)], 22, VE, ton=C['verre']), I.boule((0, 0, .285), .013, VE, 1, ton=C['verre'])), .06, -p*.55, q[1]+.016)
    [pose(I, D.bocal_vide, .26+.1*i, -p*.45, q[1]+.016, .042, .15) for i in range(2)]; pose(I, O.sphere, .3, -p*.55, q[2]+.016, .13) if False else pose(I, O.boite_poids if False else O.pile_livres, .32, -p*.5, q[2]+.016, 4); [pose(I, pierre_gravee, -.42+.17*i, -p*.6, q[2]+.016, i+6, .12, .16, rz=u(I, .3)) for i in range(4)]; I.boule((.0, -.05, 0), .001, MA, 1)
    pose(I, O.lanterne, -.36, -p*.55, q[3]+.02, .24, .07, 0) if False else None; pose(I, O.pile_livres, -.36, -p*.5, q[3]+.016, 5); pose(I, O.bougie, -.12, -p*.7, q[3]+.016, .1, .02); pose(I, lambda I: [I.boule((0, 0, .075), (.055, .07, .05), EM, 2, ton=nu(I, '#e6dcc4')), I.boule((0, -.075, .06), (.03, .05, .028), EM, 2, ton=nu(I, '#e6dcc4')), [I.boule((s*.028, -.045, .085), (.016, .012, .017), MA, 1, ton=C['sombre']) for s in (-1, 1)], [I.tube([(s*.04, 0, .11), (s*.09, .02, .17), (s*.08, -.02, .23)], [.013, .01, .004], EM, nu(I, '#b9a888'), 7, 2) for s in (-1, 1)]], .12, -p*.55, q[3]+.016); pose(I, D.bocal_vide, .36, -p*.55, q[3]+.016, .055, .2); I.nappe(lambda a, b: (.36+(b-.5)*.04, -p*.55, q[3]+.05+.24*a), 10, 3, PA, C['#1f1c22'])
    [pose(I, D.bocal_vide, -.4+.13*i, -p*.5, q[4]+.016, .05, .16+.03*(i % 2)) for i in range(3)]; pose(I, O.coffre, .25, -p*.5, q[4]+.016, .4, .24, .2, False, 'rouge'); I.tube([(math.cos(a)*.05-.0, -p-.0+.02, h-.2+math.sin(a)*.05) for a in range(7)], .004, ME, C['laiton'], 4, 0, True)
    for s in (-1, 1):       # les deux portes, ouvertes en grand
        with I.dans(T((s*(l/2-.01), -p-.01, 0)) @ R(s*1.92, 4, 'Z') @ T((-s*l/4, 0, 0))):
            I.bloc((0, 0, h/2), (l/2-.02, .03, h-.06), B, .01, ton=nu(I, c)); L = []
            for z in (.12, .5, .88, 1.26, 1.64):
                x = -l/4+.05
                while x < l/4-.08: w = I.r.uniform(.03, .055); hh = I.r.uniform(.24, .32); L.append(([(x, z), (x+w-.004, z), (x+w-.004, z+hh), (x, z+hh)], I.r.choice((ROSE, PRUNE, EAU, '#7a3a30', '#46607a', 'miel', '#6a7f4f')))); L.append(([(x+.004, z+hh*.72), (x+w-.008, z+hh*.72), (x+w-.008, z+hh*.8), (x+.004, z+hh*.8)], 'laiton')); x += w
            with I.dans(R(math.pi, 4, 'Z')) if False else I.dans(Matrix.Identity(4)): pass
            M_ = Matrix.Identity(4) if True else None; V_.pose_dessin(I, L, -.017); V_.pose_dessin(I, [([(-l*.2, .3), (l*.2, .3), (l*.2, h-.3), (-l*.2, h-.3)], 'parchemin')]+sum((D.tr(signe(j, .085), -.09, .5+.17*j)+D.trait([(-.01, .5+.17*j), (.05, .5+.17*j)], .007, '#8a7458', 1)+D.tr(D.trait([(-.02, -.03), (-.02, .03), (.02, .0), (-.02, -.0)], .009, '#4a4038', 1) if j % 3 == 0 else D.trait([(.02, .03), (-.02, .02), (.02, -.01), (-.02, -.03)], .009, '#4a4038', 2) if j % 3 == 1 else D.rond(0, 0, .02, '#4a4038', 10)+D.rond(0, 0, .012, 'parchemin', 10), .09, .5+.17*j) for j in range(8)), []), -.017, R(math.pi, 4, 'Z'))
def coffre_sept(I, l=1.2, p=.5, h=.52):
    """le coffre aux sept serrures : une par chat, en forme de patte ; la clé est au cou de chacun"""
    c = '#4a3a44'; I.bloc((0, 0, h*.36), (l, p, h*.72), B, .02, ton=nu(I, c)); I.nappe(lambda a, b: ((b-.5)*l, -math.cos(a*math.pi)*p*.5, h*.72+math.sin(a*math.pi)*h*.3), 12, 14, B, nu(I, c, 1.05, 1.15)); [I.ajoute([(s*l/2, -math.cos(a/12*math.pi)*p*.5, h*.72+math.sin(a/12*math.pi)*h*.3) for a in range(13)], [list(range(13)) if s < 0 else list(range(12, -1, -1))], B, nu(I, c)) for s in (-1, 1)]; [I.tube([(x*l, -math.cos(a/12*math.pi)*(p*.5+.006), h*.72+math.sin(a/12*math.pi)*(h*.3+.006)) for a in range(13)]+[(x*l, p*.5+.006, .02)], .016, ME, nu(I, 'fer'), 6) or I.bloc((x*l, -p/2-.006, h*.36), (.04, .014, h*.7), ME, .004, ton=nu(I, 'fer')) for x in (-.47, -.24, .24, .47)]
    for i in range(7): x = (i-3)*l*.125; I.bloc((x, -p/2-.012, h*.52), (.085, .02, .105), ME, .008, ton=nu(I, ('laiton', 'cuivre')[i % 2])); V_.pose_dessin(I, D.tr(patte(.021, 'noir', i == 0), x, h*.525), -p/2-.0235)
def bureau_chercheuse(I, l=1.25):
    """ce qu'il y a sur le bureau : la pierre à la loupe, les relevés, la chandelle qui a coulé, les outils fins"""
    pose(I, pierre_gravee, 0, .02, .002, 2, .24, .28, rz=.1); pose(I, lambda I: (I.tour([(.06, 0), (.062, .012), (.015, .02)], 14, ME, ton=nu(I, 'laiton')), I.tube([(0, 0, .015), (0, .0, .22), (-.05, -.04, .3)], .007, ME, nu(I, 'laiton'), 7, 2), I.tube([(-.05+math.cos(a)*.075-.06, -.05, .27+math.sin(a)*.075) for a in [i/18*tau for i in range(18)]], .008, ME, nu(I, 'laiton'), 7, 0, True), I.rond((-.11, -.05, .27), (-.11, -.053, .27), .07, .07, 18, VE, ton=C['verre'])), .22, -.06, .002)
    pose(I, O.livre_ouvert, -.33, -.05, .002, .38, .27, 'papier', O.lignes); [I.rond((x, y, .002), (x, y, z), .021, .019, 12, CI, ton=nu(I, 'creme')) or [I.tube([(x+math.cos(a)*.02, y+math.sin(a)*.02, z*.95), (x+math.cos(a)*.028, y+math.sin(a)*.028, .01)], .008, CI, nu(I, 'creme'), 5) for a in (.5, 2.2, 4.1)] or O.flamme(I, (x, y, z)) for x, y, z in ((.42, .16, .16), (.48, .1, .1), (.38, .09, .07))]; pose(I, O.encrier, -.08, -.17, .002); pose(I, O.plume, -.5, .15, .002, rz=.6); [I.tube([(.25+.035*i, -.24, .008), (.26+.035*i, -.12, .01)], .005, ME if i % 2 else B, nu(I, 'fer' if i % 2 else 'miel'), 6) for i in range(4)]; pose(I, O.pile_livres, -.48, .14, .002, 5) if l > 1.2 else None; pose(I, O.compas, .05, -.2, .004, .17) if hasattr(O, 'compas') else None
def tenue_expedition(I, l=1.0):
    """sa vieille tenue de chercheuse, encore pleine de poussière : le chapeau, la corde, la lanterne sourde, la pioche, la sacoche, la gourde"""
    I.bloc((0, -.014, 0), (l, .028, .12), B, .012, ton=nu(I, 'chene')); X_ = [-l/2+l/5*(i+.5) for i in range(5)]; [I.tube([(x, -.02, -.01), (x, -.09, -.01), (x, -.1, .02)], .01, B, nu(I, 'miel'), 7, 1) for x in X_]
    with I.dans(T((X_[0], -.07, -.12)) @ R(1.35, 4, 'X')): I.tour([(.17, 0), (.175, .008), (.09, .02), (.085, .09), (.05, .115), (.002, .11)], 22, CU, ton=nu(I, 'cuir')); I.tour([(.091, .022), (.088, .045)], 22, TI, ton=C['#7a3a30'])
    with I.dans(T((X_[1], -.05, .0))): corde_roulee(I, .12, 'lin_', 6)
    I.tube([(X_[2]-.02, -.06, .03), (X_[2]+.03, -.06, -.62)], .017, B, nu(I, 'miel'), 8, 1); I.tube([(X_[2]-.2, -.06, -.04), (X_[2]-.05, -.06, .025), (X_[2]+.05, -.06, .03), (X_[2]+.17, -.06, -.02)], [.004, .02, .02, .012], ME, nu(I, 'fer'), 8, 3)
    pose(I, O.lanterne, X_[3], -.1, -.02, .22, .065, .05); I.nappe(lambda a, b: (X_[4]+(a-.5)*.26, -.05-.06*math.sin(a*math.pi)**.5, -.2-.24*b), 12, 7, CU, nu(I, 'cuir')); I.nappe(lambda a, b: (X_[4]+(a-.5)*.27, -.056-.065*math.sin(a*math.pi)**.5, -.19-.13*b*(1-(a-.5)**2)), 12, 5, CU, nu(I, 'cuir', .72, .8)); [I.tube([(X_[4]+s*.12, -.05, -.21), (X_[4], -.05, .0)], .008, CU, nu(I, 'cuir', .7, .8), 5) for s in (-1, 1)]
def chaussettes_cheminee(I, l=1.3):
    """sept chaussettes de laine au manteau, une par chat"""
    P_ = D.chute((-l/2, 0, 0), (l/2, 0, 0), .05, 28); I.tube(P_, .005, TI, C['lin_'], 5)
    for i in range(7): x, y, z = P_[2+4*i]; k = (1.25, .75, 1, 1, 1, 1.05, .9)[i]; c = nu(I, (PRUNE, ROSE, EAU, 'souci', '#46505f', '#8a5a3a', '#a9b98c')[i]); I.tube([(x, -.02, z-.01), (x, -.02, z-.1*k), (x+.01, -.03, z-.135*k), (x+.05*k, -.05, z-.15*k)], [.026*k, .025*k, .028*k, .018*k], TI, c, 9, 2); I.tube([(x, -.02, z), (x, -.02, z-.025)], .031*k, TI, C['creme'], 10); V_.pose_dessin(I, D.tr(patte(.011*k, 'creme', i == 0), x, z-.07*k), -.05)
import objets3 as O3
def portrait(I, nom='caramel', l=.34, h=.42, ovale=False, c='miel'):
    """le portrait d'un de ses chats, dessiné au charbon et à la terre sur un bout de planche"""
    I.bloc((0, -.012, 0), (l, .024, h), B, .014, (0, u(I, .03), 0), ton=nu(I, ('#a98a62', '#9b7b55', '#b39568')[len(nom) % 3])); V_.pose_dessin(I, fusain(D.tr(tete_dessin(nom, min(l, h)*2.1), 0, 0)), -.0245); I.tube([(-.05, -.012, h/2-.01), (0, -.01, h/2+.05), (.05, -.012, h/2-.01)], .004, TI, nu(I, '#8f7a58'), 4)
def trone_moustache(I):
    """la place de Moustache : un tonneau coupé, garni de laine, et personne d'autre n'y dort"""
    I.tour([(.36, 0), (.4, .14), (.4, .34), (.36, .36), (.36, .24), (.003, .2)], 20, B, ton=nu(I, '#7a5a3d'), irr=.02); [I.tour([(.385+.012*k, z), (.41, z), (.41, z+.04), (.385+.012*k, z+.04)], 20, ME, ton=nu(I, 'fer')) for k, z in ((0, .06), (1, .26))]; I.boule((0, 0, .25), (.33, .33, .09), TI, 3, .08, ton=nu(I, '#cdbb95')); [I.tube([(math.cos(a)*.34, math.sin(a)*.34, .34+u(I, .015)) for a in [i/18*tau for i in range(18)]], .035, TI, nu(I, '#a58e6c'), 7, 0, True)]
def guet(I):
    """son poste d'observation : une bougie à encoches, un caillou par passant, une boîte"""
    pose(I, O3.bougie_heures, -.2, .05, 0, .2); [I.boule((-.02+.045*(i % 5), -.08+.05*(i//5), .009), (.013, .012, .009), P, 1, .1, ton=nu(I, '#a59a88')) for i in range(9)]; pose(I, lambda I: boite(I, .18, .14, .1, 'chene'), .28, .05, 0)
def salle(b, I):
    A, = pieces_de(b, I, 'odette'); S = Vie(I, b, A); r = I.r; X, Y, H = S.X, S.Y, S.H; A.b = [q for q in A.b if q[3] != 'atre']; A.zones = [rect(-2.3, -.75, -Y, -Y+1.25)]; A.cibles = [(-1.5, -Y+.8), (-.2, .3), (-2.0, .1), (1.95, 1.38), (.7, -1.55)]
    coque(S, ('planches', '#8f7358'), '#4a3140', '#b9776c', {'v':'#4f7f78', 'a':'#c99a86', 'd':'#b9776c', 'g':'#c99a86'}, PRUNE, .9, '#5a3a30', '#b08a64', (-1.25, 1.35), .9, 2, .17, solives=('#6a4638', '#6a4638', '#7a4a63', '#6a4638', '#4f7f78', '#6a4638'))
    frises(S, 'avgd', .9, lambda I, L: D.filet(I, L, 0, .04, 'creme')); frises(S, 'avgd', .46, suite(tuple(D.tr(patte(.07, '#e2c6bd', q == 0), 0, 0, (-1)**q*.25) for q in range(4)), .27)); frises(S, 'agd', 2.3, suite(tuple(D.tr(tete_dessin(n, .42), 0, 0) for n in NOMS), .3)); frises(S, 'agd', 1.95, suite((patte(.045, PRUNE), D.coeur(.035, 'creme')), .3)); frises(S, 'agd', 1.2, suite((D.tr(patte(.035, 'creme'), 0, .03), D.tr(patte(.035, 'creme'), 0, -.03)), .24))
    # LE VILLAGE DES CHATS, au fond ; les passerelles, le pont de corde, la chatière
    S.contre('v', .05, village_des_chats, 2.6, .72, 2.4, n='village des chats', jeu=.07); S.occ.append(('v', -1.3, 1.4, 0, 2.6)); zv = 1.62
    for nom, x, y, z, a, ps, k in (('moustache', .02, Y-.5, 1.65, 10, 'couche', .8), ('biscotte', -.42, Y-.5, .93, -30, 'assis', .72), ('mistigri', 1.02, Y-.42, 1.61, 25, 'assis', .72), ('caramel', -.66, Y-.52, .305, 40, 'etire', .7)): S(le, x, y, z, a, nom, ps, k, 'laiton')
    for nom, t, z, l, pt, c in (('g', 1.5, 2.12, 2.2, .1, ROSE), ('g', -1.15, 2.42, 2.0, 0, EAU), ('a', 1.6, 2.38, 2.2, 0, PRUNE), ('a', -1.55, 2.42, 2.0, 0, 'souci')): S.acc(nom, t, z, passerelle, l, .2, .2, l, pt, .24, c)
    S(le, -X+.15, 1.2, 2.145, 95, 'grisette', 'debout', .8, 'laiton'); S(le, -X+.15, -1.6, 2.435, 80, 'pompon', 'boule', .75); S(le, 1.2, -Y+.15, 2.395, 175, 'noisette', 'couche', .72, 'laiton')
    with I.obj('pont de corde'): pont_de_corde(I, (-.35, Y-.5, 2.26), (-.35, -Y+.25, 2.3), .12)
    S.acc('a', -.55, .0, chatiere, .36, 0, .34)
    # le feu, les fauteuils, le grand tapis à tête de chat, le trône de Moustache
    S.contre('d', .1, cheminee_u, 1.8, .85, H, 1.7, H-.06, .74, '#ddd0b5', '#5a3a30', n='#cheminee'); S.monte(X-1.2, .1, .8, 34, (1, .5, .2)); S(tapis_u, .5, .05, .004, -25, 1.2, 1.6); S.sol(fauteuil_u, 1.45, -1.12, -132, .85, .85, 1.3, EAU, 'creme', nom='fauteuil'); S(tricot_geant, .95, -.62, .02, -132, .8, 1.0) if False else None
    S.sol(fauteuil_de_moustache, 1.62, .62 if False else .3, -90, .9, .8, 1.1, nom='trone de Moustache') if False else S.sol(trone_moustache, -1.13, 1.0, 40, .9, .9, 1.1, nom='trone de Moustache')
    import mobilier_couture as K; S(O.panier, .8, -1.55, .003, 0, .2, .22, True, 'miel')
    with I.dans(T((.8, -1.55, .22))), I.obj('pelotes'): [pose(I, K.pelote, math.cos(i*2.4)*.11*math.sqrt(i/8), math.sin(i*2.4)*.11*math.sqrt(i/8), .03+.05*(1-i/8), .06, (ROSE, PRUNE, EAU, 'creme', 'souci')[i % 5]) for i in range(9)]
    A.bloque(rect(.57, 1.03, -1.78, -1.32), 0, .3, 'panier'); [S(K.pelote, x, y, .05, 0, .05, c) for x, y, c in ((.2, -.9, 'rouge_'), (-.75, .7, 'souci'), (.05, 1.05, EAU))]
    # LE COIN DE LA CHERCHEUSE, caché derrière le paravent
    S.sol(paravent, 1.52, 2.42, 268, 1.35, .3, 1.75, nom='paravent'); S.contre('v', 2.5, O.table_u, 1.4, .64, .82, 1.35, .6, .78, centre=True, n='bureau de la chercheuse'); S(bureau_chercheuse, 2.5, Y-.35, .792, 0, 1.3); S.contre('d', 1.75, armoire_secrete, 1.2, .5, 2.2, 1.15, 2.12, .4); S.sol(O.tabouret_u, 2.25, 2.12, 0, .36, .36, .5, nom='tabouret'); S.lum += [((2.6, Y-.75, 1.35), 10, (1, .72, .36)), ((X-.75, 1.75, 1.55), 7, (.62, .95, .7))]
    S.occ += [('v', 1.6, 3.3, 0, .85), ('d', 1.1, 2.6, 0, 2.3)]; S(corde_roulee_sol, 1.95, 2.85, .003, 0) if False else None; S(O.panier, 1.78, 2.86, .003, 0, .13, .2, False, 'racine'); [S(O.rouleau, 1.78+.05*math.cos(i*2.1), 2.86+.05*math.sin(i*2.1), .3, 0, .02, .02) if False else None for i in range(3)]; S(pierre_gravee, 3.12, 1.0+1.62, .0, -40, 4, .3, .36) if False else None; S.acc('v', 2.87, 1.48, panneau_enquete, .86, .5, .5, .84, .95); S.lum[-1:] = [((X-1.0, 1.5, 2.0), 6, (.72, .95, .7))]; S.sol(coffre_sept, -X+.32, -1.35, 90, 1.25, .54, .7, nom='coffre aux sept serrures'); S.occ.append(('g', -2.0, -.7, 0, .75))
    for z in (1.02, 1.36, 1.7): console(S, 'g', -2.1, -.55, z, .22, '#5a3a30'); S(carnets, -X+.03, -1.32, z+.003, 90, 1.5, 44)
    S.occ.append(('g', -2.15, -.5, .8, 1.98)); S.place([('a', -2.75), ('a', .3)], (1.8,), tenue_expedition, 1.0, .7, .1, .98)
    # son lit, sa cuisine, son poste d'observation
    S.contre('v', -2.35, lit_u, 1.3, 2.05, 1.2, 1.2, 1.95, (ROSE, 'creme', PRUNE), centre=True, n='lit'); S.contre('g', .35, evier_u, 1.0, .6, .95, .95, .56, .84); S.contre('a', 1.6, O.table_u, 1.15, .6, .82, 1.1, .56, .78, centre=True, n='table d observation'); S(guet, 1.6, -Y+.3, .79, 180); S(O.livre_ouvert, 1.3, -Y+.36, .79, 180, .34, .24, 'papier', O.lignes); S(O.lampe, 2.02, -Y+.25, .79, 0); S(O.chope, 1.58, -Y+.48, .79, 200, 'creme', EAU, .036, .07); S.sol(O.chaise_u, 1.5, -Y+1.0, 180, .46, .46, .95, nom='chaise') if False else None
    S.contre('a', .2, vaisselier_u, 1.05, .46, 1.85, 1.0, 1.75, .42, '#5a3a30', (('assiettes', 'bols', 'chopes'), ('chopes', 'assiettes'), ('gres', 'cruches', 'bols'))); S(gamelles, .05, Y-1.0, .003, 0); A.bloque(rect(-.62, .72, Y-1.15, Y-.85), 0, .1, 'gamelles') if False else None; S(canne, -.92, -Y+.06, .003, 180)
    S.place([('d', -1.35), ('d', -1.25)], (1.65,), portrait, .46, .3, .3, 'moustache', .38, .48); [S.place([], (1.62, 1.55, 1.45), portrait, .42, .27, .27, n, .3+.03*(i % 2), .38, i % 2 == 1, ('miel', 'laiton', 'rouge', 'sombre')[i % 4]) for i, n in enumerate(NOMS[1:])]
    menage_u(S, 'a', 2.75); S.rideaux(('#f0e4d4', PRUNE)); PT = [(napperon, .13, .12), (O3.gourde, .11), (O.sachet, .07, .05, .11), (O.chope, .08, 'creme', EAU, .036, .07), (O.bougie, .07, .12, .018), (K.tricot, .28), (O.pile_bols, .1, 3, .06), (O3.bete_bois, .1, 1.1, 2), (O3.bete_bois, .1, 1.1, 2), (O3.bete_bois, .1, 1.1, 2), (K.pelote, .07, .05, ROSE)]
    S.bords(('livres', 'gres', 'bobines', 'boites', 'chopes', 'plantes', 'vides'), PT, ('etagere', 'armoire'), ('commode', 'coffre', 'banc'), '#5a3a30', motif=D.tr(tete_dessin('noisette', 1.0), 0, 0), cols=(ROSE, EAU, PRUNE)); S.comble(('livres', 'chopes', 'plantes', 'gres', 'bobines', 'boites'), [(decalque, .3, .2, .2, (1.4, 1.7), 5, .24, .3)], 16)
    S.milieu([(panier_chat, .5, .5, .31, .22, EAU), (gueridon_u, .76, .76, .95, ('creme', ROSE)), (O.tabouret_u, .36, .36, .48)], .5); S.coins([(O.panier, .42, .42, .3, .18, .22, True, 'racine'), (O.sabots, .3, .3, .12), (D.caisse_bocaux, .5, .34, .3, 3, 2, .055, .16)])
    with I.obj('mobile de poissons'):
        for x, y, L_, c in ((-2.5, 1.9, .5, 'embleu'), (-2.2, 2.2, .62, ROSE), (-2.75, 2.35, .42, 'souci'), (-2.35, 1.6, .7, EAU), (.9, 1.3, .5, 'souci'), (1.5, -.3, .42, 'embleu'), (-1.4, -.6, .45, EAU)): I.tube([(x, y, H-.28), (x, y, H-.28-L_+.03)], .0016, TI, C['creme'], 3); poisson(I, x, y, H-.28-L_, .07, c)
    S(tapis_u, -1.5, -1.7, .004, 0, .9, 1.35, (PRUNE, 'creme', ROSE, EAU)); S(tapis_u, -2.35, .25, .004, 90, .7, 1.1, (EAU, 'creme', PRUNE, ROSE)); S(le, -1.13, 1.0, .2, 40, 'moustache', 'boule', 1.0) if False else None
    S.pend([(O.bouquet_pendu, .4, 'thym', .34), (O.bouquet_pendu, .4, 'lavande', .34), (panier_pendu, .5, .14, .12)], 8)
    for x, y, e in ((-1.5, -1.0, 26), (.5, 1.75, 30), (1.9, -1.9, 22), (-2.4, .9, 18)): S.lampe(x, y, H-.29, e, .3, .09, c=W_)
    S.monte(0, 1.6, 1.3, 9, W_); S.jour(6); S.fini(); return [(p, e*.75, c) for p, e, c in S.lum], [A]
def chat_porcelaine(I, k=0):
    """un petit chat de porcelaine, comme ceux qu'on gagne à la foire"""
    c = nu(I, ('creme', 'embleu', ROSE)[k % 3]); I.boule((0, 0, .035), (.032, .036, .036), EM, 2, ton=c); I.boule((0, -.012, .085), (.026, .024, .023), EM, 2, ton=c); [I.rond((s*.014, -.012, .1), (s*.019, -.012, .124), .009, .001, 5, EM, ton=c) for s in (-1, 1)]; I.tube([(.02, .03, .015), (.045, .01, .02), (.04, -.015, .045)], [.009, .008, .005], EM, c, 6, 2); [I.boule((s*.009, -.034, .088), .003, EM, 1, ton=C['noir']) for s in (-1, 1)]; I.tour([(.022, 0), (.024, .006)], 12, EM, (0, -.008, .064), ton=C['rouge_'])
