"""La décoration : ce que les gens de Brumeval ont peint, tissé, forgé et accroché chez eux. Chaque pièce a la sienne."""
import math
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree
from shapely.geometry import Polygon
import objets as O
from objets import C, nu, mel, u, B, P, EN, CU, TI, OS, ME, PA, MA, EM, CI, VE, FE, LI
T, R, tau = Matrix.Translation, Matrix.Rotation, math.tau
# ------------------------------------------------------------------ le pinceau : on peint sur ce qui existe déjà (mur, poutre, meuble)
class Pinceau:
    def __init__(s, I, noms=('#enduit',)):
        s.I = I
        if noms is None:            # tout ce qui n'a pas de nom : l'escalier, le plancher de l'étage
            pris = set(); [pris.update(range(o[3], o[4])) for o in I.objs]; F = [f[0] for i, f in enumerate(I.f) if i not in pris]
        else: F = [f[0] for n, a, v1, b, f1 in I.objs if n in noms for f in I.f[b:f1]]
        ids = sorted({i for f in F for i in f}); m = {i:j for j, i in enumerate(ids)}; s.b = BVHTree.FromPolygons([I.v[i] for i in ids], [[m[i] for i in f] for f in F]) if F else None
    def __call__(s, M, dessin, usure=.12, portee=.2, e=.0018, fond='platre', pli=.035):
        """dessin = [(points (x, z), couleur)], vu de face ; M = repère du mur (x à droite, z en haut, -y vers la pièce)"""
        if not s.b or s.I.terre and not getattr(s, 'garde', False): return 0        # pas de murs peints chez les gens du village
        I = s.I; W = I.T @ M; d = (W.to_3x3() @ Vector((0, 1, 0))).normalized(); vs, fs, tn = [], [], []; av = I.T; mis = []
        for pts, c in dessin:
            q = []
            for x, z in pts:
                h = s.b.ray_cast(W @ Vector((x, -portee, z)), d, portee*2)
                if h[0] is None: q = None; break
                q.append(h[0])
            if not q or max((a-q[0]).dot(d) for a in q)-min((a-q[0]).dot(d) for a in q) > pli: continue
            p = Polygon(pts); p = p if p.is_valid else p.buffer(0); bb = p.bounds; k = 0        # la couche : au-dessus de tout ce qu'on recouvre
            for bb2, p2, k2 in mis:
                if k2 >= k and bb[0] < bb2[2] and bb2[0] < bb[2] and bb[1] < bb2[3] and bb2[1] < bb[3] and p.intersection(p2).area > 2e-6: k = k2+1
            mis.append((bb, p, k)); n = len(vs); vs += [v-d*(e+k*.0008) for v in q]; fs.append(list(range(n, n+len(q)))); tn.append(nu(I, mel(c, fond, I.r.uniform(0, usure*2)), .93, 1.05))
        if fs:
            I.T = Matrix.Identity(4)
            with I.obj('#peinture'): I.ajoute(vs, fs, MA, tn)
            I.T = av
        return len(fs)
# ------------------------------------------------------------------ les motifs : des listes (points, couleur)
def tr(L, x=0, z=0, a=0, k=1, mir=1): c, s = math.cos(a), math.sin(a); return [([(x+k*(p*mir*c-q*s), z+k*(p*mir*s+q*c)) for p, q in P_], col) for P_, col in L]
def rond(x, z, r, c, n=9, rz=None): return [([(x+math.cos(i/n*tau)*r, z+math.sin(i/n*tau)*(rz or r)) for i in range(n)], c)]
def petale(x, z, L, l, a, c): f = [(0, 0), (.22, .36), (.5, .5), (.78, .34), (1, 0), (.78, -.34), (.5, -.5), (.22, -.36)]; ca, sa = math.cos(a), math.sin(a); return [([(x+p*L*ca-q*l*sa, z+p*L*sa+q*l*ca) for p, q in f], c)]
def lisse(pts, n=5):
    P_ = [Vector(p) for p in pts]; o = []
    for i in range(len(P_)-1):
        a, b, c, d = P_[max(0, i-1)], P_[i], P_[i+1], P_[min(len(P_)-1, i+2)]; o += [.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in [k/n for k in range(n)]]
    return o+[P_[-1]]
def trait(pts, l, c, n=5, l1=None):
    q = lisse(pts, n) if n > 1 else [Vector(p) for p in pts]; m = len(q); N = []; l1 = l if l1 is None else l1
    for i in range(m): d = (q[min(m-1, i+1)]-q[max(0, i-1)]).normalized(); w = (l+(l1-l)*i/(m-1))/2; N.append(((q[i].x-d.y*w, q[i].y+d.x*w), (q[i].x+d.y*w, q[i].y-d.x*w)))
    return [([N[i][1], N[i+1][1], N[i+1][0], N[i][0]], c) for i in range(m-1)]
