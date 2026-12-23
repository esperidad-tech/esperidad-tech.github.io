"""Les bêtes de la ferme et de l'écurie : la vache, le veau, les poules, le cheval, la chèvre. Rondes, douces, un peu dessin animé."""
from vie import *
CREV, ROUX_, ROSEV = '#f0e6d4', '#a5653a', '#d9a090'
def _taches(I, base, tache, seuil=.12, f=2.6, g=None):
    o = I.r.random()*40; return lambda p: C[tache] if ns(p[0]*f+o, p[1]*f, p[2]*f) > seuil else C[base]
def corps(I, R_, n=20, m=26, ton=None, mat=TI):
    """un corps rond : R_ = [(x, z, demi-largeur, demi-hauteur)] le long de l'échine ; ton = f(point)"""
    P_ = [Vector((x, 0, z)) for x, z, *_ in R_]
    def f(a, b):
        q = a*(len(R_)-1); i = min(len(R_)-2, int(q)); t = q-i; t = t*t*(3-2*t); A_, B_ = R_[i], R_[i+1]; x, z, w, h = [A_[k]*(1-t)+B_[k]*t for k in range(4)]; return (x, math.sin(b*tau)*w, z+math.cos(b*tau)*h)
    I.nappe(f, m, n, mat, (lambda a, b: ton(f(a, b))) if ton else nu(I, CREV))
    for a in (0, 1): V = [f(a, i/n) for i in range(n)]; I.ajoute(V+[(R_[-a][0], 0, R_[-a][1])], [([n, i, (i+1) % n] if a else [n, (i+1) % n, i]) for i in range(n)], mat, ton(V[0]) if ton else nu(I, CREV))
