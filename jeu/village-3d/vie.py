"""De quoi installer une maison entière vite et bien : la coque, les gros meubles qui ne se répètent jamais (cheminée, lit, armoire, vaisselier, évier, fauteuil, rideaux), et de quoi remplir les murs, les tables et les coins sans collision.
La passion et le métier de chacun se modèlent à la main dans sa maison."""
import math, random
from mathutils import Matrix, Vector, noise
from shapely.geometry import Point, box
import salles, objets as O, objets2 as M2, deco as D, visages as V_
from salles import *
from pierres import pierre
T, R, tau = Matrix.Translation, Matrix.Rotation, math.tau
def ns(x, y=0, z=0): return noise.noise(Vector((x, y, z)))
AX = {'v':0, 'a':180, 'g':90, 'd':-90}
class Vie(Salle):
    noms = 'vdga'; garnir_milieu = True
    def __init__(s, I, b, p, w=None, d=None, H=None):
        super().__init__(I, b, p); I.terre = True; I.verrier, I.lettre = b.get('id') in ('alchimiste', 'odette', 'm6'), b.get('id') in ('ecole', 'poste', 'odette', 'alchimiste'); s.w, s.d, s.H = w or b['wi'], d or b['di'], H or b['H']; s.X, s.Y = s.w/2, s.d/2; s.occ = []; s.r = I.r
        for q in p.b:
            if q[3] == 'conduit': x0, y0, x1, y1 = q[0].bounds; s.occ.append(('d' if x0 > 0 else 'g', y0-.05, y1+.05, 0, 9))
        for m in p.murs:
            f = -1 if m['nom'] in 'ad' else 1
            for t in m['trous']: a, c = sorted((f*t[0], f*t[1])); e = .29 if t[2] > .4 else .14; s.occ.append((m['nom'], a-e, c+e, t[2]-.24 if t[2] > .4 else 0, t[3]+.32))
    def pos(s, nom, t, y=.03):
        """le point du mur « nom » à la position t du monde, et l'angle"""
        return {'v':(t, s.Y-y), 'a':(t, -s.Y+y), 'g':(-s.X+y, t), 'd':(s.X-y, t)}[nom]+(AX[nom],)
    def contre(s, nom, t, f, l, p, h, *a, centre=False, n=None, jeu=.03, ok=('escalier', 'poteau'), **k):
        """un meuble contre un mur ; centre = l'objet est dessiné autour de son milieu"""
        for m in s.P.murs:
            if m['nom'] == nom and not str(n or f.__name__).startswith('#'):
                for q in m['trous']:
                    f_ = -1 if nom in 'ad' else 1; a_, c_ = sorted((f_*q[0], f_*q[1]))
                    if h > q[2]+.22 and min(c_, t+l/2)-max(a_, t-l/2) > .12: salles.CONFLITS.append((s.P.nom, n or f.__name__, [round(t, 2), nom], 'devant la fenetre ou la porte', [round((a_+c_)/2, 2), round(c_-a_, 2)]))
        x, y, an = s.pos(nom, t, jeu+(p/2 if centre else 0)); s.occ.append((nom, t-l/2, t+l/2, 0, h)); return s.sol(f, x, y, an, l, p, h, *a, dy=0 if centre else -p/2, nom=n or f.__name__, ok=ok, **k)
    def acc(s, nom, t, z, f, w, bas, haut, *a, y=-.03, rz=0, **k):
        """accroche : occupe t ± w/2, de z-bas à z+haut"""
        s.occ.append((nom, t-w/2, t+w/2, z-bas, z+haut)); mural(s, nom, t, z, f, *a, y=y, rz=rz, **k)
    def place(s, cands, zs, f, w, bas, haut, *a, **k):
        """accroche au premier endroit libre parmi cands = [(mur, t)] ou, à défaut, n'importe où"""
        for z in zs:
            for nom, t in list(cands)+[(n, q*.15) for n in s.noms for q in range(-26, 27)]:
                if s.libre_mur(nom, t, w, z-bas, z+haut, .02): s.acc(nom, t, z, f, w, bas, haut, *a, **k); return nom, t
    def libre_mur(s, nom, t, w, z0, z1, m=.05): L = s.w/2 if nom in 'av' else s.d/2; return abs(t)+w/2 < L-.12 and not any(o[0] == nom and o[1]-m < t+w/2 and o[2]+m > t-w/2 and o[3]-m < z1 and o[4]+m > z0 for o in s.occ)
    def garnir(s, L_, essais=240, noms=None, maxi=40):
        """remplit les murs : L_ = [(dessin, largeur, dessous, dessus, (hauteurs possibles), arguments)] ; chaque chose est servie à son tour"""
        n = 0; k = 0; tour = 0; Q = list(L_); noms = noms or s.noms
        while k < essais and n < maxi and Q:
            f, w, b_, h_, zs, *a = Q[tour % len(Q)]; ok = False
            for _ in range(26):
                nom = s.r.choice(noms); L = s.w/2 if nom in 'av' else s.d/2
                if L-w/2-.14 <= 0: continue
                t = s.r.uniform(-L+w/2+.14, L-w/2-.14); z = s.r.choice(zs)+u(s.I, .03)
                if z+h_ < s.H-.32 and s.libre_mur(nom, t, w, z-b_, z+h_): s.acc(nom, t, z, f, w, b_, h_, *a, rz=u(s.I, .025)); ok = True; n += 1; break
            if ok and not getattr(f, 'encore', False): Q.pop(tour % len(Q)); 
            else: tour += 1
            k += 1
        return n
    def coins(s, L_, essais=60):
        """remplit le pied des murs là où c'est libre, sans gêner le passage : L_ = [(dessin, largeur, profondeur, hauteur, arguments)]"""
        n = 0
        for f, l, p, h, *a in L_:
            for _ in range(essais):
                nom = s.r.choice(s.noms); L = s.w/2 if nom in 'av' else s.d/2
                if L-l/2-.1 <= 0: continue
                t = s.r.uniform(-L+l/2+.1, L-l/2-.1); x, y, an = s.pos(nom, t, .1+p/2); q = s.P.emprise(T((x, y, 0)) @ R(math.radians(an), 4, 'Z'), -l/2, l/2, -p/2, p/2)
                if any(o[0] == nom and o[3] < h and o[4] > 0 and o[1] < t+l/2 and o[2] > t-l/2 and o[3] < .3 for o in s.occ): continue
                if s.P.libre(q, 0, h, .015) and s.P.passe(q, 0, h): s.P.bloque(q, 0, h, f.__name__); s(f, x, y, .003, an+u(s.I, 8), *a); s.occ.append((nom, t-l/2, t+l/2, 0, h)); n += 1; break
        return n
    def dresse(s, x, y, a, l, p, z, L_, essais=60):
        """pose des choses sur un plateau l x p (centré en x, y, tourné de a) sans qu'elles se touchent : L_ = [(dessin, rayon, arguments)]"""
        M = R(math.radians(a), 4, 'Z'); mis = []
        for f, r_, *k in L_:
            rz = k.pop() if k and isinstance(k[-1], str) and k[-1] == '=' else None
            for _ in range(essais):
                if l/2-r_ < 0 or p/2-r_ < -.02: break
                X_, Y_ = s.r.uniform(-l/2+r_, l/2-r_), s.r.uniform(-max(0, p/2-r_), max(0, p/2-r_))
                if all(math.hypot(X_-m[0], Y_-m[1]) > r_+m[2] for m in mis): mis.append((X_, Y_, r_)); v = M @ Vector((X_, Y_, 0)); s(f, x+v.x, y+v.y, z+.004, a+(0 if rz else u(s.I, 25)), *k); break
        return len(mis)
    def rideaux(s, cols, sauf=(), **k):
        for m in s.P.murs:
            f = -1 if m['nom'] in 'ad' else 1
            for t in m['trous']:
                if t[2] > .4 and (m['nom'], round(f*(t[0]+t[1])/2, 1)) not in sauf: mural(s, m['nom'], f*(t[0]+t[1])/2, t[3]+.1, rideau_u, t[1]-t[0]+.02, t[3]-t[2]+.1, cols, y=-.075, **k)
    def lampe(s, x, y, z=None, e=26, h=.34, r=.1, ch=.14, c=(1, .8, .56)): z = s.H-.27 if z is None else z; s(O.lanterne, x, y, z, 0, h, r, ch); s.lum.append(((x, y, z-ch-h-.1), e, c))
    def jour(s, e=9, c=(.5, .68, 1.0)):
        """la lumière froide du dehors, à chaque fenêtre : elle fait ressortir la chaleur des lampes"""
        for m in s.P.murs:
            f = -1 if m['nom'] in 'ad' else 1
            for t in m['trous']:
                if t[2] > .4: x, y, _ = s.pos(m['nom'], f*(t[0]+t[1])/2, .42); s.lum.append(((x, y, (t[2]+t[3])/2), e, c))
    def monte(s, x, y, z, e, c=(1, .82, .6)): s.lum.append(((x, y, z), e, c))
    def bords(s, fams, petits, hauts=('etagere', 'etagere', 'vaisselier', 'armoire'), bas=('coffre', 'commode', 'banc', 'table', 'tonneaux'), c=None, noms='vgda', motif=None, prof=.42, cols=('rouge_', 'creme', 'embleu'), neuf=(), trou=.12, maxi=99):
        """fait le tour de la pièce et meuble tout ce qui reste libre au pied des murs : haut là où c'est possible, bas sous les fenêtres ; neuf = des meubles propres à la maison, servis d'abord [(dessin, l, p, h, arguments)]"""
        r = s.r; neuf = list(neuf); k = 0; hq, bq = list(hauts), list(bas); r.shuffle(hq); r.shuffle(bq); n = 0
        for nom in noms:
            L = (s.w if nom in 'av' else s.d)/2; t = -L+.18
            while t < L-.6 and n < maxi:
                mis = False
                for l in ([neuf[0][1]] if neuf else [])+[r.uniform(.95, 1.4), .9, .7, .56]:
                    c_ = t+l/2
                    if c_+l/2 > L-.16 or any(o[0] == nom and o[3] < .35 and o[1] < c_+l/2+.02 and o[2] > c_-l/2-.02 for o in s.occ): continue
                    lim = min([o[3] for o in s.occ if o[0] == nom and o[1]+.04 < c_+l/2 and o[2]-.04 > c_-l/2]+[s.H-.34]); nf = neuf and l == neuf[0][1] and neuf[0][3] <= lim; haut = not nf and lim > 1.75 and l < 1.45; pf = neuf[0][2] if nf else prof+(.06 if not haut else 0); h = neuf[0][3] if nf else min(lim, r.uniform(1.85, 2.45)) if haut else min(lim-.03, r.uniform(.46, .9))
                    if h < .4: continue
                    x, y, an = s.pos(nom, c_, .03+pf/2); q = s.P.emprise(T((x, y, 0)) @ R(math.radians(an), 4, 'Z'), -l/2, l/2, -pf/2, pf/2)
                    if not s.P.libre(q, .02, h, .01) or not s.P.passe(q, 0, h): continue
                    if nf: f, _, p_, h_, *a = neuf.pop(0); s.contre(nom, c_, f, l, p_, h_, *a)
                    elif haut:
                        g = hq[k % len(hq)]; k += 1
                        if g == 'etagere': x, y, an = s.pos(nom, c_); salles.etageres(s, x, y, an, l, h, prof-.02, fams, None, c, None, 1 if l > .95 else None); s.occ.append((nom, c_-l/2, c_+l/2, 0, h))
                        elif g == 'vaisselier' and l > .85: s.contre(nom, c_, vaisselier_u, l, prof+.05, min(h, 2.2), l-.04, min(h, 2.2)-.14, prof, c, fams if isinstance(fams[0], (list, tuple)) else (fams, fams))
                        elif g == 'armoire' and l > .7: s.contre(nom, c_, armoire_u, min(l, 1.25), prof+.08, min(h+.1, 2.25), min(l, 1.25)-.06, min(h, 2.0)-.12, prof+.02, c, motif)
                        else: x, y, an = s.pos(nom, c_); salles.etageres(s, x, y, an, l, h, prof-.02, fams, None, c, None, None); s.occ.append((nom, c_-l/2, c_+l/2, 0, h))
                    else:
                        g = bq[k % len(bq)]; k += 1; M = lambda zz, L_, P_: s.dresse(*s.pos(nom, c_, .03+pf/2)[:2], an, L_-.06, P_-.08, zz, [r.choice(petits) for _ in range(max(3, int(L_*8)))])
                        if g == 'coffre' and l > .55: hh = min(h, .5); s.contre(nom, c_, O.coffre, l, pf, hh+.02, l-.05, pf-.05, hh-.06, False, r.choice(O.BOISES), centre=True); M(hh+.02, l*.8, pf*.7)
                        elif g == 'commode' and h > .55: s.contre(nom, c_, commode_u, l, pf, h, l-.08, h-.03, pf-.05, c); M(h+.0, l, pf)
                        elif g == 'banc' and l > .8: s.contre(nom, c_, O.banc_u, l, .36, .5, l-.06, .45, centre=True, n='banc'); s(O.coussin, *s.pos(nom, c_-l*.22, .2)[:2], .455, an, .34, .3, .1, r.choice(cols)); s.dresse(*s.pos(nom, c_+l*.2, .2)[:2], an, l*.5, .28, .458, [r.choice(petits) for _ in range(2)])
                        elif g == 'tonneaux' and l > .55:
                            m = max(1, int(l/.52)); s.occ.append((nom, c_-l/2, c_+l/2, 0, .8)); s.P.bloque(q, 0, .8, 'tonneaux'); [s(O.tonneau, *s.pos(nom, c_+(i-(m-1)/2)*l/m, .3)[:2], .003, 0, .22+u(s.I, .015), min(h, .72)+u(s.I, .03) if h > .6 else .44, r.choice(('chene', 'clair', 'rouge', 'miel'))) for i in range(m)]
                        elif h > .6: hh = min(h, .84); s.contre(nom, c_, O.table_u, l, pf, hh, l-.05, pf-.02, hh-.02, centre=True, n='table'); M(hh-.012, l, pf); [s(f, *s.pos(nom, c_+dx, .28)[:2], .003, 0, *a_) for (f, *a_), dx in zip(r.sample([(O.panier, .12, .16, False, 'miel'), (O.pot, .095, .24, 'gres', 'embleu'), (O.panier, .13, .17, False, 'racine'), (O.seau, .11, .2, False), (O.pot, .09, .2, 'embrun', None)], 2), (-l*.2, l*.2))] if l > .8 else None
                        else: hh = min(h, .48); s.contre(nom, c_, O.coffre, l, pf, hh+.02, l-.05, pf-.05, hh-.06, False, r.choice(O.BOISES), centre=True); M(hh+.02, l*.8, pf*.7)
                    t = c_+l/2+r.uniform(.03, trou); mis = True; n += 1; break
                if not mis: t += .12
        return n
    def pend(s, L_, n=10, z=None, dist=.42, bas=1.98):
        """pend des choses aux solives, loin des lampes, jamais sur la tête : L_ = [(dessin, longueur, arguments)]"""
        z = s.H-.29 if z is None else z; mis = [(p[0], p[1]) for p, *_ in s.lum]; k = 0
        for i in range(n*12):
            f, lg, *a = L_[k % len(L_)]; x, y = s.r.uniform(-s.X+.3, s.X-.3), s.r.uniform(-s.Y+.3, s.Y-.3)
            if any(abs(y-m) < .24 for m in getattr(s, 'mait', ())) or any(math.hypot(x-p, y-q) < dist for p, q in mis) or any(o[2] > z-lg-.05 and o[0].distance(Point(x, y)) < .2 for o in s.P.b): continue
            mis.append((x, y)); s(f, x, y, z, s.r.uniform(0, 360), *a); k += 1
            if k >= n: return
    def milieu(s, L_, marge=.6, essais=160):
        """meuble le milieu de la pièce en laissant de quoi passer partout : L_ = [(dessin, l, p, h, arguments)]"""
        from shapely.geometry import Polygon as Pl
        if s.I.terre and s.garnir_milieu:          # de quoi ne jamais laisser le milieu vide : des choses qu'on déplace d'un coup de pied
            import objets3 as O3
            L_ = list(L_)+s.r.sample([(O.tonneau, .5, .5, .7, .21, .58, 'gris'), (O.panier, .45, .45, .4, .2, .24, True, 'racine'), (O3.souche, .46, .46, .46, .19, .43), (O.tabouret_u, .36, .36, .48), (O.panier, .42, .42, .36, .18, .22, True, 'miel'), (O.seau, .36, .36, .35, .15, .26, True), (salles.sac, .46, .46, .55, .19, .46, '#b99a62', True), (O.tonneau, .46, .46, .6, .19, .5, 'chene')], 4)
        n = 0; K = [o[0] for o in s.P.b if o[1] < 1.75 and o[2] > .3]
        for f, l, p, h, *a in L_:
            for _ in range(essais):
                x, y, an = s.r.uniform(-s.X+l/2+.3, s.X-l/2-.3), s.r.uniform(-s.Y+p/2+.3, s.Y-p/2-.3), s.r.choice((0, 90, 180, 270))+u(s.I, 14); q = s.P.emprise(T((x, y, 0)) @ R(math.radians(an), 4, 'Z'), -l/2, l/2, -p/2, p/2)
                if any(o.distance(q) < marge for o in K) or any(z.intersects(q.buffer(.1)) for z in s.P.zones) or any(q.distance(Point(c)) < .42 for c in s.P.cibles) or not s.P.libre(q, .02, h, .01) or not s.P.passe(q, 0, h): continue
                s.sol(f, x, y, an, l, p, h, *a, nom=f.__name__); K.append(q); n += 1; break
        return n
    def comble(s, fams, extra=(), maxi=26, hauts=(1.5, 1.9, 2.1), zc=(1.35, 1.6, 1.8, 2.05)):
        """la dernière passe : tout ce qui reste de mur nu reçoit une planche chargée, un crochet, un cadre"""
        L_ = list(extra); r = s.r; maxi = int(maxi*1.6)
        for i in range(maxi): L_.append((planche_pleine, w := r.choice((.55, .7, .9, 1.1)), .2, .34, hauts, w-.04, r.choice((.17, .2, .23)), fams) if i % 3 == 0 else (crochet_u, .3, .62, .06, zc) if i % 3 == 1 else (crochet_u, .26, .62, .06, zc) if i % 2 else (cadre_u, .46, .2, .2, (1.4, 1.65, 1.95), r.uniform(.26, .4), r.uniform(.22, .32)))
        n = s.garnir(L_, 1300, maxi=maxi); return n+s.bouche(fams, zc)
    def bouche(s, fams, zc=(1.35, 1.6, 1.85), part=.8):
        """passe les murs en revue de gauche à droite : là où il reste un vrai trou, on accroche quelque chose qui tient dedans"""
        r = s.r; k = r.randint(0, 5); n = 0; haut = s.H-.36
        for nom in s.noms:
            L = (s.w if nom in 'av' else s.d)/2; t = -L+.3
            while t < L-.3:
                for z in r.sample((1.2, 1.4, 1.6, 1.8, 2.0, 2.2), 6):
                    C_ = [(planche_pleine, .74, .2, .34, .66, r.choice((.15, .17, .2)), fams), (crochet_u, .3, .52, .06), (cadre_u, .5, .24, .24, r.uniform(.26, .38), r.uniform(.24, .34)), (crochet_u, .28, .52, .06), (assiette_u, .34, .18, .18, r.uniform(.11, .155)), (crochet_u, .3, .52, .06)]; f, w, b_, h_, *a = C_[k % 6]
                    if z+h_ > haut or not s.libre_mur(nom, t+w/2, w, z-b_, z+h_, .04):
                        f, w, b_, h_, *a = ((cadre_u, .3, .16, .16, r.uniform(.17, .22), r.uniform(.17, .23)), (assiette_u, .25, .13, .13, r.uniform(.085, .11)), (fleurs_u, .22, .2, .14))[k % 3]
                        if z+h_ > haut or not s.libre_mur(nom, t+w/2, w, z-b_, z+h_, .025): continue
                    if r.random() < part: s.acc(nom, t+w/2, z, f, w, b_, h_, *a, rz=u(s.I, .025)); n += 1
                    k += 1; break
                t += .13
        return n
    def montee(s):
        """le mur de l'escalier : des cadres, des assiettes et des fleurs qui montent avec les marches, et des crochets dessous"""
        b = s.b; ex = b.get('ex')
        if not ex or 'tage' in s.P.nom or getattr(s, 'monte_fait', 0): return
        s.monte_fait = 1; r = s.r; x0, x1 = ex*(s.w/2-b['el']), ex*(s.w/2-b['pal']); z_ = lambda x: b['H']*(x-x0)/(x1-x0); k = r.randint(0, 5); n = int(abs(x1-x0)/.4); T_ = [t for m in s.P.murs if m['nom'] == 'v' for t in m['trous']]; pris = lambda x, z: any(t[0]-.46 < x < t[1]+.46 and t[2]-.42 < z < t[3]+.5 for t in T_)
        for i in range(n+1):
            x = x0+(x1-x0)*(i+.35)/n
            if abs(x) > s.X-.3: continue
            z = z_(x)+1.42+u(s.I, .06); f, *a = ((cadre_u, r.uniform(.24, .32), r.uniform(.24, .32)), (assiette_u, r.uniform(.105, .14)), (cadre_u, r.uniform(.2, .26), r.uniform(.26, .34)), (fleurs_u,), (assiette_u, r.uniform(.09, .12)))[k % 5]; k += 1
            if z+.2 < s.H-.4 and not pris(x, z): mural(s, 'v', x, z, f, *a, y=-.03, rz=u(s.I, .03))
            if z_(x)-.42 > 1.05 and not pris(x, z_(x)-.5): f, bas, *a = ((crochet_u, .3), (cadre_u, .6, .28, .24), (crochet_u, .3), (assiette_u, .5, .12))[k % 4]; mural(s, 'v', x, z_(x)-bas, f, *a, y=-.03, rz=u(s.I, .03))
    def fini(s):
        s.montee()
        if s.P.passe(Point(99, 99).buffer(.1), 0, 1): return
        from shapely.ops import unary_union
        lib = s.P.c.buffer(-.33).difference(unary_union([o[0].buffer(.33) for o in s.P.b if o[1] < 1.75 and o[2] > .3])); G = sorted(getattr(lib, 'geoms', [lib]), key=lambda g: -g.area)
        for c in s.P.cibles:
            if not G or G[0].distance(Point(c)) > .28: salles.CONFLITS.append((s.P.nom, 'le héros ne va pas en', [round(v, 2) for v in c], 'près de', sorted({o[3] for o in s.P.b if o[2] > .3 and o[1] < 1.75 and o[0].distance(Point(c)) < .75})))