def fleur(r=.06, c='rouge_', k='jaune', n=6, a=.2, l=.7): return sum((petale(math.cos(a+i/n*tau)*r*.18, math.sin(a+i/n*tau)*r*.18, r*.85, r*l, a+i/n*tau, c) for i in range(n)), [])+rond(0, 0, r*.27, k)
def tulipe(r=.07, c='rouge_', c2='souci'): return petale(0, -r*.5, r*1.6, r*.7, math.pi/2+.42, c)+petale(0, -r*.5, r*1.6, r*.7, math.pi/2-.42, c)+petale(0, -r*.5, r*1.45, r*.62, math.pi/2, c2)
def lavande(h=.4, c='lavande', f='sauge'): return trait([(0, 0), (.01*h, h*.5), (0, h)], h*.022, f, 4)+petale(0, h*.1, h*.4, h*.07, 1.1, f)+petale(0, h*.08, h*.36, h*.07, 2.1, f)+sum((petale(0, h*(.55+.065*i), h*.09, h*.055, math.pi/2+s*.75, c) for i in range(7) for s in (-1, 1)), [])
def brin(h=.4, c='feuillef', n=5, l=.3, fl=None): return trait([(0, 0), (.03*h, h*.35), (-.02*h, h*.7), (0, h)], h*.02, c, 4)+sum((petale(0, h*(.14+.74*i/n), h*l*(1-.5*i/n), h*l*.42*(1-.4*i/n), math.pi/2+s*(1.05-.25*i/n), c) for i in range(n) for s in (-1, 1)), [])+(tr(fl, 0, h) if fl else petale(0, h*.94, h*.18, h*.08, math.pi/2, c))
def coeur(r=.05, c='rouge_'): return [([(0, -r), (r*.75, -r*.2), (r, r*.35), (r*.72, r*.8), (r*.3, r*.75), (0, r*.35), (-r*.3, r*.75), (-r*.72, r*.8), (-r, r*.35), (-r*.75, -r*.2)], c)]
def losange(l, h, c): return [([(-l/2, 0), (0, -h/2), (l/2, 0), (0, h/2)], c)]
def etoile(r, c='jaune', n=5, k=.42, a=math.pi/2): return [([(math.cos(a+i/n*math.pi)*(r if i % 2 == 0 else r*k), math.sin(a+i/n*math.pi)*(r if i % 2 == 0 else r*k)) for i in range(2*n)], c)]
def soleil(r=.2, c='souci', c2='jaune', n=14): return sum(([([(math.cos(i/n*tau-.11)*r*.62, math.sin(i/n*tau-.11)*r*.62), (math.cos(i/n*tau+(.13 if i % 2 else 0))*r*(1 if i % 2 else .88), math.sin(i/n*tau+(.13 if i % 2 else 0))*r*(1 if i % 2 else .88)), (math.cos(i/n*tau+.11)*r*.62, math.sin(i/n*tau+.11)*r*.62)], c if i % 2 else c2)] for i in range(n)), [])+rond(0, 0, r*.55, c2, 18)+rond(0, 0, r*.46, c, 16)+rond(-r*.17, r*.09, r*.05, 'brun')+rond(r*.17, r*.09, r*.05, 'brun')+trait([(-r*.2, -r*.12), (0, -r*.22), (r*.2, -r*.12)], r*.04, 'brun', 5)
def lune(r=.15, c='creme'): n = 12; e = [(math.cos(math.pi/2+i/n*math.pi)*r, math.sin(math.pi/2+i/n*math.pi)*r) for i in range(n+1)]; j = [(math.cos(math.pi/2+i/n*math.pi)*r*.55, math.sin(math.pi/2+i/n*math.pi)*r) for i in range(n+1)]; return [([e[i], e[i+1], j[i+1], j[i]], c) for i in range(n)]
def papillon(r=.06, c='embleu', c2='souci'): return petale(0, 0, r, r*.8, .6, c)+petale(0, 0, r, r*.8, math.pi-.6, c)+petale(0, 0, r*.7, r*.6, -.6, c2)+petale(0, 0, r*.7, r*.6, math.pi+.6, c2)+petale(0, -r*.45, r*.9, r*.16, math.pi/2, 'brun')
def oiseau(r=.09, c='embleu', v='rouge_'): return petale(-r*.9, 0, r*1.8, r*.85, .12, c)+petale(-r*.35, -r*.12, r*1.0, r*.45, .2, v)+petale(-r*1.6, -r*.22, r*.95, r*.26, .22, c)+petale(-r*1.6, -.02*r, r*.95, r*.22, .0, 'marine')+rond(r*.85, r*.3, r*.3, c)+[([(r*1.1, r*.38), (r*1.42, r*.26), (r*1.1, r*.2)], 'souci')]+rond(r*.93, r*.37, r*.055, 'creme', 6)+petale(-r*.35, r*.05, r*.85, r*.4, 2.5, 'marine')
def spirale(r=.08, c='brun', t=1.6, l=.012, s=1): n = 16; return trait([(s*math.cos(i/n*t*tau)*r*(1-i/n*.85), math.sin(i/n*t*tau)*r*(1-i/n*.85)) for i in range(n+1)], l, c, 2, l*.5)
def epi(h=.35, c='jaune'): return trait([(0, 0), (.02*h, h*.5), (.05*h, h)], h*.02, c, 4)+sum((petale(.03*h, h*(.5+.07*i), h*.12, h*.05, math.pi/2+s*.55, c) for i in range(7) for s in (-1, 1)), [])
def houblon(r=.05, c='sauge'): return sum((petale((j-(k-1)/2)*r*.42, r*(.9-.36*i), r*.62, r*.5, -math.pi/2+(j-(k-1)/2)*.35, nuance) for i, k, nuance in ((0, 1, 'feuille'), (1, 2, c), (2, 3, 'feuille'), (3, 2, c), (4, 1, 'feuille')) for j in range(k)), [])
def chope(h=.12, c='miel'): return [([(-h*.35, 0), (h*.35, 0), (h*.33, h*.85), (-h*.33, h*.85)], c)]+trait([(h*.33, h*.7), (h*.62, h*.62), (h*.6, h*.25), (h*.33, h*.16)], h*.09, c, 4)+sum((rond(-h*.28+.19*h*i, h*.9, h*.13, 'creme', 8) for i in range(4)), [])+[([(-h*.35, h*.2), (h*.35, h*.2), (h*.35, h*.28), (-h*.35, h*.28)], 'brun')]
def chaudron(h=.4): return trait([(-h*.4, h*.55), (0, h*1.05), (h*.4, h*.55)], h*.04, 'charbon', 8)+[([(math.cos(a)*h*.55, h*.3+math.sin(a)*h*.34) for a in [math.pi+i/12*math.pi for i in range(13)]]+[(h*.46, h*.52), (-h*.46, h*.52)], 'charbon')]+[([(-h*.56, h*.5), (h*.56, h*.5), (h*.52, h*.59), (-h*.52, h*.59)], 'fer')]+trait([(h*.12, h*.5), (h*.05, h*.36), (h*.15, h*.24), (h*.06, h*.08)], h*.03, 'souci', 1, h*.008)+sum((petale(x*h, -h*.12, h*k, h*.13, math.pi/2, c) for x, k, c in ((-.34, .2, 'souci'), (-.14, .27, 'rouge_'), (.06, .2, 'souci'), (.26, .26, 'rouge_'), (.4, .16, 'souci'))), [])
def flamme(h=.3): return petale(0, 0, h, h*.5, math.pi/2, 'rouge_')+petale(-h*.12, 0, h*.7, h*.32, math.pi/2+.18, 'souci')+petale(h*.13, 0, h*.62, h*.3, math.pi/2-.2, 'souci')+petale(0, h*.02, h*.42, h*.2, math.pi/2, 'jaune')
def marteaux(h=.4, c='charbon'): L = trait([(0, 0), (0, h)], h*.07, 'brun', 1)+[([(-h*.2, h*.86), (h*.24, h*.86), (h*.24, h*1.08), (-h*.12, h*1.08), (-h*.2, h*1.0)], c)]; return tr(L, h*.36, 0, .72)+tr(L, -h*.36, 0, -.72, 1, -1)
def fer_cheval(r=.1, c='charbon'): n = 14; return trait([(math.cos(-.95+i/n*(math.pi+1.9))*r, math.sin(-.95+i/n*(math.pi+1.9))*r*1.12) for i in range(n+1)], r*.36, c, 1)+sum((rond(math.cos(-.5+i/6*(math.pi+1))*r, math.sin(-.5+i/6*(math.pi+1))*r*1.12, r*.06, 'creme', 6) for i in range(7)), [])
def vase(h=.3, c='embleu', c2='creme'): return [([(-h*.2, 0), (h*.2, 0), (h*.34, h*.3), (h*.3, h*.62), (h*.13, h*.82), (h*.2, h), (-h*.2, h), (-h*.13, h*.82), (-h*.3, h*.62), (-h*.34, h*.3)], c)]+trait([(-h*.33, h*.36), (-h*.15, h*.42), (0, h*.35), (h*.15, h*.42), (h*.33, h*.36)], h*.045, c2, 4)+tr(fleur(h*.1, c2, 'souci', 6), 0, h*.58)
def grand_bouquet(h=1.2, l=1.0, vs=('embleu', 'creme'), fl=('rouge_', 'souci', 'lavande', 'camo', 'embleu'), f='feuillef'):
    """l'arbre de vie des vieilles maisons : un vase, et des tiges qui s'ouvrent des deux côtés"""
    z0 = h*.24; L = []
    for s in (-1, 1):
        for i, (x, z, r) in enumerate(((.42, .42, .055), (.47, .68, .06), (.3, .86, .055), (.2, .56, .045))): px, pz = s*x*l, z*h; L += trait([(0, z0), (s*x*l*.35, z0+(pz-z0)*.62), (px*.85, pz+(.03*h if i % 2 else -.04*h)), (px, pz)], .014, f, 6); L += sum((petale(s*x*l*k, z0+(pz-z0)*(k**.7), .085*h, .04*h, (math.pi/2-s*(.2+1.2*q)), f if q else 'sauge') for k in (.3, .5, .72) for q in (0, 1)), []); L += tr(fleur(r*h, fl[i], fl[(i+1) % len(fl)], 7 if i % 2 else 6), px, pz) if i != 2 else tr(tulipe(r*h*1.25, fl[2], fl[1]), px, pz, -s*.4)
        L += trait([(0, z0), (s*l*.24, z0+.02*h), (s*l*.38, z0+.09*h)], .01, f, 5)+sum((rond(s*l*(.26+.05*i), z0+(.03+.028*i)*h+.02, .013*h, 'rouge_', 7) for i in range(4)), [])
    return L+trait([(0, z0), (.01, h*.6), (0, h*.88)], .018, f, 5)+sum((petale(0, h*z, .1*h, .045*h, math.pi/2-s*.9, f) for z in (.4, .52, .64, .75) for s in (-1, 1)), [])+tr(fleur(.085*h, fl[0], fl[1], 9), 0, h*.92)+vase(h*.26, *vs)
