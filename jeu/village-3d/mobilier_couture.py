"""Tout ce qu'il y a chez Mélusine : étoffes, fils, ciseaux, métiers, mannequins, costumes de fête. Chaque objet sur son origine, l'avant vers -y."""
import math, random
from mathutils import Matrix, Vector, noise
import objets as O, objets2 as M2, deco as D, visages as V_
from objets import C, nu, mel, u, B, P, EN, CU, TI, OS, ME, PA, MA, EM, CI, VE, FE, LI
T, R, tau = Matrix.Translation, Matrix.Rotation, math.tau
def ns(x, y=0, z=0): return noise.noise(Vector((x, y, z)))
def pose(I, f, x, y, z, *a, rz=0, **k):
    with I.dans(T((x, y, z)) @ R(rz, 4, 'Z')): return f(I, *a, **k)
# ses couleurs à elle : la garance, le bleu de guède, le vert d'ortie, l'ivoire, le miel
GARANCE, GUEDE, ORTIE, IVOIRE, PRUNE, MIEL_, ROSE, NUIT = '#8c1f22', '#35627a', '#5f7236', '#eadcc0', '#5a3450', '#c98f33', '#c4806f', '#26355a'
ETOFFES = (GARANCE, GUEDE, ORTIE, IVOIRE, PRUNE, MIEL_, ROSE, NUIT, '#b3552a', '#7f9a92', '#75543a', '#c2ab80')
# ------------------------------------------------------------------ les étoffes pliées, roulées, en tas
def pli(I, l, p, h, c, z=0, raies=None):
    """une étoffe pliée en deux : le pli rond devant, les bords derrière"""
    q = nu(I, c, .84, 1.1); n = 7; pr = [(p/2, h*.04), (-p/2+h*.5, 0)]+[(-p/2+h*.5-math.sin(i/n*math.pi)*h*.55, h/2-math.cos(i/n*math.pi)*h/2) for i in range(1, n)]+[(-p/2+h*.5, h), (p/2, h*.96)]; m = 7; o = I.r.random()*40
    vs = [((j/m-.5)*l, y+u(I, .002)+.006*ns(j*.7+o, i), z+w+.10*h*ns(j*.6+o, i*.3)) for j in range(m+1) for i, (y, w) in enumerate(pr)]; k = len(pr); f = [[j*k+i, (j+1)*k+i, (j+1)*k+i+1, j*k+i+1] for j in range(m) for i in range(k-1)]
    t = [C[raies] if raies and j in (1, m-2) else q for j in range(m) for i in range(k-1)]; f += [list(range(k)), [m*k+i for i in range(k)][::-1]]; t += [mel(q, 'noir', .18)]*2; I.ajoute(vs, f, TI, t, True)
    I.tube([(-l/2-.001, p*.42, z+h*.5), (-l/2-.001, -p/2+h*.62, z+h*.5)], .0022, TI, mel(q, 'noir', .45), 4) if h > .03 else None
def pile_plis(I, l=.34, p=.28, n=5, cs=None, h=.045):
    z = .001
    for i in range(n): hh = h*I.r.uniform(.75, 1.2); pli_ = (u(I, .008), u(I, .008)); I.dans; pose(I, pli, pli_[0], pli_[1], 0, l*I.r.uniform(.92, 1.02), p*I.r.uniform(.94, 1.02), hh, (cs or ETOFFES)[I.r.randrange(len(cs or ETOFFES))] if not cs else cs[i % len(cs)], z, I.r.choice((None, None, None, IVOIRE, MIEL_)), rz=u(I, .03)); z += hh+.001
    return z
def coupon(I, L=.6, r=.055, c=GARANCE, bout=True, motif=None):
    """un rouleau de tissu couché le long de x, un pan qui dépasse"""
    q = nu(I, c, .9, 1.08); n = 18; m = 8; o = I.r.random()*30; tn = [C[motif] if motif and (j*3+i) % 7 == 0 else q for j in range(m) for i in range(n)]
    I.ajoute([(-L/2+L*j/m, math.cos(i/n*tau)*r*(1+.03*ns(i*.8+o, j)), r+math.sin(i/n*tau)*r*(1+.03*ns(i*.8+o, j))) for j in range(m+1) for i in range(n)], [[j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n] for j in range(m) for i in range(n)], TI, tn, True)
    for s in (-1, 1): I.tube([(s*(L/2+.001), math.cos(t)*r*(1-t/22), r+math.sin(t)*r*(1-t/22)) for t in [k*.55 for k in range(36)]], .0032, TI, mel(q, 'noir', .3), 4); I.rond((s*(L/2-.01), 0, r), (s*(L/2-.002), 0, r), r*.96, r*.96, 16, TI, ton=mel(q, 'creme', .12)); I.rond((s*L/2, 0, r), (s*(L/2+.02), 0, r), .012, .012, 8, B, ton=nu(I, 'clair'))
def bobine(I, c=GARANCE, h=.075, r=.03):
    k = nu(I, I.r.choice(('clair', 'miel', 'chene')), .9, 1.1); I.tour([(r, .001), (r*1.02, .004), (r, .01), (r*.5, .012), (r*.5, h-.012), (r, h-.01), (r*1.02, h-.004), (r, h)], 13, B, ton=k); q = nu(I, c, .9, 1.1); n = 6; I.tour([(r*.55, .012)]+[(r*(.86+.05*(i % 2)), .014+(h-.028)*i/n) for i in range(n+1)]+[(r*.55, h-.012)], 13, TI, ton=q)
def rang_bobines(I, l, cs=ETOFFES, h=.075):
    x = -l/2+.04
    while x < l/2-.03: k = I.r.uniform(.8, 1.25); pose(I, bobine, x, u(I, .012), 0, I.r.choice(cs), h*k, .028+.006*(k > 1)); x += .066*max(.95, k)
def echeveau(I, c=GARANCE, L=.36, r=.03):
    """un gros écheveau tordu sur lui-même, pendu par sa boucle, comme sur l'image"""
    q = nu(I, c, .88, 1.06)
    for s in range(3): a0 = s/3*tau; I.tube([(math.cos(a0+t*4.2)*r*(.55+.75*math.sin(t*math.pi)), math.sin(a0+t*4.2)*r*(.55+.6*math.sin(t*math.pi))-.045, -.035-t*L) for t in [k/12 for k in range(13)]], [r*(.45+.42*math.sin(k/12*math.pi)) for k in range(13)], TI, nu(I, q, .9, 1.08), 8, 1)
    I.tube([(-.012, -.02, .0), (-.024, -.045, -.05), (0, -.05, -.08), (.024, -.045, -.05), (.012, -.02, .0)], r*.36, TI, nu(I, q), 7, 2); I.tour([(r*.85, -.008), (r*.92, .0), (r*.85, .008)], 10, TI, (0, -.045, -.06), ton=nu(I, IVOIRE), anneau=True)
def rampe_echeveaux(I, cs, pas=.115):
    n = len(cs); l = n*pas+.1; I.bloc((0, -.02, .0), (l, .04, .055), B, .012, ton=nu(I, 'brun')); [(I.tube([(x, -.03, .0), (x, -.06, .005), (x, -.07, .03)], .01, B, nu(I, 'miel'), 7, 1), pose(I, echeveau, x, -.012, -.008, c, I.r.uniform(.3, .42), .031)) for x, c in [((i-(n-1)/2)*pas, c) for i, c in enumerate(cs)]]
def ruban(I, c, L=.7, l=.032, amp=.02, motif=None):
    """un ruban qui pend de l'origine"""
    q = nu(I, c, .92, 1.08); ph = u(I, 6); n = 16; I.nappe(lambda a, b: ((a-.5)*l+amp*math.sin(b*5+ph)*b, -.012-.012*math.sin(b*9+ph)*b, -b*L), 3, n, TI, lambda a, b: C[motif] if motif and .3 < a < .7 and int(b*n) % 2 else q)
def rouleau_ruban(I, c=GARANCE, r=.036, l=.032, motif=None):
    """un ruban enroulé, couché sur la tranche, le bout qui file"""
    q = nu(I, c, .92, 1.06); P_ = lambda t: (math.cos(t)*r*(.42+.58*t/26), math.sin(t)*r*(.42+.58*t/26)); T_ = [k*.45 for k in range(58)]; I.nappe(lambda a, b: (*P_(26*a), l*b+.001), 57, 2, TI, lambda a, b: C[motif] if motif and int(a*57) % 3 == 0 else q); I.rond((0, 0, .001), (0, 0, l*.98), r*.36, r*.36, 12, B, ton=nu(I, 'clair'))
def panier_chutes(I, r=.2, h=.22, cs=ETOFFES, n=9):
    """le panier aux chutes : des bouts d'étoffe qui débordent"""
    O.panier(I, r, h, False, I.r.choice(('miel', 'racine', 'jaune')))
    for i in range(n): a = i*2.4; q = r*.62*math.sqrt(i/n); c = nu(I, cs[i % len(cs)], .88, 1.08); o = u(I, 9); L = r*I.r.uniform(.75, 1.05); I.nappe(lambda s, t, a=a, q=q, o=o, L=L: (math.cos(a)*q+(s-.5)*L, math.sin(a)*q+(t-.5)*L, h*1.0+.05*ns(s*2.4+o, t*2.4, o)+.045*(1-abs(s-.5)*2)*(1-abs(t-.5)*2)-.03*(i % 3 == 0)), 7, 7, TI, c)
    for a in (.6, 3.0, 4.6): c = nu(I, cs[int(a*7) % len(cs)]); I.nappe(lambda s, t, a=a: (math.cos(a+(s-.5)*.6)*(r*1.02+.035*math.sin(t*2.2)+.02), math.sin(a+(s-.5)*.6)*(r*1.02+.035*math.sin(t*2.2)+.02), h*1.08-t*.13-.02*abs(s-.5)), 5, 6, TI, c)
def tas_tissus(I, l=.6, p=.45, h=.22, cs=ETOFFES, n=7):
    """des étoffes jetées en vrac"""
    for i in range(n): x, y = u(I, l*.24), u(I, p*.24); o = u(I, 20); c = nu(I, cs[(i*5) % len(cs)], .85, 1.08); L, W = l*I.r.uniform(.5, .75), p*I.r.uniform(.55, .8); z = h*.72*i/n; I.nappe(lambda a, b, x=x, y=y, o=o, L=L, W=W, z=z: (x+(a-.5)*L, y+(b-.5)*W, max(.004, z+h*.42*(math.sin(a*math.pi)*math.sin(b*math.pi))**.6+.05*ns(a*3+o, b*3, o)-.02)), 13, 11, TI, c)
# ------------------------------------------------------------------ les outils de la couturière
def grands_ciseaux(I, L=.34):
    c = nu(I, 'fer', 1.0, 1.25)
    for s in (-1, 1):
        with I.dans(R(s*.17, 4, 'Z')): I.ajoute([(-.012, -.01, .012), (.012, -.01, .012), (.009, L*.35, .012), (s*.002, L*.58, .009), (-.009, L*.35, .012), (-.012, -.01, .004), (.012, -.01, .004), (.009, L*.35, .004), (s*.002, L*.58, .005), (-.009, L*.35, .004)], [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]]+[[i, 5+i, 5+(i+1) % 5, (i+1) % 5] for i in range(5)], ME, c); I.tube([(-s*.004, -.01, .008), (-s*.012, -L*.12, .009), (-s*.02, -L*.2, .01)], .0075, ME, nu(I, 'noir', 1.1, 1.3), 7); k = .036 if s > 0 else .029; I.tube([(-s*.03+math.cos(i/16*tau)*k*.8, -L*.2-k*1.05+math.sin(i/16*tau)*k*1.15, .01) for i in range(16)], .0072, ME, nu(I, 'noir', 1.1, 1.3), 7, 0, True)
    I.boule((0, 0, .013), (.008, .008, .004), ME, 1, ton=C['laiton'])
def pelote_epingles(I, r=.055, c=ORTIE):
    """la pelote en forme de citrouille, hérissée d'épingles à tête de nacre"""
    n = 32; q = nu(I, c); I.nappe(lambda a, b: (math.cos(a*tau)*r*math.sin(b*math.pi)**.75*(1-.1*abs(math.cos(a*tau*4))), math.sin(a*tau)*r*math.sin(b*math.pi)**.75*(1-.1*abs(math.cos(a*tau*4))), r*.72-math.cos(b*math.pi)*r*.7*(1-.25*(math.sin(b*math.pi) < .3 and b > .5))), n, 11, TI, lambda a, b: mel(q, IVOIRE, .28) if int(a*n) % 4 == 0 else q); I.tour([(r*.98, 0), (r*1.0, .006), (r*.98, .012)], 24, TI, (0, 0, r*.62), ton=nu(I, MIEL_), anneau=True)
    for i in range(13): a = i*2.4; d = r*.72*math.sqrt(i/13); z = r*1.3-d*d*6; x, y = math.cos(a)*d, math.sin(a)*d; I.rond((x, y, z), (x*1.35, y*1.35, z+.034), .0011, .0011, 4, ME, ton=C['fer']); I.boule((x*1.35, y*1.35, z+.036), .0042, EM, 1, ton=nu(I, (IVOIRE, GARANCE, 'laiton')[i % 3]))
def de(I): I.tour([(.0125, 0), (.013, .003), (.0118, .005), (.0105, .018), (.007, .023), (.002, .0245)], 14, ME, ton=C['laiton']); I.tour([(.0128, 0), (.0136, .002), (.0128, .004)], 14, ME, ton=nu(I, 'laiton', .7, .8), anneau=True)
def craie(I): I.bloc((0, 0, .006), (.05, .042, .011), MA, .005, (0, 0, .4), (.8, .75), ton=C['#f5f0e6'])
def metre_ruban(I, L=.7, c=MIEL_):
    P_ = [(-L/2, 0), (-L*.3, .05), (-L*.08, -.03), (L*.12, .04), (L*.3, -.035), (L/2, .02)]; I.tube([(x, y, .012) for x, y in P_], 1, TI, nu(I, c), sect=[(-.001, -.0085), (.001, -.0085), (.001, .0085), (-.001, .0085)], souple=5, plat=(0, 0, 1))
def fer_plat(I, k=1.0):
    """un fer à repasser de fonte, sa semelle en pointe, sa poignée de bois"""
    c = nu(I, 'noir', .9, 1.2); S = [(-.05, .085), (-.052, .0), (-.04, -.07), (0, -.125), (.04, -.07), (.052, .0), (.05, .085)]; n = len(S)
    I.ajoute([(x*k*q, y*k*q, z*k) for z, q in ((.001, 1), (.022, 1), (.03, .96), (.052, .8), (.056, .7)) for x, y in S], [[j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i] for j in range(4) for i in range(n)]+[list(range(n))[::-1], [4*n+i for i in range(n)]], ME, c); I.tube([(0, .055*k, .05*k), (0, .062*k, .085*k), (0, .045*k, .112*k)], .008*k, ME, c, 7, 2); I.tube([(0, -.045*k, .05*k), (0, -.052*k, .085*k), (0, -.035*k, .112*k)], .008*k, ME, c, 7, 2); I.tube([(0, .062*k, .115*k), (0, .0, .121*k), (0, -.055*k, .115*k)], [.012*k, .0155*k, .012*k], B, nu(I, ('rouge', 'miel', 'sombre')[int(k*10) % 3]), 9, 2)