def encore(f): f.encore = True; return f
def coque(S, sol, plinthe, mur, cotes={}, bas=None, hb=.93, poutres='brun', lambris='#a8774c', maitresses=(), pas=.98, pierres_=1, hplinthe=.16, quoi='bois', solives=None):
    """le sol, les murs de pigments, les plinthes, le plafond ; sol = ('planches'|'dalles'|'tomettes', couleur, taille)"""
    I = S.I; S.mait = tuple(maitresses or ())
    with I.obj('#sol'): {'planches':lambda: plancher(I, S.w, S.d, sol[1]), 'dalles':lambda: dalles(I, S.w, S.d, sol[1], sol[2] if len(sol) > 2 else .6), 'tomettes':lambda: tomettes(I, S.w, S.d, sol[2] if len(sol) > 2 else .135, sol[1])}[sol[0]]() if sol else None
    murs(S, mur, pierres_, True, (), cotes, bas, hb); plinthes(S, plinthe, hplinthe, quoi); solives = None if I.terre else solives; plafond(S, [(y, -S.X, S.X) for y in maitresses], pas, poutres, solives=solives, lambris=lambris) if maitresses is not None else None
def plafond_haut(S, c='#c9a06a', c2='brun', maitresses=(-1.4, 1.3), nom='#plafond de la chambre'):
    """le plafond d'un étage : des planches, des solives, deux poutres, tout tordu"""
    S.mait = tuple(maitresses); I, X, Y, H, z0 = S.I, S.X, S.Y, S.H, S.P.z; q = max(12, round(2*Y/.34))
    with I.obj(nom):
        for i in range(q):
            x = -X
            while x < X-.01: l_ = min(I.r.uniform(1.6, 3.1), X-x); l_ = X-x if X-x-l_ < .5 else l_; I.bloc((x+l_/2, -Y+(i+.5)*2*Y/q, z0+H-.05), (l_, 2*Y/q+.004, .024), B, .005, ton=nu(I, c, .88, 1.06), main=.35); x += l_
    with I.dans(T((0, 0, z0))):
        n = max(3, round(S.w/.95))
        with I.obj('#solives'): [O.poutre_tordue(I, (x, -Y-.02, H-.14), (x, Y+.02, H-.14), .13, .14, c2, .6) for x in [-X+.09+(S.w-.18)*i/n for i in range(n+1)]]; [O.poutre_tordue(I, (-X, y, H-.31), (X, y, H-.31), .22, .22, c2, .8) for y in maitresses]
