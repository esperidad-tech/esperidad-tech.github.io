"""Les frères Pion, Achille et Octave, jumeaux. Pas une journée sans se chamailler, pas une soirée sans jouer. L'un aime le noir, l'autre le blanc : la maison est coupée en deux, au centimètre.
Leur passion : les jeux. Ils en inventent, ils en taillent, ils trichent. Le score est au mur depuis vingt-deux ans : égalité."""
from vie import *
NOI, BLA, OR4, ROU4, VER4 = '#332c30', '#eee3cd', '#c9973c', '#a33f38', '#44705a'
def piece_echec(I, k=0, c=BLA, s=1.0):
    """une pièce d'échecs : pion, tour, fou, cavalier, dame, roi"""
    q = nu(I, c, .94, 1.06); t = lambda P_, n=18: I.tour([(r*s, z*s) for r, z in P_], n, B, ton=q); b = [(.05, 0), (.053, .012), (.042, .02), (.044, .032), (.03, .045)]
    if k == 0: t(b+[(.017, .08), (.026, .09), (.016, .096)]); I.boule((0, 0, .115*s), .026*s, B, 2, ton=q)
    if k == 1: t(b+[(.026, .1), (.036, .115), (.036, .145), (.026, .146), (.026, .13), (.002, .13)]); [I.bloc((math.cos(a)*.032*s, math.sin(a)*.032*s, .152*s), (.018*s, .016*s, .018*s), B, .002, (0, 0, a), ton=q) for a in [i/5*tau for i in range(5)]]
    if k == 2: t(b+[(.018, .1), (.03, .112), (.018, .12), (.03, .145), (.02, .172), (.003, .185)]); I.boule((0, 0, .19*s), .009*s, B, 1, ton=q)
    if k == 3: t(b+[(.03, .06)]); I.tube([(0, .008*s, .05*s), (0, .02*s, .1*s), (0, .0, .15*s), (0, -.028*s, .152*s), (0, -.05*s, .13*s)], [.032*s, .027*s, .027*s, .022*s, .013*s], B, q, 9, 3); [I.ajoute([(a*.012*s, .008*s, .165*s), (a*.02*s, .0, .165*s), (a*.015*s, .008*s, .192*s)], [[0, 1, 2], [2, 1, 0]], B, q) for a in (-1, 1)]; [I.boule((0, (.03-.004*i)*s, (.09+.018*i)*s), (.006*s, .014*s, .013*s), B, 1, ton=q) for i in range(5)]
    if k == 4: t(b+[(.018, .13), (.032, .145), (.018, .152), (.036, .192), (.03, .192), (.002, .185)]); [I.boule((math.cos(a)*.034*s, math.sin(a)*.034*s, .197*s), .006*s, B, 1, ton=q) for a in [i/8*tau for i in range(8)]]; I.boule((0, 0, .2*s), .011*s, B, 1, ton=q)
    if k == 5: t(b+[(.019, .14), (.034, .155), (.019, .163), (.034, .2), (.022, .208), (.002, .212)]); I.bloc((0, 0, .232*s), (.009*s, .009*s, .04*s), B, .001, ton=q); I.bloc((0, 0, .236*s), (.028*s, .009*s, .009*s), B, .001, ton=q)