def tambour(I, r=.13, D_=None, fond=IVOIRE):
    """un tambour à broder accroché au mur : deux cercles de bois, la toile tendue, le motif au fil"""
    n = 28; I.rond((0, -.012, 0), (0, -.016, 0), r*.98, r*.98, n, TI, ton=nu(I, fond, .97, 1.03)); [I.tube([(math.cos(i/n*tau)*r*q, y, math.sin(i/n*tau)*r*q) for i in range(n)], 1, B, nu(I, k), sect=[(-.006, -.009), (.006, -.009), (.006, .009), (-.006, .009)], ferme=True, plat=(0, 1, 0)) for q, y, k in ((1.0, -.012, 'miel'), (1.075, -.011, 'clair'))]; I.bloc((0, -.012, r*1.1), (.03, .018, .018), B, .004, ton=nu(I, 'clair')); I.rond((-.022, -.012, r*1.1), (.026, -.012, r*1.1), .003, .003, 6, ME, ton=C['laiton'])
    if D_: V_.pose_dessin(I, D.tr(D_, 0, 0, 0, r/.13), -.0168, None, .0004)
def point_x(P_, k, c): e = k*.16; return [([(x*k-k*.42+s*0, z*k-s*k*.42-e), (x*k-k*.42, z*k-s*k*.42+e), (x*k+k*.42, z*k+s*k*.42+e), (x*k+k*.42, z*k+s*k*.42-e)], c) for x, z in P_ for s in (-1, 1)]
GRILLES = {'coeur':('.x.x.', 'xxxxx', 'xxxxx', '.xxx.', '..x..'), 'sapin':('..x..', '.xxx.', '..x..', '.xxx.', 'xxxxx', '..x..'), 'oiseau':('...xx..', '..xxxx.', 'x.xxxxo', 'xxxxx..', '.xxx...', '..x.x..'), 'fleur':('.x.x.', 'xx.xx', '..o..', 'xx.xx', '.x.x.'), 'etoile':('..x..', '.xxx.', 'xxoxx', '.xxx.', '..x..'), 'chat':('x...x..', 'xxxxx..', 'xoxox.x', 'xxxxx.x', '.xxxxxx', '.xxxx..', '.x..x..'), 'cloche':('..x..', '.xxx.', '.xxx.', 'xxxxx', '..o..'), 'lanterne':('..x..', '.xxx.', '.xox.', '.xox.', '.xxx.')}
def croix(n, k=.022, c=GARANCE, c2=MIEL_):
    """un motif au point de croix : chaque point est une petite croix peinte"""
    G = GRILLES[n]; h = len(G); w = max(map(len, G)); P1 = [(x-(w-1)/2, (h-1)/2-z) for z, l in enumerate(G) for x, q in enumerate(l) if q == 'x']; P2 = [(x-(w-1)/2, (h-1)/2-z) for z, l in enumerate(G) for x, q in enumerate(l) if q == 'o']; return point_x(P1, k, c)+point_x(P2, k, c2)
def frise_croix(I, L, noms=('coeur', 'sapin', 'oiseau', 'etoile'), k=.024, cs=(GARANCE, ORTIE, GUEDE, MIEL_), pas=.27):
    n = max(1, int(L/pas)); e = L/n; return sum((D.tr(croix(noms[i % len(noms)], k, cs[i % len(cs)], IVOIRE if i % 2 else MIEL_), (i+.5)*e, 0, 0, 1, 1 if i % 3 else -1) for i in range(n)), [])
