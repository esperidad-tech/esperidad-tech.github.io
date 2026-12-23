"""Les pièces composées à la main, d'après les images de référence de Romain (23 décembre 2026).
Règles : le sol est libre ; tout est rangé, du sol au plafond, par familles ; un objet vedette et deux ou trois traces de vie par pièce ; jamais deux meubles identiques ; rien n'est droit."""
import math, random
from mathutils import Matrix, Vector
from shapely.geometry import Point
from shapely.ops import unary_union
import objets as O
from peinture import lin
from objets import C, nu, mel, u, B, P, EN, CU, TI, OS, ME, PA, MA, EM, CI, VE, FE, LI
from remplir import Piece, rect, murs_rect, pieces_de
T, R, tau = Matrix.Translation, Matrix.Rotation, math.tau
CONFLITS = []
class Salle:
    def __init__(s, I, b, p): s.I, s.b, s.P = I, b, p; s.w, s.d, s.H = b['wi'], b['di'], b['H']; s.lum = []; s.pris = []
    def __call__(s, f, x, y, z=0, a=0, *arg, nom=None, **k):
        I = s.I; av = I.T
        with I.dans(T((x, y, s.P.z+z)) @ R(math.radians(a), 4, 'Z')), I.obj(nom or f.__name__): r = f(I, *arg, **k)
        s.P.compte += 1; return r
    def sol(s, f, x, y, a, l, p, h, *arg, ok=('escalier',), dy=0, **k):
        """un meuble posé par terre : on réserve sa place (l x p, centrée, décalée de dy) et on signale ce qui se gêne"""
        q = s.P.emprise(T((x, y, 0)) @ R(math.radians(a), 4, 'Z'), -l/2, l/2, -p/2+dy, p/2+dy); n = k.pop('nom', f.__name__)
        for o in s.P.b:
            if o[3] in ok: continue
            if o[1] < h and o[2] > .02 and o[0].buffer(-.012).intersects(q.buffer(-.012)): CONFLITS.append((s.P.nom, n, [round(x, 2), round(y, 2)], 'contre', o[3]))
        if any(z.buffer(-.05).intersects(q) for z in s.P.zones) and h > .1: CONFLITS.append((s.P.nom, n, [round(x, 2), round(y, 2)], 'dans un passage'))
        if not s.P.c.buffer(.03).contains(q): CONFLITS.append((s.P.nom, n, [round(x, 2), round(y, 2)], 'dans un mur'))
        s.P.bloque(q, 0, h, n); return s(f, x, y, 0, a, *arg, nom=n, **k)
    def fini(s):
        if not s.P.passe(Point(99, 99).buffer(.1), 0, 1): CONFLITS.append((s.P.nom, 'le héros ne passe pas partout'))
# ------------------------------------------------------------------ la coque : sol, murs, plafond
def tomettes(I, w, d, r=.135, c='#a05c3e'):
    """des tomettes à six côtés, posées à la main"""
    I.bloc((0, 0, -.045), (w, d, .05), P, .001, ton=mel('platre', 'brun', .6)); dx, dy = r*math.sqrt(3), r*1.5; j = 0; y = -d/2
    while y < d/2+r:
        x = -w/2+(dx/2 if j % 2 else 0)
        while x < w/2+dx/2:
            cx, cy = x+I.us(.004), y+I.us(.004); z = I.us(.0022); k = nu(I, c, .72, 1.12); k = mel(k, 'brun', .5*I.r.random()); a0 = math.pi/6+I.us(.02); q = [(math.cos(a0+i/6*tau), math.sin(a0+i/6*tau)) for i in range(6)]; X = lambda v: max(-w/2, min(w/2, v)); Y = lambda v: max(-d/2, min(d/2, v))
            if abs(cx) < w/2+r*.5 and abs(cy) < d/2+r*.5: I.ajoute([(X(cx+a*r*.955), Y(cy+b_*r*.955), -.02) for a, b_ in q]+[(X(cx+a*r*.945), Y(cy+b_*r*.945), z-.007) for a, b_ in q]+[(X(cx+a*r*.87), Y(cy+b_*r*.87), z) for a, b_ in q], [[i, (i+1) % 6, 6+(i+1) % 6, 6+i] for i in range(6)]+[[6+i, 6+(i+1) % 6, 12+(i+1) % 6, 12+i] for i in range(6)]+[[12+i for i in range(6)]], P, k, True)
            x += dx
        y += dy; j += 1
def dalles(I, w, d, c='ardoise', gros=.6):
    """de grandes dalles de pierre, toutes différentes"""
    I.bloc((0, 0, -.05), (w, d, .05), P, .001, ton=nu(I, c, .5, .55)); y = -d/2; from mathutils import noise as ns
    while y < d/2-.01:
        h = min(I.r.uniform(.6, 1.05)*gros, d/2-y); h = d/2-y if d/2-y-h < .25 else h; x = -w/2
        while x < w/2-.01:
            l = min(I.r.uniform(.6, 1.5)*gros, w/2-x); l = w/2-x if w/2-x-l < .3 else l; e = .011; N = []; X0, X1, Y0, Y1 = x+e, x+l-e, y+e, y+h-e; m = 4; ph = I.r.random()*50
            for (ax, ay), (bx, by) in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))):
                for i in range(m): t = (0.028/max(.2, math.dist((ax, ay), (bx, by))) if i == 0 else 1-.028/max(.2, math.dist((ax, ay), (bx, by))) if i == m-1 else (i+u(I, .2))/(m-1)); N.append((ax+(bx-ax)*t+.011*ns.noise(Vector((ax+bx*t, ay+by*t, ph)))*1.4, ay+(by-ay)*t+.011*ns.noise(Vector((ax+bx*t, ay+by*t, ph+9)))*1.4))
            n = len(N); cx, cy = (X0+X1)/2, (Y0+Y1)/2; z = I.us(.003); f = lambda k, zz: [(cx+(a-cx)*k, cy+(b_-cy)*k, zz) for a, b_ in N]; kk = nu(I, c, .74, 1.12)
            I.ajoute(f(1, -.025)+f(.995, z-.009)+f(.955, z), [[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)]+[[n+i, n+(i+1) % n, 2*n+(i+1) % n, 2*n+i] for i in range(n)]+[[2*n+i for i in range(n)]], P, kk, True); x += l
        y += h