def geante(I, k=0, c=BLA, h=.95): piece_echec(I, k, c, h/(.14, .165, .2, .19, .21, .255)[k])
def echiquier(I, r=.24, pieces=True):
    """l'échiquier et la partie en cours"""
    I.bloc((0, 0, .012), (2*r+.05, 2*r+.05, .024), B, .006, ton=nu(I, '#6a4028')); q = 2*r/8; [I.bloc((-r+q*(i+.5), -r+q*(j+.5), .0245), (q-.001, q-.001, .004), B, .0006, ton=nu(I, BLA if (i+j) % 2 else NOI, .95, 1.05)) for i in range(8) for j in range(8)]
    if pieces: [pose(I, piece_echec, -r+q*(i+.5), -r+q*(j+.5), .027, k, c, q/.115) for i, j, k, c in ((0, 0, 1, BLA), (1, 2, 3, BLA), (4, 0, 5, BLA), (3, 3, 0, BLA), (5, 1, 0, BLA), (6, 1, 0, BLA), (2, 1, 0, BLA), (3, 0, 4, BLA), (0, 7, 1, NOI), (4, 7, 5, NOI), (5, 4, 4, NOI), (4, 4, 0, NOI), (6, 6, 0, NOI), (7, 6, 0, NOI), (2, 5, 3, NOI), (1, 6, 0, NOI), (5, 6, 2, NOI))]
def table_jeu(I, c1=NOI, c2=BLA):
    """la table du grand match : le plateau dans le bois, un pied noir, un pied blanc"""
    I.bloc((0, 0, .7), (.95, .8, .06), B, .018, ton=nu(I, '#6a4028')); [I.tour([(.045, 0), (.06, .04), (.03, .1), (.05, .3), (.028, .5), (.05, .62), (.05, .67)], 14, B, (sx*.36, sy*.28, 0), ton=nu(I, c1 if sx < 0 else c2)) for sx in (-1, 1) for sy in (-1, 1)]; pose(I, echiquier, 0, 0, .73, .29); [pose(I, piece_echec, s*.41, -.25+.09*i, .73, i % 3, c1 if s > 0 else c2, .55) for s in (-1, 1) for i in range(5)]