def frises(S, noms, z, f, partout=True, noms2=('#enduit',)):
    pin = D.Pinceau(S.I, noms2); [D.frise(S, pin, n, z, f, partout=partout) for n in noms]; return pin
def suite(L_, pas): return lambda I, L: sum((D.tr(L_[k % len(L_)], (k+.5)*L/max(1, int(L/pas)), 0) for k in range(max(1, int(L/pas)))), [])
def escalier_vide(S, U=None): return None
# ------------------------------------------------------------------ les gros meubles, jamais deux pareils
def rideau_u(I, l=.9, h=1.1, cols=('creme', 'rouge_')):
    if I.terre: import rustique as RU; return RU.rideau_r(I, l, h, cols)
    q = O.unique(I, 'rideau', motif=('ourlet', 'uni', 'rayures') if I.terre else ('carreaux', 'rayures', 'pois', 'ourlet', 'fleurs', 'zigzag', 'uni'), tenue=('embrasse', 'droit', 'croise', 'noue'), bandeau=(0, 1), larg=(.24, .28, .32), tringle=('miel', 'fer', 'sombre', 'rouge')); c, c2 = cols[0], cols[1]; m = q['motif']; N, M_ = 24, 24
    I.tube([(-l/2-.1, -.0, 0), (l/2+.1, 0, 0)], .0115, ME if q['tringle'] == 'fer' else B, nu(I, q['tringle']), 8); [I.boule((s*(l/2+.12), 0, 0), .024, B, 1, ton=nu(I, c2)) for s in (-1, 1)]
    def col(a, b):
        i, j = int(a*N), int(b*M_); k = b > .93 or {'carreaux':(i % 6 < 2) != (j % 6 < 2) and (i % 6 < 2 or j % 6 < 2), 'rayures':i % 5 == 1, 'pois':i % 5 == 2 and j % 4 == 1, 'ourlet':b > .82, 'fleurs':(i % 6 == 3 and j % 5 == 2) or (i % 6 in (2, 4) and j % 5 == 2) or (i % 6 == 3 and j % 5 in (1, 3)), 'zigzag':(j+abs(i % 6-3)) % 7 == 0, 'uni':False}[m]; return C[c2] if k else C[c]
    for s in (-1, 1):
        ph = u(I, 5); w = q['larg']; t = q['tenue']; W = (lambda b: w) if t == 'droit' else (lambda b: w-.55*w*math.sin(min(1, b/.66)*math.pi/2)**2+(.9*w*(b-.66) if b > .66 else 0)) if t != 'croise' else (lambda b: l*.56*(1-.72*min(1, b/.6)**1.3)+(.2*(b-.6) if b > .6 else 0)); I.nappe(lambda a, b: (s*(l/2+.05-a*W(b)), -.004-.016*math.sin(a*tau*2.6+ph)*(.6+.4*b)-(.018 if s > 0 and t == 'croise' else 0), -.01-b*h*(1 if t != 'droit' else .96)), N, M_, TI, col, tu=.3, tv=h)
        if t in ('embrasse', 'croise', 'noue'): zz = -h*(.6 if t == 'croise' else .66); I.tube([(s*(l/2+.07), .02, zz), (s*(l/2-.03), -.045, zz), (s*(l/2-.14), .0, zz+.01)], .012, TI, C[c2], 7, 2); O.noeud(I, (s*(l/2-.04), -.05, zz), .035, c2) if t == 'noue' else None
    if q['bandeau']: I.nappe(lambda a, b: ((a-.5)*(l+.12), -.036-.011*math.sin(a*tau*7), .02-b*(.13+.05*abs(math.sin(a*math.pi*6)))), 48, 4, TI, lambda a, b: C[c2] if b > .74 else C[c], tu=l, tv=.15)
def cheminee_u(I, l=1.75, h=2.88, p=.74, enduit='#e6dac4', manteau='brun', pal=('#b3a48b', '#a08f78', '#c0b197', '#94866f'), cuisine=True, soupe='souci'):
    """la cheminée ; le dos en y = 0 ; l'appareil, la hotte, l'ouverture et l'ornement changent à chaque maison"""
    q = O.unique(I, 'cheminee', mur=('ronde', 'galet', 'dalle') if I.terre and not getattr(I, 'briques', False) else ('ronde', 'brique', 'galet', 'dalle'), hotte=('droite', 'evasee', 'marches', 'bombee'), tablier=('rien', 'clous') if I.terre else ('festons', 'rien', 'carreaux', 'clous'), dessus=('niche', 'planche', 'plein')); k = lambda a=.8, b=1.1: nu(I, I.r.choice(pal), a, b); ja = .34; ho = 1.08
    [pierre(I, T(((i-1.5)*(l+.22)/4, -p*.62, .05)), (l+.22)/4-.012, p*1.24, .12, .034, k()) for i in range(4)]; bq = I.r.choice(('#9a5238', '#a8623f', '#8b4a3a', '#b0714e'))
    for s in (-1, 1):
        x = s*(l/2-ja/2)
        if q['mur'] == 'ronde':
            z = .11
            while z < ho-.03: hh = min(I.r.uniform(.2, .3), ho-z); hh = ho-z if ho-z-hh < .14 else hh; pierre(I, T((x+u(I, .012), -p/2, z+hh/2)), ja*I.r.uniform(.95, 1.06), p, hh-.01, .05, k()); z += hh
        elif q['mur'] == 'dalle': pierre(I, T((x, -p/2, .11+(ho-.11)/2)) @ R(u(I, .02), 4, 'Y'), ja*.9, p, ho-.11, .06, k())
        elif q['mur'] == 'brique':
            I.bloc((x, -p/2, ho/2+.05), (ja-.03, p-.03, ho-.1), P, .004, ton=nu(I, bq, .4, .5)); n = 10
            for j in range(n):
                z = .11+(j+.5)*(ho-.11)/n; e = (ho-.11)/n-.01; [I.bloc((x+(i-.5)*ja/2+(.0 if j % 2 else .0), -p+.045, z), (ja/2-.01, .1, e), P, .012, ton=nu(I, bq, .72, 1.15)) for i in (0, 1)] if j % 2 else I.bloc((x, -p+.045, z), (ja-.01, .1, e), P, .012, ton=nu(I, bq, .72, 1.15)); [I.bloc((x+t*(ja/2-.02), -p*(i+.5)/3+.0, z), (.05, p/3-.012, e), P, .012, ton=nu(I, bq, .72, 1.15)) for i in range(3) for t in (-1, 1)]
        else:
            I.bloc((x, -p/2, ho/2+.05), (ja-.04, p-.04, ho-.1), P, .03, ton=nu(I, '#7a6b57', .7, .8))
            for j in range(9):
                for i in range(3): r_ = I.r.uniform(.05, .068); I.boule((x+(i-1)*.108+u(I, .012)+(.03 if j % 2 else 0), -p+.02, .17+j*.108), (r_, .04, r_*.86), P, 2, .12, ton=k(.75, 1.15))
                for i in range(5):
                    for t in (-1, 1): r_ = I.r.uniform(.055, .07); I.boule((x+t*(ja/2-.02), -p*(i+.6)/5.2, .17+j*.108), (.04, r_, r_*.8), P, 2, .12, ton=k(.75, 1.15))
    I.bloc((0, -.05, .6), (l-.6, .06, 1.0), P, .004, ton=nu(I, '#5a4438', .42, .5)); [I.bloc((s*(l/2-ja-.012), -p/2+.02, .6), (.03, p-.1, 1.0), P, .003, ton=nu(I, '#5a4438', .45, .55)) for s in (-1, 1)]; zm = ho+.075
    I.bloc((0, -p/2-.03, zm), (l+.2, p+.1, .16), B if q['mur'] != 'dalle' else P, .04, ton=nu(I, manteau) if q['mur'] != 'dalle' else k(.9, 1.05))
    z0, z1 = zm+.075, h; m = 14; H_ = q['hotte']
    def pr(t): return {'droite':(l*.46*(1-.12*t), p*(.92-.1*t)), 'evasee':(l*.5*(.97-.55*t**.8), p*(.94-.42*t**.8)), 'marches':(l*.49*(1-.17*math.floor(t*3.999)), p*(.94-.12*math.floor(t*3.999))), 'bombee':(l*(.47-.2*t+.05*math.sin(t*math.pi)), p*(.9-.35*t+.12*math.sin(t*math.pi)))}[H_]
    vs = []; ni = 9
    for j in range(m+1):
        t = j/m; a, b = pr(min(t, .999)); Z = z0+(z1-z0)*t; vs += [(x+.012*ns(x*3, Z*3, l), y+.014*ns(x*3+4, Z*3, l)*(y < -.01), Z) for x, y in ((-a, 0), (-a, -b*.5), (-a+.05, -b+.02), (-a*.5, -b), (0, -b), (a*.5, -b), (a-.05, -b+.02), (a, -b*.5), (a, 0))]
    en = C[enduit]; I.ajoute(vs, [[j*ni+i, j*ni+i+1, (j+1)*ni+i+1, (j+1)*ni+i] for j in range(m) for i in range(ni-1)], EN, [[tuple(min(1, v*(1+.1*ns(i_*1.1, j_*.5, 7))) for v in mel(en, '#6b5a4c', max(0, .24-j_/m)*.8)) for i_, j_ in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))] for j in range(m) for i in range(ni-1)], True)
    a, b = pr(.4); zc = z0+(z1-z0)*.42
    if q['dessus'] == 'planche': I.bloc((0, -b-.09, zc), (a*1.7, .22, .04), B, .012, ton=nu(I, manteau)); [pose(I, f, x, -b-.1, zc+.022, *k_) for f, x, *k_ in ((O.pot, -a*.55, .055, .13), (O.assiette_murale if False else O.bougie, 0, .1, .018), (O.cruche, a*.5, .05, .14, 'gres'))]; [I.poutre((s*a*.6, -b+.02, zc-.14), (s*a*.6, -b-.17, zc-.02), .04, .04, B, .01, ton=nu(I, manteau)) for s in (-1, 1)]
    if q['tablier'] == 'festons': n = 7; I.nappe(lambda a_, b_: ((a_-.5)*(l+.14), -p-.09-.008*math.sin(a_*40), zm-.02-b_*(.12+.05*abs(math.sin(a_*n*math.pi)))), 56, 4, TI, lambda a_, b_: C['creme'] if b_ > .74 else nu(I, bq, .95, 1.05))
    if q['tablier'] == 'carreaux': n = int(l/.14); [I.bloc((-l/2+.07+(i+.5)*(l-.14)/n, -p-.085, zm), ((l-.14)/n-.012, .012, .115), EM, .004, ton=nu(I, ('emvert', 'creme', 'embleu', 'creme')[i % 4])) for i in range(n)]
    if q['tablier'] == 'clous': [O.clou(I, -l/2+.05+i*(l-.1)/9, -p-.085, zm, .016) for i in range(10)]
    with I.dans(T((0, -p/2-.02, .11))): [I.tube([(s*.3, -.2, .0), (s*.3, -.2, .2), (s*.3, -.2, .24)], .014, ME, nu(I, 'noir'), 7) for s in (-1, 1)]; I.rond((-.32, -.2, .12), (.32, -.2, .12), .01, .01, 7, ME, ton=nu(I, 'noir')); O.braises(I, .56, .26, 50, .08); pose(I, O.feu, 0, .04, .05, .48, .46, 8); [pose(I, O.buche, u(I, .03), y, z_, .46, .045, rz=a_) for y, z_, a_ in ((-.06, .05, .06), (.08, .05, -.1), (.01, .12, .22))]
    if cuisine: I.tube([(l/2-ja-.03, -.12, .95), (.05, -.3, .98), (.02, -.32, .9)], .014, ME, nu(I, 'noir'), 7, 2); pose(I, O.marmite, .02, -.36, .9, .14, True, soupe)