def plancher(I, w, d, c='chene', z=0, x0=None, trous=()):
    """des planches larges et étroites, clouées, le long de x"""
    I.bloc((0, 0, z-.06), (w, d, .03), B, .001, ton=nu(I, 'noir', .5, .6)) if z == 0 else None; y = -d/2
    while y < d/2-.01:
        h = min(I.r.uniform(.13, .27), d/2-y); h = d/2-y if d/2-y-h < .08 else h; x = -w/2-I.r.uniform(0, 1.5)
        while x < w/2-.02:
            l = I.r.uniform(1.4, 3.2); a, b_ = max(-w/2, x), min(w/2, x+l); x += l
            if b_-a < .05: continue
            I.bloc(((a+b_)/2, y+h/2, z-.022), (b_-a, h+.004, .044), B, .007, ton=nu(I, c, .74, 1.08), main=.45); [O.clou(I, q, y+h*k, z+.0005, .006, (0, 0, 1), 'noir') for q in (a+.05, b_-.05) for k in (.25, .75) if b_-a > .3]
        y += h
def enduit(I, p, q, z0, z1, k, H, nom):
    """un pan d'enduit posé à la main : il ondule, le pigment naturel est passé à la brosse, sali en bas et noirci sous le plafond ; k = une couleur, ou une fonction de x"""
    from mathutils import noise as ns; o = Vector(({'a':0, 'v':20, 'g':40, 'd':60}.get(nom, 80+7*int(nom) if nom.isdigit() else 70)+I.r2.random()*0, 3.7, H)); nx, nz = max(1, round((q-p)/.13)), max(1, round((z1-z0)/.13)); vs, fs, tn = [], [], []; f = lambda x, z, e=1.: ns.noise(o+Vector((x*e, 0, z*e)))
    for j in range(nz+1):
        for i in range(nx+1): x, z = p+(q-p)*i/nx, z0+(z1-z0)*j/nz; vs.append((x, -.024-.011*f(x, z, .9)-.006*f(x, z, 3.1), z))
    for j in range(nz):
        for i in range(nx):
            x, z = p+(q-p)*(i+.5)/nx, z0+(z1-z0)*(j+.5)/nz; c = k(x) if callable(k) else k; c = C[c] if isinstance(c, str) else c; g = 1+.17*f(x+7, z, .8)+.1*f(x+3, z, 2.6)+.05*f(x, z+5, 7); c = mel(tuple(min(1, max(0, v*g)) for v in c), '#4a352a', max(0, .3-z)*.55+max(0, z-H+.45)*.4); fs.append([j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i]); tn.append(c)
    I.ajoute(vs, fs, EN, tn, True)
def boiserie(S, h=.95, c='brun', w=(.15, .3), noms='avgd'):
    """un lambris bas : des planches fendues à la hache, debout, coiffées d'une lisse épaisse"""
    I = S.I; r = I.r
    for m in S.P.murs:
        if m['nom'] not in noms: continue
        L = m['L']; T_ = sorted(m['trous']); a = -L/2
        with I.dans(m['M'] @ T((0, 0, S.P.z))), I.obj('#boiserie'):
            for p, q in [(t[0]-.1, t[1]+.1) for t in T_ if t[2] < .3]+[(L/2, L/2)]:
                x = a
                while x < p-.02: l = min(r.uniform(*w), p-x); l = p-x if p-x-l < .08 else l; I.bloc((x+l/2, -.044+u(I, .003), h/2), (l+.002, .034, h+u(I, .012)), B, .009, ton=nu(I, c, .74, 1.12), main=.8); x += l
                if p-a > .2: O.poutre_tordue(I, (a, -.062, h+.012), (p, -.062, h+u(I, .012)), .085, .075, c, .35, 6, False); O.poutre_tordue(I, (a, -.06, .09), (p, -.06, .09), .06, .17, c, .3, 6, False)
                a = max(a, q)
def pan_de_bois(S, nom, X, z0=.95, croix=True, c='brun'):
    """des poteaux et des écharpes tordues qui découpent le mur en pans de couleur"""
    I = S.I; m = next(q for q in S.P.murs if q['nom'] == nom); H = S.H; T_ = m['trous']
    with I.dans(m['M'] @ T((0, 0, S.P.z))), I.obj('#pan de bois'):
        for i, x in enumerate(X): O.poutre_tordue(I, (x, -.05, .0), (x+u(I, .05), -.05, H-.02), .17, .1, c, .9)
        if croix:
            for i, (a, b) in enumerate(zip(X, X[1:])):
                if b-a > .55 and not any(t[0]-.32 < b and t[1]+.32 > a for t in T_): s = 1 if i % 2 else -1; O.poutre_tordue(I, ((a if s > 0 else b), -.045, z0+.05), ((b if s > 0 else a), -.045, H-.25), .13, .07, c, .9, 7, False)