def patte(I, x, y, z0, r, c, sabot='#4a3a30', dx=0): I.tube([(x, y*.85, z0), (x+dx*.4, y, z0*.5), (x+dx, y, .07)], [r*1.45, r*.95, r*.85], TI, nu(I, c), 11, 4); I.tour([(r*1.05, 0), (r*.95, .075), (r*.6, .08)], 12, MA, (x+dx, y, 0), ton=nu(I, sabot))
def oeil(I, p, r=.022, s=1): x, y, z = p; I.boule((x, y, z), (r*.8, r*.55, r), EM, 2, ton=C['#2c2220']); I.boule((x+r*.35, y+s*r*.42, z+r*.4), r*.24, EM, 1, ton=C['blanc'] if 'blanc' in C else C['creme'])
def vache(I, k=1.0, c=ROUX_, cloche='laiton', fleur_=True):
    """MARGUERITE : une grosse vache rousse et blanche, sa cloche et sa pâquerette derrière l'oreille ; elle regarde vers +x"""
    with I.dans(Matrix.Scale(k, 4)):
        t = _taches(I, CREV, c, .02, 1.7); corps(I, [(-.86, .98, .06, .08), (-.8, .97, .25, .26), (-.5, .93, .34, .35), (-.05, .89, .37, .39), (.35, .93, .33, .36), (.62, 1.02, .22, .27), (.84, 1.16, .15, .19), (.98, 1.26, .11, .13)], 26, 34, t)
        [patte(I, x, s*.2, .74, .062, CREV if (x > 0) else c, dx=dx) for x, dx in ((.42, .02), (-.6, -.04)) for s in (-1, 1)]; I.boule((-.38, 0, .58), (.17, .15, .11), TI, 3, ton=nu(I, ROSEV)); [I.tube([(-.38+x*.07, y*.06, .5), (-.38+x*.08, y*.065, .43)], [.02, .013], TI, nu(I, ROSEV), 7) for x in (-1, 1) for y in (-1, 1)]
        corps(I, [(.94, 1.33, .06, .07), (.98, 1.33, .13, .14), (1.1, 1.3, .135, .14), (1.24, 1.22, .105, .115), (1.33, 1.17, .115, .105), (1.42, 1.14, .1, .088), (1.46, 1.13, .04, .04)], 20, 22, lambda p: C[ROSEV] if p[0] > 1.3 else C[CREV] if abs(p[1]) < .055+.02*math.sin(p[2]*30) else C[c]); [I.boule((1.45, s*.045, 1.155), (.014, .017, .013), TI, 1, ton=C['#8a5a50']) for s in (-1, 1)]; I.tube([(1.4, -.07, 1.085), (1.44, 0, 1.075), (1.4, .07, 1.085)], .005, TI, C['#8a5a50'], 5, 3); [oeil(I, (1.15, s*.122, 1.345), .027, s) for s in (-1, 1)]; [I.tube([(1.12, s*.115, 1.385), (1.16, s*.122, 1.392), (1.19, s*.112, 1.38)], .007, TI, C['#5a3a28'], 4, 2) for s in (-1, 1)]
        [I.nappe(lambda a, b: (1.0-.05*a+(b-.5)*.1*math.sin(min(1, a*.9+.12)*math.pi), s*(.12+.2*a), 1.37-.06*a*a), 8, 6, TI, nu(I, c)) for s in (-1, 1)]; [I.tube([(1.02, s*.075, 1.43), (1.0, s*.17, 1.49), (1.05, s*.2, 1.59)], [.028, .022, .008], EM, nu(I, '#d9c39a'), 9, 3) for s in (-1, 1)]; [I.tube([(1.02, u(I, .07), 1.45), (1.1+u(I, .03), u(I, .08), 1.42)], [.016, .005], TI, nu(I, CREV), 5) for _ in range(12)]
        I.tube([(-.85, 0, 1.12), (-.95, .02, .95), (-.93, .05, .62)], [.024, .018, .016], TI, nu(I, c), 8, 4); I.tour([(.01, .12), (.045, .05), (.02, -.09), (.002, -.13)], 9, TI, (-.93, .05, .56), ton=nu(I, CREV))
        I.tube([(.82+math.cos(a)*.03, math.sin(a)*.185, 1.13+math.cos(a)*.2) for a in [i/22*tau for i in range(22)]], .017, CU, nu(I, 'cuir'), 7, 0, True); I.tour([(.075, 0), (.066, .03), (.05, .1), (.03, .115)], 14, ME, (.89, 0, .82), ton=nu(I, cloche)); I.boule((.89, 0, .815), .016, ME, 1, ton=C['fer'])
        if fleur_: 
            with I.dans(T((1.07, -.15, 1.46)) @ R(.5, 4, 'Z')): V_.pose_dessin(I, D.fleur(.07, 'creme', 'jaune', 9), 0); I.boule((0, -.012, 0), .017, TI, 1, ton=C['jaune'])
def veau(I): vache(I, .55, '#7a4a30', 'cuivre', False)
def poule(I, c='#c9793f', k=1.0, couve=False):
    """une poule ronde : le jabot, la queue en éventail, la crête, les barbillons ; vers -y"""
    z = .02 if couve else .12; q = lambda c_=c: nu(I, c_, .9, 1.1); K = Matrix.Scale(k, 4)
    with I.dans(K):
        I.boule((0, .01, z+.1), (.1, .135, .1), TI, 3, .03, ton=q()); I.boule((0, -.085, z+.13), (.07, .075, .085), TI, 2, ton=q()); I.tube([(0, -.09, z+.15), (0, -.115, z+.23), (0, -.125, z+.27)], [.062, .042, .042], TI, q(), 12, 2); I.boule((0, -.13, z+.29), (.043, .048, .043), TI, 2, ton=q()); I.rond((0, -.17, z+.288), (0, -.21, z+.278), .014, .001, 7, MA, ton=nu(I, 'souci')); [I.boule((0, -.155+.022*i, z+.335+.004*(i % 2)), (.007, .013, .02), TI, 1, ton=nu(I, 'rouge_')) for i in range(4)]; [I.boule((s*.008, -.178, z+.256), (.007, .008, .018), TI, 1, ton=nu(I, 'rouge_')) or I.boule((s*.036, -.147, z+.298), .0075, EM, 1, ton=C['noir']) or I.boule((s*.09, .015, z+.11), (.024, .095, .062), TI, 2, ton=nu(I, c, .74, .9)) for s in (-1, 1)]
        [I.nappe(lambda a, b, t=t: (math.sin(t)*.06*a+(b-.5)*.045*math.sin(min(1, a+.15)*2.8), .1+.1*a, z+.14+.15*a*math.cos(t*.5)), 6, 4, TI, nu(I, c, .66, .85)) for t in (-1.2, -.7, -.25, .25, .7, 1.2)]
        if not couve: [I.tube([(s*.04, 0, z+.03), (s*.042, -.005, .012)], .008, MA, nu(I, 'souci'), 6) or [I.tube([(s*.042, -.005, .008), (s*.042+dx, -.05, .005)], .006, MA, nu(I, 'souci'), 5) for dx in (-.022, 0, .022)] for s in (-1, 1)]