def lit_u(I, l=1.1, L=1.95, cols=('marine', 'creme', 'rouge_'), animal=None):
    """le lit ; la tête vers +y"""
    q = O.unique(I, 'lit', tete=('coeur', 'barreaux', 'arrondi', 'planches', 'branches', 'creneaux', 'vague'), pied=('boule', 'carre', 'tourne', 'rond'), couv=('patch', 'rayures', 'uni', 'tricot') if I.terre else ('patch', 'rayures', 'carreaux', 'etoiles', 'uni', 'tricot'), bois=O.BOISES); b = q['bois']; X, Y = l/2, L/2; ht = I.r.uniform(.95, 1.15)
    for a in (-1, 1):
        for s, h in ((-1, .62), (1, ht)): (I.rond((a*X, s*Y, .001), (a*X, s*Y, h), .04, .036, 10, B, ton=nu(I, b)) if q['pied'] != 'carre' else I.poutre((a*X, s*Y, .001), (a*X, s*Y, h), .075, .075, B, .018, ton=nu(I, b))); I.boule((a*X, s*Y, h+.02), .055 if q['pied'] == 'boule' else .042, B, 2, ton=nu(I, b))
        I.bloc((a*X, 0, .32), (.05, L-.06, .2), B, .018, ton=nu(I, b))
    n = 7
    for s, h in ((-1, .56), (1, ht-.06)):
        z0 = .26; t = q['tete']
        if t == 'barreaux': [I.rond((x, s*Y, z0), (x, s*Y, h), .016, .016, 8, B, ton=nu(I, b)) for x in [-X+l*(i+1)/9 for i in range(8)]]; O.poutre_tordue(I, (-X, s*Y, h), (X, s*Y, h), .07, .07, b, .5, 6, False)
        elif t == 'branches': [I.tube([(-X+l*(i+.5)/5, s*Y, z0), (-X+l*(i+.5)/5+u(I, .06), s*Y, (z0+h)/2), (-X+l*(i+.5)/5+u(I, .08), s*Y, h+.05)], [.024, .02, .014], B, nu(I, b), 8, 2) for i in range(5)]; I.tube([(-X, s*Y, h-.03), (0, s*Y, h+.05), (X, s*Y, h-.02)], .03, B, nu(I, b), 9, 3)
        else: f = {'coeur':lambda v: .14*(abs(math.sin(v*tau)))*(1 if s > 0 else .4), 'arrondi':lambda v: .22*math.sin(v*math.pi)*(1 if s > 0 else .4), 'planches':lambda v: .0+.05*ns(v*9, s), 'creneaux':lambda v: .1*(int(v*7) % 2), 'vague':lambda v: .09*math.sin(v*tau)}[t]; [I.bloc((-X+(i+.5)*l/n, s*Y, (z0+h+f((i+.5)/n))/2), (l/n-.004, .045, h+f((i+.5)/n)-z0), B, .012, ton=nu(I, b)) for i in range(n)]
    I.bloc((0, 0, .44), (l-.07, L-.07, .22), TI, .06, ton=C['creme']); W = l+.44; N, M_ = 6, 8; K = [[mel(I.r.choice(cols), 'creme', I.r.uniform(0, .3)) for _ in range(M_)] for _ in range(N)]; c1, c2 = cols[0], cols[1]; m = q['couv']
    def g(a, b_): s = (a-.5)*W; e = max(0, abs(s)-(l/2-.02)); x = s if e == 0 else math.copysign(l/2+.032+.02*math.sin(b_*13), s); return (x, -Y+.02+b_*(L-.58), .57+.018*abs(math.sin(a*N*math.pi)*math.sin(b_*M_*math.pi))**.5-e*1.02)
    def col(a, b_):
        i, j = int(a*N*5), int(b_*M_*5); return {'patch':lambda: K[int(a*N)][int(b_*M_)] if (i % 5) and (j % 5) else C['creme'], 'rayures':lambda: C[c2] if j % 6 in (0, 1) else C[c1], 'carreaux':lambda: C[c2] if (i % 8 < 2) and (j % 8 < 2) else mel(c1, c2, .45) if (i % 8 < 2) or (j % 8 < 2) else C[c1], 'etoiles':lambda: C[c2] if (i % 6 == 3 and j % 6 in (2, 3, 4)) or (j % 6 == 3 and i % 6 in (2, 3, 4)) else C[c1], 'uni':lambda: C[c2] if b_ > .93 or b_ < .04 else nu(I, c1, .96, 1.04), 'tricot':lambda: mel(c1, 'creme', .18*((i+j) % 2)) if (j//5) % 2 else mel(c2, 'creme', .18*((i+j) % 2))}[m]()
    I.nappe(g, N*5, M_*5, TI, col, tu=W, tv=L); [I.dans for _ in ()]
    for x, a in ((-.24, .1), (.24, -.08)) if l > .95 else ((0, .06),):
        with I.dans(T((x*l, Y-.24, .57)) @ R(a, 4, 'Z') @ R(.5, 4, 'X')): O.coussin(I, .46 if l > .95 else .6, .36, .14, 'creme')
    with I.dans(T((.06, Y-.42, .585)) @ R(.35, 4, 'Z') @ R(.45, 4, 'X')): O.coussin(I, .32, .27, .11, cols[2 % len(cols)])
def armoire_u(I, l=1.05, h=2.0, p=.5, c=None, motif=None):
    """une armoire ; motif = un dessin peint sur chaque porte"""
    q = O.unique(I, 'armoire', haut=('droit', 'arc', 'pointe', 'crans'), panneau=('losange', 'cadre', 'planches', 'arc', 'diable'), pied=('boule', 'socle', 'patte'), bois=O.BOISES[:5], tiroir=(0, 1)); c = c or q['bois']; k = lambda a=.86, b=1.08: nu(I, c, a, b); z0 = .1; [I.bloc((s*(l/2-.025), -p/2, (h+z0)/2), (.05, p, h-z0), B, .014, ton=k()) for s in (-1, 1)]; I.bloc((0, -.015, h/2), (l-.05, .025, h-.1), B, .004, ton=k(.6, .7)); I.bloc((0, -p/2, h-.02), (l+.1, p+.06, .06), B, .02, ton=k())
    [I.boule((sx*(l/2-.07), -p/2+sy*(p/2-.07), .05), (.05, .05, .055), B, 2, ton=k(.7, .85)) for sx in (-1, 1) for sy in (-1, 1)] if q['pied'] != 'socle' else I.bloc((0, -p/2, .055), (l+.04, p+.02, .11), B, .016, ton=k(.75, .9)); zt = .1
    if q['tiroir']: I.bloc((0, -p+.0, .2), (l-.1, .04, .18), B, .014, ton=k()); [O.clou(I, x, -p-.03, .2, .018, c='laiton') for x in (-l*.22, l*.22)]; zt = .3
    if q['haut'] != 'droit': n = 9; f = {'arc':lambda v: .16*math.sin(v*math.pi), 'pointe':lambda v: .2*(1-abs(v-.5)*2), 'crans':lambda v: .06+.07*((int(v*n)) % 2)}[q['haut']]; [I.bloc((-l/2+(i+.5)*l/n, -p+.01, h+.0+f((i+.5)/n)/2), (l/n-.002, .035, f((i+.5)/n)+.02), B, .008, ton=k()) for i in range(n)]
    for s in (-1, 1):
        w = l/2-.06; x = s*(w/2+.006); H_ = h-zt-.09; zc = zt+H_/2+.01; I.bloc((x, -p+.0, zc), (w, .035, H_), B, .012, ton=k()); y = -p-.022; t = q['panneau']
        if t == 'cadre': [I.bloc((x, y, zc+dz), (w-.1, .016, H_*.42), B, .01, ton=k(.76, .9)) for dz in (-H_*.24, H_*.24)]
        if t == 'losange': [I.poutre((x+sx*(w/2-.05), y, zc), (x, y, zc+sz*H_*.36), .035, .016, B, .006, ton=k(.76, .9)) for sx in (-1, 1) for sz in (-1, 1)]
        if t == 'planches': [I.bloc((x, y, zc+dz), (w-.02, .02, .09), B, .008, ton=k(.76, .9)) for dz in (-H_*.36, 0, H_*.36)]
        if t == 'arc': I.tube([(x+math.cos(a)*(w/2-.05), y, zc+H_*.18+math.sin(a)*(w/2-.05)) for a in [i/8*math.pi for i in range(9)]], .013, B, k(.76, .9), 6); [I.rond((x+sx*(w/2-.05), y, zc-H_*.4), (x+sx*(w/2-.05), y, zc+H_*.18), .013, .013, 6, B, ton=k(.76, .9)) for sx in (-1, 1)]
        if t == 'diable': I.poutre((x-(w/2-.04), y, zc-H_*.42), (x+(w/2-.04), y, zc+H_*.42), .05, .018, B, .007, ton=k(.76, .9)); [I.bloc((x, y, zc+dz), (w-.02, .018, .07), B, .007, ton=k(.76, .9)) for dz in (-H_*.43, H_*.43)]
        O.clou(I, s*.05, -p-.04, zc, .02, c='laiton')
        if motif and not I.terre: V_.pose_dessin(I, D.tr(motif, x, zc+(H_*.24 if t in ('cadre', 'planches') else 0), 0, 1, s), -p-.034, None, .0005)
def vaisselier_u(I, l=1.5, h=2.1, p=.44, c=None, fams=(('assiettes', 'bols', 'chopes'), ('assiettes', 'verres', 'cruches'), ('gres', 'cruches', 'vides'))):
    """le bas à portes, le haut plein de vaisselle"""
    q = O.unique(I, 'vaisselier', haut=('droit', 'arc', 'crans', 'frise'), porte=('cadre', 'grille', 'planche', 'rideau'), bois=O.BOISES[:5], pas=(.32, .36, .4)); c = c or q['bois']; k = lambda a=.85, b=1.08: nu(I, c, a, b); hb = .86; n = max(2, round(l/.55)); I.bloc((0, -p/2, hb), (l+.06, p+.05, .05), B, .016, ton=k()); [I.bloc((-l/2+.02+(l-.04)*i/n, -p/2, hb/2), (.04, p, hb), B, .012, ton=k()) for i in range(n+1)]; I.bloc((0, -p/2, .07), (l, p, .05), B, .01, ton=k()); I.bloc((0, -.012, h/2), (l, .022, h), B, .004, ton=k(.6, .72)); w = (l-.04)/n
    for i in range(n):
        x = -l/2+.02+w*(i+.5); s = 1 if i % 2 else -1
        if q['porte'] == 'rideau': I.nappe(lambda a, b: (x+(a-.5)*(w-.06), -p+.02-.014*math.sin(a*tau*3), hb-.06-b*(hb-.18)), 20, 8, TI, lambda a, b: C['creme'] if int(a*20) % 5 == 1 or b > .9 else nu(I, 'rouge_', .95, 1.03))
        else: I.bloc((x, -p+.005, hb/2+.03), (w-.05, .034, hb-.16), B, .012, ton=k()); I.boule((x+s*(-w/2+.08), -p-.028, hb*.55), .016, ME, 1, ton=C['laiton']); I.bloc((x, -p-.014, hb/2+.03), (w-.17, .014, hb-.3), B, .008, ton=k(.74, .88)) if q['porte'] == 'cadre' else [I.poutre((x-w/2+.08+(w-.16)*j/3, -p-.014, .16), (x-w/2+.08+(w-.16)*j/3, -p-.014, hb-.12), .02, .014, B, .004, ton=k(.74, .88)) for j in range(4)] if q['porte'] == 'grille' else None
    ph = p*.68; [I.bloc((s*(l/2-.02), -ph/2, (h+hb)/2), (.04, ph, h-hb), B, .012, ton=k()) for s in (-1, 1)]; Z = [hb+.03]
    while Z[-1]+q['pas']*1.6 < h: Z.append(Z[-1]+q['pas'])
    [I.bloc((0, -ph/2, z-.018), (l-.05, ph-.02, .032), B, .01, ton=k()) for z in Z[1:]]; I.bloc((0, -ph/2, h), (l+.08, ph+.05, .05), B, .018, ton=k())
    if q['haut'] in ('arc', 'crans', 'frise'): m = 11; f = {'arc':lambda v: .14*math.sin(v*math.pi), 'crans':lambda v: .05+.05*(int(v*m) % 2), 'frise':lambda v: .06+.03*math.sin(v*tau*3)}[q['haut']]; [I.bloc((-l/2+(i+.5)*l/m, -ph, h+f((i+.5)/m)/2+.02), (l/m-.002, .03, f((i+.5)/m)), B, .008, ton=k()) for i in range(m)]
    for j, z in enumerate(Z):
        e = (Z[j+1] if j+1 < len(Z) else h)-z-.05; x = -l/2+.05; g_ = 0
        while x < l/2-.1 and g_ < 40:
            g_ += 1
            for w_, g in salles.groupe(I, I.r.choice(fams[j % len(fams)]), e, ph-.03):
                if x+w_ > l/2-.04: x = l/2; break
                with I.dans(T((x+w_/2, -ph/2-.005, z+.002))): g(I)
                x += w_
            x += .01
def commode_u(I, l=.9, h=.82, p=.46, c=None):
    q = O.unique(I, 'commode', n=(2, 3, 4), poignee=('boule', 'anneau', 'coquille'), bois=O.BOISES, face=('droite', 'bombee', 'creuse')); c = c or q['bois']; k = lambda a=.86, b=1.08: nu(I, c, a, b); I.bloc((0, -p/2, h/2+.02), (l-.03, p-.03, h-.1), B, .014, ton=k(.75, .9)); I.bloc((0, -p/2, h), (l+.06, p+.05, .045), B, .018, ton=k()); [O.coupe(I, 'tourne', sx*(l/2-.05), -p/2+sy*(p/2-.05), .001, .1, .035, c) for sx in (-1, 1) for sy in (-1, 1)]; n = q['n']; e = (h-.16)/n
    for j in range(n):
        z = .11+(j+.5)*e; m = 1 if l < .8 else 2
        for i in range(m): x = (i-(m-1)/2)*(l-.06)/m; I.bloc((x, -p-.006-(.012 if q['face'] == 'bombee' else 0), z), ((l-.06)/m-.02, .034, e-.022), B, .014, ton=k()); [(I.boule((x+dx, -p-.036, z), .016, ME, 1, ton=C['laiton']) if q['poignee'] == 'boule' else I.tube([(x+dx+math.cos(a)*.022, -p-.032, z+math.sin(a)*.022) for a in [t/8*tau for t in range(8)]], .004, ME, C['laiton'], 5, 0, True) if q['poignee'] == 'anneau' else I.boule((x+dx, -p-.028, z), (.03, .014, .014), ME, 1, ton=nu(I, 'fer'))) for dx in ((0,) if m == 2 else (-l*.22, l*.22))]
def evier_u(I, l=1.1, p=.56, h=.84):
    """l'évier : la cuve, le seau dessous, la vaisselle qui sèche, le torchon"""
    q = O.unique(I, 'evier', cuve=('pierre', 'bois', 'cuivre', 'email'), pied=('piliers', 'caisse', 'treteau'), linge=('rouge_', 'embleu', 'emvert', 'souci', 'lavande')); m, c = {'pierre':(P, '#a89a84'), 'bois':(B, 'miel'), 'cuivre':(ME, 'cuivre'), 'email':(EM, 'creme')}[q['cuve']]; m, c = {'cuivre':(B, '#8f6d49'), 'email':(P, '#b5a88f')}.get(q['cuve'], (m, c)) if I.terre else (m, c); k = lambda a=.85, b=1.05: nu(I, c, a, b); e = .2
    if q['pied'] == 'piliers': [pierre(I, T((s*(l/2-.13), -p/2, (h-e)/2)), .2, p*.9, h-e, .04, nu(I, '#a08f78')) for s in (-1, 1)]
    elif q['pied'] == 'caisse': [I.bloc((s*(l/2-.03), -p/2, (h-e)/2), (.05, p-.04, h-e), B, .012, ton=nu(I, 'chene')) for s in (-1, 1)]; I.bloc((0, -p/2, .1), (l-.06, p-.06, .04), B, .01, ton=nu(I, 'chene'))
    else: [I.poutre((s*(l/2-.1)+dx, -p/2+t*(p/2-.05), .001), (s*(l/2-.14), -p/2+t*(p/2-.12), h-e), .055, .055, B, .014, ton=nu(I, 'chene')) for s, dx in ((-1, -.03), (1, .03)) for t in (-1, 1)]
    I.bloc((0, -p/2, h-e+.03), (l, p, .06), m, .02, ton=k(.8, .9)); [I.bloc((0, -p/2+s*(p/2-.035), h-e/2+.02), (l, .07, e), m, .022, ton=k()) for s in (-1, 1)]; [I.bloc((s*(l/2-.035), -p/2, h-e/2+.02), (.07, p-.12, e), m, .022, ton=k()) for s in (-1, 1)]; I.bloc((0, -p/2, h-.06), (l-.14, p-.14, .008), LI, .001, ton=(.09, .13, .14))
    pose(I, O.seau, -.02, -p/2, .13 if q['pied'] == 'caisse' else .003, .14, .24, True); pose(I, O.pile, -l*.24, -p*.52, h-.052, 4, .1); pose(I, O.bol, .1, -p*.5, h-.052, .07, .05, 'emvert')
    with I.dans(T((l*.28, -p+.0, h+.022))): O.torchon(I, .28, .36, .06, 'creme', q['linge'])
def fauteuil_u(I, c='rouge_', c2='creme'):
    if I.terre: import rustique as RU; return RU.siege_u(I, c)
    q = O.unique(I, 'fauteuil', dos=('rond', 'oreilles', 'bas', 'haut', 'coeur'), tissu=('uni', 'boutons') if I.terre else ('uni', 'carreaux', 'rayures', 'boutons'), pied=('boule', 'bois', 'bascule')); k = mel(c, 'creme', .1); hd = {'rond':.7, 'oreilles':.86, 'bas':.5, 'haut':.95, 'coeur':.75}[q['dos']]; z0 = .06 if q['pied'] == 'bascule' else 0
    if q['pied'] == 'bascule': [I.tube([(s*.27, -.42, .1), (s*.27, -.15, .025), (s*.27, .2, .03), (s*.27, .46, .13)], .024, B, nu(I, 'chene'), 8, 3) for s in (-1, 1)]; [I.rond((s*.27, y, .03), (s*.27, y, .2), .02, .02, 8, B, ton=nu(I, 'chene')) for s in (-1, 1) for y in (-.22, .22)]
    else: [I.boule((a*.27, b*.26, .06), (.036, .036, .07), B, 2, ton=nu(I, 'chene')) for a in (-1, 1) for b in (-1, 1)]
    I.bloc((0, 0, .27+z0), (.68, .66, .2), TI, .08, ton=nu(I, k)); n, m = 16, 14; w = lambda b: .72-.2*b**2.2*(q['dos'] != 'oreilles'); top = lambda a: {'coeur':.1*abs(math.sin(a*tau)), 'rond':.14*math.sin(a*math.pi)}.get(q['dos'], .05*math.sin(a*math.pi)); f = lambda a, b, s: Vector(((a-.5)*w(b), .2+.05*b+(-.05*math.sin(a*math.pi)*math.sin(b*math.pi) if s < 0 else .13+.04*math.sin(a*math.pi))-(.22*max(0, abs(a-.5)*2-.72)*(b > .35)*2.2 if q['dos'] == 'oreilles' else 0), .32+z0+b*(hd+top(a))))
    def ch(a, b): i, j = int(a*n), int(b*m); return {'uni':lambda: nu(I, k, .97, 1.03), 'carreaux':lambda: C[c2] if (i % 4 == 1) or (j % 4 == 1) else k, 'rayures':lambda: C[c2] if i % 4 == 1 else k, 'boutons':lambda: k}[q['tissu']]()
    [I.nappe(lambda a, b, s=s: f(a, b, s), n, m, TI, ch) for s in (-1, 1)]; bord = [(0, i/m) for i in range(m)]+[(i/n, 1) for i in range(n)]+[(1, 1-i/m) for i in range(m+1)]; N = len(bord)-1; I.nappe(lambda t, v: f(*bord[round(t*N)], -1).lerp(f(*bord[round(t*N)], 1), v), N, 2, TI, nu(I, k)); I.tube([f(*z, -1).lerp(f(*z, 1), .3) for z in bord[::2]], .05, TI, nu(I, k), 9, 2)
    [I.boule(f(a, b, -1)+Vector((0, -.012, 0)), .016, TI, 1, ton=C[c2]) for a in (.25, .5, .75) for b in (.35, .65)] if q['tissu'] == 'boutons' else None
    for s in (-1, 1): I.tube([(s*.34, .22, .5+z0), (s*.36, .0, .56+z0), (s*.35, -.26, .54+z0), (s*.34, -.33, .42+z0), (s*.33, -.33, .22+z0)], [.075, .085, .085, .08, .06], TI, nu(I, k), 12, 3)
    with I.dans(T((0, -.04, .35+z0))): O.coussin(I, .52, .56, .17, mel(c, c2, .35))
def tapis_u(I, l=1.0, L=1.6, cols=('rouge_', 'creme', 'embleu', 'souci')):
    q = O.unique(I, 'tapis', sorte=('rond', 'losanges', 'rayures', 'fleurs', 'patch'), g=(0, 1, 2, 3, 4, 5)); i = q['g'] % len(cols); c = tuple(cols[i:]+cols[:i])
    if I.terre: q = dict(q, sorte={'patch':'rayures', 'fleurs':'losanges'}.get(q['sorte'], q['sorte'])); n_ = ('#cdbb95', '#7a5a42', '#a88f6c', '#5a4a3e', '#8a5a40', '#8b8668'); c = (n_[q['g']], c[0], n_[(q['g']+2) % 6], n_[(q['g']+3) % 6])          # de la laine brute, un seul bain de teinture
    if q['sorte'] == 'rond': D.tapis_rond(I, min(l, L)*.62, (c*3)[:6])
    elif q['sorte'] == 'patch': import mobilier_couture as K; K.tapis_patchwork(I, l, L, c, 5+q['g'] % 3, 7+q['g'] % 4)
    else: D.tapis_tisse(I, l, L, q['sorte'], (c*2)[:4])
@encore
def cadre_u(I, l=.36, h=.3): __import__('rustique').accroche_u(I, l*I.r.uniform(.9, 1.1), h*I.r.uniform(.9, 1.1)) if I.terre else O.cadre(I, l*I.r.uniform(.8, 1.2), h*I.r.uniform(.8, 1.2), I.r.choice(('paysage', 'bete', 'portrait')) if False else I.r.choice(('paysage', 'portrait')))
def menage_u(S, nom, t):
    """le coin du ménage : le seau et ses balais, tous différents"""
    def va(a, q):
        x, y, an = S.pos(a, q, .35); z = S.P.emprise(T((x, y, 0)) @ R(math.radians(an), 4, 'Z'), -.21, .21, -.21, .21); return S.libre_mur(a, q, .42, 0, 1.5, .01) and S.P.libre(z, .02, 1.5, .01) and not any(o.intersects(z) for o in S.P.zones) and S.P.passe(z, 0, 1.5)
    if nom in 'avgd' and not va(nom, t):          # la place est prise : on cherche la plus proche
        C_ = [(a, q*.13) for a in S.noms if a in 'avgd' for q in range(-40, 41) if va(a, q*.13)]; x0, y0, _ = S.pos(nom, t); C_.sort(key=lambda c: math.dist(S.pos(*c)[:2], (x0, y0)))
        if not C_: return
        nom, t = C_[0]
    n = S.r.randint(3, 6); S.contre(nom, t, D.balais, .4, .4, 1.5, S.r.uniform(.145, .175), S.r.uniform(.28, .36), n, centre=True, n='seau a balais', jeu=.15)
@encore
def planche_pleine(I, l=.8, p=.2, fams=('gres', 'livres', 'boites'), c=None):
    """une petite étagère de mur, avec de quoi dessus"""
    q = O.unique(I, 'planche', console=('triangle', 'corde', 'boule', 'plein'), bois=O.BOISES, n=(2, 3), bord=(0, 1), e=(0, 1, 2, 3)); c = c or q['bois']; I.bloc((0, -p/2, -.02), (l, p, .036), B, .012, ton=nu(I, c)); I.bloc((0, -p+.012, .012), (l-.02, .016, .035), B, .006, ton=nu(I, c)) if q['bord'] else None; n = q['n']
    for i in range(n):
        x = -l/2+.09+(l-.18)*i/(n-1)
        if q['console'] == 'triangle': I.bloc((x, -.02, -.12), (.04, .036, .17), B, .012, ton=nu(I, c)); I.poutre((x, -.03, -.19), (x, -p*.8, -.045), .038, .038, B, .01, ton=nu(I, c))
        elif q['console'] == 'corde': I.tube([(x, -p+.02, -.03), (x, -.01, .3)], .005, TI, C['lin_'], 5); I.boule((x, -.012, .3), .014, ME, 1, ton=nu(I, 'fer'))
        elif q['console'] == 'boule': I.tube([(x, -.015, -.16), (x, -p*.5, -.15), (x, -p*.75, -.045)], [.02, .017, .014], B, nu(I, c), 8, 3); I.boule((x, -.02, -.17), .025, B, 1, ton=nu(I, c))
        else: I.bloc((x, -p*.42, -.09), (.034, p*.8, .11), B, .02, ton=nu(I, c))
    x = -l/2+.03; k = 0
    while x < l/2-.07 and k < 30:
        k += 1
        for w, g in salles.groupe(I, I.r.choice(fams), .3, p-.02):
            if x+w > l/2-.02: x = l/2; break
            with I.dans(T((x+w/2, -p/2, .002))): g(I)
            x += w
        x += I.r.uniform(.01, .06)
@encore
def pateres_u(I, n=3):
    """des vêtements pendus à des chevilles"""
    import mobilier_couture as K; l = n*.24+.06; q = O.unique(I, 'patere', a=('chemise', 'veste', 'gilet', 'manteau'), b=range(12), c=range(5)); I.bloc((0, -.018, .02), (l, .034, .09), B, .013, ton=nu(I, O.BOISES[q['c']]))
    for i in range(n):
        x = (i-(n-1)/2)*.24; I.tube([(x, -.03, .02), (x, -.085, .03), (x, -.11, .055)], .01, B, nu(I, 'clair'), 7, 1)
        with I.dans(T((x, -.095, .01)) @ R(.5 if (i+q['b']) % 2 else -.4, 4, 'Z')): K.vetement(I, ('chemise', 'veste', 'gilet', 'manteau')[(i+q['b']) % 4], K.ETOFFES[(q['b']+i*5) % 12])
def tapissier(S, nom, t, z, l, h, col, motif, bord='souci'):
    """une tenture peinte accrochée au mur"""
    def f(I): I.rond((-l/2-.05, -.02, 0), (l/2+.05, -.02, 0), .013, .013, 8, B, ton=nu(I, 'miel')); I.nappe(lambda a, b: ((a-.5)*l, -.014-.008*math.sin(a*19), -.01-b*h), 26, 12, TI, lambda a, b: C[bord] if b > .92 or min(a, 1-a) < .05 else nu(I, col, .97, 1.02)); V_.pose_dessin(I, D.tr(motif, 0, -h/2), -.028, None, .0007)
    S.acc(nom, t, z, f, l+.12, h+.05, .04)

def panier_pendu(I, r=.15, h=.14, c='miel', plein=None):
    """un panier au bout de sa corde"""
    I.tube([(0, 0, .03), (0, 0, -.16)], .005, TI, C['lin_'], 5)
    with I.dans(T((0, 0, -.18-h*2.1))): O.panier(I, r, h, True, c); [O.fleur(I, (math.cos(i*2.4)*r*.8*math.sqrt(i/18), math.sin(i*2.4)*r*.8*math.sqrt(i/18), h*.98), .022, plein, 6, (u(I, .5), u(I, .5), 1)) for i in range(18)] if plein else None

def corde_roulee(I, r=.1, c='lin_', n=5): [I.tube([(math.cos(a)*r*(1+u(I, .06)), -.03-.012*k, -r+math.sin(a)*r*1.25-.01) for a in [i/14*tau for i in range(14)]], .009, TI, nu(I, c), 5, 2, True) for k in range(n)]; I.tube([(0, -.02, .0), (.01, -.09, -.05), (0, -.03, -.09)], .01, TI, nu(I, c), 5, 2)
@encore
def fleurs_u(I):
    """un petit cornet de fleurs séchées, cloué au mur"""
    q = O.unique(I, 'cornet fleurs', c=('racine', 'embleu', 'rouge_', 'sauge', 'cuir', 'creme'), f=('rouge_', 'souci', 'lavande', 'camo', 'creme', 'embleu'), n=(3, 4, 5, 6)); I.rond((0, -.045, -.17), (0, -.05, -.02), .008, .045, 11, OS if q['c'] == 'racine' else EM, ton=nu(I, q['c']))
    for i in range(q['n']): a = -.7+1.4*i/(q['n']-1); x, z = math.sin(a)*.085, .02+.075*math.cos(a)+u(I, .015); I.tube([(0, -.05, -.05), (x*.6, -.055, z*.5), (x, -.06, z)], .0028, MA, nu(I, 'feuillef'), 4); V_.pose_dessin(I, D.tr(D.fleur(.024, q['f'], 'jaune', 5+i % 3), x, z), -.064)
def assiette_u(I, r=.13):
    if I.terre: import rustique as RU; return RU.assiette_r(I, r)
    """une assiette peinte au mur : quatre motifs, toutes les couleurs"""
    q = O.unique(I, 'assiette murale', c=('creme', 'embleu', 'rouge_', 'emvert', 'souci', '#d9c7a5'), c2=('embleu', 'rouge_', 'sauge', 'souci', 'brun', 'creme'), d=(0, 1, 2, 3, 4)); c, c2 = q['c'], q['c2'] if q['c2'] != q['c'] else 'brun'; I.rond((0, -.008, 0), (0, -.026, 0), r*.72, r, 26, EM, ton=nu(I, c)); I.tube([(math.cos(a)*r*.97, -.027, math.sin(a)*r*.97) for a in [i/28*tau for i in range(28)]], .006, EM, nu(I, c2), 5, 0, True)
    V_.pose_dessin(I, (D.fleur(r*.5, c2, 'jaune', 7), D.oiseau(r*.5, c2, 'souci'), D.spirale(r*.5, c2, 2.4, r*.08), D.etoile(r*.5, c2, 8, .5)+D.rond(0, 0, r*.14, 'creme', 10), D.coeur(r*.42, c2))[q['d']]+sum((D.rond(math.cos(a)*r*.78, math.sin(a)*r*.78, r*.05, c2, 7) for a in [i/12*tau for i in range(12)]), []), -.0275)
def crochet_u(I, quoi=None):
    """un clou de bois et ce qui y pend : jamais deux fois la même chose de la même couleur"""
    COL = ('rouge_', 'embleu', 'souci', 'sauge', 'creme', 'cuir', '#7a4a63', '#4f6f8f', '#a9b98c', '#b0694a'); q = O.unique(I, 'crochet', quoi=(quoi,) if quoi else ('corde', 'chapeau', 'sac', 'echarpe', 'louche', 'panier', 'gant', 'herbes', 'clef', 'poele', 'chaussettes', 'tamis', 'bonnet', 'gourde', 'planche', 'cloche', 'torchon', 'oignons'), c=COL); k, c = q['quoi'], q['c']; I.tube([(0, .0, .0), (0, -.06, .008), (0, -.07, .03)], .011, B, nu(I, I.r.choice(O.BOISES)), 7, 1); I.rond((0, .002, 0), (0, -.014, 0), .028, .025, 10, B, ton=nu(I, 'chene'))
    if k == 'corde': corde_roulee(I, I.r.uniform(.075, .11), 'lin_' if c in ('creme', 'souci') else c, I.r.randint(3, 6))
    if k == 'chapeau': I.tour([(.13, -.0), (.135, .008), (.07, .02), (.066, .09), (.045, .12), (.002, .122)], 20, TI if c != 'souci' else OS, (0, 0, 0), ton=nu(I, c)) if False else None; 
    if k == 'chapeau':
        with I.dans(T((0, -.03, -.09)) @ R(math.pi/2, 4, 'X')): I.tour([(.13, .0), (.135, .008), (.07, .02), (.066, .085), (.045, .11), (.002, .112)], 20, OS if c in ('souci', 'creme') else TI, ton=nu(I, c)); I.tour([(.0705, .022), (.069, .045)], 20, TI, ton=nu(I, 'sombre'))
    if k == 'sac': I.nappe(lambda a, b: ((a-.5)*(.17+.05*b), -.04-.045*math.sin(a*math.pi)*(.4+b*.8), -.12-.26*b), 12, 8, TI, nu(I, c)); [I.tube([(s*.08, -.045, -.13), (s*.03, -.05, -.03), (0, -.05, .015)], .007, TI, nu(I, c, .7, .8), 5, 2) for s in (-1, 1)]; I.boule((0, -.09, -.2), .012, B, 1, ton=nu(I, 'sombre'))
    if k == 'echarpe': [I.nappe(lambda a, b: (s*.035+(a-.5)*.075, -.05-.012*math.sin(a*6)-.01*s, .0-(.42+.08*s)*b), 5, 14, TI, lambda a, b: C['creme'] if int(b*(9+s*2)) % 3 == 0 else nu(I, c, .97, 1.03)) for s in (-1, 1)]
    if k == 'louche': I.tube([(0, -.05, .0), (0, -.045, -.28)], .007, ME, nu(I, 'cuivre' if c in ('rouge_', 'souci') else 'fer'), 6, 1); I.boule((0, -.06, -.31), (.045, .035, .035), ME, 2, ton=nu(I, 'cuivre' if c in ('rouge_', 'souci') else 'fer')); I.tube([(.03, -.05, 0), (.06, -.05, -.22), (.06, -.05, -.3)], [.006, .006, .022], B, nu(I, 'miel'), 7, 1)
    if k == 'panier':
        with I.dans(T((0, -.13, -.3))): O.panier(I, .11, .1, True, ('miel', 'racine', 'brun')[I.r.randint(0, 2)])
    if k == 'gant': [I.boule((s*.045, -.04, -.12), (.034, .016, .06), TI, 2, ton=nu(I, c)) or I.boule((s*.045+s*.035, -.042, -.1), (.013, .013, .03), TI, 1, ton=nu(I, c)) or I.tour([(.03, -.07), (.034, -.035)], 10, TI, (s*.045, -.04, 0), ton=nu(I, 'creme')) or I.tube([(s*.045, -.035, -.04), (0, -.05, .01)], .003, TI, C['lin_'], 4, 1) for s in (-1, 1)]
    if k == 'herbes': 
        with I.dans(T((0, -.075, .0))): O.bouquet_pendu(I, {'rouge_':'souci', 'embleu':'lavande', 'souci':'souci', 'sauge':'sauge'}.get(c, 'thym'), I.r.uniform(.3, .42))
    if k == 'clef': I.tube([(math.cos(a)*.04, -.05, -.05+math.sin(a)*.04) for a in [i/12*tau for i in range(12)]], .004, ME, nu(I, 'fer'), 5, 0, True); [I.tube([(math.sin(a)*.03, -.055-.006*i, -.08), (math.sin(a)*.09, -.055-.006*i, -.2)], .006, ME, nu(I, ('laiton', 'fer', 'cuivre')[i % 3]), 6) or I.bloc((math.sin(a)*.082+.012, -.055-.006*i, -.185), (.03, .006, .022), ME, .002, ton=nu(I, 'fer')) for i, a in enumerate((-.5, -.1, .35))]
    if k == 'poele': I.rond((0, -.035, -.26), (0, -.06, -.26), .1, .115, 22, ME, ton=nu(I, 'fer' if c != 'souci' else 'cuivre')); I.rond((0, -.062, -.26), (0, -.045, -.26), .1, .088, 22, ME, ton=nu(I, 'charbon')) if False else None; I.bloc((0, -.045, -.08), (.03, .014, .2), ME, .005, ton=nu(I, 'fer'))
    if k == 'chaussettes': [I.tube([(s*.05, -.05, -.01), (s*.05, -.05, -.17), (s*.05+.01, -.075, -.21), (s*.05+.012, -.12, -.215)], [.026, .024, .027, .02], TI, nu(I, c), 9, 2) or I.tube([(s*.05, -.05, .0), (s*.05, -.05, -.03)], .029, TI, C['creme'], 9) for s in (-1, 1)]
    if k == 'tamis': I.rond((0, -.02, -.14), (0, -.075, -.14), .125, .125, 24, B, ton=nu(I, 'clair')); I.rond((0, -.07, -.14), (0, -.0765, -.14), .112, .112, 22, OS, ton=nu(I, 'creme'))
    if k == 'bonnet': I.tour([(.075, -.17), (.08, -.14), (.07, -.07), (.03, -.015), (0, -.01)], 14, TI, (0, -.07, 0), ton=nu(I, c)); I.tour([(.082, -.175), (.086, -.145)], 14, TI, (0, -.07, 0), ton=nu(I, 'creme')); I.boule((0, -.07, .0), .026, TI, 1, .1, ton=nu(I, 'creme'))
    if k == 'gourde': I.boule((0, -.065, -.26), (.07, .045, .08), TI, 3, ton=nu(I, 'cuir')); I.rond((0, -.065, -.19), (0, -.065, -.15), .018, .014, 9, B, ton=nu(I, 'miel')); I.tube([(-.055, -.06, -.21), (0, -.06, .015), (.055, -.06, -.21)], .006, TI, nu(I, c), 5, 2)
    if k == 'planche': I.bloc((0, -.035, -.2), (.17, .02, .27), B, .012, ton=nu(I, 'miel')); I.bloc((0, -.035, -.045), (.05, .02, .08), B, .01, ton=nu(I, 'miel'))
    if k == 'cloche': I.tube([(0, -.05, .01), (0, -.05, -.12)], .01, TI, nu(I, c), 6); I.tour([(.055, -.23), (.05, -.2), (.035, -.14), (.0, -.12)], 16, ME, (0, -.05, 0), ton=nu(I, 'laiton')); I.boule((0, -.05, -.235), .013, ME, 1, ton=nu(I, 'fer'))
    if k == 'torchon': I.nappe(lambda a, b: ((a-.5)*.2*(.25+.75*b**.5), -.05-.018*math.sin(a*14)*b, .0-.34*b), 18, 12, TI, lambda a, b: nu(I, c, .97, 1.03) if (.7 < b < .76 or .82 < b < .86 or int(a*18) in (3, 14)) else C['creme'])
    if k == 'oignons':
        with I.dans(T((0, -.07, .0))): ail(I, 7, *([] if c in ('creme', 'souci') else []))
def dessin_enfant(I, k=0, l=.24, h=.18):
    if I.terre: import rustique as RU; return RU.ardoise_charbon(I, k, l, h)
    """un dessin d'enfant épinglé de travers"""
    with I.dans(R(u(I, .12), 4, 'Y')): V_.pose_dessin(I, [([(-l/2, -h/2), (l/2, -h/2), (l/2, h/2), (-l/2, h/2)], ('creme', 'papier', '#dfe6e4')[k % 3])]+D.tr({0:D.tr([([(-.04, 0), (.04, 0), (.04, .05), (-.04, .05)], '#b5402e'), ([(-.05, .05), (.05, .05), (0, .09)], '#4f6f8f')], 0, -.05)+D.soleil(.03, 'souci', 'jaune', 9) if k % 2 else D.tr(D.soleil(.04, 'souci', 'jaune', 9), .06, .04)+D.trait([(-.1, -.05), (.1, -.05)], .01, 'feuillef', 1), 1:D.rond(0, .02, .025, '#f0cfae', 12)+D.trait([(0, 0), (0, -.045)], .009, '#b5402e', 1)+D.trait([(-.03, -.01), (.03, -.01)], .007, '#b5402e', 1)+D.trait([(0, -.04), (-.02, -.075)], .007, 'brun', 1)+D.trait([(0, -.04), (.02, -.075)], .007, 'brun', 1), 2:D.tr(V_.chat_dessin(), 0, 0, 0, .28), 3:D.fleur(.045, '#b5402e', 'souci', 7)+D.trait([(0, -.03), (0, -.08)], .008, 'feuillef', 1), 4:D.oiseau(.06, '#4f6f8f', 'souci'), 5:D.trait([(-.08, -.04), (.08, -.04), (.05, -.07), (-.05, -.07), (-.08, -.04)], .009, 'brun', 1)+D.trait([(0, -.04), (0, .06), (.06, -.02), (0, -.02)], .008, '#4f6f8f', 1), 6:D.coeur(.05, '#b5402e')}[k % 7], 0, 0), -.006); I.boule((0, -.008, h/2-.015), .006, EM, 1, ton=C['rouge_'])
def tas_linge(I, r=.22, cols=('rouge_', 'embleu', 'creme'), n=5): [I.nappe(lambda a, b: (math.cos(k*2.1)*r*.35+(a-.5)*r*1.5, math.sin(k*2.1)*r*.3+(b-.5)*r*1.3, .012+.03*k+.045*math.exp(-((a-.5)**2+(b-.5)**2)*9)+.028*abs(ns(a*4+k*3, b*4))), 14, 12, TI, nu(I, cols[k % len(cols)])) for k in range(n)]
def epee_bois(I, L=.7, c='miel', g='rouge_'): I.bloc((0, 0, L*.6), (.055, .018, L*.78), B, .008, ton=nu(I, c)); I.bloc((0, 0, L*.2), (.2, .03, .035), B, .01, ton=nu(I, g)); I.tube([(0, 0, .0), (0, 0, L*.2)], .017, B, nu(I, 'brun'), 8)
def echasses(I, h=1.45, c='rouge_'): [I.tube([(s*.13, 0, 0), (s*.1, -.0, h)], .02, B, nu(I, 'miel'), 8, 2) or I.bloc((s*.13+.0, -.07, .38), (.06, .15, .05), B, .012, ton=nu(I, c)) for s in (-1, 1)]
def caisse_jouets(I, l=.6, p=.4, h=.32, c='embleu'):
    """la caisse à jouets, qui déborde"""
    I.bloc((0, 0, h/2), (l, p, h), B, .015, ton=nu(I, c)); I.bloc((0, 0, h-.03), (l-.07, p-.07, .08), MA, .01, ton=C['sombre'])
    for i in range(12): x, y = u(I, l*.36), u(I, p*.3); z = h+.02+I.r.uniform(0, .07); [lambda: I.boule((x, y, z), .055, TI, 2, .02, ton=nu(I, ('rouge_', 'souci', 'embleu')[i % 3])), lambda: I.bloc((x, y, z), (.08, .08, .08), B, .01, (u(I, 1), u(I, 1), u(I, 1)), ton=nu(I, ('miel', 'rouge_', 'emvert', 'souci')[i % 4])), lambda: (I.boule((x, y, z+.02), (.05, .07, .045), TI, 2, ton=nu(I, 'cuir')), I.boule((x, y-.07, z+.05), .035, TI, 2, ton=nu(I, 'cuir')), [I.boule((x+s*.025, y-.07, z+.085), .013, TI, 1, ton=nu(I, 'cuir')) for s in (-1, 1)]), lambda: I.tube([(x-.12, y, z), (x+.12, y+.05, z+.07)], .014, B, nu(I, 'miel'), 7)][i % 4]()

def gueridon_u(I, cols=('creme', 'rouge_'), dessus=None):
    """une petite table ronde, sa nappe ou son plateau nu, et ce qu'on y a laissé"""
    q = O.unique(I, 'gueridon', pied=(0, 1, 2), nappe=(0,) if I.terre else (0, 1), dessus=('pain', 'fruits', 'bougies', 'linge', 'osselets') if I.terre else ('the', 'livres', 'plante', 'jeu', 'fruits', 'bougies', 'pain'), r=(.3, .34, .38), bois=O.BOISES); r, c = q['r'], q['bois']; h = I.r.uniform(.6, .7)
    if q['pied'] == 0: I.tour([(.05, .1), (.035, h*.4), (.06, h*.6), (.035, h-.04)], 14, B, ton=nu(I, c)); [I.tube([(0, 0, .16), (math.cos(a)*r*.5, math.sin(a)*r*.5, .09), (math.cos(a)*r*.75, math.sin(a)*r*.75, .02)], [.035, .03, .025], B, nu(I, c), 8, 2) for a in (.3, 2.4, 4.5)]
    elif q['pied'] == 1: [I.tube([(math.cos(a)*r*.8, math.sin(a)*r*.8, 0), (math.cos(a)*r*.55, math.sin(a)*r*.55, h-.03)], .026, B, nu(I, c), 8, 2) for a in [i/4*tau+.4 for i in range(4)]]
    else: O.tonneau(I, r*.72, h-.04, c)
    I.tour([(r*.96, h-.035), (r, h-.02), (r*.98, h), (.003, h+.001)], 26, B, ton=nu(I, c), irr=.02)
    if q['nappe']: I.nappe(lambda a, b: ((r*1.0*min(1, b*1.4)+.02*max(0, b-.72)*4+.012*math.sin(a*tau*9)*max(0, b-.72)*4)*math.cos(a*tau), (r*1.0*min(1, b*1.4)+.02*max(0, b-.72)*4+.012*math.sin(a*tau*9)*max(0, b-.72)*4)*math.sin(a*tau), h+.006-max(0, b-.72)*.75), 54, 12, TI, lambda a, b: C[cols[1]] if .86 < b < .93 or (b < .5 and int(a*54) % 9 == 0) else C[cols[0]])
    z = h+.009; P = lambda f, x, y, *a, **k: pose(I, f, x, y, z, *a, **k); k = q['dessus']
    if dessus: pose(I, dessus, 0, 0, z); return      # ce que la maison y pose, et rien d'autre
    if k == 'linge': __import__('rustique').linge_plie; P(__import__('rustique').linge_plie, -.05, .05, .26, .2, 3); P(O.bougie, .16, -.1, .1, .018); P(O.chope, -.12, -.16, 'gres', 'brun', .036, .08)
    if k == 'osselets': [I.boule((I.us(.09), I.us(.09), z+.012), (.013, .009, .011), CI, 1, ton=nu(I, 'creme')) for _ in range(5)]; P(O.chope, -.15, .1, 'gres', 'brun', .036, .08); P(O.bougie, .15, .12, .11, .018)
    if k == 'the': P(O.theiere, .02, .06, ('laiton', 'cuivre')[I.r.randint(0, 1)], .075); P(O.chope, -.14, -.08, 'creme', cols[1], .034, .06); P(O.chope, .13, -.11, 'creme', cols[1], .034, .06); P(O.assiette, -.12, .13, .075, 'creme', cols[1])
    if k == 'livres': P(O.pile_livres, -.08, .06, 5); P(O.livre_ouvert, .1, -.08, .26, .18, 'papier', O.lignes); P(O.bougie, .14, .13, .12, .018)
    if k == 'plante': P(O.pot_plante, 0, 0, .09, .13, 'terre', 'feuille', I.r.choice(('rouge_', 'souci', 'creme', 'lavande')), 1.2)
    if k == 'jeu': P(O.cartes, -.08, .05); P(O.des, .1, -.05); P(O.chope, .13, .12, 'gres', 'embleu', .036, .08); P(O.bougie, -.15, -.12, .09, .018)
    if k == 'fruits': P(O.bol, 0, 0, .13, .07, 'creme', cols[1], None); [I.boule((math.cos(i*2.4)*.055*(i > 0), math.sin(i*2.4)*.055*(i > 0), z+.07+.03*(i == 0)), .034, EM, 2, .03, ton=nu(I, ('rouge_', 'souci', '#a9b95a')[i % 3])) for i in range(6)]
    if k == 'bougies': [P(O.bougie, math.cos(i*2.1)*.09, math.sin(i*2.1)*.09, .08+.05*i, .02) for i in range(3)]
    if k == 'pain': P(O.planche_a_pain, 0, .0); P(O.pain, .0, .01, .2, .055); P(O.couteau, .02, -.13, rz=1.4)
def plante_u(I, fl=None):
    """une grande plante en pot, à hauteur d'homme ou presque"""
    q = O.unique(I, 'grande plante', pot=('terre', 'gres', 'embleu', 'emvert', 'creme'), forme=(0, 1, 2), f=('feuille', 'sauge', 'feuillef', '#8aa65a')); r = .17; I.tour([(r*.72, .001), (r*.98, .2), (r*1.08, .22), (r*1.08, .27), (r*.95, .275), (r*.88, .23), (.003, .22)], 20, MA if q['pot'] == 'terre' else EM, ton=nu(I, q['pot'])); I.tour([(r*.9, .235), (.003, .25)], 14, MA, ton=nu(I, 'brun'))
    if q['forme'] == 0: [I.tube(P_ := [(0, 0, .23), (math.cos(a)*.1, math.sin(a)*.1, .23+L*.6), (math.cos(a)*(.18+.1*L), math.sin(a)*(.18+.1*L), .23+L*.95)], .006, MA, nu(I, q['f']), 5, 2) or O.feuille(I, P_[2], (math.cos(a), math.sin(a), .15), .26, .15, q['f']) for a, L in [(i*2.4, I.r.uniform(.45, 1.05)) for i in range(13)]]
    if q['forme'] == 1: I.tube([(0, 0, .23), (.02, .01, .7), (0, 0, 1.05)], [.022, .017, .013], B, nu(I, 'brun'), 8, 2); [O.feuille(I, (math.cos(a)*rr*.35, math.sin(a)*rr*.35, z), (math.cos(a), math.sin(a), I.r.uniform(-.1, .7)), .12, .055, q['f']) for a, rr, z in [(i*2.4, .3*math.sqrt(I.r.random())+.05, 1.0+u(I, .24)) for i in range(95)]]; [I.boule((math.cos(i*2.4)*.17, math.sin(i*2.4)*.17, 1.0+u(I, .16)), .032, EM, 2, ton=nu(I, fl or 'souci')) for i in range(9)]
    if q['forme'] == 2: [I.nappe(lambda t, w: (math.cos(a)*(.03+L*.42*t**1.4)-math.sin(a)*(w-.5)*.05*(1-t**2), math.sin(a)*(.03+L*.42*t**1.4)+math.cos(a)*(w-.5)*.05*(1-t**2), .24+L*(t-.5*t**3)), 9, 2, MA, nu(I, q['f'], .85, 1.12)) for a, L in [(i*2.4, I.r.uniform(.6, 1.1)) for i in range(26)]]
def coussins_u(I, cols=('rouge_', 'creme', 'souci'), r=.6):
    """un coin par terre : un tapis rond, trois coussins, un livre, une bougie"""
    D.tapis_rond(I, r, tuple(cols)*2); [pose(I, O.coussin, math.cos(a)*r*.55, math.sin(a)*r*.55, .02, .4, .38, .13, cols[(i+1) % len(cols)], rz=a+u(I, .4)) for i, a in enumerate((.4, 2.5, 4.6))]; pose(I, O.livre_ouvert, .02, .03, .022, .26, .18, 'papier', O.lignes, rz=u(I, 2))
def debut(b, I, nom, porte, cibles=(), rez=0):
    """une maison d'une pièce : la salle, le passage de la porte, là où le héros doit pouvoir aller"""
    A = pieces_de(b, I, nom)[rez]; S = Vie(I, b, A); A.b = [q for q in A.b if q[3] != 'atre']; A.zones = [rect(porte-.8, porte+.8, -S.Y, -S.Y+1.2)]; A.cibles = [(porte, -S.Y+.8)]+list(cibles); return S, A, S.X, S.Y, S.H
W_ = (1, .8, .57)
def lampes(S, L_, r=.09, h=.3): [S.lampe(x, y, S.H-.29, e, h, r, c=W_) for x, y, e in L_]
def rends(S, *P_): S.fini(); return [(p, e*.75, c) for p, e, c in S.lum], list(P_)
def dos(I, l=2.6, h=2.2, c='chene', fams=('gres', 'boites', 'vides'), n=5):
    """le dos d'un grand meuble qui coupe une pièce : des planches, une tablette, et tout ce qu'on y a pendu"""
    m = max(5, int(l/.3)); [I.bloc((-l/2+l*(i+.5)/m, -.012, h/2), (l/m-.006, .024, h-.02), B, .007, (0, u(I, .004), 0), ton=nu(I, c, .86, 1.1)) for i in range(m)]; [I.bloc((0, -.032, z), (l-.03, .022, .1), B, .008, ton=nu(I, c, .75, .85)) for z in (h*.1, h*.9)]; pose(I, planche_pleine, -l*.25, -.026, h*.55, l*.44, .16, fams); pose(I, planche_pleine, l*.27, -.026, h*.7, l*.38, .15, fams); [pose(I, crochet_u, x, -.026, z) for x, z in [(-l/2+.2+(l-.4)*i/(n-1), h*(.87 if i % 2 == 0 else .4 if abs(-l/2+(l)*i/(n-1)) < 0 else .5)) for i in range(n)]]; V_.pose_dessin(I, D.tr(D.spirale(.0, c), 0, 0) if False else [], -.03)