def pointille(I, L, z=0, l=.012, c=IVOIRE, pas=.085, plein=.6): n = max(1, int(L/pas)); return [([(x+u(I, .003), z-l/2+u(I, .002)), (x+pas*plein, z-l/2+u(I, .003)), (x+pas*plein, z+l/2+u(I, .002)), (x, z+l/2)], c) for x in [i*L/n for i in range(n)]]
def zigzag(I, L, z=0, h=.05, l=.01, c=MIEL_, pas=.07): n = max(2, int(L/pas)); P_ = [(i*L/n, z+(h/2 if i % 2 else -h/2)) for i in range(n+1)]; return sum((D.trait([P_[i], P_[i+1]], l, c, 1) for i in range(n)), [])
def patron(I, forme, c='#e2c69a', k=1.0, coutures=True):
    """une pièce de patron punaisée au mur : devant, manche, col, jupe ; les traits de coupe, les repères"""
    F_ = dict(devant=[(-.12, -.2), (.12, -.2), (.13, .02), (.1, .06), (.13, .13), (.05, .2), (.03, .15), (-.03, .15), (-.05, .2), (-.12, .2)], manche=[(-.09, -.2), (.1, -.2), (.13, .05), (.08, .16), (0, .2), (-.09, .15), (-.14, .04)], col=[(-.18, -.04), (-.12, -.09), (0, -.06), (.12, -.09), (.18, -.04), (.13, .05), (0, .03), (-.13, .05)], jupe=[(-.2, -.18), (0, -.21), (.2, -.18), (.09, .17), (0, .155), (-.09, .17)], carre=[(-.09, -.09), (.09, -.095), (.085, .09), (-.092, .088)])[forme]
    P_ = [(x*k, z*k) for x, z in F_]; n = len(P_); cx, cz = sum(p[0] for p in P_)/n, sum(p[1] for p in P_)/n; D_ = [(P_, c)]
    if coutures: Q = [(cx+(x-cx)*.88, cz+(z-cz)*.9) for x, z in P_]; D_ += sum((D.trait([Vector(a).lerp(Vector(b), t), Vector(a).lerp(Vector(b), t+.28)], .0035, 'brun', 1) for a, b in zip(Q, Q[1:]+Q[:1]) for t in (.02, .36, .7)), [])
    V_.pose_dessin(I, D_, -.012, None, .0006); [I.boule((x*.93, -.018, z*.93), .006, ME, 1, ton=nu(I, ('laiton', GARANCE)[i % 2])) for i, (x, z) in enumerate(P_[::max(1, n//3)])]
# ------------------------------------------------------------------ les vêtements
def buste_pts(b):
    """le tour du buste à la hauteur b (0 = hanches, 1 = cou) : largeur, profondeur"""
    q = [(0, .165, .125), (.12, .168, .13), (.38, .122, .1), (.52, .135, .11), (.68, .168, .135), (.82, .175, .115), (.9, .13, .09), (.95, .062, .06), (1, .055, .055)]
    for (a, w, d), (c, w2, d2) in zip(q, q[1:]):
        if a <= b <= c: t = (b-a)/(c-a); t = t*t*(3-2*t); return w+(w2-w)*t, d+(d2-d)*t
    return .055, .055
def corps(I, H=.6, z=0, c=IVOIRE, b0=0, b1=1, e=0.0, m=TI, col=None, n=26, k=16, plis=0):
    f = lambda a, b: (lambda w, d, t, o: (math.sin(t)*(w+e+o), -math.cos(t)*(d+e+o)-.014*math.exp(-((b0+(b1-b0)*b-.68)/.1)**2)*(math.cos(t) > 0)*abs(math.sin(t*2)), z+H*(b0+(b1-b0)*b)))(*buste_pts(b0+(b1-b0)*b), a*tau, plis*math.sin(a*tau*11)*(1-b)); q = nu(I, c, .96, 1.04); I.nappe(f, n, k, m, col or q)
def pied_mannequin(I, h=.9, c=None):
    q = O.unique(I, 'pied de mannequin', pied=('tripode', 'rond', 'croix'), bois=('sombre', 'rouge', 'miel', 'chene', 'brun'), bagues=(1, 2, 3)); c = c or q['bois']; I.tour([(.022, .1), (.03, .14), (.018, .2), (.022, h*.5), (.017, h*.8), (.024, h)], 12, B, ton=nu(I, c)); [I.tour([(.02, 0), (.036, .012), (.02, .028)], 12, B, (0, 0, h*(.42+.16*i)), ton=nu(I, c, .8, .95)) for i in range(q['bagues'])]
    if q['pied'] == 'rond': I.tour([(.16, .001), (.17, .015), (.15, .035), (.06, .055), (.03, .11)], 18, B, ton=nu(I, c))
    else: [I.tube([(0, 0, .13), (math.cos(a)*.1, math.sin(a)*.1, .11), (math.cos(a)*.19, math.sin(a)*.19, .022)], [.022, .02, .016], B, nu(I, c), 8, 2) for a in ([i/3*tau+.5 for i in range(3)] if q['pied'] == 'tripode' else [i/4*tau+.4 for i in range(4)])]
def mannequin(I, h=.9, H=.6, habit='corsage', c=ORTIE, c2=MIEL_):
    """le buste de toile sur son pied, et l'ouvrage en cours dessus"""
    pied_mannequin(I, h); corps(I, H, h, '#dcc6a0', .5 if habit == 'robe' else 0); I.tour([(.056, 0), (.06, .012), (.04, .024), (.02, .03), (.024, .05), (.004, .065)], 14, B, (0, 0, h+H), ton=nu(I, 'chene'))
    if habit == 'corsage':
        corps(I, H, h, c, .06, .86, .009, TI, lambda a, b: nu(I, c, .97, 1.03) if min(a % .125, .125-a % .125) > .008 else mel(c, 'noir', .3)); [I.boule((0, -.0-buste_pts(.1+.07*i)[1]-.012-(.014 if .5 < .1+.07*i < .8 else 0), h+H*(.1+.07*i)), .008, ME, 1, ton=C[c2]) for i in range(10)]; I.tube([(math.sin(i/22*tau)*(.175+.012), -math.cos(i/22*tau)*(.115+.014), h+H*.855) for i in range(22)], .006, TI, nu(I, c2), 6, 0, True)
    if habit == 'robe':
        corps(I, H, h, c, .34, .84, .012); I.nappe(lambda a, b: (math.sin(a*tau)*(.137+.36*b**1.25+.026*math.sin(a*tau*9)*b), -math.cos(a*tau)*(.115+.33*b**1.25+.026*math.sin(a*tau*9)*b), h+H*.38-b*(h+H*.38-.06)), 72, 20, TI, lambda a, b: C[c2] if b > .93 or .8 < b < .83 else nu(I, c, .97, 1.03)); I.tube([(math.sin(i/22*tau)*.146, -math.cos(i/22*tau)*.123, h+H*.4) for i in range(22)], .014, TI, nu(I, c2), 7, 0, True); I.tube([(.03, .11, h+H*.4), (.06, .16, h+H*.3), (.05, .2, h+H*.05)], .012, TI, nu(I, c2), 7, 2)
        for s in (-1, 1): I.tube([(s*.15, 0, h+H*.82), (s*.215, -.01, h+H*.74), (s*.2, -.03, h+H*.6)], [.05, .078, .045], TI, nu(I, c), 14, 3); I.tube([(s*.2, -.035, h+H*.6), (s*.198, -.036, h+H*.575)], .05, TI, nu(I, c2), 14)
def tenue(I, c=ORTIE, c2='cuir', attribut='dague', h=.86, H=.62):
    """une tenue de héros prête à partir : la tunique, la cape à capuche, la ceinture ; l'attribut dit à qui elle est"""
    pied_mannequin(I, h); corps(I, H, h, '#dcc6a0'); k = nu(I, c, .95, 1.03); kc = nu(I, c2, .8, 1)
    corps(I, H, h, mel(c, IVOIRE, .3), .0, .9, .01); I.nappe(lambda a, b: (math.sin(a*tau)*(.178+.05*b+.012*math.sin(a*tau*8)*b), -math.cos(a*tau)*(.14+.05*b+.012*math.sin(a*tau*8)*b), h+.02-b*.36), 48, 9, TI, lambda a, b: C[MIEL_] if b > .88 else mel(c, IVOIRE, .3)); corps(I, H, h, c2, .3, .8, .017, CU, lambda a, b: mel(kc, 'noir', .35) if min(a % .1667, .1667-a % .1667) < .007 else kc)
    I.tube([(math.sin(i/24*tau)*.187, -math.cos(i/24*tau)*.147, h+.07) for i in range(24)], 1, CU, nu(I, 'cuirf'), sect=[(-.007, -.022), (.007, -.022), (.007, .022), (-.007, .022)], ferme=True, plat=(0, 0, 1)); I.bloc((0, -.157, h+.07), (.05, .012, .05), ME, .004, ton=C['laiton'])
    I.nappe(lambda a, b: (lambda t, w: (math.sin(t)*(.19+w*.13+.016*math.sin(a*30)*w), math.cos(t)*(.145+w*.11+.016*math.sin(a*30)*w)+.01, h+H*.86-w*.95))((a-.5)*3.5, b), 44, 20, TI, lambda a, b: C[MIEL_] if min(a, 1-a) < .03 or b > .95 else k);
    def cap(a, b): t = (a-.5)*math.tau*.78; q = math.sin(b*math.pi*.92+.12); q = max(q, .3 if b < .8 else 0); return (math.sin(t)*(.125*q+.014), math.cos(t)*(.14*q+.014)+.025, h+H*.86+.345*b-.02*math.cos(t)*b)
    I.boule((0, .015, h+H+.1), (.078, .09, .115), B, 3, .02, ton=nu(I, 'clair')); I.boule((0, -.075, h+H+.09), (.014, .018, .022), B, 1, ton=nu(I, 'clair')); I.rond((0, .01, h+H-.03), (0, .012, h+H+.03), .042, .04, 12, B, ton=nu(I, 'clair')); I.nappe(cap, 26, 13, TI, k); I.tube([cap(i/8*.0, i/8) for i in range(9)], .013, TI, nu(I, c, .8, .9), 7) ; I.tube([cap(1, i/8) for i in range(9)], .013, TI, nu(I, c, .8, .9), 7); I.boule((0, -.13, h+H*.845), (.02, .012, .02), ME, 2, ton=C['laiton'])
    z = h+.07
    if attribut == 'dague': I.tube([(.16, -.1, z), (.19, -.12, z-.24)], [.018, .01], CU, nu(I, 'cuirf'), 8); I.rond((.158, -.098, z+.0), (.15, -.092, z+.08), .011, .013, 8, B, ton=nu(I, 'rouge')); [I.tube([(-.16, .06+.02*i, h+H*.45), (-.1, .16+.02*i, h+H*1.05)], .005, B, nu(I, 'miel'), 5) or I.boule((-.1, .16+.02*i, h+H*1.05), (.014, .005, .03), MA, 1, ton=nu(I, IVOIRE)) for i in range(4)]
    if attribut == 'fioles': [(I.bloc((math.sin(t)*.197, -math.cos(t)*.157, z-.045), (.045, .034, .07), CU, .008, (0, 0, t), ton=nu(I, 'cuir')), I.tour([(.012, 0), (.013, .03), (.006, .04), (.007, .05)], 9, VE, (math.sin(t)*.205, -math.cos(t)*.165, z-.03), ton=C[q])) for t, q in zip([-1.35+.45*i for i in range(7)], (GARANCE, 'souci', 'emvert', GUEDE, 'lavande', 'jaune', ROSE))]
    if attribut == 'grimoire':
        with I.dans(T((-.2, -.09, z-.2)) @ R(.5, 4, 'Z')): O.livre(I, .05, .22, .15, NUIT)
        I.tube([(-.2, -.09, z+.02), (-.12, -.15, h+H*.5), (.1, -.13, h+H*.82)], .008, CU, nu(I, 'cuirf'), 6, 3)
    if attribut == 'luth':
        with I.dans(T((.05, .19, h+.1)) @ R(-.45, 4, 'Y')): I.nappe(lambda a, b: (math.sin(a*tau)*.13*math.sin(b*math.pi)**.7, .02+.075*max(0, math.cos(a*tau))*math.sin(b*math.pi)**.6-.012*(math.cos(a*tau) < 0), -.14+.3*b), 22, 12, B, lambda a, b: nu(I, 'miel' if int(a*11) % 2 else 'rouge', .95, 1.02)); I.bloc((0, .02, .28), (.035, .025, .28), B, .006, ton=nu(I, 'sombre')); I.bloc((0, .05, .43), (.05, .08, .02), B, .005, (.5, 0, 0), ton=nu(I, 'sombre')); [I.boule((s*.035, .04+.02*j, .425), .008, OS, 1, ton=C[IVOIRE]) for s in (-1, 1) for j in range(3)]
def vetement(I, quoi='chemise', c=IVOIRE, c2=None):
    """un vêtement sur son cintre ; le crochet est à l'origine"""
    I.tube([(0, 0, .0), (.012, 0, .022), (0, 0, .034), (-.012, 0, .02)], .0035, ME, nu(I, 'fer'), 5, 2); I.tube([(-.19, 0, -.085), (-.1, 0, -.045), (0, 0, -.012), (.1, 0, -.045), (.19, 0, -.085)], .009, B, nu(I, 'miel'), 7, 2); k = nu(I, c, .92, 1.05); L, W, B_ = {'chemise':(.62, .2, .24), 'veste':(.58, .2, .23), 'robe':(1.02, .19, .36), 'manteau':(1.0, .21, .28), 'jupe':(.6, .13, .3), 'gilet':(.48, .17, .19)}[quoi]; ph = u(I, 6); c2 = c2 or mel(c, 'noir', .35)
    def g(a, b):
        t = a*tau; w = W+(B_-W)*b**1.4; w = min(w, .05+b*2.2) if b < .1 else w; d = .055+.03*b+.012*math.sin(a*tau*5+ph)*b; return (math.sin(t)*w, -math.cos(t)*d, -.035-.075*min(1, b*8)*abs(math.sin(t))-b*L)
    I.nappe(g, 40, 18, TI, lambda a, b: C[c2] if b > .94 or (quoi in ('veste', 'manteau', 'gilet', 'chemise') and min(a, 1-a) < .018) else k, tu=.6, tv=L)
    if quoi in ('chemise', 'veste', 'manteau', 'robe'): l = .46 if quoi != 'robe' else .22; [I.tube([(s*.17, 0, -.1), (s*.235, -.012, -.22), (s*.245, -.02, -.1-l*.7), (s*.24, -.03, -.1-l)], [.05, .053, .044, .05], TI, k, 11, 3) or I.tube([(s*.24, -.03, -.085-l), (s*.24, -.03, -.115-l)], .053, TI, C[c2], 11) for s in (-1, 1)]
    if quoi in ('veste', 'manteau', 'gilet', 'chemise'): [I.boule((.0, -.062-.028*b, -.05-b*L), .009, ME if quoi != 'chemise' else EM, 1, ton=C['laiton'] if quoi != 'chemise' else C[IVOIRE]) for b in [.12+.14*i for i in range(6)]]
    if quoi == 'manteau': I.tube([(-.1, -.03, -.05), (-.06, -.075, -.075), (0, -.085, -.12), (.06, -.075, -.075), (.1, -.03, -.05), (0, .05, -.03)], .03, TI, C[c2], 9, 2, True)
def patere_habits(I, L_, pas=.24):
    """une planche à chevilles, et des habits qui attendent leur dernier essayage, chacun son étiquette"""
    n = len(L_); l = n*pas+.12; I.bloc((0, -.02, .02), (l, .04, .085), B, .014, ton=nu(I, 'rouge'))
    for i, (q, c, c2) in enumerate(L_):
        x = (i-(n-1)/2)*pas; I.tube([(x, -.03, .02), (x, -.09, .03), (x, -.12, .055)], .011, B, nu(I, 'miel'), 7, 1)
        with I.dans(T((x, -.1, .01)) @ R(u(I, .25)+(.55 if i % 2 else -.45), 4, 'Z')): vetement(I, q, c, c2)
        I.bloc((x+.05, -.17, -.2), (.04, .003, .055), PA, .001, (0, .3, 0), ton=C['parchemin']); I.tube([(x+.02, -.14, -.1), (x+.048, -.168, -.175)], .0012, TI, C[GARANCE], 4)
def veste_a_plat(I, c=GARANCE):
    """la veste rouge en cours, à plat sur la table : les manches, le col ouvert, les boutons, les épingles"""
    k = lambda: nu(I, c, .95, 1.04)
    F_ = [(-.2, -.26), (-.03, -.27), (0, -.24), (.03, -.27), (.2, -.26), (.215, -.05), (.19, .1), (.23, .2), (.09, .27), (.05, .2), (0, .16), (-.05, .2), (-.09, .27), (-.23, .2), (-.19, .1), (-.215, -.05)]
    n = len(F_); h = lambda x, y: .02+.035*max(0, 1-(x/.22)**2)*max(0, 1-(y/.29)**2)+.006*ns(x*14, y*14); m = 5; vs = [(x*q, y*q, .004+(h(x*q, y*q))*(1 if q < .97 else .25)) for q in (1, .96, .7, .4) for x, y in F_]+[(0, 0, .058)]; I.ajoute(vs, [[j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i] for j in range(3) for i in range(n)]+[[3*n+i, 3*n+(i+1) % n, 4*n] for i in range(n)], TI, k(), True)
    I.ajoute([(-.05, .2, .03), (0, .16, .042), (.05, .2, .03), (.03, .245, .022), (-.03, .245, .022)], [[0, 1, 2, 3, 4]], TI, C[IVOIRE], True); I.tube([(-.088, .262, .026), (-.055, .195, .044), (0, .15, .056), (.055, .195, .044), (.088, .262, .026)], .014, TI, k(), 9, 2)
    with I.dans(T((0, 0, .004)) @ Matrix.Scale(.5, 4, (0, 0, 1))):
        for s in (-1, 1): I.tube([(s*.13, .19, .07), (s*.22, .15, .085), (s*.31, .05, .085), (s*.35, -.07, .075), (s*.34, -.17, .06)], [.05, .075, .078, .066, .044], TI, k(), 14, 3); I.tube([(s*.34, -.165, .06), (s*.337, -.215, .056)], [.048, .054], TI, C[IVOIRE], 14)
    [I.tube([(-.002+u(I, .001), -.2+.028*i, .06), (-.002, -.186+.028*i, .06)], .0022, TI, C[IVOIRE], 4) for i in range(11)]; [I.boule((.022, -.19+.075*i, .057-.02*abs(-.19+.075*i)), (.0105, .0105, .005), ME, 1, ton=C['laiton']) for i in range(5)]
def drap_de_coupe(I, l=.95, p=.7, c=GARANCE, tombe=.4, bord=0):
    """le drap rouge étalé, le patron tracé à la craie, un pan qui tombe devant (y = -bord)"""
    q = nu(I, c, .97, 1.03); L = p+tombe
    def g(a, b): s = b*L; x = (a-.5)*l*(1+.02*math.sin(s*7)); f = .016*math.sin(a*22+1)*min(1, max(0, (s-p)/.12)); return (x, p-s-bord, .004+.003*ns(a*6, s*7)) if s < p-.012 else (x, -.014-bord-abs(f)-.004, -(s-p)-.0) if s > p+.014 else (x, -.006-bord, .001)
    I.nappe(g, 34, 34, TI, lambda a, b: mel(q, 'noir', .12) if b > .97 else q, tu=l, tv=L)
    def craie_(P_):
        for a, b in zip(P_, P_[1:]):
            a, b = Vector(a), Vector(b); m = max(1, round((b-a).length/.03)); [I.tube([(*a.lerp(b, i/m), .0095), (*a.lerp(b, (i+.6)/m), .0095)], .0016, MA, C['#f7efe2'], 4) for i in range(m)]
    craie_([(l*.12, .12), (l*.1, .4), (l*.16, .52), (l*.3, .5), (l*.4, .38), (l*.42, .12), (l*.12, .12)]); craie_([(l*.27, .14), (l*.27, .36)])
# ------------------------------------------------------------------ les meubles de l'atelier
def table_de_coupe(I, l=2.2, p=1.12, h=.86):
    """la grande table de coupe, usée au bord, un mètre gravé dedans ; des tiroirs devant, un tiré, plein de galons ; dessous, des étagères d'étoffes"""
    c = 'chene'; O.planche(I, -l/2, l/2, -p/2, p/2, h, .065, c, 5, .016); [I.bloc((s*(l/2-.02), 0, h-.034), (.075, p+.02, .072), B, .018, ton=nu(I, c)) for s in (-1, 1)]; [O.coupe(I, 'tourne', sx*(l/2-.11), sy*(p/2-.1), .001, h-.065, .05, c) for sx in (-1, 1) for sy in (-1, 1)]
    [I.bloc((x, -p/2+.006, h+.001), (.004, .05+.03*(i % 5 == 0), .002), MA, .0004, ton=C['noir']) for i, x in enumerate([-l/2+.14+k*.1 for k in range(int((l-.28)/.1)+1)])]
    n = 3; w = (l-.36)/n; I.bloc((0, p/2-.09, h-.15), (l-.24, .03, .17), B, .01, ton=nu(I, c, .8, .95)); [I.bloc((s*(l/2-.11), 0, h-.15), (.03, p-.26, .17), B, .01, ton=nu(I, c, .8, .95)) for s in (-1, 1)]; I.bloc((0, 0, h-.245), (l-.26, p-.2, .02), B, .006, ton=nu(I, c, .7, .85))
    for i in range(n):
        x = -l/2+.18+w*(i+.5); t = .34 if i == 0 else .0
        with I.dans(T((x, -p/2+.07-t, h-.155))):
            I.bloc((0, 0, 0), (w-.02, .03, .165), B, .012, ton=nu(I, c)); I.boule((0, -.028, 0), .02, ME, 2, ton=C['laiton'])
            if t:
                [I.bloc((s*(w/2-.03), .23, -.01), (.018, .44, .12), B, .005, ton=nu(I, c, .7, .85)) for s in (-1, 1)]; I.bloc((0, .23, -.066), (w-.06, .44, .012), B, .003, ton=nu(I, c, .6, .75))
                for k in range(11): pose(I, rouleau_ruban, -w/2+.085+(k % 4)*.135, .08+.115*(k//4), -.058, ETOFFES[(k*5) % 12], .046, .058, (None, IVOIRE, None, MIEL_)[k % 4])
                I.nappe(lambda a, b: (w*.22+(a-.5)*.05, .02-.09*math.sin(b*1.6), .05-.2*b*b), 3, 14, TI, lambda a, b: C[GARANCE] if .25 < a < .75 and int(b*14) % 2 else C[IVOIRE])
    I.bloc((0, 0, .2), (l-.2, p-.18, .035), B, .01, ton=nu(I, c, .8, .95)); x = -l/2+.32
    for i in range(int((l-.5)/.36)+1):
        for y in (-p*.2, p*.22): pose(I, pile_plis, x+u(I, .01), y, .219, .31, .36, I.r.randint(3, 6), None, .06)
        x += .36
def armoire_tissus(I, l=1.15, h=2.0, p=.48, c='#5d7350'):
    """l'armoire verte, portes ouvertes, bourrée d'étoffes pliées et roulées"""
    k = lambda a=.86, b=1.08: nu(I, c, a, b); [I.bloc((s*(l/2-.02), -p/2, h/2), (.045, p, h), B, .012, ton=k()) for s in (-1, 1)]; I.bloc((0, -.015, h/2), (l-.05, .025, h-.04), B, .004, ton=nu(I, 'sombre', .7, .85)); I.bloc((0, -p/2, .06), (l, p, .12), B, .014, ton=k()); O.poutre_tordue(I, (-l/2-.05, -p/2-.01, h+.02), (l/2+.05, -p/2-.01, h+.02), .1, p+.08, c, .3, 6, False)
    Z = (.14, .56, .94, 1.3, 1.66); [I.bloc((0, -p/2+.01, z-.015), (l-.08, p-.06, .032), B, .008, ton=k(.75, .95)) for z in Z]
    for j, z in enumerate(Z):
        x = -l/2+.21; H_ = (Z[j+1]-z if j < len(Z)-1 else h-z)-.07
        while x < l/2-.12:
            q = I.r.random()
            if j == 0 and q < .5: pose(I, panier_chutes, x+.02, -p/2, z+.003, .15, .16, ETOFFES, 7); x += .37
            elif q < .3: [pose(I, coupon, x+.0, -p/2+(k_ % 2)*.0, z+.003+.105*k_, .3, .05, ETOFFES[(j*4+k_*3+int(x*9)) % 12], rz=math.pi/2) for k_ in range(min(3, int(H_/.11)))]; x += .14
            else: pose(I, pile_plis, x+.02, -p/2+.02, z+.003, .3, .34, max(2, min(6, int(H_/.058))), None, .05); x += .335
    for s, a in ((-1, 1.42), (1, 1.9)):
        with I.dans(T((s*(l/2-.01), -p-.02, .13)) @ R(s*a, 4, 'Z')):
            w = l/2-.03; I.bloc((-s*w/2, -.0, h/2-.09), (w, .035, h-.2), B, .012, ton=k()); [I.bloc((-s*w/2, -.02*q, z), (w-.13, .012, hh), B, .008, ton=k(.78, .92)) for q in (-1, 1) for z, hh in ((h*.24, h*.34), (h*.66, h*.4))]; I.boule((-s*(w-.05), -.03, h*.47), .016, ME, 1, ton=C['laiton']); I.boule((-s*(w-.05), .03, h*.47), .016, ME, 1, ton=C['laiton'])
            V_.pose_dessin(I, D.tr(croix('fleur', .03, GARANCE, MIEL_), -s*w/2, h*.66)+D.tr(croix('oiseau', .028, IVOIRE, MIEL_), -s*w/2, h*.24, 0, 1, s), -.0275, None, .0005)
    pose(I, O.coffre, -.18, -p/2, h+.085, .5, .32, .2, False, 'miel') ; pose(I, coupon, .32, -p/2+.05, h+.085, .36, .05, PRUNE); pose(I, coupon, .32, -p/2-.07, h+.085, .4, .05, MIEL_)
def metier(I, l=1.25, h=1.95):
    """le métier à tisser debout, appuyé au mur : la chaîne tendue, l'écharpe rayée qui descend, les navettes"""
    with I.dans(R(-.12, 4, 'X')):
        c = 'miel'; [O.poutre_tordue(I, (s*l/2, 0, .02), (s*(l/2-.02), 0, h), .075, .06, c, .35, 7, False) for s in (-1, 1)]; [I.rond((-l/2-.1, -.05, z), (l/2+.1, -.05, z), .034, .034, 11, B, ton=nu(I, c)) for z in (.5, h-.12)]; [I.bloc((0, -.01, z), (l, .05, .06), B, .014, ton=nu(I, c)) for z in (.18, h*.62)]; [I.tour([(.055, 0), (.055, .03)], 8, B, (s*(l/2+.11), -.05, z), ton=nu(I, 'rouge')) for s in () for z in ()]
        w = l*.62; n = 44; z0, z1 = .53, h-.12; zt = z0+(z1-z0)*.4; [I.rond((-w/2+w*i/n, -.085, zt-.02), (-w/2+w*i/n, -.085, z1), .0021, .0021, 4, TI, ton=nu(I, IVOIRE, .94, 1.03)) for i in range(n+1)]
        cs = (GARANCE, GARANCE, IVOIRE, GUEDE, ORTIE, MIEL_, IVOIRE, PRUNE, PRUNE, ROSE); m = 26; I.nappe(lambda a, b: ((a-.5)*w*(1+.012*math.sin(b*19)), -.087-.004*ns(a*9, b*9), zt-b*(zt-z0)), 22, m, TI, lambda a, b: nu(I, cs[int(b*m*.5) % 10] if (int(a*22)+int(b*m)) % 9 else IVOIRE, .94, 1.05)); I.nappe(lambda a, b: ((a-.5)*w, -.09-.05*math.sin(b*2.6)-.01*math.sin(a*25)*b, z0-b*.34), 22, 12, TI, lambda a, b: nu(I, cs[int(b*12*.6+3) % 10], .94, 1.05)); [I.tube([(-w/2+w*i/22, -.095, z0-.34), (-w/2+w*i/22+u(I, .006), -.1, z0-.42)], .004, TI, nu(I, IVOIRE), 4) for i in range(23)]
        I.rond((-l/2-.02, -.1, zt+.2), (l/2+.02, -.1, zt+.2), .014, .014, 8, B, ton=nu(I, 'clair')); [I.tube([(-w/2+w*(i+.5)/14, -.1, zt+.2), (-w/2+w*(i+.5)/14, -.085, zt+.14)], .0025, TI, C[GARANCE], 4) for i in range(14)]
        with I.dans(T((.05, -.115, zt+.035)) @ R(.06, 4, 'Y')): navette(I)
def navette(I, c=GARANCE): I.tube([(-.13, 0, 0), (-.08, 0, .004), (0, 0, .006), (.08, 0, .004), (.13, 0, 0)], [.004, .018, .022, .018, .004], B, nu(I, 'miel'), 10, 2); I.tube([(-.055, -.014, .008), (.055, -.014, .008)], .012, TI, nu(I, c), 8)
def rouet(I):
    """le rouet : la grande roue, la pédale, la quenouille de laine"""
    c = 'rouge'; q = lambda: nu(I, c, .85, 1.1); I.poutre((-.42, 0, .3), (.42, 0, .46), .13, .055, B, .016, ton=q()); [I.tube([(x, y*.05, z), (x+dx, y*.2, .001)], [.022, .016], B, q(), 8) for x, y, z, dx in ((-.34, -1, .31, -.05), (-.34, 1, .31, -.05), (.36, 0, .44, .1))]
    r = .31; cx, cz = -.17, .78; [I.poutre((cx+s*0, s*.055, .36), (cx, s*.05, cz+.03), .05, .03, B, .01, ton=q()) for s in (-1, 1)]; I.tube([(cx+math.cos(i/32*tau)*r, 0, cz+math.sin(i/32*tau)*r) for i in range(32)], 1, B, q(), sect=[(-.018, -.022), (.018, -.022), (.018, .022), (-.018, .022)], ferme=True, plat=(0, 1, 0)); I.rond((cx, -.05, cz), (cx, .05, cz), .035, .035, 12, B, ton=q()); [I.tour([(.008, .03), (.012, .1), (.007, .15), (.013, .22), (.008, r-.01)], 8, B, ton=q()) if False else I.tube([(cx+math.cos(a)*.03, 0, cz+math.sin(a)*.03), (cx+math.cos(a)*r*.5, 0, cz+math.sin(a)*r*.5), (cx+math.cos(a)*r*.95, 0, cz+math.sin(a)*r*.95)], [.008, .013, .008], B, q(), 8, 1) for a in [i/10*tau for i in range(10)]]
    [I.tour([(.018, 0), (.024, .1), (.014, .2), (.02, .3), (.01, .34)], 9, B, (x, 0, z), ton=q()) for x, z in ((.2, .42), (.36, .45))]; I.rond((.17, 0, .7), (.39, 0, .74), .012, .012, 8, ME, ton=nu(I, 'fer')); I.tube([(.22, 0, .71), (.28, 0, .72), (.34, 0, .73)], [.022, .034, .022], TI, nu(I, IVOIRE), 10, 2); I.tube([(cx+.02, -.0, cz+r+.01), (.24, 0, .75)], .003, TI, C[IVOIRE], 4); I.tube([(cx+.05, 0, cz-r-.01), (.24, 0, .68)], .003, TI, C[IVOIRE], 4)
    I.tube([(.4, 0, .45), (.42, .0, .85), (.4, 0, 1.12)], [.013, .011, .009], B, q(), 8, 1); I.boule((.41, 0, 1.02), (.062, .06, .13), TI, 3, .18, ton=nu(I, IVOIRE, .95, 1.02)); I.tube([(.41+math.cos(t*2)*.066, math.sin(t*2)*.064, .93+.03*t) for t in range(7)], .006, TI, C[GARANCE], 6, 2); I.poutre((-.1, -.1, .05), (.12, -.1, .035), .12, .02, B, .006, ton=q())
def cheminee_platre(I, l=1.75, h=2.9, p=.72):
    """la cheminée de Mélusine : des jambages de pierre, un gros manteau de bois, une hotte de plâtre qui se resserre ; le dos en y = 0"""
    from pierres import pierre, teinte
    pal = ('#b9ab92', '#a99c86', '#c6b99e', '#9c9080'); k = lambda: nu(I, I.r.choice(pal), .82, 1.08); [pierre(I, T(((i-1.5)*(l+.24)/4, -p*.62, .055)), (l+.24)/4-.012, p*1.24, .12, .035, k()) for i in range(4)]
    for s in (-1, 1):
        z = .115
        for i, hh in enumerate((.27, .24, .28, .22)): pierre(I, T((s*(l/2-.17+u(I, .01)), -p/2, z+hh/2)), .34*(1.06 if i % 2 else .96), p*(1 if i % 2 else .95), hh-.008, .04, k()); z += hh
    z = 1.125; I.bloc((0, -.05, .6), (l-.6, .06, 1.0), P, .004, ton=nu(I, '#5a4438', .45, .55)); [I.bloc((s*(l/2-.36), -p/2+.02, .6), (.03, p-.1, 1.0), P, .003, ton=nu(I, '#5a4438', .5, .6)) for s in (-1, 1)]; O.poutre_tordue(I, (-l/2-.1, -p/2-.02, z+.08), (l/2+.1, -p/2-.02, z+.08), p+.14, .17, 'brun', .35, 7) if False else I.bloc((0, -p/2-.03, z+.075), (l+.2, p+.1, .16), B, .035, ton=nu(I, 'brun'))
    z0, z1 = z+.155, h; n = 12; o = 3.3; pr = lambda t: (l*.5*(.96-.5*t**.85), p*(.94-.42*t**.8)); vs, m = [], 14
    for j in range(m+1):
        t = j/m; a, b = pr(t); Z = z0+(z1-z0)*t; L_ = [(-a, 0), (-a, -b*.5), (-a+.05, -b+.02), (-a*.5, -b), (0, -b), (a*.5, -b), (a-.05, -b+.02), (a, -b*.5), (a, 0)]; vs += [(x+.012*ns(x*3, Z*3, o), y+.014*ns(x*3+4, Z*3, o)*(y < -.01), Z) for x, y in L_]
    q = 9; I.ajoute(vs, [[j*q+i, j*q+i+1, (j+1)*q+i+1, (j+1)*q+i] for j in range(m) for i in range(q-1)], EN, [tuple(min(1, v*(1+.09*ns(i*1.1, j*.5, 7))) for v in mel('#e8dcc6', '#6b5a4c', max(0, .22-j/m)*.7)) for j in range(m) for i in range(q-1)], True)
    with I.dans(T((0, -p/2-.02, .115))): [I.tube([(s*.3, y, .04), (s*.3, y, .2), (s*.3, y-.0, .24)], .014, ME, nu(I, 'noir'), 7) for s in (-1, 1) for y in (-.2,)]; [I.rond((-.32, -.2, z_), (.32, -.2, z_), .009, .009, 7, ME, ton=nu(I, 'noir')) for z_ in (.07, .13, .19)]; O.braises(I, .56, .26, 60, .09); pose(I, O.feu, 0, .04, .05, .5, .5, 9)
    [pose(I, O.buche, u(I, .03), -p/2-.02+y, .16+z_, .5, .045, rz=a) for y, z_, a in ((-.06, 0, .06), (.08, .01, -.08), (.01, .075, .2))]
def table_a_broder(I, l=1.0, p=.5, h=.76):
    O.table_simple(I, l, p, h, 'rouge') if False else None; c = 'rouge'; O.plateau(I, l, p, h, .04, c, 'vivant', 3); [O.coupe(I, 'bobine', x, y, .001, h-.04, .034, c) for x in (-l/2+.08, l/2-.08) for y in (-p/2+.08, p/2-.07)]; I.bloc((0, -p/2+.05, h-.09), (l-.2, .025, .1), B, .008, ton=nu(I, c)); I.boule((0, -p/2+.03, h-.09), .014, ME, 1, ton=C['laiton'])
def tambour_sur_pied(I, r=.17):
    """le grand tambour ovale, incliné sur son support, une broderie commencée"""
    I.bloc((0, .02, .012), (.2, .12, .022), B, .008, ton=nu(I, 'chene')); [I.poutre((s*.08, .02, .02), (s*.08, .03, .15), .022, .018, B, .005, ton=nu(I, 'chene')) for s in (-1, 1)]
    with I.dans(T((0, .015, .155)) @ R(-.95, 4, 'X')): tambour(I, r, D.tr(D.brin(.17, 'feuillef', 5), -.02, -.085)+D.tr(D.fleur(.036, GARANCE, MIEL_, 6), .035, .03)+D.tr(D.fleur(.028, GUEDE, MIEL_, 5), -.05, .02)+D.tr(D.tulipe(.03, ROSE, GARANCE), .0, .07))
def devidoir(I, h=1.0):
    """le dévidoir en parapluie, un écheveau tendu dessus"""
    c = 'miel'; I.tour([(.13, .001), (.14, .02), (.04, .05), (.02, .1), (.024, h*.5), (.014, h)], 14, B, ton=nu(I, c)); n = 10; [(I.rond((0, 0, z0), (math.cos(i/n*tau)*.23, math.sin(i/n*tau)*.23, h*.78), .006, .006, 5, B, ton=nu(I, c))) for i in range(n) for z0 in (h*.55, h*.98)]; [I.tube([(math.cos(i/40*tau)*(.236+.004*k), math.sin(i/40*tau)*(.236+.004*k), h*.755+.016*k+.005*math.sin(i)) for i in range(40)], .009, TI, nu(I, GUEDE, .88, 1.1), 6, 0, True) for k in range(4)]
def tapis_patchwork(I, l=1.5, L=2.1, cs=ETOFFES, n=7, m=10):
    """un tapis de chutes cousues : pas un carré pareil, les coutures bien visibles, le bord qui ondule"""
    K = [[mel(I.r.choice(cs), IVOIRE, I.r.uniform(0, .22)) for _ in range(m)] for _ in range(n)]; o = u(I, 9); N, M_ = n*5, m*5
    def col(a, b):
        i, j = int(a*n), int(b*m); fx, fy = (a*n) % 1, (b*m) % 1; q = K[i][j]; s = (i*3+j*5) % 6
        if min(fx, fy) < .2: return mel(q, 'noir', .3)
        return mel(q, IVOIRE, .3) if s == 1 and int(fx*5) == int(fy*5) else mel(q, MIEL_, .5) if s == 2 and int(fy*5) == 3 else q
    I.nappe(lambda a, b: ((a-.5)*l*(1+.03*ns(b*4+o)), (b-.5)*L*(1+.025*ns(a*4, o)), .011+.006*ns(a*7+o, b*9)-(.008 if min(a, 1-a, b, 1-b) < .001 else 0)), N, M_, TI, col, tu=l, tv=L); I.tube([((a-.5)*l*(1+.03*ns(b*4+o)), (b-.5)*L*(1+.025*ns(a*4, o)), .008) for a, b in [(i/12, 0) for i in range(12)]+[(1, i/16) for i in range(16)]+[(1-i/12, 1) for i in range(12)]+[(0, 1-i/16) for i in range(16)]], .011, TI, nu(I, GARANCE), 6, 1, True)
def bocal_boutons(I, r=.05, h=.14, cs=None):
    """un bocal plein de boutons"""
    O.bocal(I, r, h*.82, 'grains', IVOIRE, .05, 0) if False else None; I.tour([(r*.9, .001), (r, .012), (r, h*.72), (r*.78, h*.84), (r*.82, h*.86)], 16, VE, ton=(.85, .93, .92)); I.tour([(r*.86, 0), (r*.88, .02), (r*.7, .03), (.004, .03)], 14, CU, (0, 0, h*.84), ton=nu(I, 'cuirf')) if I.r.random() < .5 else None
    for i in range(70): a = i*2.4; q = r*.84*math.sqrt((i % 14)/14); z = .012+(i//14)*h*.125; rr = I.r.uniform(.007, .0115); I.rond((math.cos(a)*q, math.sin(a)*q, z), (math.cos(a)*q+u(I, .003), math.sin(a)*q+u(I, .003), z+.005), rr, rr, 8, EM, ton=nu(I, (cs or (GARANCE, IVOIRE, GUEDE, MIEL_, ORTIE, 'brun', ROSE))[i % 7]))
def planche_repasser(I, l=1.25, h=.82):
    """la planche à repasser posée sur ses deux tréteaux, une chemise dessus, le fer debout au bout"""
    n = 9; W = lambda t: .17*(1 if t < .6 else math.sqrt(max(.05, 1-((t-.6)/.44)**2))); vs = [(-l/2+l*i/n, s*W(i/n), z) for z in (h-.04, h+.012) for i in range(n+1) for s in (-1, 1)]; k = 2*(n+1); I.ajoute(vs, [[k+2*i, k+2*i+1, k+2*i+3, k+2*i+2] for i in range(n)]+[[2*i, 2*i+2, 2*i+3, 2*i+1] for i in range(n)]+[[2*i+s, k+2*i+s, k+2*i+2+s, 2*i+2+s] for i in range(n) for s in (0, 1)]+[[0, 1, k+1, k], [k-2, 2*k-2, 2*k-1, k-1]], TI, nu(I, IVOIRE, .92, 1), True)
    for x in (-l*.33, l*.24): [I.poutre((x+s*.02, s*.24, .001), (x, s*.08, h-.04), .045, .04, B, .012, ton=nu(I, 'chene')) for s in (-1, 1)]; I.bloc((x, 0, h*.36), (.035, .36, .04), B, .01, ton=nu(I, 'chene')); I.bloc((x, 0, h-.06), (.05, .3, .045), B, .012, ton=nu(I, 'chene'))
    with I.dans(T((.03, 0, h+.012)) @ R(math.pi/2, 4, 'Z')): I.nappe(lambda a, b: ((a-.5)*.36*(1-.25*(b > .75)), (b-.5)*.56, .006+.008*abs(ns(a*6, b*5, 2))) if abs((a-.5)*.36) < .165 else (math.copysign(.172, a-.5), (b-.5)*.56, .0-.05*(abs(a-.5)-.45)*9), 18, 12, TI, lambda a, b: C[GUEDE] if b > .93 else nu(I, '#e9ddc4', .97, 1.02)); I.dans
    pose(I, fer_plat, -l*.42, 0, h+.014, 1.0, rz=1.2)
def charrette_banderoles(I, l=.7, p=.42, h=.42):
    """la caisse des banderoles de la fête, qu'elle coud toutes : des fanions qui débordent de tous les côtés"""
    for s in (-1, 1): [I.bloc((0, s*(p/2-.012), .06+.12*k+.055), (l, .022, .108), B, .007, ton=nu(I, 'clair')) for k in range(3)]; [I.bloc((s*(l/2-.012), 0, .06+.12*k+.055), (.022, p-.05, .108), B, .007, ton=nu(I, 'clair')) for k in range(3)]
    I.bloc((0, 0, .05), (l-.03, p-.03, .02), B, .004, ton=nu(I, 'chene', .7, .8)); pose(I, tas_tissus, 0, 0, .2, l*.85, p*.85, .24, ETOFFES, 8); [D.fanions(I, Vector(a), Vector(b), n, f, tuple(I.r.sample(ETOFFES, 5)), .1, .12) for a, b, n, f in (((-l/2, -p/2-.02, h*.98), (l*.2, -p/2-.02, h*.98), 5, .13), ((l*.05, -p/2-.035, h), (l/2, -p/2-.035, h*.96), 4, .09))]
def fut_rouleaux(I, r=.2, h=.5, n=8, cs=ETOFFES):
    """un demi-tonneau plein de rouleaux de tissu debout"""
    O.seau(I, r, h, False) if False else M2.tonneau_ouvert(I, r, h, (.1, .08, .06), I.r.choice(('chene', 'rouge', 'clair')))
    for i in range(n):
        a = i*2.4; q = r*.6*math.sqrt((i+.3)/n); L = I.r.uniform(.75, 1.1)+.08*(i == 0); x, y = math.cos(a)*q, math.sin(a)*q; c = nu(I, cs[(i*7+2) % len(cs)], .88, 1.08); rr = .042; tx, ty = x*.35+u(I, .03), y*.35+u(I, .03); I.tube([(x, y, h*.25), (x+tx*.5, y+ty*.5, h*.25+L*.5), (x+tx, y+ty, h*.25+L)], rr, TI, c, 14, 1); I.tube([(x+tx+math.cos(t)*rr*(1-t/17), y+ty+math.sin(t)*rr*(1-t/17), h*.25+L+.002) for t in [k*.6 for k in range(26)]], .003, TI, mel(c, 'noir', .3), 4)
def balles_de_fortune(I):
    """derrière le rideau de l'escalier : les étoffes bon marché de Fortuné, encore ficelées, qui déteignent en rose ; elle jure qu'elle tisse tout elle-même"""
    for i, (x, y, z, c, a) in enumerate(((-.2, 0, 0, '#c2516a', .1), (.17, .03, 0, '#b8456a', -.12), (0, .0, .19, '#cc6a7c', .3))):
        with I.dans(T((x, y, z)) @ R(a, 4, 'Z')): [pli(I, .32, .26, .058, c, .001+.06*k) for k in range(3)]; I.bloc((0, 0, .092), (.33, .018, .19), TI, .002, ton=C['lin_']); I.bloc((0, 0, .092), (.018, .275, .19), TI, .002, ton=C['lin_']); O.noeud(I, (0, 0, .19), .025)
    I.bloc((.03, -.13, .12), (.1, .004, .06), PA, .001, (0, .1, 0), ton=C['parchemin']); [I.boule((-.1+.07*i+u(I, .02), -.2-.015*(i % 3), .003), (.03+.012*(i % 2), .02, .002), MA, 1, .3, ton=nu(I, '#d98a9a', .9, 1.05)) for i in range(6)]
def rideau_tringle(I, l=.9, h=1.2, c=GARANCE, c2=IVOIRE, ouvert=.45):
    """un rideau sur anneaux, à moitié tiré"""
    I.rond((-l/2-.06, 0, 0), (l/2+.06, 0, 0), .013, .013, 8, B, ton=nu(I, 'miel')); w = l*(1-ouvert); n = 9; I.nappe(lambda a, b: (-l/2+a*w, -.03*math.sin(a*tau*n/2)*(.7+.3*b)-.002, -.02-b*h), n*6, 14, TI, lambda a, b: C[c2] if b > .92 or .84 < b < .87 else nu(I, c, .94, 1.04), tu=w*1.6, tv=h); [I.tube([(-l/2+w*(i+.5)/n, math.cos(k/8*tau)*.018, math.sin(k/8*tau)*.018-.004) for k in range(8)], .003, ME, C['laiton'], 5, 0, True) for i in range(n)]
def ourson(I, k=1.0, c='#a8754a', c2=GARANCE):
    """un ours de chiffon rapiécé"""
    q = lambda a=.92, b=1.05: nu(I, c, a, b); I.boule((0, 0, .09*k), (.075*k, .062*k, .085*k), TI, 3, .04, ton=q()); I.boule((0, -.008*k, .21*k), (.062*k, .058*k, .056*k), TI, 3, .03, ton=q()); I.boule((0, -.06*k, .197*k), (.026*k, .018*k, .021*k), TI, 2, ton=mel(c, IVOIRE, .5)); I.boule((0, -.078*k, .204*k), (.008*k, .006*k, .006*k), EM, 1, ton=C['noir']); [I.boule((s*.045*k, .0, .262*k), (.022*k, .012*k, .022*k), TI, 2, ton=q()) for s in (-1, 1)]; [I.boule((s*.022*k, -.058*k, .222*k), .0065*k, EM, 1, ton=C['noir']) for s in (-1, 1)]; [I.tube([(s*.055*k, -.01, .14*k), (s*.1*k, -.04*k, .1*k), (s*.095*k, -.06*k, .065*k)], [.022*k, .024*k, .02*k], TI, q(), 9, 2) for s in (-1, 1)]; [I.tube([(s*.04*k, -.02*k, .045*k), (s*.06*k, -.1*k, .03*k), (s*.065*k, -.13*k, .045*k)], [.03*k, .028*k, .026*k], TI, q(), 9, 2) for s in (-1, 1)]; I.bloc((.02*k, -.062*k, .09*k), (.045*k, .006, .04*k), TI, .002, (0, .2, 0), ton=C[c2]); I.tube([(math.cos(i/12*tau)*.05*k, math.sin(i/12*tau)*.045*k, .158*k) for i in range(12)], .01*k, TI, C[c2], 7, 0, True)
def modele(I, k=0):
    """un dessin de costume punaisé : une silhouette, trois couleurs, une note"""
    c1, c2, c3 = [(GARANCE, MIEL_, NUIT), (ORTIE, IVOIRE, 'brun'), (PRUNE, ROSE, MIEL_), (GUEDE, IVOIRE, GARANCE), (MIEL_, '#c4602f', 'brun'), (NUIT, MIEL_, IVOIRE)][k % 6]; w, h = .17, .24; D_ = [([(-w/2, -h/2), (w/2, -h/2+.004), (w/2-.003, h/2), (-w/2+.002, h/2-.003)], 'papier')]
    D_ += [([(-.02, .03), (.02, .03), (.05, -.08), (-.05, -.08)], c1), ([(-.022, .055), (.022, .055), (.024, .015), (-.024, .015)], c2)]+D.rond(0, .075, .017, '#e2b48c', 10)+[([(-.02, .05), (-.05, .0), (-.043, -.006), (-.016, .03)], c2), ([(.02, .05), (.05, .0), (.043, -.006), (.016, .03)], c2)]+[([(-.022, .085), (.022, .085), (.005 if k % 2 else .03, .115), (-.03 if k % 3 == 0 else -.01, .108)], c3)]+[([(-.018+.02*i, -.083), (-.006+.02*i, -.083), (-.006+.02*i, -.098), (-.018+.02*i, -.098)], 'brun') for i in (0, 1)]+[([(-.07+.022*i, -.112), (-.054+.022*i, -.112), (-.054+.022*i, -.104), (-.07+.022*i, -.104)], c) for i, c in enumerate((c1, c2, c3))]+[([(.02, -.106-.0*i), (.07, -.106), (.07, -.109), (.02, -.109)], 'encre') for i in (0,)]
    V_.pose_dessin(I, D_, -.008, None, .0005); I.boule((0, -.014, h/2-.012), .006, ME, 1, ton=nu(I, ('laiton', GARANCE, GUEDE)[k % 3]))
# ------------------------------------------------------------------ l'étage : les costumes de la fête
def dragon(I, pts, r=.2, c=GARANCE, c2=MIEL_, c3=ORTIE):
    """LE dragon de la fête : un long corps de toile cousu d'écailles, tendu sur des cerceaux, qui serpente sous les poutres"""
    P_ = [Vector(p) for p in pts]; m = len(P_); K = []
    for i in range(m-1):
        for k in range(7): t = k/7; g = lambda j: P_[max(0, min(m-1, j))]; a, b, d, e = g(i-1), g(i), g(i+1), g(i+2); K.append(.5*((2*b)+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t**3))
    K.append(P_[-1]); N = len(K); n = 20; vs, tn = [], []; rr = lambda i: r*(.82+.3*math.sin(min(1, i/N*2.2)*math.pi/2))*(1-max(0, (i/N-.45)/.55)**1.6*.88)*(1+.05*math.cos(i*tau/4)); Fr = []
    for i, p in enumerate(K):
        d = (K[min(N-1, i+1)]-K[max(0, i-1)]).normalized(); X = d.cross(Vector((0, 0, 1))).normalized(); Z = X.cross(d); Fr.append((p, X, Z)); vs += [p+X*math.cos(j/n*tau)*rr(i)+Z*math.sin(j/n*tau)*rr(i)*1.04 for j in range(n)]
    fs = []
    for i in range(N-1):
        for j in range(n): fs.append([i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j]); a = (j+.5)/n*tau; tn.append(nu(I, IVOIRE if math.sin(a) < -.55 else c2 if (i//2+j//2) % 4 == 0 else c3 if (i//2+j//2) % 4 == 2 and (i % 2) else c, .92, 1.06))
    fs += [[(N-1)*n+j for j in range(n)]]; tn.append(C[c]); I.ajoute(vs, fs, TI, tn, True)
    for i in range(0, N-3, 2): p, X, Z = Fr[i]; q, _, Z2 = Fr[i+1]; h = rr(i)*(.62 if i % 4 else .85); [I.ajoute([p+Z*rr(i)*.96-X*.0, q+Z2*rr(i+1)*.96, (p+q)/2+Z*(rr(i)+h)], [[0, 1, 2]], TI, nu(I, c2 if i % 4 else c3, .92, 1.06), False)]
    for i in range(4, N-2, 7): p, X, Z = Fr[i]; I.tube([p+X*math.cos(j/n*tau)*rr(i)*1.02+Z*math.sin(j/n*tau)*rr(i)*1.06 for j in range(n)], .011, B, nu(I, 'miel'), 6, 0, True)
    p, d, X, Z = K[-1], (K[-1]-K[-3]).normalized(), Fr[-1][1], Fr[-1][2]; [I.ajoute([p, p+d*.2+X*s*.15+Z*.05, p+d*.34+X*s*.02], [[0, 1, 2]], TI, nu(I, c2)) for s in (-1, 1)]; [I.tube([p, p+d*.2+X*u(I, .08)-Vector((0, 0, .08)), p+d*.28+X*u(I, .12)-Vector((0, 0, .3))], .006, TI, nu(I, k), 5, 2) for k in (c, c2, c3, GUEDE, ROSE)]
    # la tête : une gueule en papier collé, de gros yeux, des cornes, une crinière de rubans
    p, X, Z = Fr[0]; d = (K[0]-K[2]).normalized(); d = Vector((d.x, d.y, d.z*.4)).normalized(); X = d.cross(Vector((0, 0, 1))).normalized(); Z = X.cross(d); M = Matrix((X, -d, Z)).transposed().to_4x4(); M.translation = p+d*.05       # -y du repère = le museau
    with I.dans(M):
        k = r/.2; b_ = lambda a, b: nu(I, c, a, b); I.boule((0, -.1*k, .04*k), (.23*k, .27*k, .2*k), TI, 3, .05, ton=b_(.96, 1.02)); I.boule((0, -.36*k, .0), (.17*k, .24*k, .1*k), TI, 3, .04, ton=b_(.98, 1.05)); I.boule((0, -.3*k, -.13*k), (.15*k, .23*k, .055*k), TI, 3, .04, ton=nu(I, IVOIRE)); I.boule((0, -.3*k, -.075*k), (.135*k, .22*k, .035*k), MA, 2, ton=C['#5a1420'])
        [I.boule((s*.07*k, -.57*k, .045*k), (.035*k, .03*k, .032*k), TI, 2, ton=b_(.8, .9)) for s in (-1, 1)]; [I.rond((s*q[0]*k, q[1]*k, -.05*k), (s*q[0]*k*.97, q[1]*k, -.115*k), .018*k, .002, 6, EM, ton=C[IVOIRE]) for s in (-1, 1) for q in ((.05, -.555), (.1, -.5), (.135, -.42), (.15, -.33))]
        for s in (-1, 1): I.boule((s*.13*k, -.21*k, .19*k), (.075*k, .07*k, .08*k), EM, 3, ton=C[IVOIRE]); I.boule((s*.145*k, -.272*k, .195*k), (.036*k, .02*k, .04*k), EM, 2, ton=C[c3]); I.boule((s*.148*k, -.288*k, .197*k), (.017*k, .01*k, .026*k), EM, 1, ton=C['noir']); I.tube([(s*.05*k, -.26*k, .27*k), (s*.13*k, -.25*k, .3*k), (s*.22*k, -.2*k, .24*k)], [.014*k, .024*k, .01*k], TI, nu(I, c2), 8, 2); I.tube([(s*.1*k, -.02*k, .2*k), (s*.17*k, .06*k, .34*k), (s*.15*k, .02*k, .46*k)], [.034*k, .024*k, .004], TI, nu(I, c2), 9, 3); I.ajoute([(s*.2*k, .0, .06*k), (s*.38*k, .1*k, .18*k), (s*.34*k, .12*k, .0), (s*.4*k, .16*k, -.1*k), (s*.21*k, .08*k, -.06*k)], [[0, 1, 2], [0, 2, 4], [2, 3, 4]], TI, [nu(I, q) for q in (c3, c2, c3)])
        I.tube([(0, -.45*k, -.075*k), (.02*k, -.66*k, -.09*k), (-.02*k, -.8*k, -.16*k), (.02*k, -.9*k, -.14*k)], 1, TI, nu(I, '#d23c3c'), sect=[(-.004, -.03*k), (.004, -.03*k), (.004, .03*k), (-.004, .03*k)], souple=3, plat=(1, 0, 0))
        for i in range(26): a = -.5+i/25*(math.pi+1.0); x, z = math.cos(a)*.21*k, .03*k+math.sin(a)*.2*k; L = I.r.uniform(.16, .34)*k; I.tube([(x, .05*k, z), (x*1.35, .14*k, z*1.35+.02), (x*1.5, .24*k+u(I, .03), z*1.3-L*.6)], [.014, .012, .005], TI, nu(I, ETOFFES[(i*5) % 12]), 5, 2)
def masque(I, k=0, s=1.0):
    """un masque de fête accroché au mur : renard, hibou, soleil, lune, chat, sanglier, grenouille, lapin"""
    c, c2 = [('#c9692f', IVOIRE), ('#7a5a3c', MIEL_), (MIEL_, '#c4602f'), ('#b9c4d0', NUIT), ('#4a4a52', ROSE), ('#6a4a38', ROSE), (ORTIE, MIEL_), (IVOIRE, ROSE)][k % 8]; q = nu(I, c, .97, 1.03); H, W = .15*s, .12*s
    def face(a, b): t = (a-.5)*math.pi; f = (b-.5)*math.pi; return (math.sin(t)*math.cos(f*.92)*W, -.012-math.cos(t)*math.cos(f)*.075*s, math.sin(f)*H*.86)
    I.nappe(face, 18, 14, PA, lambda a, b: C[c2] if k % 8 == 0 and b < .42 and abs(a-.5) > .08 or k % 8 == 7 and (a-.5)**2+(b-.35)**2 < .02 else q); yy = lambda x, z: face(.5+math.asin(max(-.99, min(.99, x/W)))/math.pi, .5+math.asin(max(-.99, min(.99, z/(H*.86))))/math.pi)[1]
    for e in (-1, 1): x, z = e*.045*s, .03*s; y = yy(x, z); I.boule((x, y-.001, z), (.023*s, .006, .016*s), MA, 2, ton=C['#1a1614']); I.tube([(x+math.cos(i/12*tau)*.028*s, yy(x+math.cos(i/12*tau)*.028*s, z+math.sin(i/12*tau)*.021*s)-.002, z+math.sin(i/12*tau)*.021*s) for i in range(12)], .0035*s, MA, C[c2], 5, 0, True)
    m = k % 8; o = lambda P_, y=-.02, col=c: I.ajoute([(x*s, y*s, z*s) for x, z in P_]+[(x*s, (y+.018)*s, z*s) for x, z in P_], [list(range(len(P_))), [2*len(P_)-1-i for i in range(len(P_))]]+[[i, len(P_)+i, len(P_)+(i+1) % len(P_), (i+1) % len(P_)] for i in range(len(P_))], PA, nu(I, col, .95, 1.04))
    if m in (0, 4): [o([(e*.04, .1), (e*.115, .19), (e*.115, .06)], -.025) or o([(e*.06, .105), (e*.103, .155), (e*.105, .08)], -.03, c2) for e in (-1, 1)]; I.rond((0, -.075*s, -.02*s), (0, -.15*s, -.04*s), .034*s, .008*s, 9, PA, ton=nu(I, c2)); I.boule((0, -.152*s, -.038*s), .012*s, EM, 1, ton=C['noir'])
    if m == 1: [o([(e*.03, .1), (e*.1, .175), (e*.12, .05)], -.03) for e in (-1, 1)]; I.rond((0, -.085*s, .01*s), (0, -.115*s, -.04*s), .02*s, .002, 6, EM, ton=C[MIEL_]); [I.tube([(e*.045*s+math.cos(a)*.03*s, -.075*s, .03*s+math.sin(a)*.026*s), (e*.045*s+math.cos(a)*.055*s, -.058*s, .03*s+math.sin(a)*.05*s)], [.006*s, .002], PA, nu(I, IVOIRE), 5) for e in (-1, 1) for a in [i/9*tau for i in range(9)]]
    if m == 2: [o([(math.cos(a-.13)*.125, math.sin(a-.13)*.135), (math.cos(a)*(.21 if i % 2 else .18), math.sin(a)*(.22 if i % 2 else .185)), (math.cos(a+.13)*.125, math.sin(a+.13)*.135)], -.012, c if i % 2 else c2) for i, a in enumerate([j/14*tau for j in range(14)])]; I.tube([(-.05*s, yy(-.05*s, -.05*s)-.003, -.045*s), (0, yy(0, -.07*s)-.003, -.075*s), (.05*s, yy(.05*s, -.05*s)-.003, -.045*s)], .006*s, MA, C[c2], 6, 2)
    if m == 3: o([(.0, .16), (.07, .135), (.125, .06), (.135, -.04), (.1, -.12), (.02, -.165), (.06, -.1), (.075, 0), (.05, .1)], -.03, c); [o([(x+math.cos(a)*q, z+math.sin(a)*q) for i in range(10) for a, q in [(i/10*tau, .022 if i % 2 else .01)]], -.05, MIEL_) for x, z in ((-.13, .12), (-.15, -.06), (.17, .1))]
    if m == 5: I.rond((0, -.07*s, -.03*s), (0, -.15*s, -.045*s), .05*s, .042*s, 12, PA, ton=nu(I, c2)); [I.boule((e*.017*s, -.152*s, -.045*s), (.009*s, .004, .012*s), MA, 1, ton=C['noir']) for e in (-1, 1)]; [I.tube([(e*.06*s, -.09*s, -.07*s), (e*.085*s, -.12*s, -.06*s), (e*.085*s, -.12*s, -.02*s)], [.011*s, .009*s, .002], EM, C[IVOIRE], 7, 2) for e in (-1, 1)]; [o([(e*.05, .1), (e*.12, .14), (e*.11, .05)], -.03) for e in (-1, 1)]
    if m == 6: [I.boule((e*.06*s, -.045*s, .115*s), (.042*s, .04*s, .042*s), PA, 2, ton=q) or I.boule((e*.063*s, -.083*s, .12*s), (.02*s, .008*s, .02*s), EM, 1, ton=C['noir']) for e in (-1, 1)]; I.tube([(-.09*s, yy(-.09*s, -.04*s)-.004, -.035*s), (0, yy(0, -.075*s)-.004, -.085*s), (.09*s, yy(.09*s, -.04*s)-.004, -.035*s)], .007*s, MA, C[c2], 6, 3)
    if m == 7: [I.tube([(e*.04*s, -.02*s, .11*s), (e*.06*s, -.03*s, .2*s), (e*(.05 if e < 0 else .13)*s, -.04*s, (.3 if e < 0 else .24)*s)], [.028*s, .034*s, .014*s], PA, nu(I, c), 9, 3) for e in (-1, 1)]; I.boule((0, -.09*s, -.01*s), (.014*s, .01*s, .01*s), EM, 1, ton=C[c2]); [I.bloc((e*.009*s, -.083*s, -.06*s), (.015*s, .006, .028*s), EM, .002, ton=C['papier']) for e in (-1, 1)]
    [I.tube([(e*W*.98, -.01, 0), (e*(W+.012), -.012, -.1*s), (e*(W+u(I, .02)), -.012, -.22*s)], .004, TI, nu(I, c2), 5, 2) for e in (-1, 1)]
def chapeau(I, k=0):
    """les chapeaux de la fête : pointu, couronne, bonnet à grelots, tricorne à plume, turban, champignon"""
    m = k % 6
    if m == 0: c = PRUNE; I.tour([(.19, 0), (.2, .008), (.1, .02), (.095, .03), (.06, .16), (.025, .3), (.004, .38)], 20, TI, ton=nu(I, c), dx=.05, irr=.06); I.tour([(.1, 0), (.104, .02), (.094, .035)], 20, TI, (0, 0, .02), ton=C[MIEL_], anneau=True); [I.boule((math.cos(a)*(.092-.2*z), math.sin(a)*(.092-.2*z)-.003, .03+z), (.012, .012, .012), ME, 1, ton=C[MIEL_]) for a, z in ((4.3, .1), (5.2, .06), (4.8, .18), (5.6, .14))]
    if m == 1: n = 24; I.nappe(lambda a, b: (math.cos(a*tau)*(.095+.012*b), math.sin(a*tau)*(.095+.012*b), .001+b*(.07+.05*(abs((a*8) % 1-.5)*2)**1.3)), 48, 5, PA, lambda a, b: C['or_'] if b > .2 else nu(I, 'laiton')); [I.boule((math.cos(i/8*tau)*.109, math.sin(i/8*tau)*.109, .125), .01, EM, 1, ton=nu(I, (GARANCE, GUEDE, ORTIE, IVOIRE)[i % 4])) for i in range(8)]; I.tour([(.092, 0), (.108, .01), (.106, .028), (.092, .03)], 20, TI, ton=nu(I, IVOIRE), anneau=True)
    if m == 2:
        cs = (GARANCE, MIEL_, GUEDE); I.tour([(.098, 0), (.102, .03), (.09, .08), (.04, .12), (.004, .125)], 18, TI, ton=nu(I, NUIT)); [(I.tube([(math.cos(a)*.05, math.sin(a)*.05, .1), (math.cos(a)*.13, math.sin(a)*.13, .17), (math.cos(a)*.2, math.sin(a)*.2, .1), (math.cos(a)*.21, math.sin(a)*.21, .03)], [.05, .044, .028, .008], TI, nu(I, c), 10, 3), I.boule((math.cos(a)*.21, math.sin(a)*.21, .02), .016, ME, 2, ton=C['laiton'])) for a, c in zip((.6, 2.7, 4.8), cs)]
    if m == 3: I.tour([(.085, 0), (.09, .02), (.082, .08), (.06, .1), (.004, .105)], 18, TI, ton=nu(I, NUIT)); I.nappe(lambda a, b: (math.cos(a*tau)*(.085+.1*b), math.sin(a*tau)*(.085+.1*b), .01+.085*b*(.35+.65*max(0, math.cos(a*tau*3+.4))**.7)), 45, 6, TI, lambda a, b: C[MIEL_] if b > .8 else nu(I, NUIT, .97, 1.05)); I.tube([(.08, -.05, .06), (.13, .0, .16), (.12, .09, .22), (.06, .16, .2)], .004, OS, C[IVOIRE], 5, 3); [O.feuille(I, (.11+.02*math.sin(i*.4), -.02+.02*i, .13+.013*i-.0012*i*i), (.5*(-1)**i, .6, .1), .07, .025, GARANCE) for i in range(9)]
    if m == 4: [I.tube([(math.cos(a+k_*.35)*(.092-.006*k_), math.sin(a+k_*.35)*(.092-.006*k_), .03+.026*k_+.018*math.sin(a)) for a in [i/16*tau for i in range(16)]], .026-.001*k_, TI, nu(I, (ROSE, IVOIRE, MIEL_, ROSE)[k_]), 9, 0, True) for k_ in range(4)]; I.boule((0, 0, .11), (.07, .07, .045), TI, 2, ton=nu(I, ROSE)); I.boule((0, -.105, .09), (.018, .01, .022), EM, 2, ton=C[GUEDE])
    if m == 5: I.tour([(.05, 0), (.055, .03), (.045, .05), (.19, .045), (.205, .06), (.18, .12), (.11, .17), (.004, .19)], 22, TI, ton=nu(I, '#b8352f'), irr=.03); [I.boule((math.cos(a)*q, math.sin(a)*q, .19-q*q*3.2), (.024, .024, .008), TI, 2, ton=C[IVOIRE]) for a, q in ((0, .02), (1, .1), (2.3, .12), (3.5, .09), (4.6, .13), (5.5, .11), (.4, .165), (2.9, .17), (4.1, .17))]
def porte_chapeau(I, h=.3, k=0): pied = nu(I, ('miel', 'rouge', 'sombre', 'chene')[k % 4]); I.tour([(.07, .001), (.075, .012), (.02, .03), (.012, h*.6), (.05, h*.8), (.065, h*.92), (.04, h)], 14, B, ton=pied); pose(I, chapeau, 0, 0, h-.03, k)
def portant(I, L_, l=1.6, h=1.7):
    """la longue tringle aux costumes, sur ses deux pieds à roulettes"""
    c = 'rouge'; [I.poutre((s*l/2, 0, .06), (s*l/2, 0, h), .05, .045, B, .014, ton=nu(I, c)) for s in (-1, 1)]; [I.poutre((s*l/2, -.25, .07), (s*l/2, .25, .07), .05, .055, B, .014, ton=nu(I, c)) for s in (-1, 1)]; [I.rond((s*l/2-.015, y, .03), (s*l/2+.015, y, .03), .03, .03, 10, B, ton=nu(I, 'sombre')) for s in (-1, 1) for y in (-.21, .21)]; I.rond((-l/2-.06, 0, h-.03), (l/2+.06, 0, h-.03), .017, .017, 9, B, ton=nu(I, 'miel')); [I.boule((s*(l/2+.075), 0, h-.03), .03, B, 2, ton=nu(I, 'miel')) for s in (-1, 1)]; I.bloc((0, 0, .1), (l, .05, .05), B, .012, ton=nu(I, c))
    n = len(L_)
    for i, (q, c1, c2) in enumerate(L_):
        with I.dans(T((-l/2+.13+(l-.26)*(i+.5)/n, 0, h-.045)) @ R(math.pi/2+u(I, .16), 4, 'Z')): vetement(I, q, c1, c2)
def costume_ours(I):
    """le costume d'ours de la fête, qui attend debout sur son mannequin : la peau brune, le ventre clair, la tête posée dessus"""
    c = '#7a5236'; k = lambda: nu(I, c, .92, 1.06); pied_mannequin(I, .5); I.boule((0, 0, .95), (.25, .2, .42), TI, 3, .06, ton=k()); I.boule((0, -.07, .9), (.17, .15, .3), TI, 3, .04, ton=nu(I, '#c9a479')); [I.tube([(s*.17, 0, 1.2), (s*.3, -.03, 1.0), (s*.31, -.08, .78)], [.075, .075, .062], TI, k(), 12, 3) for s in (-1, 1)]; [I.tube([(s*.11, 0, .62), (s*.13, -.01, .36), (s*.14, -.03, .14)], [.11, .095, .08], TI, k(), 12, 2) for s in (-1, 1)]; [I.boule((s*.14, -.07, .075), (.085, .13, .06), TI, 2, .05, ton=k()) for s in (-1, 1)]; I.boule((0, -.02, 1.46), (.19, .18, .175), TI, 3, .05, ton=k()); I.boule((0, -.18, 1.42), (.075, .06, .055), TI, 2, ton=nu(I, '#c9a479')); I.boule((0, -.235, 1.44), (.024, .015, .018), EM, 1, ton=C['noir']); [I.boule((s*.14, .0, 1.61), (.06, .03, .06), TI, 2, ton=k()) for s in (-1, 1)]; [I.boule((s*.065, -.175, 1.5), .016, EM, 1, ton=C['noir']) for s in (-1, 1)]; I.tube([(math.cos(i/16*tau)*.17, math.sin(i/16*tau)*.15, 1.3+.012*math.sin(i*2.5)) for i in range(16)], .028, TI, nu(I, GARANCE), 9, 0, True); O.noeud(I, (0, -.17, 1.29), .07, GARANCE)
def paravent_patchwork(I, n=3, l=.58, h=1.72):
    """le paravent d'essayage, en chutes cousues ; elle y jette ce qu'elle vient d'essayer"""
    x = -n*l*.46
    for i in range(n):
        s = 1 if i % 2 else -1; M = T((x+l*.46, 0, 0)) @ R(s*.38, 4, 'Z'); x += l*.92; K = [[mel(I.r.choice(ETOFFES), IVOIRE, .12) for _ in range(9)] for _ in range(4)]
        with I.dans(M):
            [I.poutre((a*(l/2-.02), 0, .001), (a*(l/2-.02), 0, h+.03*(a*s)), .042, .036, B, .012, ton=nu(I, 'miel')) for a in (-1, 1)]; [I.bloc((0, 0, z), (l-.05, .03, .045), B, .01, ton=nu(I, 'miel')) for z in (.12, h-.04)]
            for f in (-.004, .004): I.nappe(lambda a, b, f=f: ((a-.5)*(l-.08), f+.004*ns(a*5, b*9, i), .14+b*(h-.2)), 16, 36, TI, lambda a, b: mel(K[int(a*4)][int(b*9)], IVOIRE, .6) if ((a*4) % 1 < .25 or (b*9) % 1 < .25) and (int(a*16)+int(b*36)) % 2 else K[int(a*4)][int(b*9)])
            if i != 1: c = nu(I, (GUEDE, ROSE)[i//2]); I.nappe(lambda a, b: ((a-.5)*.4, (-.035-.012*math.sin(a*19)*min(1, b*3) if b < .5 else .035), h+.03-abs(b-.5)*2*(-1)*-.0-(abs(b-.47)*1.1 if abs(b-.5) > .03 else 0)), 20, 18, TI, c)
def psyche(I, l=.6, h=1.7):
    """la grande psyché penchée, un ruban et un mètre accrochés au cadre"""
    c = 'miel'; [I.poutre((s*(l/2+.07), 0, .05), (s*(l/2+.06), 0, h*.72), .05, .045, B, .014, ton=nu(I, c)) for s in (-1, 1)]; [I.tube([(s*(l/2+.07), -.24, .02), (s*(l/2+.07), -.1, .07), (s*(l/2+.07), .1, .07), (s*(l/2+.07), .24, .02)], .026, B, nu(I, c), 9, 2) for s in (-1, 1)]; I.bloc((0, 0, .13), (l+.12, .045, .06), B, .014, ton=nu(I, c)); [I.boule((s*(l/2+.06), 0, h*.75), .034, B, 2, ton=nu(I, 'rouge')) for s in (-1, 1)]
    with I.dans(T((0, 0, h*.56)) @ R(.1, 4, 'X')):
        n = 36; O_ = [(math.cos(i/n*tau)*l/2*(1-.06*abs(math.sin(i/n*tau))**8), math.sin(i/n*tau)*h*.4) for i in range(n)]; I.tube([(x, 0, z) for x, z in O_], [.026+.006*(i % 3 == 0) for i in range(n)], B, nu(I, 'rouge'), 9, 0, True); I.ajoute([(x*.98, -.006, z*.985) for x, z in O_], [list(range(n))], 'Miroir', (.92, .95, .97)); I.ajoute([(x*.98, .012, z*.985) for x, z in O_], [list(range(n))[::-1]], B, nu(I, 'sombre')); [I.boule((x, -.028, z), (.022, .012, .022), TI, 1, ton=nu(I, k)) for (x, z), k in zip(O_[6:13:2], (GARANCE, ROSE, MIEL_, GUEDE))]
def lit_theatre(I, l=1.25, L=1.95, H=2.1, c=GARANCE):
    """son lit : une alcôve de théâtre, rideaux rouges à franges, un soleil cousu au fond ; la tête vers +y"""
    X, Y = l/2, L/2; b = 'rouge'; [O.poutre_tordue(I, (a*X, q*Y, .001), (a*X, q*Y, H), .085, .085, b, .7, 7, False) for a in (-1, 1) for q in (-1, 1)]; [I.bloc((a*X, 0, .35), (.055, L-.08, .2), B, .018, ton=nu(I, b)) for a in (-1, 1)]; I.bloc((0, -Y, .36), (l-.06, .05, .3), B, .018, ton=nu(I, b)); I.bloc((0, 0, .47), (l-.09, L-.09, .2), TI, .06, ton=C[IVOIRE])
    [O.poutre_tordue(I, p, q, .07, .07, b, .5, 6, False) for p, q in (((-X, -Y, H-.04), (X, -Y, H-.04)), ((-X, Y, H-.04), (X, Y, H-.04)), ((-X, -Y, H-.04), (-X, Y, H-.04)), ((X, -Y, H-.04), (X, Y, H-.04)))]
    n = 26; I.nappe(lambda a, b_: ((a-.5)*(l-.08), Y-.03-.014*math.sin(a*tau*6), .5+b_*(H-.6)), 48, 10, TI, lambda a, b_: nu(I, NUIT, .97, 1.03));
    with I.dans(T((0, Y-.05, 1.42))): V_.pose_dessin(I, D.soleil(.26, MIEL_, '#e8bd55', 16)+D.rond(-.05, .03, .012, 'brun', 8)+D.rond(.05, .03, .012, 'brun', 8)+D.trait([(-.05, -.04), (0, -.065), (.05, -.04)], .009, 'brun', 4)+sum((D.tr(D.etoile(.03, IVOIRE), x, z) for x, z in ((-.42, .2), (.4, .25), (-.35, -.25), (.38, -.2), (-.48, .0))), []), -.002, None, .0008)
    for a in (-1, 1):
        for y0, y1 in ((-Y+.06, -Y+.42), (Y-.42, Y-.06)): W = lambda t: 1-.5*math.sin(min(1, t/.62)*math.pi/2)**2+(.35*(t-.62) if t > .62 else 0); m = y0 if y0 < 0 else y1; I.nappe(lambda s, t, a=a, m=m, sg=(1 if y0 < 0 else -1): (a*(X+.012*math.sin(s*tau*4)), m+sg*s*.4*W(t), H-.06-t*(H-.32)), 26, 20, TI, lambda s, t: C[MIEL_] if t > .95 or s > .96 else nu(I, c, .95, 1.04)); I.tube([(a*(X+.03), m+(.0 if y0 < 0 else -.23), 1.0), (a*(X+.045), m+(.12 if y0 < 0 else -.12), .98), (a*(X+.03), m+(.23 if y0 < 0 else 0), 1.0)], .014, TI, C[MIEL_], 7, 2)
    for p, q, d in (((-X, -Y-.045), (X, -Y-.045), 0), ((-X-.045, -Y), (-X-.045, Y), 1), ((X+.045, -Y), (X+.045, Y), 1)): Lg = math.dist(p, q); k = round(Lg/.21); I.nappe(lambda s, t: (p[0]+(q[0]-p[0])*s, p[1]+(q[1]-p[1])*s, H+.02-t*(.13+.09*abs(math.sin(s*k*math.pi)))), k*6, 4, TI, lambda s, t: C[MIEL_] if t > .74 else nu(I, c, .95, 1.03))
    ed = [[mel(I.r.choice(ETOFFES), IVOIRE, .15) for _ in range(8)] for _ in range(7)]; W = l+.42; N, M_ = 7, 8
    def g(a, b_): s = (a-.5)*W; e = max(0, abs(s)-(l/2-.03)); x = s if e == 0 else math.copysign(l/2+.004+.02*math.sin(b_*13), s); return (x, -Y+.03+b_*(L-.62), .6+.02*abs(math.sin(a*N*math.pi)*math.sin(b_*M_*math.pi))**.5-e*1.02)
    I.nappe(g, N*4, M_*4, TI, lambda a, b_: C[IVOIRE] if (a*N) % 1 < .2 or (b_*M_) % 1 < .2 else ed[int(a*N)][int(b_*M_)])
    for x, y, a, k, w, p in ((-.27, .7, .08, IVOIRE, .54, .38), (.27, .7, -.06, IVOIRE, .54, .38), (0, .5, .1, ROSE, .42, .32), (.3, .46, -.3, GUEDE, .34, .28)):
        with I.dans(T((x, y, .62)) @ R(a, 4, 'Z') @ R(.55, 4, 'X')): O.coussin(I, w, p, .14, k)
    with I.dans(T((-.3, .36, .625)) @ R(.3, 4, 'Z')): ourson(I, 1.0)
def malle_costumes(I, l=.95, p=.55, h=.5):
    """la malle ouverte d'où débordent les costumes"""
    c = 'vertfonce'; [I.bloc((0, q*(p/2-.015), h/2), (l, .03, h), B, .01, ton=nu(I, c)) for q in (-1, 1)]; [I.bloc((q*(l/2-.015), 0, h/2), (.03, p-.05, h), B, .01, ton=nu(I, c)) for q in (-1, 1)]; I.bloc((0, 0, .03), (l-.04, p-.04, .03), B, .004, ton=nu(I, c, .6, .7)); [I.bloc((x, -p/2-.004, h/2), (.05, .012, h+.004), CU, .003, ton=nu(I, 'cuir')) for x in (-l*.3, l*.3)]; I.bloc((0, -p/2-.012, h-.08), (.09, .016, .08), ME, .004, ton=C['laiton']); [I.bloc((sx*l/2*.985, sy*p/2*.97, z), (.05, .05, .05), ME, .008, ton=nu(I, 'laiton', .75, .9)) for sx in (-1, 1) for sy in (-1, 1) for z in (.03, h-.03)]
    with I.dans(T((0, p/2, h)) @ R(-.42, 4, 'X')): I.nappe(lambda a, b: ((a-.5)*l, .02+.13*math.sin(b*math.pi), b*p), 6, 10, B, nu(I, c)); [I.nappe(lambda a, b, x=x: (x+(a-.5)*.05, .026+.13*math.sin(b*math.pi), b*p), 1, 10, CU, nu(I, 'cuir')) for x in (-l*.3, l*.3)]
    pose(I, tas_tissus, 0, -.02, h*.72, l*.86, p*.8, .24, ETOFFES, 9)
    for x, c_, L_ in ((-.25, MIEL_, .3), (.1, PRUNE, .38), (.33, ROSE, .26)): I.nappe(lambda a, b, x=x, L_=L_: (x+(a-.5)*(.16+.04*b), -p/2+.05-.075*min(1, b*4)-.012*math.sin(a*12)*b, h+.05*math.sin(min(1, b*3)*math.pi/2)*(b < .3)+.04-max(0, b-.2)*L_*1.2), 9, 14, TI, lambda a, b, c_=c_: C[IVOIRE] if b > .92 else nu(I, c_, .95, 1.04))
def estrade(I, l=1.35, p=1.05, h=.17):
    """la petite estrade où l'on essaie, ses planches, sa rampe de lumignons"""
    n = 6; [I.bloc((-l/2+(i+.5)*l/n, 0, h-.022), (l/n-.004, p, .044), B, .012, ton=nu(I, 'miel', .8, 1.05)) for i in range(n)]; [I.bloc((0, s*(p/2-.02), h/2-.02), (l-.02, .035, h-.045), B, .008, ton=nu(I, GARANCE, .9, 1.05)) for s in (-1, 1)]; [I.bloc((s*(l/2-.02), 0, h/2-.02), (.035, p-.06, h-.045), B, .008, ton=nu(I, GARANCE, .9, 1.05)) for s in (-1, 1)]
    for i in range(5): x = -l/2+.16+i*(l-.32)/4; I.nappe(lambda a, b: (x+math.sin((a-.5)*math.pi)*.045, -p/2+.075-math.cos((a-.5)*math.pi)*.035, h+.002+b*(.05+.02*math.cos((a-.5)*math.pi))), 8, 2, ME, C['laiton']); I.tour([(.012, 0), (.013, .03), (.006, .034)], 8, CI, (x, -p/2+.085, h+.002), ton=C['cire']); O.flamme(I, (x, -p/2+.085, h+.036), .024)
def coiffeuse(I, l=1.0, p=.45, h=.74):
    """la table à maquillage : trois glaces, des pots de fard, une houppette, une perruque"""
    c = mel(GUEDE, IVOIRE, .25); O.planche(I, -l/2, l/2, -p/2, p/2, h, .035, c, 2); [O.coupe(I, 'tourne', x, y, .001, h-.035, .03, c) for x in (-l/2+.06, l/2-.06) for y in (-p/2+.06, p/2-.06)]; I.bloc((0, -p/2+.045, h-.095), (l-.14, .025, .1), B, .008, ton=nu(I, c)); [I.boule((x, -p/2+.026, h-.095), .014, ME, 1, ton=C['laiton']) for x in (-.2, .2)]
    for x, a, w, hh in ((0, 0, .38, .56), (-.3, .5, .24, .46), (.3, -.5, .24, .46)):
        with I.dans(T((x, p/2-.05-.0*abs(a)-(.045 if a else 0), h+.005)) @ R(a, 4, 'Z')): I.bloc((0, 0, hh/2), (w, .025, hh), B, .01, ton=nu(I, c)); I.bloc((0, -.0135, hh/2), (w-.05, .003, hh-.05), 'Miroir', .001, ton=(.92, .95, .97))
    for i, (x, y, k) in enumerate(((-.36, -.06, GARANCE), (-.27, -.1, ROSE), (-.19, -.05, MIEL_), (.2, -.1, GUEDE), (.28, -.05, IVOIRE))): I.tour([(.026, 0), (.03, .006), (.029, .026), (.025, .027), (.022, .02), (.003, .021)], 13, EM, (x, y, h+.001), ton=nu(I, IVOIRE)); I.tour([(.023, 0), (.003, .004)], 12, MA, (x, y, h+.021), ton=nu(I, k))
    I.boule((-.06, -.1, h+.03), (.04, .04, .028), TI, 2, .15, ton=C[ROSE]); [I.rond((.06+.018*i, -.13, h+.006), (.075+.018*i, -.02, h+.006), .004, .003, 5, B, ton=nu(I, ('miel', 'rouge', 'noir')[i])) for i in range(3)]
    with I.dans(T((.4, -.03, h+.001))): I.tour([(.05, .001), (.052, .01), (.015, .02), (.013, .06), (.06, .1), (.07, .16), (.055, .22), (.01, .245)], 14, B, ton=nu(I, 'clair')); [I.tube([(math.cos(a)*.045, math.sin(a)*.045+.01, .235), (math.cos(a)*.09, math.sin(a)*.085+.01, .2), (math.cos(a)*.1, math.sin(a)*.095+.01, .12), (math.cos(a)*.085, math.sin(a)*.08+.01, .05)], [.022, .026, .024, .012], TI, nu(I, '#d9b45a', .85, 1.1), 8, 2) for a in [.2+i*.42 for i in range(7)]]
def lampion_etoile(I, r=.17, c=MIEL_):
    """un lampion en étoile, en papier huilé ; pendu par le haut"""
    I.tube([(0, 0, 0), (0, 0, -.18)], .004, TI, C['lin_'], 5); n = 5; O_ = [(math.cos(math.pi/2+i/10*tau)*(r if i % 2 == 0 else r*.45), math.sin(math.pi/2+i/10*tau)*(r if i % 2 == 0 else r*.45)) for i in range(10)]; z = -.18-r; I.ajoute([(x, 0, z+q) for x, q in O_]+[(0, -r*.34, z), (0, r*.34, z)], [[i, (i+1) % 10, 10] for i in range(10)]+[[(i+1) % 10, i, 11] for i in range(10)], FE, [tuple(v*k for v in (.95, .55, .2)) for i in range(20) for k in [.55+.25*(i % 2)]]); I.tube([(x, 0, z+q) for x, q in O_], .006, B, nu(I, 'miel'), 5, 0, True)
def tricot(I):
    """l'écharpe en cours sur ses aiguilles, la pelote qui a roulé"""
    I.nappe(lambda a, b: ((a-.5)*.2, .02-.34*b, .006+.008*abs(ns(a*5, b*7))), 14, 20, TI, lambda a, b: C[(GARANCE, IVOIRE, GUEDE)[int(b*10) % 3]] if (int(a*14)+int(b*20)) % 5 else mel(GARANCE, IVOIRE, .5)); [I.rond((s*.17-.02, .03+.012*s, .012), (-s*.02, .02, .02), .0045, .0045, 6, B, ton=nu(I, 'miel')) or I.boule((s*.17-.02, .03+.012*s, .012), .009, B, 1, ton=nu(I, 'rouge')) for s in (-1, 1)]; I.tube([(.1, .02, .008), (.17, -.05, .006), (.14, -.13, .006), (.2, -.17, .03)], .003, TI, C[GARANCE], 5, 3); I.boule((.22, -.19, .042), .042, TI, 2, .05, ton=nu(I, GARANCE)); [I.tube([(.22+math.cos(t)*.043*math.cos(a), -.19+math.sin(t)*.043, .042+math.cos(t)*.043*math.sin(a)) for t in [k/12*tau for k in range(12)]], .003, TI, nu(I, GARANCE, 1.05, 1.2), 4, 0, True) for a in (.3, .8, 1.4, 2.2)]

def casier_laines(I, l=.88, h=2.15, p=.32, nx=3, nz=7):
    """le casier aux laines : une case par couleur, les pelotes serrées comme des fruits"""
    c = 'miel'; k = lambda: nu(I, c, .78, 1.05); [I.bloc((-l/2+l*i/nx, -p/2, h/2), (.03, p, h), B, .01, ton=k()) for i in range(nx+1)]; [I.bloc((0, -p/2, .02+(h-.04)*j/nz), (l, p, .03), B, .01, ton=k()) for j in range(nz+1)]; I.bloc((0, -.008, h/2), (l-.02, .016, h-.02), B, .003, ton=nu(I, 'sombre', .6, .75))
    w, e = l/nx-.03, (h-.04)/nz-.03
    for i in range(nx):
        for j in range(nz):
            cc = ETOFFES[(i*5+j*7+3) % 12]; x, z = -l/2+l*(i+.5)/nx, .035+(h-.04)*j/nz; r = min(w/4.1, e/3.9)
            for q in range(6): xx = x+(-1+(q % 3))*r*1.95 if q < 3 else x+(-.5+(q-3))*r*1.95; zz = z+r if q < 3 else z+r*2.72; pose(I, pelote, xx if q < 5 else x+r*.4, -p*.62+u(I, .012) if q < 5 else -p*.3, zz if q < 5 else z+r, r*1.0, cc) if q < 5 or I.r.random() < .4 else None
def pelote(I, r=.05, c=GARANCE):
    q = nu(I, c, .88, 1.08); I.boule((0, 0, 0), r, TI, 2, .03, ton=q); a, b = u(I, 3), u(I, 1); M = R(a, 4, 'Z') @ R(b, 4, 'X')
    for k in range(5): d = (k-2)*r*.32; rr = math.sqrt(max(0, r*r*1.03-d*d)); I.tube([M @ Vector((math.cos(i/9*tau)*rr, math.sin(i/9*tau)*rr, d)) for i in range(9)], r*.06, TI, nu(I, q, 1.0, 1.25), 4, 0, True)
def casier_plis(I, l=.58, h=1.35, p=.42, n=3):
    c = 'chene'; [I.bloc((s*(l/2-.015), -p/2, h/2), (.03, p, h), B, .01, ton=nu(I, c)) for s in (-1, 1)]; Z = [.03+(h-.06)*j/n for j in range(n+1)]; [I.bloc((0, -p/2, z), (l, p, .03), B, .01, ton=nu(I, c)) for z in Z]; I.bloc((0, -.008, h/2), (l-.02, .016, h-.02), B, .003, ton=nu(I, 'sombre', .6, .75))
    for j, z in enumerate(Z[:-1]): e = Z[j+1]-z-.05; pose(I, pile_plis, 0, -p/2+.01, z+.017, l-.1, p-.08, max(2, int(e/.062)), None, .052)
def abecedaire(I, l=.72, h=.98):
    """le grand marquoir brodé par sa grand-mère : le chat, les sapins, la lanterne, la cloche, un vers de travers"""
    [I.bloc((0, -.022, s*h/2), (l+.09, .036, .055), B, .014, ton=nu(I, 'rouge')) for s in (-1, 1)]; [I.bloc((s*l/2, -.022, 0), (.055, .036, h), B, .014, ton=nu(I, 'rouge')) for s in (-1, 1)]; k = .017; D_ = [([(-l/2, -h/2), (l/2, -h/2), (l/2, h/2), (-l/2, h/2)], IVOIRE)]
    for z, L_ in ((.36, (('etoile', MIEL_), ('coeur', GARANCE), ('etoile', MIEL_), ('coeur', GARANCE), ('etoile', MIEL_))), (.19, (('oiseau', GUEDE), ('sapin', ORTIE), ('lanterne', NUIT), ('sapin', ORTIE), ('oiseau', GUEDE))), (-.2, (('fleur', ROSE), ('cloche', MIEL_), ('fleur', GARANCE), ('cloche', MIEL_), ('fleur', ROSE)))): D_ += sum((D.tr(croix(n, k, c, IVOIRE if n == 'lanterne' else MIEL_), (i-2)*.128, z, 0, 1, -1 if i > 2 else 1) for i, (n, c) in enumerate(L_)), [])
    D_ += D.tr(croix('chat', .034, '#6b6460', MIEL_), 0, -.005)+sum((D.tr(croix('coeur', .009, GARANCE), x, .0) for x in (-.24, .24)), [])
    for j, z in enumerate((-.33, -.385)): x = -.26; D_ += [([(x+.032*i, z-.008), (x+.032*i+(.022 if (i*7+j) % 5 else .006), z-.008), (x+.032*i+(.022 if (i*7+j) % 5 else .006), z+.008), (x+.032*i, z+.008)], NUIT) for i in range(17) if (i*3+j*2) % 7]
    D_ += [D.tr(p, 0, 0) for p in ()]; V_.pose_dessin(I, D_+sum((D.tr(pointille(I, l-.08, 0, .008, GARANCE, .035), -(l-.08)/2, z) for z in (-.45, .45)), []), -.012, None, .0004)
def bouts_de_fil(I, n=16, r=.5):
    for i in range(n): a = u(I, 3.1); q = r*math.sqrt(I.r.random()); x, y = math.cos(a)*q, math.sin(a)*q; I.tube([(x, y, .004), (x+u(I, .05), y+u(I, .05), .005), (x+u(I, .09), y+u(I, .09), .004)], .0018, TI, nu(I, ETOFFES[i % 12]), 4, 3)
def tablette_etoffes(I, l, p=.28, sorte='plis', c='chene'):
    """une tablette de mur bien pleine : des plis, des rouleaux, des bobines, des bocaux de boutons"""
    I.bloc((0, -p/2, -.02), (l, p, .038), B, .012, ton=nu(I, c)); n = max(2, round(l/.7)); [(I.bloc((-l/2+.1+(l-.2)*i/(n-1), -.02, -.13), (.045, .04, .19), B, .012, ton=nu(I, c)), I.poutre((-l/2+.1+(l-.2)*i/(n-1), -.03, -.19), (-l/2+.1+(l-.2)*i/(n-1), -p*.8, -.045), .042, .042, B, .01, ton=nu(I, c))) for i in range(n)]
    x = -l/2+.03
    while x < l/2-.1 and sorte != 'rien':
        if sorte == 'bobines': pose(I, rang_bobines, 0, -p*.62, .001, l-.05); pose(I, rang_bobines, 0, -p*.28, .001, l-.05, ETOFFES[::-1], .1); break
        if sorte == 'plis': w = min(I.r.uniform(.26, .34), l/2-x-.01); pose(I, pile_plis, x+w/2, -p/2+.01, .001, w-.02, p-.05, I.r.randint(3, 5), None, .05); x += w
        if sorte == 'rouleaux': [pose(I, coupon, x+.06, -p/2, .001+.1*k, p*.92, .05, ETOFFES[int(abs(x)*37+k*5) % 12], rz=math.pi/2) for k in range(2 if int(x*50) % 3 else 1)]; x += .125
        if sorte == 'boutons': q = I.r.uniform(.045, .06); pose(I, bocal_boutons, x+q, -p*.5, .001, q, I.r.uniform(.13, .2)); x += 2*q+.025

def boites_chapeaux(I, n=4):
    """une pile de boîtes à chapeaux rayées, de travers"""
    z = .001
    for i in range(n): r = .2-.025*i+u(I, .012); h = .15+u(I, .02); c1, c2 = ((GARANCE, IVOIRE), (GUEDE, IVOIRE), (MIEL_, PRUNE), (ORTIE, IVOIRE), (ROSE, NUIT))[(i+int(r*50)) % 5]; x, y = u(I, .02), u(I, .02); m = 24; I.nappe(lambda a, b: (x+math.sin(a*tau)*r, y-math.cos(a*tau)*r, z+b*h), m, 2, PA, lambda a, b: C[c1] if int(a*m) % 4 < 2 else C[c2]); I.tour([(r*1.05, 0), (r*1.06, .04), (r*1.0, .05), (.004, .052)], m, PA, (x, y, z+h-.03), ton=nu(I, c1)); z += h+.023; 
    I.tube([(x-r*.9, y, z), (x-r*.3, y, z+.05), (x+r*.3, y, z+.05), (x+r*.9, y, z)], .006, TI, C[c2], 6, 3)
def grosse_caisse(I, r=.33, e=.34):
    """la grosse caisse du défilé, posée sur son berceau, un maillet dessus"""
    [I.poutre((s*.22, y, .001), (s*.16, y, .13), .05, .045, B, .012, ton=nu(I, 'rouge')) for s in (-1, 1) for y in (-.13, .13)]; [I.bloc((0, y, .09), (.42, .045, .05), B, .012, ton=nu(I, 'rouge')) for y in (-.13, .13)]; z = r+.12; n = 40; P_ = lambda a, q: (math.sin(a)*q, math.cos(a)*q+z)
    I.nappe(lambda a, b: (P_(a*tau, r)[0], (b-.5)*e, P_(a*tau, r)[1]), n, 3, B, lambda a, b: C[GARANCE] if int(a*n/4) % 2 else C[NUIT]); [I.nappe(lambda a, b, s=s: (P_(a*tau, r*b*.985)[0], s*(e/2-.002)-s*.006*(1-b), P_(a*tau, r*b*.985)[1]), n, 3, CU, nu(I, IVOIRE)) for s in (-1, 1)]; [I.tube([(P_(i/n*tau, r+.012)[0], s*(e/2-.01), P_(i/n*tau, r+.012)[1]) for i in range(n)], 1, B, nu(I, 'miel'), sect=[(-.016, -.024), (.016, -.024), (.016, .024), (-.016, .024)], ferme=True, plat=(0, 1, 0)) for s in (-1, 1)]
    for i in range(12): a = (i+.5)/12*tau; b = (i+1)/12*tau; [I.tube([(P_(a, r+.02)[0], -e/2+.02, P_(a, r+.02)[1]), (P_(q, r+.02)[0], e/2-.02, P_(q, r+.02)[1])], .005, TI, C['lin_'], 5) for q in (b, i/12*tau)]
    V_.pose_dessin(I, D.tr(D.soleil(.17, MIEL_, '#d9a94a', 12), 0, z), -e/2-.003, None, .0006); I.rond((-.16, .05, z+r+.035), (.12, -.03, z+r+.03), .01, .012, 8, B, ton=nu(I, 'clair')); I.boule((.15, -.035, z+r+.045), .042, TI, 2, .05, ton=C[IVOIRE])
def cheval_baton(I, L=1.15):
    """le cheval de bois du défilé, une tête de chiffon sur un bâton ; appuyé, le bas à l'origine"""
    I.rond((0, -.22, .01), (0, -.06, L), .015, .016, 9, B, ton=nu(I, 'miel')); c = nu(I, '#d8c6a6'); I.tube([(0, -.07, L-.12), (0, -.05, L+.03), (0, -.075, L+.16), (0, -.12, L+.2)], [.055, .068, .072, .07], TI, c, 14, 3); I.tube([(0, -.09, L+.2), (0, -.2, L+.14), (0, -.29, L+.08)], [.074, .058, .048], TI, c, 14, 3); I.boule((0, -.3, L+.075), (.05, .035, .045), TI, 2, ton=nu(I, ROSE)); [I.boule((s*.058, -.14, L+.215), (.012, .014, .016), EM, 1, ton=C['noir']) for s in (-1, 1)]; [I.rond((s*.04, -.075, L+.25), (s*.06, -.06, L+.34), .026, .003, 8, TI, ton=c) for s in (-1, 1)]
    [I.tube([(u(I, .012), -.02-.02*(i > 6), L+.3-.05*i), (u(I, .05), .05, L+.27-.05*i), (u(I, .06), .07, L+.17-.05*i)], [.014, .013, .004], TI, nu(I, (GARANCE, MIEL_)[i % 2]), 6, 2) for i in range(9)]; [I.tube([(math.cos(q/14*tau)*r_, y+dy*math.sin(q/14*tau), z+math.sin(q/14*tau)*r_) for q in range(14)], .007, CU, nu(I, 'cuirf'), 6, 0, True) for y, z, r_, dy in ((-.23, L+.125, .06, -.02),)]; [I.boule((s*.062, -.225, L+.13), .013, ME, 1, ton=C['laiton']) for s in (-1, 1)]
def echasses(I, h=1.9):
    for s in (-1, 1): x = s*.11; I.poutre((x, -.3, .001), (x+s*.02, -.04, h), .05, .04, B, .012, ton=nu(I, (GARANCE, GUEDE)[s > 0], .9, 1.1)); y = -.3+.26*.3; I.bloc((x+s*.05, y-.06, h*.3), (.09, .14, .045), B, .012, ton=nu(I, 'miel')); [I.tour([(.03, 0), (.036, .01), (.03, .02)], 10, TI, (x+s*.02*q, -.3+.26*q, h*q), ton=C[MIEL_], anneau=True) for q in (.55, .7, .85)]
def ailes(I, k=1.0, c=GUEDE, c2=MIEL_):
    """des ailes de papillon en toile sur des baguettes, pendues au mur par leurs bretelles"""
    for s in (-1, 1):
        for P_, c_ in (([(.02, .02), (.12, .26), (.34, .36), (.5, .26), (.48, .06), (.28, -.02), (.04, -.02)], c), ([(.02, -.03), (.22, -.05), (.38, -.12), (.36, -.32), (.2, -.36), (.07, -.2)], c2)):
            q = D.lisse([(x*k, z*k) for x, z in P_]+[(P_[0][0]*k, P_[0][1]*k)], 4) if hasattr(D, 'lisse') else P_; q = [(float(v[0]), float(v[1])) for v in q]; L_ = [([(s*x, z) for x, z in q], c_)]; cx, cz = sum(x for x, z in q)/len(q), sum(z for x, z in q)/len(q); L_ += [([(s*(cx+(x-cx)*.72), cz+(z-cz)*.72) for x, z in q], mel(c_, IVOIRE, .45))]+D.rond(s*cx, cz, .045*k, GARANCE if c_ == c else NUIT, 14)+D.rond(s*cx, cz, .022*k, IVOIRE, 10); V_.pose_dessin(I, L_, -.05, None, .0012); I.tube([(s*x, -.05, z) for x, z in q[:-1]], .008, B, nu(I, 'miel'), 6, 0, True)
    I.tube([(0, -.05, -.22*k), (0, -.055, .12*k)], [.022, .03], TI, nu(I, 'brun'), 10, 2); I.tube([(-.05, -.045, .05), (0, -.03, .3*k), (.05, -.045, .05)], .006, TI, C[GARANCE], 6, 2)
def ombrelle(I, r=.42, c=ROSE, c2=IVOIRE):
    """une ombrelle de papier, ouverte, posée sur le côté"""
    with I.dans(T((0, 0, r*.92)) @ R(1.95, 4, 'X')):
        n = 12; I.nappe(lambda a, b: (math.cos(a*tau)*r*b, math.sin(a*tau)*r*b, -.2*b**1.7*(1+.0*a)-.018*b*abs(math.sin(a*n*math.pi))), n*4, 6, PA, lambda a, b: C[GARANCE] if b > .92 else C[c] if int(a*n) % 2 else C[c2]); [I.tube([(0, 0, -.004), (math.cos(i/n*tau)*r*.5, math.sin(i/n*tau)*r*.5, -.07), (math.cos(i/n*tau)*r, math.sin(i/n*tau)*r, -.205)], .0045, B, nu(I, 'miel'), 5, 1) for i in range(n)]; I.rond((0, 0, .06), (0, 0, -.62), .009, .011, 8, B, ton=nu(I, 'rouge')); I.boule((0, 0, .07), .018, B, 1, ton=nu(I, 'miel'))
def lune_geante(I, h=1.35):
    """la lune du défilé, en papier collé, à moitié peinte ; sur son pied, le pot de peinture à côté"""
    I.bloc((0, 0, .03), (.5, .4, .05), B, .014, ton=nu(I, 'chene')); I.rond((0, 0, .05), (0, 0, .5), .022, .022, 9, B, ton=nu(I, 'chene')); zc = .5+.4; n = 26; R1 = .42
    def g(a, b): t = -2.15+4.3*a; w = (.02+.15*math.sin(a*math.pi)); q = b*tau; cx, cz = math.cos(t)*(R1-w), math.sin(t)*(R1-w); return (-(cx+math.cos(q)*w*math.cos(t))+.12, math.sin(q)*w*.62, zc+cz+math.cos(q)*w*math.sin(t))
    I.nappe(g, n, 14, PA, lambda a, b: nu(I, '#d9c98f' if a > .45+.06*math.sin(b*19) else '#cfc6b4', .96, 1.04)); [I.boule((x, y, z), s_, MA if k else PA, 2, ton=C[c]) for x, y, z, s_, c, k in ((-.215, -.075, zc+.09, (.022, .012, .012), 'brun', 1), (-.1, -.05, zc-.0, (.05, .04, .04), '#d9c98f', 0))]; I.tube([(-.2, -.085, zc-.13), (-.15, -.08, zc-.155), (-.1, -.06, zc-.14)], .008, MA, C[GARANCE], 6, 2)
    pose(I, O.pot, .3, -.12, .001, .06, .1, 'gres', None, False); I.tour([(.052, 0), (.003, .003)], 12, LI, (.3, -.12, .085), ton=C['#d9c98f']); I.rond((.3, -.12, .06), (.34, -.16, .24), .006, .005, 6, B, ton=nu(I, 'miel'))
def dessus_rideau(I, l=1.34, h=.94, p=.9, ouvert=.42):
    """la grande planche sous la fenêtre de l'escalier : dessus, ses affaires ; dessous, un rideau à moitié tiré"""
    O.planche(I, -l/2, l/2, -p/2, p/2, h, .045, 'rouge', 3, .014); [I.poutre((s*(l/2-.05), y, .001), (s*(l/2-.05), y, h-.045), .07, .065, B, .016, ton=nu(I, 'rouge')) for s in (-1, 1) for y in (-p/2+.05, p/2-.06)]
    with I.dans(T((0, -p/2+.035, h-.08))): rideau_tringle(I, l-.22, h-.12, PRUNE, MIEL_, ouvert)