PLUM = ('#c9793f', '#efe6d4', '#5a4a48', '#d9a24a', '#8a5a3c', '#a9a29a')
def nid(I, r=.2, k=None, oeufs=3):
    """un nid de paille ; dedans, une poule qui couve ou des œufs"""
    [I.tube([(math.cos(a)*q, math.sin(a)*q, z), (math.cos(a+.5)*q*1.04, math.sin(a+.5)*q*1.04, z+u(I, .02)), (math.cos(a+1.0)*q, math.sin(a+1.0)*q, z+u(I, .015))], .006, B, nu(I, 'jaune', .75, 1.05), 4, 1) for a, q, z in [(I.r.random()*tau, r*I.r.uniform(.55, 1), I.r.uniform(.01, .09)) for _ in range(70)]]; I.tour([(r*.9, .003), (r*.8, .04), (.003, .03)], 16, MA, ton=nu(I, 'jaune', .6, .7))
    [I.boule((math.cos(i*2.1)*.05, math.sin(i*2.1)*.05, .065), (.025, .025, .033), EM, 2, ton=C[('creme', '#d9b48f', '#efdcc0')[i % 3]]) for i in range(oeufs)] if k is None else pose(I, poule, 0, 0, .05, PLUM[k % 6], 1.0, True)
def cheval(I, k=1.0, c='#8a5a3a', crin='#3f2f2a', bas=CREV, ruban=None):
    """un cheval de trait, large et doux, des poils aux sabots, la crinière qui tombe ; vers +x"""
    with I.dans(Matrix.Scale(k, 4)):
        q = lambda p: tuple(v*(.94+.1*ns(p[0]*3, p[1]*3, p[2]*3)) for v in C[c]); corps(I, [(-.98, 1.2, .07, .1), (-.9, 1.2, .27, .29), (-.6, 1.19, .35, .37), (-.1, 1.14, .345, .36), (.35, 1.17, .33, .36), (.58, 1.27, .23, .32), (.7, 1.4, .15, .27)], 26, 32, q)
        I.nappe(lambda a, b: (.5+.55*a+math.cos(b*tau)*(.29-.13*a)*.8, math.sin(b*tau)*(.165-.055*a), 1.28+.58*a-math.cos(b*tau)*(.2-.08*a)*.55), 16, 20, TI, nu(I, c)); [patte(I, x, s*.21, 1.0, .078, c, '#3a302a', dx) for x, dx in ((.42, .02), (-.68, -.03)) for s in (-1, 1)]; [I.nappe(lambda a, b: (x+math.cos(b*tau)*(.085+.07*a+.012*math.sin(b*60)), s*.21+math.sin(b*tau)*(.085+.07*a+.012*math.sin(b*60)), .27-.24*a), 6, 34, TI, nu(I, bas)) for x in (.44, -.71) for s in (-1, 1)]
        corps(I, [(1.0, 1.96, .06, .08), (1.03, 1.94, .115, .155), (1.16, 1.89, .12, .155), (1.33, 1.77, .088, .11), (1.47, 1.67, .09, .1), (1.56, 1.61, .075, .078), (1.59, 1.59, .03, .03)], 20, 22, lambda p: C[bas] if abs(p[1]) < .028 and p[2] > 1.7-(p[0]-1.4)*.8 and p[0] > 1.05 else C['#6a4a40'] if p[0] > 1.5 else C[c]); [I.boule((1.565, s*.045, 1.635), (.014, .012, .017), TI, 1, ton=C['#3a2a26']) for s in (-1, 1)]; [oeil(I, (1.19, s*.112, 1.94), .027, s) for s in (-1, 1)]; [I.nappe(lambda a, b: (1.02-.02*a+(b-.5)*.075*math.sin(min(1, a*.86+.16)*math.pi), s*(.075+.03*a), 2.06+.17*a), 7, 5, TI, nu(I, c)) for s in (-1, 1)]
        for i in range(34): t = i/33; x, z = 1.04-.5*t, 2.09-.52*t; s = -1 if i % 3 else 1; I.tube([(x, 0, z), (x-.03, s*(.1+.05*t), z-.03), (x-.03+u(I, .03), s*(.15+.05*t), z-.26-.08*ns(i, 3))], [.028, .024, .006], TI, nu(I, crin), 6, 3)
        [I.tube([(1.06, u(I, .04), 2.1), (1.15, u(I, .06), 2.07), (1.23+u(I, .02), u(I, .07), 1.95)], [.02, .017, .005], TI, nu(I, crin), 5, 2) for _ in range(9)]; [I.tube([(-.95, u(I, .03), 1.36), (-1.1, u(I, .05), 1.25), (-1.12+u(I, .05), u(I, .08), .8), (-1.07+u(I, .05), u(I, .08), .42)], [.03, .03, .026, .006], TI, nu(I, crin), 6, 3) for _ in range(16)]
        if ruban: [I.nappe(lambda a, b, s=s: (1.0-.0*a, s*(.02+.11*a)-.0, 2.16+.07*math.sin(b*3-1.5)*(.3+.7*a)), 5, 5, TI, nu(I, ruban)) for s in (-1, 1)]; I.boule((1.0, 0, 2.16), .028, TI, 1, ton=nu(I, ruban)); [I.tube([(x, -.16+.0*i, z), (x-.02, -.19, z-.1)], .012, TI, nu(I, ruban), 5) for i, (x, z) in enumerate(((.9, 1.72), (.75, 1.55), (.62, 1.4)))]