def rinceau(I, L, h=.2, fl=('rouge_', 'souci', 'lavande'), f='feuillef', pas=.42, bout=None):
    """une frise qui court : une tige qui ondule, des feuilles, une fleur à chaque creux"""
    n = max(2, round(L/pas)); q = L/n; P_ = [(i*q/2, (h*.22 if i % 2 else -h*.22)+u(I, .008)) for i in range(2*n+1)]; D = trait(P_, .012, f, 5)
    for i in range(1, 2*n): x, z = P_[i]; s = 1 if i % 2 else -1; D += sum((petale(x+dx, z-s*.004, h*.36, h*.17, math.pi/2*(-s)+a, ('sauge', f)[k]) for k, (dx, a) in enumerate(((-.03, .7), (.03, -.7)))), []); D += tr(((bout or fleur)(h*.21, fl[(i//2) % len(fl)], fl[(i//2+1) % len(fl)]) if i % 2 == 0 or not bout else bout(h*.21)), x, z+s*h*.2) if i % 2 == 0 or n < 40 else []
    return D
def tige(h, tete, f='feuillef', pen=.0): return trait([(0, 0), (pen*h*.4, h*.5), (pen*h, h)], .009, f, 4)+sum((petale(pen*h*k*.7, h*k, h*.3, h*.1, math.pi/2+s*(.95-.3*k), ('sauge', f)[j % 2]) for j, (k, s) in enumerate(((.12, 1), (.2, -1), (.38, 1), (.5, -1)))), [])+tr(tete, pen*h, h)
def jardin(I, L, h=.42, pas=.17, c=('rouge_', 'souci', 'lavande', 'camo', 'embleu', 'jaune')):
    """un jardin peint qui pousse le long du mur, avec un papillon ou une abeille de temps en temps"""
    D = []; n = max(1, int(L/pas)); r = I.r
    for i in range(n):
        x = (i+.5)*L/n+u(I, .03); hh = h*r.uniform(.5, 1.05); k = r.randint(0, 6); a, b_ = r.sample(c, 2); pen = u(I, .22)
        D += tr(lavande(hh), x, 0, pen*.4) if k == 0 else tr(tige(hh, tulipe(.05, a, b_), pen=pen), x) if k == 1 else tr(brin(hh, r.choice(('feuille', 'sauge', 'feuillef'))), x, 0, -pen*.5) if k == 2 else tr(epi(hh, 'jaune'), x) if k == 3 else tr(tige(hh, fleur(r.uniform(.035, .06), a, b_, r.choice((5, 6, 7, 9))), pen=pen), x)
        if i % 5 == 2: D += tr(papillon(.05, a, b_), x+pas*.5, h*1.25+u(I, .05), u(I, .5))
    return D
def filet(I, L, z=0, l=.03, c='rouge_', pas=.25, v=.006): n = max(2, round(L/pas)); return trait([(L*i/n, z+u(I, v)) for i in range(n+1)], l, c, 1)
# ------------------------------------------------------------------ peindre les murs, les poutres
def pans(m, x0=None, x1=None):
    """les morceaux de mur sans fenêtre ni porte"""
    L = m['L']; T_ = sorted((t[0]-.3, t[1]+.3) for t in m['trous']); a = -L/2 if x0 is None else x0; b = L/2 if x1 is None else x1; o = []
    for p, q in T_+[(b, b)]:
        if min(p, b)-a > .25: o.append((a, min(p, b)))
        a = max(a, q)
    return o
def frise(S, pin, nom, z, f, *a, x0=None, x1=None, partout=False, **k):
    """une frise le long d'un mur : partout = au-dessus des fenêtres, sans s'arrêter"""
    m = next(q for q in S.P.murs if q['nom'] == nom); L = m['L']
    for p, q in ([(-L/2 if x0 is None else x0, L/2 if x1 is None else x1)] if partout else pans(m, x0, x1)): pin(m['M'] @ T((p+.02, 0, S.P.z+z)), f(S.I, q-p-.04, *a, **k))
def peint(S, pin, nom, x, z, D, a=0, k=1):
    """un dessin sur un mur ; x (ou y) en coordonnées de la maison"""
    m = next(q for q in S.P.murs if q['nom'] == nom); pin(m['M'] @ T((-x if nom in 'ad' else x, 0, S.P.z+z)), tr(D, 0, 0, a, k))
def poutre_peinte(S, pin, y, x0, x1, z, f, *a, faces=(-1, 1), **k):
    """une frise sur les deux joues d'une poutre maîtresse (posée le long de x)"""
    for s in faces: M = T((x0 if s < 0 else x1, y, z)) @ R(0 if s < 0 else math.pi, 4, 'Z'); pin(M, f(S.I, x1-x0, *a, **k), portee=.32)
def sous_poutre(S, pin, x0, y0, x1, y1, z, D, pas):
    """des petits motifs sous une poutre"""
    a, b = Vector((x0, y0, z)), Vector((x1, y1, z)); d = b-a; n = int(d.length/pas); an = math.atan2(d.y, d.x)
    for i in range(n): p = a+d*(i+.5)/n; pin(T(p) @ R(an, 4, 'Z') @ R(-math.pi/2, 4, 'X'), D[i % len(D)], portee=.3)
# ------------------------------------------------------------------ les tapis
def tapis_rond(I, r=.8, c=('rouge_', 'creme', 'souci', 'vert', 'creme', 'embleu')):
    """un tapis de tresses cousues en rond"""
    n = round(r/.052)
    with I.obj('tapis'):
        for k in range(n):
            q = (k+.6)*r/n; m = max(10, int(q*tau/.045)); cc = c[(k//2) % len(c)]; c2 = c[(k//2+1) % len(c)]; I.tour([(q-r/n*.52, .002), (q-r/n*.3, .013), (q, .016), (q+r/n*.3, .013), (q+r/n*.52, .002)], m, TI, ton=[nu(I, cc if (i+j) % 5 < 4 else c2, .82, 1.12) for j in range(4) for i in range(m)]+[C[cc]]*(2*m+2), irr=.01, anneau=True)
def tapis_tisse(I, l=.9, L=1.6, motif='losanges', c=('rouge_', 'creme', 'marine', 'souci'), fr=True):
    """un tapis tissé : le dessin est fait point par point"""
    nx, ny = round(l/.03), round(L/.03); f, a_, b_, d_ = c
    def col(a, b):
        i, j = int(a*nx), int(b*ny); e = min(i, nx-1-i, j, ny-1-j)
        if e < 1: return C[b_]
        if e < 3: return C[a_] if (i+j) % 3 else C[d_]
        if e == 3: return C[b_]
        X, Y_ = abs(i-(nx-1)/2), j-4; h = (ny-8); 
        if motif == 'losanges': p = 18; y = abs((Y_ % p)-p/2+.5); s = X+y; return C[d_] if s < 2 else C[b_] if s < 5 else C[a_] if s < 7 else mel(f, 'noir', .12*((i+j) % 2)) if s > 10 or s < 9 else C[a_]
        if motif == 'rayures': q = (j//3) % 7; return C[(f, f, a_, b_, a_, f, d_)[q]] if q != 3 or i % 4 < 2 else C[a_]
        if motif == 'fleurs': p = 14; x_, y_ = (i % p)-p//2, (j % p)-p//2; q = x_*x_+y_*y_; return C[d_] if q < 3 else C[a_] if q < 12 and (abs(x_) < 1.5 or abs(y_) < 1.5 or abs(abs(x_)-abs(y_)) < 1.5) else C['sauge'] if x_ == 0 and y_ < 0 else mel(f, 'noir', .1*((i+j) % 2))
        if motif == 'etoiles': p = 12; x_, y_ = ((i+(6 if (j//p) % 2 else 0)) % p)-6, (j % p)-6; return C[d_] if abs(x_)+abs(y_) < 2 or (x_ == 0 and abs(y_) < 4) or (y_ == 0 and abs(x_) < 4) else mel(f, 'noir', .1*((i+j) % 2))
        return C[f]
    with I.obj('tapis'):
        ph = u(I, 5); I.nappe(lambda a, b: ((a-.5)*l+.012*math.sin(b*7+ph), (b-.5)*L+.01*math.sin(a*6+ph), .011+.004*math.sin(b*17+ph)*math.sin(a*5)), nx, ny, TI, lambda a, b: nu(I, col(a, b), .9, 1.06), tu=l, tv=L)
        if fr:
            for q in (-1, 1):
                for i in range(int(l/.035)): x = -l/2+.018+i*.035; I.tube([(x, q*L/2*.99, .01), (x+I.us(.01), q*(L/2+.035), .007), (x+I.us(.016), q*(L/2+.07), .004)], .0038, TI, nu(I, b_), 4)
def peau(I, L=1.5, l=1.0, c='brun', c2=None, taches=None, poil=1.0):
    """une peau de bête : quatre pattes, le cou, la queue, le poil plus sombre sur l'échine et une frange de poils au bord"""
    pro = [(0, 1.0), (.1, .98), (.2, .8), (.3, .86), (.36, 1.02), (.42, 1.06), (.47, .8), (.56, .62), (.7, .55), (.85, .52), (1.0, .5), (1.15, .52), (1.3, .56), (1.44, .66), (1.55, .84), (1.63, 1.12), (1.7, 1.14), (1.77, .96), (1.86, .74), (1.95, .72), (2.0, .92)]        # rayon selon l'angle, d'un bout (le cou) à l'autre (la queue)
    def ray(t):         # t : 0 au cou → 2 à la queue
        for (a, p), (b, q) in zip(pro, pro[1:]):
            if a <= t <= b: return p+(q-p)*(t-a)/(b-a)
        return .8
    M = 72; K = 7; ph = u(I, 9); c2 = c2 or mel(c, 'noir', .45); vs, fs, tn = [(0, 0, .024)], [], []
    def pt(k, i): an = i/M*tau; t = abs(math.atan2(math.sin(an), math.cos(an)))/math.pi*2; r = ray(t)*(1+.05*noise.noise(Vector((math.cos(an)*3+ph, math.sin(an)*3, 0)))); q = (k/K)**.85; return Vector((math.sin(an)*r*q*l*.62, math.cos(an)*r*q*L*.52, .024*(1-q**4)+.004+.006*noise.noise(Vector((math.sin(an)*q*5+ph, math.cos(an)*q*5, 2)))))
    def teinte(p):
        if taches and noise.noise(Vector((p.x*3.2+ph, p.y*3.2, 7)))*1.6 > .12: return nu(I, taches, .8, 1.1)
        return nu(I, mel(c2, c, min(1, abs(p.x)/(l*.2)+.15+.3*noise.noise(p*6))), .82, 1.12)
    with I.obj('peau'):
        for k in range(1, K+1): vs += [pt(k, i) for i in range(M)]
        for i in range(M): fs.append([0, 1+i, 1+(i+1) % M]); tn.append(teinte((vs[1+i]+Vector(vs[0]))/2))
        for k in range(K-1):
            for i in range(M): a, b = 1+k*M+i, 1+k*M+(i+1) % M; fs.append([a, a+M, b+M, b]); tn.append(teinte((vs[a]+vs[b+M])/2))
        I.ajoute(vs, fs, TI, tn, True); V, F, N = [], [], []
        for i in range(M*4):          # la frange
            an = i/(M*4)*M; p = pt(K, an).lerp(pt(K, an), 0); d = Vector((p.x, p.y, 0)).normalized(); d = (d+Vector((u(I, .35), -.35+u(I, .3), 0))).normalized(); q = Vector((-d.y, d.x, 0))*I.r.uniform(.009, .017); e = I.r.uniform(.025, .06)*poil; n = len(V); V += [p-d*.02+q+Vector((0, 0, .008)), p-d*.02-q+Vector((0, 0, .008)), p+d*e+Vector((0, 0, .001))]; F.append([n, n+1, n+2]); N.append(teinte(p))
        for _ in range(int(560*L*l)):       # les mèches, toutes couchées vers la queue
            k, i = I.r.uniform(.4, K-.3), I.r.uniform(0, M); p = pt(k, i); d = Vector((u(I, .4)+p.x*.5, -1, 0)).normalized(); q = Vector((-d.y, d.x, 0))*I.r.uniform(.008, .015); e = I.r.uniform(.04, .08)*poil; n = len(V); V += [p+q+Vector((0, 0, .001)), p-q+Vector((0, 0, .001)), p+d*e+Vector((0, 0, .011*poil))]; F.append([n, n+1, n+2]); N.append(tuple(x*I.r.uniform(.86, 1.16) for x in teinte(p)))
        I.ajoute(V, F, TI, N, False)
# ------------------------------------------------------------------ ce qui s'accroche
def chute(a, b, f, n): a, b = Vector(a), Vector(b); return [a.lerp(b, i/n)-Vector((0, 0, f*4*(i/n)*(1-i/n))) for i in range(n+1)]
def fanions(I, a, b, n=9, f=.16, c=('rouge_', 'creme', 'souci', 'vert', 'embleu'), l=.17, h=.2):
    if I.terre: return
    """une guirlande de petits triangles de tissu, taillés dans des restes"""
    P_ = chute(a, b, f, n*2); I.tube(P_, .005, TI, C['lin_'], 5); d = (Vector(b)-Vector(a)).normalized(); w = Vector((-d.y, d.x, 0))
    for i in range(n): p = P_[2*i+1]; q = d*l*.45; e = w*u(I, .04); k = nu(I, c[i % len(c)], .85, 1.1); hh = h*I.r.uniform(.88, 1.1); A = p-q; B_ = p+q; A.z = P_[2*i+1].z-.0; B_.z = A.z; m = p-Vector((0, 0, hh))+e; mi = (A+m)/2+w*.012, (B_+m)/2+w*.012; I.ajoute([A, B_, mi[1], m, mi[0]], [[0, 1, 2, 4], [4, 2, 3]], TI, k, True); I.boule(p-Vector((0, 0, hh*.36))+w*.012, (.016,)*3, TI, 1, ton=C[c[(i+2) % len(c)]])
def guirlande(I, a, b, f=.14, fl=('rouge_', 'souci', 'camo', 'lavande'), v='sauge', pas=.03):
    """une guirlande de feuilles et de fleurs séchées"""
    L = (Vector(b)-Vector(a)).length; n = max(6, round(L/pas)); P_ = chute(a, b, f, n); I.tube(P_, .005, MA, C['feuillef'], 5)
    for i, p in enumerate(P_): 
        for _ in range(2): O.feuille(I, p, (u(I, 1), u(I, 1), -.5+u(I, .6)), I.r.uniform(.05, .085), .03, (v, 'feuillef')[I.r.random() < .4])
        if i % 4 == 2: O.fleur(I, p+Vector((u(I, .015), u(I, .015), -.018)), I.r.uniform(.024, .036), fl[(i//4) % len(fl)], 7, (u(I, .7), u(I, .7), -.5))
def echeveaux(I, L=1.3, n=7, c=('rouge_', 'souci', 'jaune', 'sauge', 'embleu', 'lavande', 'camo')):
    """les écheveaux de laine qu'elle vient de teindre, pendus à une perche"""
    I.tube([(-L/2, -.1, 0), (0, -.1, -.012), (L/2, -.1, 0)], .014, B, nu(I, 'miel'), 8, 3); [I.tube([(x, 0, .02), (x, -.1, .016)], .009, ME, nu(I, 'fer'), 6) for x in (-L*.42, L*.42)]
    for i in range(n):
        x = -L*.4+L*.8*i/(n-1); h = I.r.uniform(.36, .5); k = C[c[i % len(c)]]
        for j in range(7): e = (j-3)*.011; I.tube([(x+e, -.1, .016), (x+e*1.6, -.122, -.03), (x+e*2.2, -.126, -h*.5), (x+e*1.3, -.118, -h), (x+e*1.2, -.1, -h-.02), (x+e*1.3, -.082, -h), (x+e*2.2, -.076, -h*.5), (x+e*1.6, -.08, -.03)], .009, TI, nu(I, k, .82, 1.12), 6, 2, True)
        I.tour([(.03, 0), (.036, .012), (.03, .024)], 10, TI, (x, -.1, -h*.24), ton=C['creme'], anneau=True)
def pigment(I, c='rouge_', r=.075): O.bol(I, r, r*.7, 'creme', None); I.boule((0, 0, r*.5), (r*.82, r*.82, r*.62), MA, 3, .12, ton=nu(I, c, .95, 1.1))
def pinceaux(I, n=7): O.pot(I, .055, .13, 'gres', 'embleu', False); [(I.tube([(math.cos(a)*.02, math.sin(a)*.02, .05), (math.cos(a)*.055, math.sin(a)*.055, .27+.03*(i % 3))], .005, B, nu(I, 'miel'), 6), I.boule((math.cos(a)*.061, math.sin(a)*.061, .295+.03*(i % 3)), (.011, .011, .024), TI, 1, ton=nu(I, ('rouge_', 'embleu', 'souci', 'brun', 'lavande')[i % 5]))) for i, a in enumerate([k/n*tau for k in range(n)])]
def miroir(I, r=.2, c='laiton'):
    """un miroir ovale dans un cadre sculpté"""
    n = 28; I.ajoute([(math.cos(i/n*tau)*r, -.012, math.sin(i/n*tau)*r*1.3) for i in range(n)], [list(range(n))[::-1]], ME, mel('blanc', 'bleu', .18)); I.tube([(math.cos(i/n*tau)*r*1.04, -.018, math.sin(i/n*tau)*r*1.34) for i in range(n)], .022, ME if c == 'laiton' else B, nu(I, c), 8, 0, True); [I.boule((math.cos(i/12*tau)*r*1.12, -.024, math.sin(i/12*tau)*r*1.42), (.022, .012, .022), ME if c == 'laiton' else B, 1, ton=nu(I, c, 1, 1.2)) for i in range(12)]; [I.boule((s*.03, -.026, r*1.5), (.035, .014, .03), ME if c == 'laiton' else B, 1, ton=nu(I, c)) for s in (-1, 0, 1)]
def mobile(I, L=.5, quoi='fleurs'):
    """un mobile qui tourne au plafond : des fleurs séchées, ou les astres"""
    I.tube([(0, 0, 0), (0, 0, -.18)], .003, TI, C['lin_'], 5); D = []
    for z, a, l in ((-.18, .3, .42), (-.3, 1.9, .3)): v = Vector((math.cos(a), math.sin(a), 0)); I.tube([-v*l+Vector((0, 0, z)), Vector((0, 0, z+.02)), v*l+Vector((0, 0, z))], .006, B if quoi == 'fleurs' else ME, nu(I, 'miel' if quoi == 'fleurs' else 'laiton'), 7, 2); D += [v*l*s+Vector((0, 0, z)) for s in (-1, -.5, .5, 1)]
    for i, p in enumerate(D):
        h = I.r.uniform(.14, .34); q = p-Vector((0, 0, h)); I.tube([p, q], .002, TI, C['lin_'], 4)
        if quoi == 'fleurs': O.fleur(I, q, .036, ('rouge_', 'souci', 'lavande', 'camo', 'embleu', 'jaune')[i % 6], 8, (u(I, .3), u(I, .3), -1)) if i % 2 else [O.feuille(I, q, (math.cos(k), math.sin(k), -.9), .05, .024, 'sauge') for k in (0, 2, 4)]
        else: I.boule(q, (.05, .036, .028, .042)[i % 4], EM, 3, ton=nu(I, ('souci', 'embleu', 'creme', 'rouge_', 'emvert', 'jaune')[i % 6])); I.tour([(.06, -.002), (.078, 0), (.06, .002)], 20, ME, tuple(q), ton=C['laiton'], anneau=True) if i % 4 == 0 else None
def grimpante(I, pts, fl=('rouge_', 'camo'), dens=1.0, dehors=(0, -1, 0), c='feuille', gf=.036):
    """un rosier grimpant : la tige suit les points, les feuilles et les roses débordent vers la pièce"""
    P_ = [Vector(p) for p in pts]; I.tube(P_, .008, B, nu(I, 'feuillef', .7, .9), 6, 2); D = Vector(dehors); r = I.r
    for a, b in zip(P_, P_[1:]):
        L = (b-a).length; n = max(1, int(L*26*dens)); d = (b-a).normalized(); w = d.cross(D).normalized()
        for i in range(n):
            p = a.lerp(b, (i+r.random())/n)+w*u(I, .055)+D*r.uniform(.004, .035); O.feuille(I, p, w*u(I, 1)+D*.5+d*u(I, .6), r.uniform(.045, .075), .036, r.choice((c, 'feuillef', 'sauge')))
            if i % 7 == 3: q = p+D*.03; k = r.choice(fl); O.fleur(I, q, gf*r.uniform(.8, 1.2), k, 8, D+Vector((u(I, .4), u(I, .4), u(I, .4)))); O.fleur(I, q+D*.007, gf*.6, k, 6, D+Vector((u(I, .3), u(I, .3), u(I, .3))))
# ------------------------------------------------------------------ l'œuvre du forgeron : l'arbre de bois et de fer
def arbre_de_fer(I, l=3.6, h=1.6):
    """au pignon de la forge : un tronc de vieux bois, des branches de fer forgé en volutes, des feuilles de cuivre et de laiton battu, un soleil derrière ; l'origine est au pied, au milieu"""
    r = I.r; n = 40; cz = h*.6; q = h*.27; I.tour([(q, 0), (q*.98, .02), (q*.2, .035), (.003, .036)], n, ME, ton=nu(I, 'laiton', .8, 1)) if False else None
    with I.dans(T((0, -.012, cz)) @ R(math.pi/2, 4, 'X')): I.tour([(q, .0), (q*.99, .014), (q*.6, .024), (.003, .026)], n, ME, ton=[nu(I, 'cuivre', .8, 1.15) for _ in range(n*3+4)], irr=.02); [I.boule((math.cos(i*2.4)*q*.93*math.sqrt(i/60), math.sin(i*2.4)*q*.93*math.sqrt(i/60), .02), (.012, .012, .006), ME, 1, ton=nu(I, 'cuivre', 1, 1.3)) for i in range(4, 60)]
    for i in range(18): a = i/18*tau; v = Vector((math.cos(a), 0, math.sin(a))); w = Vector((-v.z, 0, v.x)); L = q*(1.42 if i % 2 else 1.25); I.ajoute([v*q*1.04+w*.035+Vector((0, -.012, cz)), v*q*1.04-w*.035+Vector((0, -.012, cz)), v*L+Vector((0, -.012, cz)), v*q*1.2+Vector((0, -.03, cz))], [[0, 3, 1], [0, 2, 3], [3, 2, 1]], ME, nu(I, 'laiton', .85, 1.1)) if v.z*L+cz < h*1.02 else None
    # le tronc et les racines de bois
    I.tube([(-.02, -.07, 0), (.04, -.08, h*.16), (-.03, -.08, h*.32), (.02, -.075, h*.46)], [.12, .085, .075, .055], B, nu(I, 'chene', .8, 1), 12, 5); [I.tube([(s*.05, -.07, .1), (s*.22, -.07, .045), (s*(.42+.1*k), -.06, .03+.02*k)], [.05, .035, .012], B, nu(I, 'chene', .75, 1), 9, 4) for s in (-1, 1) for k in (0, 1)]; [I.tour([(.092+.0*k, 0), (.1, .012), (.1, .03), (.092, .042)], 14, ME, (0.02, -.08, h*z), ton=nu(I, 'fer'), anneau=True) for k, z in enumerate((.13, .36))]
    # les branches : chacune s'enroule en volute, comme le fer qu'on tourne à chaud ; elles remplissent le triangle
    def volute(p0, p1, sens, tours=8.5, N=46, k=5.5, creux=-.7):
        th, x_, z_, Q = 0, 0, 0, [(0, 0)]
        for i in range(N): t = (i+.5)/N; th = creux*math.sin(t*math.pi*.8)+tours*t**k; x_ += math.cos(th)*(1-.35*t); z_ += sens*math.sin(th)*(1-.35*t); Q.append((x_, z_))
        a0 = math.atan2(z_, x_); L0 = math.hypot(x_, z_); dx, dz = p1[0]-p0[0], p1[1]-p0[1]; a1 = math.atan2(dz, dx); q_ = math.hypot(dx, dz)/L0; c_, s_ = math.cos(a1-a0)*q_, math.sin(a1-a0)*q_; return [(p0[0]+x*c_-z*s_, p0[1]+x*s_+z*c_) for x, z in Q]
    F, G = [], []; tr_ = h*.44
    for i, (x, z, v) in enumerate(((.93, .1, 1), (.7, .3, 1), (.78, .13, .8), (.5, .5, 1), (.44, .27, .8), (.3, .7, 1), (.12, .86, .9))):
        for s in (-1, 1):
            p1 = (s*x*l/2, .06*h+z*h*.98); p0 = (s*.02, tr_-(.1*h if z < .25 else 0)); Q = volute(p0, p1, -s if z > .2 else s, creux=-.7 if z > .2 else -.5); m = len(Q); y = -.05-.008*i; I.tube([(a_, y, b_) for a_, b_ in Q], [.024*v*(1-.62*j/(m-1)) for j in range(m)], ME, nu(I, 'noir', 1.1, 1.6), 8, 0); F += [(Vector((Q[j][0], y, Q[j][1])), s) for j in range(8, 30, 3)]
            for j, sg, k in ((14, 1, .3), (21, -1, .26), (28, 1, .2)):         # les petites volutes qui partent de la branche
                if k*x < .12: continue
                a_, b_ = Q[j]; ta = math.atan2(Q[j+1][1]-b_, Q[j+1][0]-a_)+sg*.75; L_ = k*x*l*.42; e_ = (a_+math.cos(ta)*L_, b_+math.sin(ta)*L_)
                if e_[1] < .03*h: continue
                q2 = volute((a_, b_), e_, sg, 7, 26); I.tube([(u_, y-.012, w_) for u_, w_ in q2], [.013*(1-.55*n_/26) for n_ in range(27)], ME, nu(I, 'noir', 1.1, 1.6), 6, 0); G.append(Vector((q2[-1][0], y-.02, q2[-1][1]))); F.append((Vector((q2[7][0], y-.012, q2[7][1])), s))
    for i, (p, s) in enumerate(F):          # les feuilles battues, de cuivre, de laiton et de fer
        for q_ in (-1, 1): a = I.r.uniform(.4, 1.2)*q_+(0 if s > 0 else math.pi); O.feuille(I, p+Vector((0, -.012, 0)), (math.cos(a), -.25, math.sin(a)), I.r.uniform(.1, .16)*l/4.6, .06*l/4.6, ('cuivre', 'laiton', 'cuivre', 'fer')[(i+q_) % 4], ME, (0, -1, .1), .3)
    for i, g in enumerate(G):
        if i % 2 == 0: I.boule(g+Vector((0, -.012, 0)), .034, EM, 2, ton=C[('rouge_', 'souci')[i % 4 // 2]])         # les fruits d'émail
    x, z = .62*l/3.6, .66*h         # l'oiseau de fer sur sa branche
    I.boule((x, -.1, z), (.075, .035, .045), ME, 3, ton=nu(I, 'fer', 1.1, 1.3)); I.boule((x+.07, -.1, z+.045), .03, ME, 2, ton=nu(I, 'fer', 1.1, 1.3)); I.rond((x+.095, -.1, z+.045), (x+.135, -.1, z+.038), .01, .001, 6, ME, ton=C['laiton']); O.feuille(I, (x-.05, -.1, z+.005), (-1, 0, -.15), .13, .05, 'cuivre', ME, (0, -1, 0)); O.feuille(I, (x+.03, -.13, z+.02), (-1, 0, .3), .1, .05, 'cuivre', ME, (0, -1, 0))
# ------------------------------------------------------------------ le coin du ménage
def balai_u(I, p, e, fleuri=False):
    """un balai, tête en haut, du point p au point e : jamais deux fois le même"""
    q = O.unique(I, 'balai', tete=('bouleau', 'paille', 'crin', 'plumes', 'franges', 'herisson', 'genet', 'rond'), manche=('droit', 'tordu', 'vrille', 'noueux'), bois=('miel', 'chene', 'gris', 'clair', 'rouge', 'brun', 'vert', 'bleu'), lien=('rouge_', 'creme', 'embleu', 'souci', 'lavande', 'sauge'), bagues=(0, 1, 2, 3)); p, e = Vector(p), Vector(e); d = (e-p).normalized(); L = (e-p).length; W = Matrix.Translation(e) @ d.to_track_quat('Z', 'X').to_matrix().to_4x4(); w = d.orthogonal().normalized(); w2 = d.cross(w); r = I.r; k = q['tete']; li = q['lien']
    if fleuri: k = 'bouleau'; li = 'lavande'
    n = 12; am = {'droit':.003, 'tordu':.02, 'vrille':.013, 'noueux':.01}[q['manche']]; I.tube([p+d*L*i/n+(w*math.sin(i*{'droit':.5, 'tordu':.42, 'vrille':1.6, 'noueux':2.3}[q['manche']])+w2*(math.cos(i*1.6) if q['manche'] == 'vrille' else 0))*am*min(1, i/2) for i in range(n+1)], [.0125+(.004 if q['manche'] == 'noueux' and i % 3 == 1 else 0) for i in range(n+1)], B, C['#efe3cf'] if fleuri else nu(I, q['bois']), 8, 2)
    with I.dans(W):
        [I.tour([(.017, 0), (.0195, .008), (.017, .016)], 10, TI, (0, 0, -.12-.13*j), ton=C[li], anneau=True) for j in range(q['bagues'])]
        if k in ('bouleau', 'genet'):
            N = 40 if k == 'bouleau' else 54; R_ = .085 if k == 'bouleau' else .12; hh = .42 if k == 'bouleau' else .34; [I.tube([(math.cos(j*2.4)*.018, math.sin(j*2.4)*.018, -.04), (math.cos(j*2.4)*R_*.6*math.sqrt(j/N), math.sin(j*2.4)*R_*.6*math.sqrt(j/N), hh*.45), (math.cos(j*2.4)*R_*math.sqrt(j/N)+u(I, .01), math.sin(j*2.4)*R_*math.sqrt(j/N), hh*r.uniform(.85, 1.05))], .0032, B, nu(I, 'brun' if k == 'bouleau' else 'feuillef', .8, 1.3), 4) for j in range(N)]; [I.tour([(.026+.006*j, 0), (.033+.006*j, .01), (.027+.006*j, .02)], 10, TI, (0, 0, .02+.06*j), ton=C[li]) for j in range(2)]
        elif k == 'paille': I.ajoute([(x*w_, y*t, z) for z, w_, t in ((-.03, .03, .022), (.1, .09, .028), (.34, .15, .024)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[4*j+i, 4*j+(i+1) % 4, 4*j+4+(i+1) % 4, 4*j+4+i] for j in range(2) for i in range(4)]+[[8, 9, 10, 11]], OS, nu(I, 'jaune', .75, .9)); [I.bloc((0, 0, z), (w_*2, .064, .014), TI, .004, ton=C[li]) for z, w_ in ((.06, .075), (.14, .104))]
        elif k == 'crin': lb = r.uniform(.24, .36); kc = r.choice(('charbon', 'racine', 'creme')); I.bloc((0, 0, .02), (lb, .07, .05), B, .012, ton=nu(I, q['bois'], .8, 1)); [I.tube([(-lb*.45+lb*.1*j, y, .04), (-lb*.46+lb*.103*j, y*1.3, .14)], .008, TI, nu(I, kc, .8, 1.4), 5) for j in range(10) for y in (-.02, .0, .02)]
        elif k == 'plumes': co = r.choice((('creme', 'brun', 'gris'), ('charbon', 'embleu', 'charbon'), ('rouge_', 'souci', 'brun'))); [O.feuille(I, (0, 0, .02+.012*(j % 9)), (math.cos(j*2.4), math.sin(j*2.4), .9), .19, .06, co[j % 3], TI, (0, 0, 1), .5) for j in range(26)]
        elif k == 'franges': [I.tube([(0, 0, .03), (math.cos(j*2.4)*.05, math.sin(j*2.4)*.05, .03), (math.cos(j*2.4)*.075, math.sin(j*2.4)*.075, -.12), (math.cos(j*2.4)*.06, math.sin(j*2.4)*.06, -.3+u(I, .04))], .009, TI, nu(I, 'creme' if j % 4 else li, .75, 1), 5, 2) for j in range(20)]
        elif k == 'herisson': I.boule((0, 0, .06), .085, TI, 3, .3, ton=nu(I, 'racine')); [I.tube([(0, 0, .06), Vector((0, 0, .06))+Vector((u(I, 1), u(I, 1), u(I, 1))).normalized()*.13], .0035, TI, nu(I, 'racine', .8, 1.2), 4) for j in range(60)]
        else: I.tour([(.02, -.02), (.09, .0), (.095, .03), (.02, .045)], 18, B, ton=nu(I, q['bois'], .8, 1)); [I.tube([(math.cos(j*2.4)*.085*math.sqrt(j/50), math.sin(j*2.4)*.085*math.sqrt(j/50), .03), (math.cos(j*2.4)*.105*math.sqrt(j/50), math.sin(j*2.4)*.105*math.sqrt(j/50), .15)], .0055, OS, nu(I, 'racine', .7, 1.2), 5) for j in range(50)]
    if fleuri:              # le balai d'Iris : le manche peint, un ruban qui tourne, des fleurs nouées
        I.tube([p+d*(L*(.12+.8*i/40))+(w*math.cos(i*.75)+w2*math.sin(i*.75))*.0165 for i in range(41)], .0055, TI, C['rouge_'], 5, 1); [O.fleur(I, e+d*.05+(w*math.cos(i*1.05)+w2*math.sin(i*1.05))*.045, .032, ('rouge_', 'souci', 'camo', 'embleu')[i % 4], 8, w*math.cos(i*1.05)+w2*math.sin(i*1.05)) for i in range(6)]; [I.nappe(lambda a, b, s=s: e+d*(.03-b*.3)+w*(.03+.05*b+.012*math.sin(b*9))*s+w2*(a-.5)*.03, 2, 10, TI, C['lavande']) for s in (-1, 1)]
def balais(I, r=.19, h=.36, qui=6):
    """un seau plein de balais, tous différents"""
    O.seau(I, r, h, False); n = qui if isinstance(qui, int) else len(qui)
    for i in range(n): a = i/n*tau+.3; q = r*.5; p = Vector((math.cos(a)*q, math.sin(a)*q, .05)); L = I.r.uniform(1.12, 1.42); balai_u(I, p, p+Vector((math.cos(a)*.16, math.sin(a)*.16, 1)).normalized()*L)
def balai_seul(I, L=1.35, fleuri=False): balai_u(I, (0, -.2, .02), (0, -.05, L), fleuri)
def lessive(I, r=.24, h=.2):
    """le baquet, le savon, la brosse et l'éponge"""
    O.seau(I, r, h, True) if False else I.tour([(r*.86, .001), (r, h), (r*.93, h), (r*.8, .03), (.002, .03)], 16, B, ton=O.DOUVES(I, 16, 'clair')*4+[C['clair']]*16 if False else nu(I, 'clair')); [I.tour([(r*(.87+.13*z)+.001, 0), (r*(.87+.13*z)+.009, 0), (r*(.87+.13*z)+.01, .02), (r*(.87+.13*z), .02)], 18, ME, (0, 0, h*z), ton=C['fer'], anneau=True) for z in (.2, .75)]; I.tour([(r*.92, 0), (.002, .001)], 16, LI, (0, 0, h*.72), ton=mel('embleu', 'creme', .62)); [I.boule((math.cos(i*2.4)*r*.8*math.sqrt(i/26), math.sin(i*2.4)*r*.8*math.sqrt(i/26), h*.73), I.r.uniform(.012, .032), CI, 2, ton=C['creme']) for i in range(3, 26)]
    I.bloc((0, -r*.96, h+.012), (.18, .06, .024), B, .008, ton=nu(I, 'miel')); [I.tube([(-.07+.02*i, -r*.96+y, h), (-.07+.02*i, -r*.96+y, h-.03)], .006, TI, nu(I, 'racine'), 5) for i in range(8) for y in (-.015, .015)]
def mur_menage(I, l=.9):
    """au mur : la pelle à poussière, la balayette, la brosse, les chiffons"""
    I.bloc((0, -.02, 0), (l, .035, .08), B, .012, ton=nu(I, 'chene')); X = [(-.5+(i+.5)/4)*l for i in range(4)]; [I.rond((x, -.03, -.005), (x, -.1, .02), .011, .013, 8, B, ton=nu(I, 'clair')) for x in X]
    x = X[0]; I.tube([(x, -.07, 0), (x, -.055, -.17)], .011, B, nu(I, 'miel'), 7); I.bloc((x, -.05, -.3), (.22, .012, .24), ME, .004, ton=nu(I, 'cuivre')); [I.bloc((x+s*.108, -.075, -.31), (.01, .055, .2), ME, .003, ton=nu(I, 'cuivre')) for s in (-1, 1)]
    x = X[1]; I.tube([(x, -.07, 0), (x, -.06, -.2)], .013, B, nu(I, 'rouge'), 8); I.bloc((x, -.06, -.22), (.12, .035, .05), B, .01, ton=nu(I, 'rouge')); [I.tube([(x-.05+.0125*i, -.06+y, -.24), (x-.056+.0138*i, -.06+y*1.4, -.35)], .006, OS, nu(I, 'racine', .7, 1.1), 5) for i in range(9) for y in (-.01, .01)]
    for x, c in ((X[2], 'rouge_'), (X[3], 'embleu')): I.nappe(lambda a, b, x=x: (x+(a-.5)*(.05+.17*b**.6), -.085-.016*math.sin(a*tau*2+b*2)*(.3+b), .01-.4*b), 14, 12, TI, lambda a, b, c=c: C[c] if int(b*12) in (9, 10) or int(a*14) in (2, 11) else nu(I, 'creme', .92, 1))
# ------------------------------------------------------------------ la réserve de bocaux vides
def bocal_vide(I, r=.06, h=.17, renverse=False, tissu=None):
    P_ = [(r*.86, .001), (r, .012), (r, h*.74), (r*.92, h*.83), (r*.76, h*.88), (r*.76, h*.92), (r*.84, h*.95), (r*.84, h), (r*.74, h), (r*.7, h*.9), (r*.92, h*.74), (r*.92, .022), (.002, .02)]
    with I.dans(T((0, 0, h)) @ R(math.pi, 4, 'X') if renverse else Matrix.Identity(4)): I.tour(P_, 18, VE, ton=mel('verre', I.r.choice(('blanc', 'emvert', 'bleu')), .16)); (I.tour([(r*.98, -.012), (r*.95, .0), (r*.86, .02), (.002, .026)], 16, TI, (0, 0, h*.98), ton=nu(I, tissu), irr=.08), I.tour([(r*.86, 0), (r*.92, .006), (r*.86, .012)], 14, TI, (0, 0, h*.9), ton=C['lin_'], anneau=True)) if tissu else None
def caisse_bocaux(I, nx=4, ny=2, r=.058, h=.18, et=1):
    """une caisse à claire-voie, de la paille, et les bocaux vides rangés dedans ; une deuxième couche tête en bas"""
    l, p = nx*r*2.15+.04, ny*r*2.15+.04; I.bloc((0, 0, .014), (l, p, .022), B, .006, ton=nu(I, 'miel')); [I.bloc((0, s*(p/2), z), (l+.03, .016, .05), B, .005, ton=nu(I, 'miel', .8, 1.1)) for s in (-1, 1) for z in (.045, .12)]; [I.bloc((s*(l/2), 0, z), (.016, p, .05), B, .005, ton=nu(I, 'miel', .8, 1.1)) for s in (-1, 1) for z in (.045, .12)]; [I.bloc((s*(l/2-.012), t*(p/2-.012), .085), (.022, .022, .15), B, .004, ton=nu(I, 'clair')) for s in (-1, 1) for t in (-1, 1)]
    for i in range(nx):
        for j in range(ny):
            with I.dans(T(((i-(nx-1)/2)*r*2.15, (j-(ny-1)/2)*r*2.15, .04))): bocal_vide(I, r, h*I.r.uniform(.92, 1.04), I.r.random() < .3)
    [I.tube([(u(I, l*.46), u(I, p*.46), .05+.05*I.r.random()), (u(I, l*.46), u(I, p*.46), .06+.05*I.r.random())], .0025, OS, nu(I, 'jaune', .7, 1), 4) for _ in range(40)]