def murs(S, c='platre', pierres=2, jambages=True, sauf=(), couleurs={}, bas=None, hb=.95):
    """l'enduit, avec quelques pierres qui réapparaissent, et des pierres autour des fenêtres"""
    if S.I.terre: import rustique; return rustique.murs(S, jambages)
    I, H = S.I, S.H
    for m in S.P.murs:
        c_ = couleurs.get(m['nom'], c); L = m['L']; T_ = sorted(m['trous']); xs = sorted({-L/2, L/2} | {max(-L/2, t[0]) for t in T_} | {min(L/2, t[1]) for t in T_})
        with I.dans(m['M'] @ T((0, 0, S.P.z))), I.obj('#enduit'):
            for p, q in zip(xs, xs[1:]):
                if q-p < .01: continue
                z = 0
                for a, b_ in sorted((t[2], t[3]) for t in T_ if t[0] < (p+q)/2 < t[1])+[(H, H)]:
                    for z0, z1, k in ((z, min(a, hb), bas), (max(z, hb), a, c_)) if bas else ((z, a, c_),):
                        if z1-z0 > .01: enduit(I, p, q, z0, z1, k, H, m['nom'])
                    z = max(z, b_)
        if m['nom'] in sauf: continue
        with I.dans(m['M'] @ T((0, 0, S.P.z))), I.obj('#pierres du mur'):
            if jambages:
                for t in T_:
                    if t[2] < .4: continue
                    for s_ in (-1, 1):
                        z = t[2]-.02
                        while z < t[3]+.1: h = I.r.uniform(.16, .27); w = I.r.uniform(.14, .27); e = t[0] if s_ < 0 else t[1]; I.bloc((e+s_*(w/2+.07), -.03, z+h/2), (w, .075, h-.012), P, .02, ton=nu(I, 'pierre', .78, 1.1)); z += h
                    n = 5; [I.bloc(((t[0]+t[1])/2+(i-(n-1)/2)*(t[1]-t[0]+.3)/n, -.03, t[3]+.2+.03*math.cos((i-2)*.8)), ((t[1]-t[0]+.3)/n-.01, .08, .2), P, .02, (0, (i-2)*.07, 0), ton=nu(I, 'pierre', .78, 1.1)) for i in range(n)]
                    I.bloc(((t[0]+t[1])/2, -.1, t[2]-.09), (t[1]-t[0]+.4, .2, .07), B, .018, ton=nu(I, 'brun'))
            for _ in range(pierres):
                x, z = I.r.uniform(-L/2+.5, L/2-.5), I.r.uniform(.4, H-.6)
                if any(t[0]-.7 < x < t[1]+.7 for t in T_): continue
                for k in range(I.r.randint(4, 8)): I.bloc((x+I.us(.3), -.021, z+(k//3)*.17+I.us(.02)), (I.r.uniform(.15, .3), .022, .14), P, .009, (0, I.us(.06), 0), ton=nu(I, 'pierre', .8, 1.1))
def plinthes(S, c='brun', h=.15, quoi='bois'):
    """la liaison entre le sol et le mur : des planches moulurées, ou de grosses pierres ; chaque morceau est taillé à la main"""
    I = S.I; r = I.r
    for m in S.P.murs:
        L = m['L']; P_ = sorted((t[0]-.09, t[1]+.09) for t in m['trous'] if t[2] < .2); a = -L/2; V = []
        for p, q in P_+[(L/2, L/2)]: V += [(a, p)] if p-a > .08 else []; a = max(a, q)
        with I.dans(m['M'] @ T((0, 0, S.P.z))), I.obj('#plinthe'):
            for x0, x1 in V:
                x = x0
                while x < x1-.01:
                    l = min(r.uniform(.9, 2.3) if quoi == 'bois' else r.uniform(.22, .5), x1-x); l = x1-x if x1-x-l < (.35 if quoi == 'bois' else .12) else l; hh = h*r.uniform(.94, 1.05) if quoi == 'bois' else h*r.uniform(.75, 1.25)
                    if quoi == 'bois': k = nu(I, c, .82, 1.08); I.bloc((x+l/2, -.041, hh/2-.004), (l-.002, .036, hh), B, .01, ton=k, main=.6); I.bloc((x+l/2, -.05, hh-.004), (l-.002, .05, .026), B, .011, ton=k, main=.6); [O.clou(I, q, -.06, hh*.45, .006, (0, -1, 0), 'noir') for q in (x+.06, x+l-.06)] if l > .3 else None
                    else: I.bloc((x+l/2, -.055, hh/2-.01), (l-.012, .085, hh), P, .028, ton=nu(I, c, .76, 1.1))
                    x += l
def poteaux(S, L):
    """des poteaux de bois tordus dans les murs : [(mur, position le long du mur)]"""
    for nom, x in L:
        m = next(q for q in S.P.murs if q['nom'] == nom)
        with S.I.dans(m['M'] @ T((0, 0, S.P.z))), S.I.obj('#poteau'): O.poutre_tordue(S.I, (x, -.055, .0), (x+u(S.I, .03), -.055, S.H-.02), .17, .1, 'brun', .7)
def plafond(S, maitresses=(), pas=.95, c='brun', escalier=True, solives=None, lambris=None):
    """les solives d'un mur à l'autre, et les grosses poutres maîtresses en dessous ; toutes tordues"""
    I, b = S.I, S.b; w, d, H = S.w, S.d, S.H; ex = b['ex']; ty = d/2-.52; n = max(3, round(w/pas)); h0, h1 = sorted((ex*(w/2-b['pal']), ex*(w/2-b['pal']-2.8))) if ex else (9, 9)
    with I.obj('#solives'):
        for i in range(n+1): x = -w/2+.09+(w-.18)*i/n; O.poutre_tordue(I, (x, -d/2-.02, H-.185), (x, ty-.6 if h0-.1 < x < h1+.1 else d/2+.02, H-.185), I.r.uniform(.14, .18), .18, solives[i % len(solives)] if solives else c, .55)
        if lambris:
            for i in range(n):
                x0, x1 = -w/2+.09+(w-.18)*i/n, -w/2+.09+(w-.18)*(i+1)/n; q = 4
                for j in range(q): xa, xb = x0+(x1-x0)*j/q, x0+(x1-x0)*(j+1)/q; y1 = ty-.58 if xb > h0-.05 and xa < h1+.05 else d/2; I.bloc(((xa+xb)/2, (y1-d/2)/2, H-.062), (xb-xa-.004, y1+d/2, .02), B, .004, ton=nu(I, lambris, .9, 1.08), main=.3)
        for y, x0, x1 in maitresses: O.poutre_tordue(I, (x0, y, H-.41), (x1, y, H-.41), .27, .28, c, .8)
# ------------------------------------------------------------------ les étagères et ce qu'on y range
def groupe(I, fam, H, p):
    """une petite famille d'objets semblables, prête à être alignée : [(largeur, dessin)]"""
    r = I.r; o = []; f = lambda w, g: o.append((w, g))
    if I.terre:         # les livres et le verre étaient rares : on range du grès, du bois, du linge
        fam = {'livres':fam if getattr(I, 'lettre', False) else r.choice(('linge', 'boites', 'bois')), 'vides':fam if getattr(I, 'verrier', False) else r.choice(('gres', 'bois', 'cruches')), 'bocaux':fam if getattr(I, 'verrier', False) else r.choice(('gres', 'sachets', 'paniers')), 'verres':'chopes', 'bouteilles':fam if getattr(I, 'verrier', False) else 'cruches', 'flacons':fam if getattr(I, 'verrier', False) else 'gres', 'assiettes':r.choice(('assiettes', 'bois'))}.get(fam, fam)
    if fam == 'linge': import rustique as RU; w_ = min(.3, r.uniform(.2, .32)); f(w_+.02, lambda I, n=min(7, max(2, int(H/.05))): RU.linge_plie(I, w_, min(p*.8, .24), n)); return o
    if fam == 'bois': import rustique as RU; rr = min(p*.42, .11); [f(rr*2+.015, lambda I, k=k: RU.ecuelles(I, rr, min(H*.8, .16), k)) for k in [r.randint(0, 3) for _ in range(r.randint(1, 3))]]; return o
    if fam == 'bocaux':
        h = min(H*.93, r.choice((.2, .25, .29, .33, .36))); rr = min(p*.42, h*r.uniform(.33, .44)); 
        for _ in range(r.randint(2, 4)): q, c = r.choice((('feuilles', 'feuille'), ('feuilles', 'sauge'), ('petales', 'souci'), ('petales', 'camo'), ('grains', 'lavande'), ('grains', 'souci'), ('baies', 'baie'), ('racines', 'racine'), ('grains', 'feuillef'), ('racines', 'brun'), ('petales', 'rouge_'), ('feuilles', 'embrun'))); hh = h*r.uniform(.93, 1.04); f(rr*2+.008, lambda I, q=q, c=c, hh=hh: O.bocal(I, rr, hh*.79, q, c, r.uniform(.6, 1), .42))
    elif fam == 'gres':
        h = min(H*.88, r.choice((.18, .24, .3))); rr = min(p*.42, h*r.uniform(.36, .46)); c, bd = r.choice((('gres', 'embleu'), ('gres', None), ('embrun', None), ('creme', 'emvert'), ('emvert', None))); [f(rr*2.12+.012, lambda I, hh=h*r.uniform(.94, 1.03): O.pot(I, rr, hh*.8, c, bd)) for _ in range(r.randint(2, 4))]
    elif fam == 'paquets': [f(w_+.012, lambda I, w_=w_, k=k: [I.dans for _ in ()] or empile(I, O.paquet, k, w_, min(p*.7, .15), min(.09, H*.4))) for w_, k in [(r.uniform(.11, .17), r.choice((1, 2)) if H > .22 else 1) for _ in range(r.randint(1, 3))]]
    elif fam == 'sachets': rr = .05; [f(.105, lambda I, k=k: O.sachet(I, .05, min(H*.85, .125)*k)) for k in [r.uniform(.85, 1.05) for _ in range(r.randint(2, 4))]]
    elif fam == 'paniers': rr = min(p*.44, .15); h = min(H*.62, .16); f(rr*2.4, lambda I: garni(I, rr, h, r.choice(('feuille', 'souci', 'lavande', 'baie', None, None))))
    elif fam == 'livres': L = r.uniform(.4, .7); f(L+.01, lambda I: O.rang_livres(I, L, min(H*.95, .33), min(p*.8, .22)))
    elif fam == 'assiettes': rr = min(p*.44, .125); [f(rr*2+.02, lambda I, n=n: O.pile(I, n, rr, *r.choice((('creme', 'emvert'), ('creme', 'embleu'), ('gres', None))))) for n in [min(int((H-.05)/.0125), r.randint(5, 13)) for _ in range(r.randint(1, 3))]]
    elif fam == 'bols': rr = min(p*.4, .08); [f(rr*2+.02, lambda I, n=n: O.pile_bols(I, n, rr, *r.choice((('creme', 'emvert'), ('emvert', None), ('gres', 'embleu'))))) for n in [min(int((H-.07)/.026)+1, r.randint(2, 6)) for _ in range(r.randint(2, 3))]]
    elif fam == 'chopes': c = r.choice(('gres', 'creme', 'embrun', 'emvert')); [f(.125, lambda I: O.chope(I, c, r.choice(('emvert', 'embleu', 'brun')), .04, .1)) for _ in range(r.randint(3, 5))]
    elif fam == 'verres': [f(.08, lambda I: rangs(I, O.verre, p, .034, min(.105, H*.8))) for _ in range(r.randint(3, 6))]
    elif fam == 'bouteilles': h = min(H*.88, r.uniform(.24, .31)); rr = h*.155; c = r.choice(('bouteille', 'ambre', 'rouge_', 'embrun', 'embleu')); [f(rr*2+.016, lambda I, k=k: O.flacon(I, rr, h*k*.94, c)) for k in [r.uniform(.94, 1.02) for _ in range(r.randint(2, 5))]]
    elif fam == 'flacons': h = min(H*.8, r.uniform(.11, .17)); rr = h*.26; [f(rr*2+.012, lambda I, c=c: O.flacon(I, rr, h*.93, c)) for c in [r.choice(('ambre', 'bouteille', 'embleu', 'embrun')) for _ in range(r.randint(3, 6))]]
    elif fam == 'futs': rr = min(H*.485, .2); f(rr*2+.02, lambda I: devant(I, p, lambda I: O.tonneau(I, rr, p+.02, r.choice(('chene', 'rouge', 'clair')), True, True)))
    elif fam == 'cruches': h = min(H*.88, r.uniform(.19, .27)); rr = min(p*.3, h*.34); c = r.choice(('emvert', 'gres', 'embrun', 'creme')); [f(rr*2.9, lambda I, k=k: O.cruche(I, rr, h*k, c, 'feuillef' if c in ('gres', 'creme') else None)) for k in [r.uniform(.92, 1) for _ in range(r.randint(1, 2))]]
    elif fam == 'couverts': f(.13, lambda I: O.couverts(I)) if H > .24 else f(.1, lambda I: O.bobine(I))
    elif fam == 'fromages': [f(.2, lambda I, k=k: empile(I, lambda I, *a: O.fromage(I), k, 0, 0, .066)) for k in [min(int(H/.07), r.randint(1, 3)) for _ in range(r.randint(1, 3))]]
    elif fam == 'pains': [f(.2, lambda I: O.miche(I, min(.085, H*.4))) for _ in range(r.randint(1, 3))]
    elif fam == 'rouleaux': [f(.075, lambda I, z=z: couches(I, O.rouleau, p, min(p, .3), .032)) for z in range(r.randint(2, 5))]
    elif fam == 'boites': [f(w_+.014, lambda I, w_=w_, h_=h_, c=c: boite(I, w_, p*.75, h_, c)) for w_, h_, c in [(r.uniform(.14, .26), min(H*.8, r.uniform(.09, .2)), r.choice(('rouge', 'chene', 'vert', 'clair'))) for _ in range(r.randint(1, 2))]]
    elif fam == 'plantes': rr = min(.085, H*.3); f(rr*3, lambda I: O.pot_plante(I, rr, rr*1.5, r.choice(('terre', 'gres', 'embrun')), r.choice(('feuille', 'sauge', 'feuillef')), r.choice((None, 'souci', 'lavande')), .8 if H < .4 else 1))
    elif fam == 'ferraille': f(.34, lambda I: caissette(I, .32, p*.8, min(.14, H*.5)))
    elif fam == 'fers': [f(.205, lambda I, n=n: [pose(I, O.fer, 0, .0, i*.0145, 1.1) for i in range(n)]) for n in [r.randint(2, 6) for _ in range(r.randint(2, 3))]]
    elif fam == 'vides': import deco; h = min(H*.86, r.choice((.15, .19, .23, .27))); rr = min(p*.4, h*.34); [f(rr*2.08, lambda I, k=k, q=q, t=t: deco.bocal_vide(I, rr, h*k, q, t)) for k, q, t in [(r.uniform(.94, 1.03), r.random() < .3, r.choice((None, None, 'rouge_', 'creme', 'lavande'))) for _ in range(r.randint(2, 4))]]
    elif fam == 'bobines': [f(.08, lambda I: O.bobine(I)) for _ in range(r.randint(3, 5))]
    return o
def pose(I, f, x, y, z, *a, rz=0, **k):
    with I.dans(T((x, y, z)) @ R(rz, 4, 'Z')): f(I, *a, **k)
def empile(I, f, n, w, p, h): [pose(I, f, u(I, .004), u(I, .004), i*(h+.004), w, p, h, rz=u(I, .06)) for i in range(n)]
def devant(I, p, g):
    with I.dans(T((0, p/2-.02, 0))): g(I)
def rangs(I, f, p, *a): [pose(I, f, u(I, .003), y, 0, *a) for y in ([-p*.24, p*.12] if p > .24 else [0])]
def couches(I, f, p, L, r_):
    for y, z in ((0, r_+.002), (0, r_*3)):
        with I.dans(T((u(I, .004), p*.42, z)) @ R(math.pi/2, 4, 'X')): f(I, L, r_*.95)
def garni(I, r_, h, c):
    O.panier(I, r_, h, False)
    if c in ('feuille',): pose(I, O.touffe, 0, 0, h*.7, r_*.95, .12, 26, 'feuille', .05)
    elif c: [O.fleur(I, (math.cos(i*2.4)*r_*.9*math.sqrt(i/40), math.sin(i*2.4)*r_*.9*math.sqrt(i/40), h*.95+.03*(1-i/40)), .024, c, 6, (u(I, .5), u(I, .5), 1)) for i in range(40)] if c != 'baie' else [I.boule((math.cos(i*2.4)*r_*.88*math.sqrt(i/45), math.sin(i*2.4)*r_*.88*math.sqrt(i/45), h*.92+.03*(1-i/45)), .02, EM, 1, ton=nu(I, 'baie')) for i in range(45)]
    else: I.nappe(lambda a, b: ((a-.5)*r_*1.7, (b-.5)*r_*1.7, h*.85+.03*math.sin(a*9)*math.sin(b*8)), 8, 8, TI, nu(I, I.r.choice(('lin_', 'creme', 'bleu', 'rouge_'))))
def boite(I, l, p, h, c): I.bloc((0, 0, h*.4), (l, p, h*.8), B, .008, ton=nu(I, c)); I.bloc((0, 0, h*.88), (l+.012, p+.012, h*.2), B, .008, ton=nu(I, c, .8, .95)); I.bloc((0, -p/2-.003, h*.72), (.03, .008, .035), ME, .002, ton=C['laiton'])
def caissette(I, l, p, h, plein=True):
    for q in (-1, 1): I.bloc((0, q*(p/2-.008), h/2), (l, .016, h), B, .005, ton=nu(I, 'chene')); I.bloc((q*(l/2-.008), 0, h/2), (.016, p-.032, h), B, .005, ton=nu(I, 'chene'))
    I.bloc((0, 0, .01), (l-.02, p-.02, .016), B, .003, ton=nu(I, 'chene', .6, .7))
    if plein: [I.rond((u(I, l*.4), u(I, p*.32), .02), (u(I, l*.42), u(I, p*.36), h*I.r.uniform(1, 1.7)), I.r.uniform(.005, .011), None, 7, ME, ton=nu(I, 'fer', .8, 1.25)) for _ in range(14)]
def etageres(S, x, y, a, l, h, p, familles, z=None, c=None, fond=None, bas='paniers', montants=None, vide=0):
    """un mur d'étagères : chaque tablette reçoit ses familles, alignées. « familles » = liste par tablette, ou une seule liste pour toutes"""
    I = S.I; q = O.unique(I, 'etagere', c=O.BOISES[:5], f=('sombre', 'rouge', 'vertfonce', 'brun'), pas=(.33, .36, .39, .42), cor=(True, False), dec=(0, .03, -.03)); c = c or q['c']; fond = fond or q['f']
    if z is None: z = [.07, .52+q['dec']]; 
    while len(z) < 2 or z[-1]+q['pas']*1.55 < h: z.append(z[-1]+q['pas']+u(I, .02))
    S.sol(lambda I: None, x-math.sin(math.radians(a))*0, y, a, l, p, h, dy=-p/2, nom='etagere')
    M = T((x, y, S.P.z)) @ R(math.radians(a), 4, 'Z')
    with I.dans(M):
        with I.obj('etagere'): niv, cases = O.rayonnage(I, l, h, p, z, c, fond, montants, q['cor'])
        for i, (zz, hh) in enumerate(niv):
            L_ = familles[min(i, len(familles)-1)] if isinstance(familles[0], (list, tuple)) else familles
            for x0, x1 in cases:
                xx = x0+.008; n = 0; dernier = None
                while xx < x1-.06 and n < 24:
                    f = I.r.choice([k for k in L_ if k != dernier] or L_); dernier = f; n += 1
                    for w, g in groupe(I, f, hh, p-.03):
                        if xx+w > x1:
                            if f == 'livres' and x1-xx > .1: w, g = x1-xx-.004, (lambda I, l_=x1-xx-.008, h_=min(hh*.93, .31), q=min((p-.03)*.8, .22): O.rang_livres(I, l_, h_, q))
                            elif x1-xx > .075: w, g = min(.115, x1-xx-.004), (lambda I, q=min(.05, (x1-xx-.01)/2), h_=hh, k=I.r.random(), c=I.r.choice(('ambre', 'bouteille', 'embrun', 'gres')): O.flacon(I, q, min(h_*.85, q*4.4), c) if k < .5 else O.sachet(I, q, min(h_*.8, q*2.4)))
                            else: continue
                        if I.r.random() < vide: xx += w; continue
                        with I.dans(T((xx+w/2, -p/2-.012, zz)) @ R(u(I, .05) if f not in ('futs', 'livres', 'rouleaux') else 0, 4, 'Z')), I.obj(f): g(I)
                        S.P.compte += 1; xx += w
                    xx += .004
    return niv
# ------------------------------------------------------------------ des choses à pendre et à poser, propres à ces pièces
def jambon(I, k=1.0): I.tube([(0, 0, 0), (0, 0, -.12*k)], .004, TI, C['lin_'], 5); I.tour([(.018, 0), (.028, .05), (.045, .1), (.085, .2), (.1, .3), (.08, .39), (.03, .43)][::-1] if False else [(.03, 0), (.08, .04), (.102, .13), (.088, .22), (.048, .32), (.026, .38), (.03, .42), (.018, .44)], 14, CU, (0, 0, -.56*k), ton=nu(I, 'rouge_', .5, .62))
def ail(I, n=11):
    I.tube([(0, 0, 0), (.004, 0, -.1), (-.004, 0, -.62)], .009, OS, nu(I, 'miel'), 6, 2)
    for i in range(n): a = i*2.3; I.tour([(.004, 0), (.024, .008), (.029, .022), (.018, .038), (.005, .056)], 9, EM, (math.cos(a)*.032, math.sin(a)*.032, -.14-i*.047), ton=nu(I, 'creme', .9, 1.03))
def saucisses(I, n=6):
    z = -.03
    for i in range(n): I.tube([(u(I, .012), u(I, .01), z), (u(I, .02)+.02*(-1)**i, u(I, .02), z-.045), (u(I, .012), u(I, .01), z-.09)], [.005, .021, .005], CU, nu(I, 'rouge_', .55, .75), 9, 3); z -= .096
def sac(I, r=.2, h=.46, plein='jaune', ouvert=True, c='lin_'):
    I.tour([(r*.86, .002), (r*1.02, h*.16), (r*.98, h*.5), (r*.9, h*.8), (r*.93, h*.86), (r*1.02, h*.9), (r*1.0, h*.97), (r*.86, h*.97), (r*.82, h*.84)], 18, TI, ton=nu(I, c, .85, 1.02), irr=.07) if ouvert else I.tour([(r*.86, .002), (r*1.03, h*.18), (r*.98, h*.55), (r*.6, h*.78), (r*.3, h*.85), (r*.42, h*.98), (r*.36, h)], 18, TI, ton=nu(I, c, .85, 1.02), irr=.08)
    if ouvert: I.tour([(r*.84, 0), (r*.4, h*.07), (.003, h*.09)], 16, MA, (0, 0, h*.84), ton=nu(I, plein, .6, .75)); [I.boule((math.cos(i*2.4)*r*.8*math.sqrt(i/60), math.sin(i*2.4)*r*.8*math.sqrt(i/60), h*(.85+.08*(1-i/60))), (.009, .007, .006), MA, 1, ton=nu(I, plein, .7, 1.1)) for i in range(60)]
    else: O.corde(I, [(math.cos(i/10*tau)*r*.33, math.sin(i/10*tau)*r*.33, h*.85) for i in range(11)], .008)
def chaudiere(I, r=.55):
    """la grande chaudière en cuivre du brasseur, sur son foyer de briques"""
    n = 16
    for k in range(4):
        for i in range(n): a = (i+.5*(k % 2))/n*tau; I.bloc((math.cos(a)*r*1.02, math.sin(a)*r*1.02, .07+k*.135), (r*.36, .13, .125), P, .018, (0, 0, a+math.pi/2), ton=nu(I, 'brique', .75, 1.1)) if not (k in (0, 1) and abs((a-1.5*math.pi+math.pi) % tau-math.pi) < .3) else None
    I.tour([(r*.9, 0), (r*.9, .01)], 18, P, (0, 0, .54), ton=nu(I, 'brique', .5, .6)); I.boule((0, -r*.75, .12), (.17, .2, .09), FE, 2, .3, ton=C['braise'], lisse=False)
    with I.gauchi(.01): I.tour([(r*.86, .55), (r*1.0, .72), (r*1.02, 1.0), (r*.92, 1.2), (r*.55, 1.36), (r*.24, 1.44), (r*.2, 1.62), (r*.24, 1.64), (r*.2, 1.68)], 26, ME, ton=C['cuivre']); [I.tour([(r*q-.01, 0), (r*q+.012, 0), (r*q+.012, .03), (r*q-.01, .03)], 26, ME, (0, 0, z), ton=nu(I, 'cuivre', .7, .8), anneau=True) for z, q in ((.74, 1.0), (1.1, .985))]
    I.tube([(0, 0, 1.62), (0, 0, 1.86), (-.12, 0, 1.98), (-.45, 0, 1.95), (-.8, 0, 1.5), (-.84, 0, 1.0)], [.075, .06, .05, .042, .035, .03], ME, C['cuivre'], 12, 4); I.rond((0, -r*.98, .86), (0, -r*1.25, .84), .03, .025, 10, ME, ton=C['laiton']); I.bloc((0, -r*1.17, .9), (.02, .02, .09), ME, .005, ton=C['laiton'])
def cuve(I, r=.48, h=.85, moult='ambre'):
    n = 22
    with I.gauchi(.014, 2): 
        I.tour([(r*.94, .002), (r*1.03, h), (r*.95, h), (r*.88, .06), (.003, .06)], n, B, ton=[k for _ in range(4) for k in O.DOUVES(I, n, 'clair')]+[C['clair']]*2, lisse=True); [I.tour([(r*(.94+.09*z)-.004, 0), (r*(.94+.09*z)+.008, 0), (r*(.94+.09*z)+.011, .045), (r*(.94+.09*z)-.004, .045)], n, ME, (0, 0, h*z), ton=nu(I, 'fer'), anneau=True) for z in (.12, .5, .84)]
        I.tour([(r*.93, 0), (.003, .004)], n, LI, (0, 0, h*.84), ton=C[moult])
    I.tube([(r*.2, .05, h*.4), (-r*.5, .1, h*1.75)], .018, B, nu(I, 'miel'), 9); [I.bloc((r*.32*math.cos(q), r*.32*math.sin(q), h*.86) if False else (r*.22, .05, h*.5), (.2, .03, .1), B, .01, (0, .4, 0), ton=nu(I, 'miel')) for q in (0,)]
def couvert_mis(I, k):
    """ce qui reste d'un repas : toujours différent"""
    O.assiette(I, .12, 'creme', I.r.choice(('emvert', 'embleu')))
    if k % 3 == 0: pose(I, O.tranche, -.02, .02, .012, .042); pose(I, O.miettes, .02, -.02, .01, .05); pose(I, O.cuillere, .03, -.01, .016, rz=.9)
    if k % 3 == 1: pose(I, O.couteau, .17, 0, 0, rz=.1); pose(I, O.fromage, 0, 0, .011) if False else pose(I, O.miettes, 0, 0, .01, .06, 14)
    if k % 3 == 2: pose(I, O.bol, 0, 0, .011, .062, .05, 'emvert', None, 'souci'); pose(I, O.cuillere, .05, .01, .05, rz=1.2)
def panier_pain(I): O.panier(I, .13, .09, True, 'racine'); [pose(I, O.miche, x, y, .055, .06, rz=a) for x, y, a in ((-.05, .03, 0), (.055, .02, 1), (0, -.05, 2))]
def mise(S, t, l, p, h, rnd, places):
    """met la table : le milieu, puis une place devant chaque siège"""
    I = S.I; M = T((t[0], t[1], S.P.z+h+.002)) @ R(math.radians(t[2]), 4, 'Z'); r = I.r
    def q(f, x, y, *a, rz=0, nom=None, **k):
        with I.dans(M @ T((x, y, 0)) @ R(rz, 4, 'Z')), I.obj(nom or f.__name__): f(I, *a, **k)
        S.P.compte += 1
    q(O.bougie, u(I, .05), 0, r.uniform(.1, .17), .019); 
    m = [(panier_pain, ()), (O.cruche, (.075, .22, r.choice(('gres', 'emvert', 'creme')), r.choice((None, 'feuillef')))), (O.bol, (.085, .07, 'emvert', None, 'brun')), (O.flacon, (.038, .26, 'bouteille')), (O.miche, (.09,))]; r.shuffle(m); xs = [-l*.2, l*.2, -l*.36, l*.36] if l > 1.5 else [-.2, .2]
    for x, (f, a) in zip(xs, m): q(f, x+u(I, .03), u(I, .05), *a, rz=r.uniform(-.6, .6))
    for k, (x, y, a) in enumerate(places):
        q(couvert_mis, x, y, k+r.randint(0, 2), rz=a, nom='couvert'); c, s_ = math.cos(a), math.sin(a); d = lambda X, Y: (x+c*X-s_*Y, y+s_*X+c*Y); q(r.choice((O.chope, O.verre)), *d(.215, .13), rz=r.uniform(0, 6))
        if k % 3 == 1: q(O.couteau, *d(-.16, 0), rz=a)
def serviette(S, t, l, p, h, x, cote=-1, **k):
    I = S.I; M = T((t[0], t[1], S.P.z+h)) @ R(math.radians(t[2]), 4, 'Z') @ T((x, cote*p/2, .001)) @ R(0 if cote < 0 else math.pi, 4, 'Z')
    with I.dans(M), I.obj('torchon'): O.torchon(I, **k)
def tablee(S, x, y, a, l, p, sieges, rond=False, ecart=.27):
    """une table, ses sièges tous différents, et ce qu'il y a dessus. sieges = 'cc bb' : devant / derrière, c chaise, t tabouret, B banc"""
    I = S.I; h = S.sol(O.table_u, x, y, a, l, p, .76, l, p, rond=rond, nom='table'); pl = []; M = R(math.radians(a), 4, 'Z')
    for cote, rang in zip((-1, 1), sieges.split()):
        if rang == '-': continue
        n = len(rang)
        for i, k in enumerate(rang):
            X = 0 if n == 1 else (i-(n-1)/2)*(l*.8/max(1, n-1) if n > 1 else 0)*(1 if not rond else .55); dd = {'c':.265, 't':.235, 'B':.27}[k]; Y = cote*(p/2+dd+u(I, .03)); v = M @ Vector((X, Y, 0))
            if k == 'c': S.sol(O.chaise_u, x+v.x, y+v.y, a+(180 if cote > 0 else 0)+180+u(I, 9), .42, .42, .95, nom='chaise')
            if k == 't': S.sol(O.tabouret_u, x+v.x, y+v.y, a+u(I, 40), .32, .32, .46, nom='tabouret')
            if k == 'B': S.sol(O.banc_u, x+v.x, y+v.y, a, l*.92, .3, .46, l*.92, nom='banc'); pl += [(q*l*.24, cote*(p/2-.17), 0 if cote < 0 else math.pi) for q in (-1, 1)]
            else: pl.append((X, cote*(p/2-.17), 0 if cote < 0 else math.pi))
    mise(S, (x, y, a), l, p, h, rond, pl); return h
def mur_de(S, nom): return next(q for q in S.P.murs if q['nom'] == nom)
def tablette(S, nom, x0, x1, z, p, familles, c=None):
    """une planche sur des consoles, le long d'un mur ; x en coordonnées de la maison (ou y pour les murs de côté)"""
    I = S.I; m = mur_de(S, nom); f = (lambda v: -v) if nom in 'ad' else (lambda v: v); a, b_ = sorted((f(x0), f(x1))); c = c or I.r.choice(O.BOISES[:5])
    with I.dans(m['M'] @ T((0, -.024, S.P.z))):
        with I.obj('tablette'):
            I.bloc(((a+b_)/2, -p/2, z-.02), (b_-a, p, .04), B, .012, ton=nu(I, c)); n = max(2, round((b_-a)/1.1)); [(I.bloc((a+.12+(b_-a-.24)*i/(n-1), -.022, z-.14), (.05, .045, .2), B, .012, ton=nu(I, c)), I.poutre((a+.12+(b_-a-.24)*i/(n-1), -.03, z-.2), (a+.12+(b_-a-.24)*i/(n-1), -p*.8, z-.05), .045, .045, B, .012, ton=nu(I, c))) for i in range(n)]
        xx = a+.03
        while xx < b_-.12:
            for w, g in groupe(I, I.r.choice(familles), .34, p-.02):
                if xx+w > b_-.02: xx = b_; break
                with I.dans(T((xx+w/2, -p/2, z+.003))), I.obj('sur la tablette'): g(I)
                S.P.compte += 1; xx += w
            xx += I.r.uniform(.01, .05)
def patere(S, nom, x, z, n=4):
    """des chapeaux, des sacoches et des capes à des patères"""
    I = S.I; m = mur_de(S, nom); X = -x if nom in 'ad' else x; l = n*.21+.08
    with I.dans(m['M'] @ T((X, -.024, S.P.z+z))), I.obj('pateres'):
        I.bloc((0, -.018, 0), (l, .035, .1), B, .012, ton=nu(I, I.r.choice(O.BOISES[:5])))
        for i in range(n):
            x_ = (i-(n-1)/2)*.21; I.rond((x_, -.03, -.005), (x_, -.11, .025), .012, .014, 8, B, ton=nu(I, 'clair')); q = (i+I.r.randint(0, 1)) % 3
            with I.dans(T((x_, -.1, .01))):
                if q == 0: I.tour([(.17, -.03), (.175, -.022), (.1, -.012), (.09, .06), (.06, .09), (.003, .095)], 18, TI, (0, -.02, -.02), ton=nu(I, I.r.choice(('vert', 'brun', 'marine', 'racine'))), irr=.09); I.tour([(.103, 0), (.106, .02), (.095, .02)], 18, CU, (0, -.02, -.028), ton=C['cuirf'], anneau=True)
                elif q == 1: O.drape(I, [(.02, -.02), (-.0, .012), (-.03, -.02), (-.05, -.2), (-.06, -.78)], .3, I.r.choice(('marine', 'rouge_', 'vert', 'brun')), plis=3, amp=.035, n=20, serre=-.35)
                else: I.bloc((0, -.02, -.34), (.2, .08, .2), CU, .03, ton=nu(I, 'cuir')); I.bloc((0, -.066, -.3), (.205, .02, .12), CU, .012, ton=nu(I, 'cuirf')); I.tube([(-.09, -.01, -.26), (0, 0, .02), (.09, -.01, -.26)], .007, CU, C['cuirf'], 6, 3)
def lierre_sur(S, x, y, z, a, l, chutes=2):
    """un lierre posé en haut d'une étagère, qui court et retombe devant"""
    I = S.I
    with I.dans(T((x, y, S.P.z+z)) @ R(math.radians(a), 4, 'Z')), I.obj('lierre'):
        O.pot_plante(I, .085, .13, 'terre', 'feuille'); I.dans
        for k in range(chutes): sx = (k-(chutes-1)/2)*l/max(1, chutes-1) if chutes > 1 else 0; e = I.r.uniform(.45, 1.0); O.lierre(I, [(0, -.03, .16), (sx*.4, -.13, .1), (sx*.8, -.2, .02), (sx, -.215, -.12), (sx+u(I, .05), -.21, -.12-e*.5), (sx+u(I, .08), -.215, -.12-e)], None, I.r.choice(('feuille', 'feuillef')), .062)
def etal(S, nom, x0, x1, z, choses, y=-.15, dx=0):
    """des objets choisis, espacés régulièrement le long d'un mur (sur une tablette ou un établi) ; choses = [(dessin, arguments...)]"""
    m = mur_de(S, nom); f = (lambda v: -v) if nom in 'ad' else (lambda v: v); n = len(choses)
    for i, (g, *a) in enumerate(choses):
        x = x0+(x1-x0)*(i+.5)/n; k = a.pop() if a and isinstance(a[-1], dict) else {}; rz = k.pop('rz', u(S.I, .15)); yy = k.pop('y', y)
        with S.I.dans(m['M'] @ T((f(x), yy, S.P.z+z+.003)) @ R(rz, 4, 'Z')), S.I.obj(g.__name__): g(S.I, *a, **k)
        S.P.compte += 1
def console(S, nom, x0, x1, z, p, c='chene', n=None):
    """la tablette nue, sur ses consoles"""
    I = S.I; m = mur_de(S, nom); f = (lambda v: -v) if nom in 'ad' else (lambda v: v); a, b_ = sorted((f(x0), f(x1))); n = n or max(2, round((b_-a)/1.1))
    with I.dans(m['M'] @ T((0, -.024, S.P.z))), I.obj('tablette'):
        I.bloc(((a+b_)/2, -p/2, z-.022), (b_-a, p, .044), B, .014, ton=nu(I, c)); [(I.bloc((a+.1+(b_-a-.2)*i/(n-1), -.022, z-.15), (.055, .045, .22), B, .014, ton=nu(I, c)), I.poutre((a+.1+(b_-a-.2)*i/(n-1), -.03, z-.22), (a+.1+(b_-a-.2)*i/(n-1), -p*.8, z-.05), .05, .05, B, .014, ton=nu(I, c))) for i in range(n)]
def mural(S, nom, x, z, f, *a, y=-.026, rz=0, **k):
    """accroche un objet à un mur ; x (ou y pour les murs de côté) en coordonnées de la maison"""
    m = mur_de(S, nom); X = -x if nom in 'ad' else x
    with S.I.dans(m['M'] @ T((X, y, S.P.z+z)) @ R(rz, 4, 'Y')), S.I.obj(f.__name__): f(S.I, *a, **k)
    S.P.compte += 1
def composer(b, I):
    import importlib; m = importlib.import_module('salle_'+b['id']); L, P_ = m.salle(b, I); I.T = Matrix.Identity(4); return [(p, e*1.9, c) for p, e, c in L], P_
def etage(U, b, I, k):
    """l'étage : pour l'instant, les meubles seulement, sans rien par terre ; à composer à la main ensuite"""
    import interieurs as N; I.T = Matrix.Identity(4); U.desordre = lambda *a, **q: None; U.rebord = True; {'taverne':lambda: (U.mur('lit', 6), U.mur('coffre', 4), U.mur('commode', 2), U.mur('armoire'), U.garnir(N.CHAMBRE, .4)), 'herboristerie':lambda: (U.mur('grand lit'), U.mur('armoire'), U.mur('coffre'), U.mur('commode'), U.mur('gradins de plantes'), U.pendu('herbes', 16), U.garnir(N.CHAMBRE, .4))}[k]()