def chevre(I, k=1.0, c='#e6dccb'):
    with I.dans(Matrix.Scale(k, 4)):
        corps(I, [(-.42, .62, .04, .05), (-.38, .61, .13, .14), (-.1, .58, .165, .175), (.2, .61, .145, .165), (.34, .7, .09, .12), (.44, .82, .06, .08)], 20, 24, _taches(I, c, '#8a6a52', .2, 3)); [patte(I, x, s*.09, .5, .03, c) for x in (-.28, .18) for s in (-1, 1)]; corps(I, [(.38, .89, .03, .04), (.41, .89, .065, .07), (.5, .86, .06, .065), (.6, .8, .045, .045), (.64, .78, .02, .02)], 16, 16, lambda p: C[c]); [oeil(I, (.48, s*.058, .885), .015, s) or I.tube([(.4, s*.03, .94), (.34, s*.05, 1.05), (.24, s*.07, 1.1)], [.018, .014, .005], EM, nu(I, '#8a7a68'), 8, 3) or I.nappe(lambda a, b: (.4+(b-.5)*.045*math.sin(min(1, a+.15)*2.7), s*(.06+.12*a), .9-.04*a), 6, 4, TI, nu(I, c)) for s in (-1, 1)]; [I.tube([(.58, u(I, .015), .76), (.57+u(I, .02), u(I, .02), .64)], [.01, .003], TI, nu(I, c), 4) for _ in range(9)]; I.tube([(-.42, 0, .68), (-.5, 0, .76)], [.025, .008], TI, nu(I, c), 6)