def de_tabouret(I, s=.42, c=BLA, p=NOI):
    """un dé pour s'asseoir"""
    I.bloc((0, 0, s/2), (s, s, s), B, .05, ton=nu(I, c)); P_ = {1:[(0, 0)], 3:[(-1, -1), (0, 0), (1, 1)], 5:[(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)], 2:[(-1, 1), (1, -1)], 6:[(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    for n, M in ((5, T((0, 0, s+.001))), (3, T((0, -s/2-.001, s/2)) @ R(math.pi/2, 4, 'X')), (2, T((s/2+.001, 0, s/2)) @ R(math.pi/2, 4, 'Y')), (6, T((-s/2-.001, 0, s/2)) @ R(-math.pi/2, 4, 'Y'))):
        with I.dans(M): [I.tour([(s*.075, 0), (.002, .001)], 14, EM, (x*s*.26, y*s*.26, 0), ton=C[p]) for x, y in P_[n]]
def domino(I, a=5, b=3, L=.5):
    """un domino géant, debout contre le mur"""
    l = L/2; I.bloc((0, -.03, L/2), (l, .06, L), B, .014, ton=nu(I, NOI)); I.bloc((0, -.0605, L/2), (l*.86, .003, .008), B, .001, ton=C[BLA]); P_ = {0:[], 1:[(0, 0)], 2:[(-1, 1), (1, -1)], 3:[(-1, 1), (0, 0), (1, -1)], 4:[(-1, -1), (-1, 1), (1, -1), (1, 1)], 5:[(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)], 6:[(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}; [I.rond((x*l*.26, -.06, z0+z*l*.26), (x*l*.26, -.0635, z0+z*l*.26), l*.085, l*.085, 12, EM, ton=C[BLA]) for n, z0 in ((a, L*.75), (b, L*.25)) for x, z in P_[n]]
def carte_geante(I, k=0, h=.72):
    """une carte à jouer grande comme une porte de placard"""
    l = h*.66; c = (ROU4, NOI)[k % 2]; sym = lambda q: D.coeur(q, c) if k % 4 == 0 else [([(0, -q), (q*.7, 0), (0, q), (-q*.7, 0)], c)] if k % 4 == 2 else D.tr(D.coeur(q, c), 0, 0, math.pi)+[([(-q*.15, -q*.4), (q*.15, -q*.4), (q*.35, -q*1.3), (-q*.35, -q*1.3)], c)] if k % 4 == 1 else D.rond(0, q*.5, q*.48, c, 12)+D.rond(-q*.5, -q*.15, q*.48, c, 12)+D.rond(q*.5, -q*.15, q*.48, c, 12)+[([(-q*.12, 0), (q*.12, 0), (q*.35, -q*1.2), (-q*.35, -q*1.2)], c)]
    with I.dans(R(u(I, .08), 4, 'Y')): I.bloc((0, -.01, 0), (l, .014, h), PA, .02, ton=C[BLA]); L = D.tr(sym(.035*h/.5), -l*.36, h*.37)+D.tr(sym(.035*h/.5), l*.36, -h*.37, math.pi); L += D.tr(sym(.14*h/.72), 0, 0) if k > 3 else [([(-l*.32, -h*.36), (l*.32, -h*.36), (l*.32, h*.36), (-l*.32, h*.36)], '#e0cda0')]+sum((D.tr(D.rond(0, h*.13, h*.075, '#f0cfae', 14)+[([(-h*.1, h*.19), (h*.1, h*.19), (h*.12, h*.29), (h*.06, h*.24), (0, h*.3), (-h*.06, h*.24), (-h*.12, h*.29)], OR4)]+[([(-h*.13, 0), (h*.13, 0), (h*.09, h*.07), (-h*.09, h*.07)], c)]+D.rond(-h*.025, h*.14, h*.009, NOI, 6)+D.rond(h*.025, h*.14, h*.009, NOI, 6)+D.trait([(-h*.02, h*.105), (h*.02, h*.105)], h*.008, ROU4, 1), 0, 0, a) for a in (0, math.pi)), []); V_.pose_dessin(I, L, -.018)
def score(I, l=1.15, h=.95):
    """l'ardoise du score : vingt-deux ans de bâtons, et toujours égalité"""
    I.bloc((0, -.013, 0), (l, .026, h), B, .012, ton=nu(I, '#6a4028')); I.bloc((0, -.029, 0), (l-.09, .006, h-.09), MA, .002, ton=C['#2c3536']); c = '#e9e4d8'; L = D.trait([(0, -h*.42), (0, h*.42)], .01, c, 1)+D.trait([(-l*.44, h*.27), (l*.44, h*.27)], .01, c, 1)+D.tr(D.trait([(-.04, -.04), (0, .05), (.04, -.04)], .012, c, 1)+D.trait([(-.024, -.01), (.024, -.01)], .01, c, 1), -l*.24, h*.36)+D.tr(D.trait([(math.cos(a)*.042, math.sin(a)*.045) for a in [i/14*tau for i in range(15)]], .012, c, 1), l*.24, h*.36)
    for s in (-1, 1):
        for j in range(5):
            for i in range(4): x, z = s*l*.24+(i-1.5)*.115, h*.18-.125*j; L += sum((D.trait([(x-.035+.02*q+u(I, .003), z-.035), (x-.035+.02*q+u(I, .003), z+.035)], .007, c, 1) for q in range(4)), [])+D.trait([(x-.05, z-.02), (x+.04, z+.02)], .007, '#e39a8f' if (i+j) % 3 == 0 else c, 1)
    V_.pose_dessin(I, L, -.033)
def boite_jeu(I, k=0): c = (ROU4, VER4, '#3f5f86', OR4, '#7a4a63', '#a5603a')[k % 6]; I.bloc((0, 0, .035), (.3, .22, .07), B, .008, ton=nu(I, c)); V_.pose_dessin(I, D.tr((D.etoile(.05, BLA, 5), D.coeur(.045, BLA), D.losange(.08, .11, BLA), D.spirale(.05, BLA, 2, .01), D.rond(0, 0, .04, BLA, 12), D.etoile(.05, BLA, 8, .5))[k % 6], 0, 0), 0, T((0, 0, .0705)) @ R(-math.pi/2, 4, 'X')); V_.pose_dessin(I, [([(-.12, .02), (.12, .02), (.12, .05), (-.12, .05)], BLA)], -.1105)
def etagere_jeux(I, l=1.4, h=2.05, p=.3, c=NOI, nz=5):
    I.bloc((0, -.012, h/2), (l, .022, h), B, .005, ton=nu(I, ROU4 if c == NOI else VER4, .7, .8)); [I.bloc((s*l/2, -p/2, h/2), (.05, p, h), B, .012, ton=nu(I, c)) for s in (-1, 1)]; hz = (h-.1)/nz; [I.bloc((0, -p/2, .05+hz*j), (l, p, .032), B, .008, ton=nu(I, c)) for j in range(nz+1)]
    for j in range(nz):
        z = .067+hz*j
        for i in range(4):
            x = -l/2+l/4*(i+.5); t = (i+j*3) % 5
            if t in (0, 1, 3): [pose(I, boite_jeu, x, -p*.5, z+.072*q, i+j+q, rz=u(I, .06)) for q in range(I.r.randint(2, 4))]
            elif t == 2: [pose(I, piece_echec, x-.09+.06*q, -p*(.4+.2*(q % 2)), z, q+j, BLA if q % 2 else NOI, 1.05) for q in range(4)]
            else: I.tour([(.07, 0), (.075, .1), (.07, .1), (.065, .02), (.003, .02)], 16, CU, (x, -p*.5, z), ton=nu(I, 'cuir')); [I.bloc((x+u(I, .035), -p*.5+u(I, .035), z+.1+.012*(q % 3)), (.024, .024, .024), EM, .004, (u(I, 1), u(I, 1), u(I, 1)), ton=C[BLA if q % 2 else ROU4]) for q in range(8)]
def quilles(I): [I.tour([(.03, 0), (.035, .02), (.055, .1), (.028, .24), (.036, .29), (.003, .325)], 14, EM, (((i % 3)-1)*.17+(.085 if i//3 == 1 else 0), (i//3-1)*.15, 0), ton=nu(I, BLA)) or I.tour([(.0305, .22), (.0305, .24)], 14, EM, (((i % 3)-1)*.17+(.085 if i//3 == 1 else 0), (i//3-1)*.15, 0), ton=C[ROU4]) for i in range(8)]; I.boule((.1, -.42, .09), .09, B, 3, ton=nu(I, ROU4))
def jeu_oie(I, r=1.0):
    """LE JEU DE L'OIE, peint par terre : on y joue avec ses pieds"""
    n = 40; L = []; f = lambda t: (r*(.98-.72*t), t*2.55*tau)
    for i in range(n):
        (q0, a0), (q1, a1) = f(i/n), f((i+.94)/n); w = r*.115; c = (BLA, ROU4, OR4, VER4, '#e0cda0', '#3f5f86')[i % 6]; P_ = [(math.cos(a)*q, math.sin(a)*q) for a, q in [(a0+(a1-a0)*k/4, q0+(q1-q0)*k/4+w) for k in range(5)]+[(a0+(a1-a0)*k/4, q0+(q1-q0)*k/4-w) for k in range(4, -1, -1)]]; L.append((P_, c)); m = (a0+a1)/2; qm = (q0+q1)/2; L += D.tr(D.oiseau(r*.05, NOI if c != NOI else BLA, OR4), math.cos(m)*qm, math.sin(m)*qm, m-math.pi/2) if i % 5 == 4 else D.rond(math.cos(m)*qm, math.sin(m)*qm, r*.022, NOI if c == BLA else BLA, 8)
    L += D.rond(0, 0, r*.16, OR4, 18)+D.etoile(r*.12, ROU4, 5)
    with I.dans(R(-math.pi/2, 4, 'X')): V_.pose_dessin(I, L, 0, None, .0004)
def sol_damier(I, w, d, q=.46):
    nx, nz = max(2, round(w/q)), max(2, round(d/q)); a, b_ = w/nx, d/nz
    for i in range(nx):
        for j in range(nz): x = -w/2+a*(i+.5); n = (i+j) % 2; I.bloc((x+u(I, .003), -d/2+b_*(j+.5)+u(I, .003), -.021), (a-.008, b_-.008, .044), B, .007, (0, 0, u(I, .006)), ton=nu(I, ('#d9c9aa', '#4a3c38')[n], .82, 1.1), main=.4)
def salle(b, I):
    A, U = pieces_de(b, I, 'm4'); S = Vie(I, b, A); r = I.r; X, Y, H = S.X, S.Y, S.H; A.b = [q for q in A.b if q[3] != 'atre']; xs = X-b['el']; A.zones = [rect(.8, 2.4, -Y, -Y+1.2), rect(xs-.8, xs+.1, Y-1.1, Y)]; A.cibles = [(1.6, -Y+.8), (xs-.45, Y-.6), (-1.2, -1.6), (1.3, .8)]; S.occ += [('v', xs-.1, X, 0, H)]; moit = lambda x: BLA if x < 0 else '#4a4148'
    coque(S, None, '#2a2224', '#e0d2b8', {'a':lambda x: '#4a4148' if x < 0 else '#e0d2b8', 'v':lambda x: '#e0d2b8' if x < 0 else '#4a4148', 'g':'#e0d2b8', 'd':'#4a4148'}, ROU4, .9, '#4a3830', '#8f7452', (-1.4, 1.3), .9, 1, .17, solives=(BLA, '#3a3034'))
    with I.obj('#sol'): sol_damier(I, S.w, S.d)
    frises(S, 'avgd', .9, lambda I, L: D.filet(I, L, 0, .04, OR4)); frises(S, 'avgd', .46, suite((D.coeur(.06, BLA), D.tr([([(0, -.075), (.055, 0), (0, .075), (-.055, 0)], NOI)], 0, 0), D.tr(D.coeur(.06, NOI), 0, 0, math.pi), D.rond(0, 0, .03, OR4, 10)), .22)); frises(S, 'g', 2.24, suite((D.losange(.12, .16, NOI), D.losange(.06, .08, ROU4)), .17)); frises(S, 'd', 2.24, suite((D.losange(.12, .16, BLA), D.losange(.06, .08, OR4)), .17))
    S.contre('g', .1, cheminee_u, 1.65, .82, H, 1.55, H-.06, .74, '#e0d2b8', '#3a2c2a', n='#cheminee'); S.monte(-X+1.2, .1, .8, 30, (1, .5, .2))
    S.sol(table_jeu, .1, -.55, 0, 1.0, .85, .95, nom='table du grand match'); S.sol(fauteuil_u, -.95, -.55, -90 if False else 90, .85, .85, 1.3, BLA, NOI, nom='fauteuil blanc'); S.sol(fauteuil_u, 1.15, -.55, 90 if False else -90, .85, .85, 1.3, NOI, BLA, nom='fauteuil noir'); S.lum.append(((.1, -.55, 2.0), 24, W_))
    S.contre('d', .2, etagere_jeux, 1.5, .36, 2.15, 1.45, 2.05, .3, NOI); S.contre('g', 1.95, etagere_jeux, 1.4, .36, 2.15, 1.35, 2.05, .3, BLA) ; S.contre('d', 2.1 if False else 1.75, evier_u, 1.0, .58, .95, .95, .54, .84)
    for k, x, y, c, h in ((5, 2.9, -3.2, NOI, 1.15), (4, 3.2, -1.05, NOI, 1.05), (3, -3.2, -3.2, BLA, 1.0), (1, -3.25, -1.35, BLA, .95), (0, -2.1, 2.55, BLA, .8), (2, -2.6, 3.1, NOI, .95)): S.sol(geante, x, y, u(I, 20), .42, .42, 1.2, k, c, h, nom='piece geante') 
    S.contre('a', -2.0, O.coffre, .95, .5, .5, .9, .46, .44, False, 'sombre', centre=True); S.contre('a', .0, tas_dominos, 1.1, .35, .65); S.place([('v', -2.2), ('a', .1)], (1.6,), score, 1.2, .5, .5); [S.place([p], (1.75, 1.6), carte_geante, .56, .4, .4, k) for k, p in enumerate((('a', -2.0), ('g', -1.4), ('d', -1.1), ('g', 1.2), ('v', -.9)))]
    [S.sol(de_tabouret, x, y, a, .44, .44, .44, .4, c, p, nom='de') for x, y, a, c, p in ((-.3, .55, 20, BLA, NOI), (.75, .7, -15, NOI, BLA))]
    for x, f, *k in ((1.2, O.tonneau, .23, .56, 'sombre'), (1.75, O.panier, .19, .22, True, 'miel'), (.7, O.tonneau, .22, .5, 'clair')): S(f, x, Y-.5, .003, 0, *k)
    A.bloque(rect(xs+1.2, X, Y-.9, Y), 0, .7, 'reserve'); menage_u(S, 'v', -3.1) if S.libre_mur('v', -3.1, .4, 0, 1.4) else None; S.rideaux((BLA, NOI)); PT = [(boite_jeu, .19, k) for k in range(5)]+[(piece_echec, .07, k, BLA if k % 2 else NOI, 1.3) for k in range(6)]+[(O.chope, .08, 'creme', ROU4, .038, .08), (O.bougie, .07, .12, .02), (O.des, .05)]
    S.bords(('boites', 'livres', 'gres', 'chopes'), PT, ('etagere', 'armoire'), ('coffre', 'commode', 'banc'), motif=D.coeur(.13, ROU4), cols=(NOI, BLA, ROU4)); S.comble(('boites', 'livres', 'gres'), [(carte_geante, .42, .28, .28, (1.4, 1.75), k, .5) for k in (4, 5, 6, 7)], 20); S.milieu([(quilles, .6, .75, .4), (gueridon_u, .76, .76, .95, (BLA, NOI)), (de_tabouret, .4, .4, .4, .36, ROU4, BLA)], .45)
    S(tapis_u, 1.6, -2.55, .004, 0, .85, 1.1, (ROU4, BLA, NOI, OR4)); lampes(S, ((-1.9, -1.9, 18), (2.2, -1.9, 18), (-1.6, 1.6, 18), (1.5, 1.2, 20)), .09, .28); S.jour(7); S.fini(); L2 = chambre(U, b, I); return [(p, e*.75, c) for p, e, c in S.lum]+[((x, y, z+U.z), e*.75, c) for (x, y, z), e, c in L2], [A, U]
def tas_dominos(I): [pose(I, domino, -.42+.17*i, -.06-.03*i, 0, (5, 2, 6, 1, 4, 3)[i], (3, 6, 1, 5, 4, 2)[i], .6-.05*i, rz=.12*i) for i in range(6)]
def chambre(U, b, I):
    I.T = Matrix.Identity(4); S = Vie(I, b, U, b['wi'], b['dsi'], b['H2']); r = I.r; X, Y, H = S.X, S.Y, S.H; U.zones = [rect(X-.95, X, Y-1.2, Y)]; U.cibles = [(X-.55, Y-.9), (.3, 1.7), (-.2, -2.6)]
    murs(S, '#e0d2b8', 1, True, (), {'g':'#e0d2b8', 'd':'#4a4148', 'a':lambda x: '#4a4148' if x < 0 else '#e0d2b8', 'v':lambda x: '#e0d2b8' if x < 0 else '#4a4148'}, VER4, .85); plinthes(S, '#2a2224', .15); plafond_haut(S, '#9a7c54', '#4a3830', (-1.4, 1.3)); frises(S, 'avgd', .85, lambda I, L: D.filet(I, L, 0, .035, OR4)); frises(S, 'avgd', .44, suite((D.rond(0, 0, .055, BLA, 14)+D.rond(0, 0, .025, VER4, 10), D.losange(.07, .1, OR4), D.rond(0, 0, .055, NOI, 14)+D.rond(0, 0, .025, VER4, 10), D.losange(.07, .1, OR4)), .2)); frises(S, 'gd', 2.04, suite((D.etoile(.05, OR4, 5), D.rond(0, 0, .016, ROU4, 7)), .2))
    with I.obj('jeu de l oie'): 
        with I.dans(T((.1, -.75, U.z+.026))): jeu_oie(I, 1.35)
    S.contre('g', 2.1, lit_u, .01, .01, .01) if False else S.contre('v', -X+.75, lit_u, 1.15, 2.05, 1.1, 1.05, 1.95, (BLA, NOI, ROU4), centre=True, n='lit blanc', ok=('escalier', 'poteau')); S.contre('a', X-.8, lit_u, 1.15, 2.05, .8, 1.05, 1.95, (NOI, BLA, OR4), centre=True, n='lit noir', ok=('escalier', 'poteau'))
    S.contre('v', -X+1.75, commode_u, .5, .42, .62, .46, .58, .38, 'clair'); S(O.lampe, -X+1.75, Y-.25, .605, 0); S.contre('d', -.9 if False else -.75, commode_u, .5, .42, .62, .46, .58, .38, 'sombre') if False else None; S.contre('g', 1.4 if False else -.9, etagere_jeux, .9, .36, 1.7, .85, 1.62, .3, ROU4, 4); S.contre('d', .1, O.table_u, 1.1, .6, .82, 1.05, .56, .78, centre=True, n='table d invention'); S(echiquier, X-.33, .2, .785, 80, .17); [S(piece_echec, X-.2-.05*i, -.25+.06*i, .785, 0, i, BLA if i % 2 else NOI, 1.0) for i in range(5)]; S.sol(de_tabouret, X-1.05, .1, 0, .44, .44, .44, .4, BLA, ROU4, nom='de')
    [S.place([p], (1.5, 1.4), carte_geante, .46, .33, .33, k, .6) for k, p in ((1, ('d', 1.1)), (6, ('g', .9)), (3, ('v', -1.6)), (4, ('v', .1)))]
    [S.sol(geante, x, y, u(I, 20), .36, .36, .9, k, c, h, nom='piece geante') for k, x, y, c, h in ((0, -3.2, -3.4, BLA, .7), (3, .3, 3.45 if False else -3.45, NOI, .85))]
    S.rideaux((ROU4, BLA)); PT = [(boite_jeu, .19, k) for k in range(5)]+[(piece_echec, .07, k, BLA if k % 2 else NOI, 1.3) for k in range(6)]+[(O.pile_livres, .14, 3), (O.bougie, .07, .12, .02)]; S.bords(('boites', 'livres', 'gres'), PT, ('etagere', 'armoire'), ('coffre', 'commode', 'banc'), motif=D.losange(.18, .26, OR4), cols=(NOI, BLA, ROU4)); S.comble(('boites', 'livres'), maxi=14, hauts=(1.4, 1.7), zc=(1.3, 1.5, 1.7)); S.coins([(tas_linge, .45, .4, .2, .2, (NOI, BLA, ROU4)), (O.sabots, .3, .3, .12)])
    with I.obj('fanions'):
        with I.dans(T((0, 0, U.z))): D.fanions(I, (-X+.45, .4, H-.5), (X-.45, .4, H-.5), 20, .1, (NOI, BLA, ROU4, OR4), .17, .18)
    lampes(S, ((-1.4, .3, 18), (1.5, -.6, 18), (.2, 2.0, 16)), .09, .28); S.jour(5); S.fini(); return S.lum
