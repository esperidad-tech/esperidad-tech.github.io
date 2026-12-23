"""Remplit une pièce sans que rien ne se touche : chaque meuble réserve sa place avant d'être dessiné.
Règles : jamais de meuble haut ni d'objet accroché devant une fenêtre, l'entrée, l'âtre et l'escalier restent libres, et on peut toujours marcher de la porte à l'âtre et à l'escalier."""
import math, random
from mathutils import Matrix, Vector
from shapely.geometry import Polygon, Point, box
from shapely.affinity import affine_transform
from shapely.ops import unary_union
from shapely.prepared import prep
from catalogue import MUR, LIBRE, MURAL, PLAFOND, PETIT, SOL
import catalogue2
BAS = ('boite', 'panier', 'pot', 'livres', 'bottes', 'courge', 'petit coffret', 'pile de linge', 'petit tonnelet', 'bouteille', 'pot', 'panier')
T, R = Matrix.Translation, Matrix.Rotation
PARTERRE = ('chaussons', 'cruchon et bol', 'balai et pelle', 'gros coussin', 'boulette de papier', 'cagette vide', 'pelote', 'panier de pain')
MANQUE = []
class Piece:
    def __init__(s, I, nom, contour, murs, z, haut, poutres, graine):
        s.I, s.nom, s.c, s.murs, s.z, s.haut, s.poutres = I, nom, contour, murs, z, haut, poutres; s.r = random.Random(graine); s.b = []; s.zones = []; s.cibles = []; s.tops = []; s.bas = []; s.compte = 0; s.reste = None; s.faits = {}; s.muet = False; s.pp = []; s.bas_t = []; s.meubles = []; s.att = []
    def bloque(s, p, z0, z1, nom='mur'): s.b.append((p, z0, z1, nom))
    def zone(s, p): s.zones.append(p)          # on y marche, on n'y pose rien
    def libre(s, p, z0, z1, m=.012, zones=True, dehors=False):
        q = p.buffer(m, join_style=2)
        if not dehors and not s.c.buffer(.004).contains(p): return False
        if zones and z0 < 1.9 and any(q.intersects(k) for k in s.zones): return False
        return not any(z0 < b[2]-.001 and z1 > b[1]+.001 and q.intersects(b[0]) for b in s.b)
    def passe(s, p, z0, z1):
        """peut-on encore marcher partout où il faut ? (un héros fait 68 cm de large)"""
        if z1 < .3 or z0 > 1.75 or not s.cibles: return True
        o = [b[0] for b in s.b if b[2] > .3 and b[1] < 1.75]+[p]; f = s.c.buffer(-.33).difference(unary_union(o).buffer(.33)); g = [k for k in (f.geoms if hasattr(f, 'geoms') else [f]) if not k.is_empty]
        d = [min(range(len(g)), key=lambda i: g[i].distance(Point(c))) if g else -1 for c in s.cibles]; return bool(g) and len(set(d)) == 1 and all(g[d[0]].distance(Point(c)) < .3 for c in s.cibles)
    def dessine(s, a, M, *arg):
        with s.I.dans(M), s.I.obj(a['nom']): a['f'](s.I, s.r, *arg)
        s.compte += 1
    @staticmethod
    def emprise(M, x0, x1, y0, y1): return Polygon([(M @ Vector((x, y, 0))).to_2d() for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    def dessus(s, a, M, z, trous=(), xm=0):
        for x0, x1, y0, y1, zz, h in (a['dessus']() if a.get('dessus') else []): 
            if trous and zz > .6 and y1 > -.2 and y1-y0 > .3: y1 = -.2
            s.tops.append((M, x0, x1, y0, y1, zz, h))
        for t in a.get('sous', ()): s.bas_t.append((M, *t))
    def rate(s, nom):
        if not s.muet: MANQUE.append((s.nom, nom))
        return False
    def mur(s, nom, n=1, sur=None, x=None, essais=90):
        a = MUR[nom]; l, p, h = a['dim']; ok = True
        for _ in range(n):
            for k in range(essais):
                m = s.r.choice([q for q in s.murs if sur is None or q['nom'] in sur]); L = m['L']
                if L < l+.02: continue
                u = x if x is not None and k == 0 else s.r.choice((-L/2+l/2+.18, L/2-l/2-.18)) if s.r.random() < .5 and L > l+.3 else s.r.uniform(-L/2+l/2+.01, L/2-l/2-.01)
                tr = [t for t in m['trous'] if t[0]-(.2 if t[2] > .3 else .34) < u+l/2 and t[1]+(.2 if t[2] > .3 else .34) > u-l/2]
                if any(h > t[2]-.12 for t in tr): continue
                M = m['M'] @ T((u, -.036, s.z+.006)); q = s.emprise(M, -l/2, l/2, -p, 0)
                if any(q.intersects(k_[0]) for k_ in s.bas): continue
                if s.libre(q, 0, h) and s.passe(q, 0, h): s.bloque(q, 0, h, nom); s.meubles.append(q); s.dessine(a, M); s.dessus(a, M, s.z, tr); s.faits[nom] = s.faits.get(nom, 0)+1; break
            else: ok = s.rate(nom)
        return ok
    def milieu(s, nom, n=1, x=None, y=None, a=None, essais=140, pres=None):
        it = LIBRE[nom]; ok = True; l, p, h = it['dim']; X0, Y0, X1, Y1 = s.c.bounds
        for i in range(n):
            for k in range(essais):
                an = a if a is not None else s.r.choice((0, 90, 180, 270))+s.r.uniform(-9, 9); j = min(1, k/40)
                cx = s.r.uniform(X0+.3, X1-.3) if x is None else x+s.r.uniform(-1, 1)*j; cy = s.r.uniform(Y0+.3, Y1-.3) if y is None else y+s.r.uniform(-1, 1)*j*.6
                M = T((cx, cy, s.z+.006)) @ R(math.radians(an), 4, 'Z'); q = s.emprise(M, -l/2, l/2, -p/2, p/2)
                if any(q.intersects(k_[0]) for k_ in s.bas): continue
                if s.libre(q, 0, h, .03) and s.passe(q, 0, h): s.bloque(q, 0, h, nom); s.meubles.append(q); s.dessine(it, M); s.dessus(it, M, s.z); s.faits[nom] = s.faits.get(nom, 0)+1; break
            else: ok = s.rate(nom)
        return ok
    def tapis(s, l, p, x, y, a=0, m='Volet rouge'):
        from mobilier import tapis
        if x is not None: s.att.append((l, p, a, m)); return
        l0 = s.vide(); x, y = l0[1], l0[2]
        for k in (1, .85, .7, .55):
            M = T((x, y, s.z)) @ R(math.radians(a), 4, 'Z'); q = s.emprise(M, -l*k/2, l*k/2, -p*k/2, p*k/2)
            if s.libre(q, 0, .03, .02, zones=False):
                with s.I.dans(M), s.I.obj('tapis'): tapis(s.I, 0, 0, 0, l*k, p*k, m, .002)
                s.bas.append((q, .034)); s.b.append((q, 0, .001, 'tapis')); return
    def mural(s, nom, n=1, sur=None, essais=90, z=None):
        a = MURAL[nom]; l, p, h, z0 = a['dim']; ok = True
        for _ in range(n):
            for k in range(essais):
                m = s.r.choice([q for q in s.murs if sur is None or q['nom'] in sur]); L = m['L']
                if L < l+.1: continue
                u = s.r.uniform(-L/2+l/2+.04, L/2-l/2-.04); zz = (z if z is not None else z0)+s.r.uniform(-.06, .06)*(k > 0)+(s.r.uniform(0, .35) if k > 30 else 0)
                if zz+h > s.haut-.36 or any(t[0]-(.2 if t[2] > .3 else .34) < u+l/2 and t[1]+(.2 if t[2] > .3 else .34) > u-l/2 and t[2]-.16 < zz+h and t[3]+.3 > zz for t in m['trous']): continue
                M = m['M'] @ T((u, -.004, s.z+zz)); q = s.emprise(M, -l/2, l/2, -p, 0)
                if s.libre(q, zz-.12, zz+h+.03, .03, zones=zz < 1.2 and p > .15): s.bloque(q, zz-.12, zz+h, nom); s.dessine(a, M); s.dessus(a, M, s.z); s.faits[nom] = s.faits.get(nom, 0)+1; break
            else: ok = s.rate(nom)
        return ok
    def pendu(s, nom, n=1, essais=60, bas=1.86, pres=None):
        a = PLAFOND[nom]; rr, lg = a['dim']
        for _ in range(n):
            for k in range(essais):
                x, y0, y1, zb = s.r.choice(s.poutres) if nom != 'lustre' or k > 30 else s.r.choice(sorted(s.poutres, key=lambda t: abs(t[0]-s.c.centroid.x))[:max(1, len(s.poutres)//2)]); y = s.r.uniform(y0+rr+.05, y1-rr-.05) if y1-y0 > 2*rr+.1 else (y0+y1)/2; q = Point(x, y).buffer(rr, 6); b = zb-lg
                if s.libre(q, max(0, b), zb-.01, .01, zones=b < 1.8) and (b > max(bas, 2.3) or not any(q.intersects(k) for k in s.zones)) and (b > bas or s.passe(q, b, zb)): s.bloque(q, b, zb-.01, nom); s.dessine(a, T((x, y, s.z+zb)) @ R(s.r.uniform(0, 6.28), 4, 'Z') if nom not in ('chandelles', 'echarpes') else T((x, y, s.z+zb)) @ R(s.r.choice((0, 1.571)), 4, 'Z')); break
            else: s.rate(nom)
    def garnir(s, quoi, dens=1.0):
        """pose les petites choses sur tout ce qui a un dessus"""
        quoi = tuple(quoi)+s.quoi_plus
        if s.reste: s.comble(*s.reste)
        for l_, p_, a_, m_ in s.att+[(1.7, 1.2, 90, s.r.choice(('Volet rouge', 'Volet bleu', 'Lavande', 'Automne', 'Volet vert')))]*(s.c.area > 26 and s.parterre is PARTERRE): s.tapis(l_, p_, None, None, a_, m_)
        for m in s.murs:            # le rebord des fenêtres
            for t in m['trous']:
                if .6 < t[2] < 1.5 and t[1]-t[0] < 1.2 and s.rebord: s.tops.append((m['M'], t[0]+.13, t[1]-.13, -.128, -.008, s.z+t[2]+.012, .26))
        s.pose_dessus(quoi, s.tops, dens); s.pose_dessus(s.dessous, s.bas_t, .5)
    parterre = PARTERRE; rebord, dessous, quoi_plus = True, BAS, ('petit coffret', 'petit pot fleuri')
    def pose_dessus(s, quoi, tops, dens):
        for M, x0, x1, y0, y1, z, h in tops:
            pris = []; garde = s.__dict__.setdefault('garde', []); L, P = x1-x0, y1-y0; n = int(L*max(P, .16)*34*dens)+3
            for _ in range(n*4):
                a = PETIT[s.r.choice(quoi if P > .13 else REBORD)]; rr, hh = a['dim']
                if hh > h or rr*2 > P+.03: continue
                x = s.r.uniform(x0+rr, x1-rr) if L > 2*rr else None; y = s.r.uniform(y0+rr, y1-rr) if P > 2*rr else (y0+y1)/2
                if x is None or any(math.hypot(x-p[0], y-p[1]) < rr+p[2]+.008 for p in pris): continue
                Q = M @ T((x, y, z+.002)); w = Q.translation; q = Point(w.x, w.y).buffer(rr, 6)
                if any(w.z-s.z < b[2]-.001 and w.z-s.z+hh > b[1]+.001 and q.intersects(b[0]) and b[3] in ACCROCHE for b in s.b): continue
                if any(k_ != id(pris) and w.z-s.z < z1 and w.z-s.z+hh > z0 and q.intersects(p) for k_, p, z0, z1 in s.pp): continue
                s.pp.append((id(pris), q, w.z-s.z, w.z-s.z+hh)); garde.append(pris); pris.append((x, y, rr)); s.dessine(a, Q @ R(s.r.uniform(-.9, .9) if rr > .12 else s.r.uniform(0, 6.28), 4, 'Z')); 
                if len(pris) >= n: break
    def vide(s):
        o = unary_union([b[0] for b in s.b if (b[2] > .3 and b[1] < 1.75) or b[3] == 'tapis']+s.zones); l = s.c.difference(o); X0, Y0, X1, Y1 = s.c.bounds; return max(((l.boundary.distance(p), p.x, p.y) for i in range(26) for j in range(26) for p in [Point(X0+(i+.5)*(X1-X0)/26, Y0+(j+.5)*(Y1-Y0)/26)] if l.contains(p)), default=(0, 0, 0))
    def comble(s, murs, milieux, muraux):
        """tant qu'il reste un mur nu ou un grand vide, on y met quelque chose du même thème"""
        s.muet = True; s.reste = None
        for k in range(26):
            c = sorted(murs, key=lambda n: s.faits.get(n, 0)+s.r.random()*.9)
            if not any(s.mur(n, essais=24) for n in c[:4]) and not any(s.mur(n, essais=24) for n in c[4:]): break
        for k in range(14):
            m = s.vide()
            if m[0] < .86: break
            if not any(s.milieu(n, x=m[1], y=m[2], a=a, essais=14) for n in sorted(milieux, key=lambda n: s.faits.get(n, 0)+s.r.random()*.5) for a in (0, 90)): break
        for k in range(14):
            c = sorted(muraux, key=lambda n: s.faits.get(n, 0)+s.r.random()*.9)
            if not any(s.mural(n, essais=40) for n in c): break
        s.muet = False
    def desordre(s, quoi, n=12, essais=50):
        """le bazar par terre : plutôt le long des murs et au pied des meubles"""
        dur = unary_union([b[0] for b in s.b if b[1] < .1 and b[2] > .3]+[s.c.exterior.buffer(.01)]); X0, Y0, X1, Y1 = s.c.bounds; bord = s.c.exterior; dedans_ = s.c.buffer(-.034)
        n = max(n, int(s.c.area*.75)) if n > 8 else n; leg = [q for q in quoi if SOL[q]['dim'][1] < .29]+list(s.parterre); n2 = int(s.c.area*1.15) if n > 8 else 0; plats = [q for q in ('petit tapis', 'peau de bete', 'petit tapis') if n > 8 and s.parterre is PARTERRE]
        for i in range(-len(plats)-int(s.c.area/14)*bool(plats), n+n2):
            nom = s.r.choice(plats) if i < 0 else s.r.choice(quoi) if i < n else s.r.choice(leg); a = SOL[nom]; rr, h = a['dim']
            for k in range(essais):
                if s.meubles and i >= 0 and k < essais*.7:       # d'abord au pied d'un meuble
                    e_ = s.r.choice(s.meubles).buffer(rr+s.r.uniform(.02, .1), join_style=1).exterior; p = e_.interpolate(s.r.random()*e_.length)
                else: p = Point(s.r.uniform(X0+rr, X1-rr), s.r.uniform(Y0+rr, Y1-rr))
                q = p.buffer(rr, 8)
                if dur.distance(p) > rr+.14+(.5 if h < .1 else 0)+(9 if i < 0 else 0) or (a['nom'] in LOURD and bord.distance(p) > rr+.75 and not k < essais*.7) or not dedans_.contains(q) or not s.libre(q, 0, h, .008): continue
                dz = 0
                sur_t = [k_ for k_ in s.bas if q.intersects(k_[0])]
                if sur_t:
                    if i < 0 or not sur_t[0][0].contains(q): continue
                    dz = sur_t[0][1]
                if not s.passe(q, 0, h): continue
                s.bloque(q, 0, h, a['nom']); s.dessine(a, T((p.x, p.y, s.z+dz+.006)) @ R(s.r.uniform(0, 6.28), 4, 'Z')); break
REBORD = ('petit pot fleuri', 'petit pot fleuri', 'bougie', 'fiole', 'encrier et plume')
ACCROCHE = set(MURAL) | set(PLAFOND)
LOURD = {'caisse', 'sac', 'sac ouvert', 'tonnelet', 'buches', 'corbeille', 'grande plante', 'seau', 'cruche', 'pile de livres', 'charbon', 'lingots', 'tas de linge', 'bottes au sol', 'arrosoir', 'citrouille', 'pot casse'}

def rect(x0, x1, y0, y1): return box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
def murs_rect(w, d, O, noms='avgd'):
    a = dict(v=(0, d/2, 0, w), a=(0, -d/2, 180, w), d=(w/2, 0, -90, d), g=(-w/2, 0, 90, d)); return [dict(nom=n, L=a[n][3], M=T((a[n][0], a[n][1], 0)) @ R(math.radians(a[n][2]), 4, 'Z'), trous=[(-t[0]-t[2]/2, -t[0]+t[2]/2, t[1], t[1]+t[3]) for t in O.get(n, ())]) for n in noms]
def pieces_de(b, I, graine):
    """les pièces d'une maison faite avec maison() : le bas, et l'étage s'il y en a un"""
    w, d = b['wi'], b['di']; H = b['H']; e = b['etage']; q = {'d':1, 'g':-1}.get(b['cc'], 0); n = max(3, round(w/.95)); n2 = max(2, round(w/2.2)+1); ty = d/2-.52; ex = b['ex']; dsi = b['dsi']
    coins = lambda P, dd: [P.bloque(rect(a*w/2, a*(w/2-.165), c*dd/2, c*(dd/2-.165)), 0, 9, 'poteau') for a in (-1, 1) for c in (-1, 1)]
    cx = q*(w/2-.42); solives = [(-w/2+.12+(w-.24)*i/(n-1), -d/2+.1, (ty-.65 if ex else d/2-.1), H-.29) for i in range(1, n-1)]
    entraits = lambda dd, zz: [(x, -dd/2+.1, dd/2-.1, zz-.15) for x in [-w/2+.14+(w-.28)*i/(n2-1) for i in range(1, n2-1)] if not (q and abs(x-cx) < .75)]
    A = Piece(I, b['nom'], rect(-w/2, w/2, -d/2, d/2), murs_rect(w, d, b['O']), 0, H, solives if e else entraits(d, b['top']) or [(0, -d/2+.3, d/2-.3, b['top']+b['rise']-.45)], graine); av = -d/2
    if b['porte'] is not None: x = b['porte']; A.zone(rect(x-.95, x+.95, av, av+1.5)); A.cibles.append((x, av+.9))
    for t in b['O']['a']+b['O']['v']+b['O']['g']+b['O']['d']:
        if t[1] < 0 and t[2] != 1.15:
            if t in b['O']['a']: A.zone(rect(t[0]-t[2]/2, t[0]+t[2]/2, av, av+1.0)); A.cibles.append((t[0], av+.7))
            elif t in b['O']['g']: A.zone(rect(-w/2, -w/2+.9, -t[0]-.55, -t[0]+.55)); A.cibles.append((-w/2+.6, -t[0]))
    coins(A, d)
    if q: A.bloque(rect(q*w/2, q*(w/2-1.18), .1-.9, .1+.9), 0, H+3, 'atre'); A.zone(rect(q*(w/2-1.18), q*(w/2-1.65), -.4, .6)); A.cibles.append((q*(w/2-1.55), .1))
    if ex: xs = ex*(w/2-b['el']); A.bloque(rect(xs-ex*.2, ex*(w/2-b['pal']), ty-.62, d/2), 0, H, 'escalier'); A.zone(rect(xs-ex*.2, xs-ex*.95, ty-.5, d/2)); A.cibles.append((xs-ex*.6, ty-.05))
    r = [A]
    if e:
        U = Piece(I, b['nom']+' (étage)', rect(-w/2, w/2, -dsi/2, dsi/2), murs_rect(w, dsi, {k:[(t[0], t[1]-H, t[2], t[3]) for t in v] for k, v in b['U'].items()}), H+.006, b['H2'], entraits(dsi, b['H2']) or [(0, -.5, .5, b['H2'])], graine+'h')
        coins(U, dsi)
        if q: U.bloque(rect(q*w/2, q*(w/2-.8), .1-.5, .1+.5), 0, 9, 'conduit')
        if ex: U.bloque(rect(ex*(w/2-b['pal']+.03), ex*(w/2-b['pal']-2.9), ty-.63, dsi/2), 0, 1.05, 'tremie'); U.zone(rect(ex*w/2, ex*(w/2-b['pal']), ty-.8, dsi/2)); U.cibles.append((ex*(w/2-.5), ty-.35))
        else: U.cibles.append((0, 0))
        r.append(U)
    return r

def boiseries(b, I, rideau=True):
    """plinthes, poteaux d'angle, lisse sous le plafond et rideaux : ce qui finit proprement les murs de l'intérieur"""
    w, d = b['wi'], b['di']; q = {'d':1, 'g':-1}.get(b['cc'], 0); ex = b['ex']; terre = b.get('sol') == 'Terre battue'; et = I.r.choice(('Volet rouge', 'Volet bleu', 'Volet vert', 'Lavande', 'Tissu', 'Automne'))
    for dd, z, H, O, bas in ((d, 0, b['H'], b['O'], 1),)+(((b['dsi'], b['H']+.006, b['H2'], {k:[(t[0], t[1]-b['H'], t[2], t[3]) for t in v] for k, v in b['U'].items()}, 0),) if b['etage'] else ()):
        for a in (-1, 1):
            for c in (-1, 1): I.poutre((a*(w/2-.055), c*(dd/2-.055), z), (a*(w/2-.055), c*(dd/2-.055), z+H-(.12 if bas and b['etage'] else -.02)), .13, .13, 'Bois', .02)
        for m in murs_rect(w, dd, O):
            L = m['L']; c = m['nom']; cou = [(t[0], t[1]) for t in m['trous'] if t[2] < .2]
            if q and c == b['cc']: u = -.1 if c == 'd' else .1; e = .8 if bas else .45; cou.append((u-e, u+e)) if bas else cou.append((u-e, u+e))
            if ex and c == 'v' and bas: xs = ex*(w/2-b['el']); cou.append((min(xs-ex*.15, ex*(w/2-b['pal'])), max(xs-ex*.15, ex*(w/2-b['pal']))))
            p = -L/2+.13
            with I.dans(m['M'] @ T((0, 0, z))):
                for u, v in sorted(cou)+[(L/2-.13, 9)]:
                    if u-p > .06: I.bloc(((p+u)/2, -.013, .075), (u-p, .03, .15), 'Bois' if not terre else 'Pierre', .008, ton=I.ton(.85, 1))
                    p = max(p, v)
                for t in m['trous']:
                    if t[2] < .4 or not rideau: continue
                    I.rond((t[0]-.09, -.05, t[3]+.09), (t[1]+.09, -.05, t[3]+.09), .014, n=6, mat='Bois'); 
                    for s_ in (-1, 1): e = t[0] if s_ < 0 else t[1]; I.bloc((e+s_*.015, -.05, (t[2]+t[3])/2+.02), (.15, .045, t[3]-t[2]+.1), et, .02, haut=(.85, 1), ton=I.ton(.9, 1.05))
