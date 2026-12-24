"""Le dehors des maisons, fait à la main (Romain, nuit du 23 au 24 décembre) : « il y a pas encore assez le côté chaque bâtiment est un peu unique ».
Chaque maison a sa recette : ses pierres, son torchis, ses bois tordus, la forme de ses volets, sa porte, son toit, sa cheminée. Rien n'est droit, rien n'est pareil.
Une Forme qui a un attribut « sty » (la recette) se sert des outils d'ici au lieu des anciens outils réguliers de formes.py."""
import math, random
from mathutils import Matrix, Vector, noise
import objets as O, rustique as RU
from formes import Forme
from peinture import lin
T, R, tau = Matrix.Translation, Matrix.Rotation, math.tau
B, P, EN, CU, TI, OS, ME, PA, MA, EM = 'Bois peint', 'Pierre peinte', 'Enduit', 'Cuir', 'Tissu peint', 'Osier', 'Metal peint', 'Papier', 'Mat', 'Email'
nu, C, mel, u = O.nu, O.C, O.mel, O.u
def ns(x, y=0, z=0): return noise.noise(Vector((x, y, z)))
# ------------------------------------------------------------------ les palettes
BOIS = dict(gris='#8b7d6a', brun='#6a4a33', noir='#40352c', miel='#94704a', chene='#7d5b3f', fume='#54443a', clair='#a5855c')
PIERRES = dict(
 gres=('#b3a389', '#c0b196', '#a4957c', '#b8a582', '#ab9a83', '#c8baa0'), ocre=('#b89a6c', '#c6aa7c', '#a78a60', '#b6a07a', '#9d8564', '#cdb68c'), schiste=('#7f7a72', '#8f897e', '#6f6b65', '#9a9284', '#85796c', '#a19a8d'),
 galet=('#a39a8a', '#8d8678', '#b7ab96', '#7d776c', '#a08b70', '#c2b8a5'), brune=('#8d7558', '#9f8565', '#7b664e', '#a99072', '#927e66', '#6f5f4c'), blanche=('#c9c0ac', '#d5ccb8', '#b9b09c', '#cfc2a4', '#bdb3a2', '#ddd4c0'),
 melee=('#a99a82', '#b9ab92', '#8c8375', '#a78b68', '#c2b69f', '#7f776b', '#a5764f', '#b09a7c'), rousse=('#a07a5a', '#b08c6a', '#8f6a4e', '#b89c78', '#9b8468', '#a99a82'))
ENDUIT = dict(chaux='#ddd4c0', chaux_grise='#c9c1b0', ocre='#c6ab80', ocre_pale='#d3c09c', rouge='#a17c65', rouge_pale='#b99b80', torchis='#c2a47a', argile='#b18a64', brun='#a08560', gris='#b5ab99', creme='#d9c8a4', fume='#aa9a80')
TUILES = dict(rousse=('#8c5239', '#7b4833', '#99624a', '#6e4434', '#a06c4e', '#85584a'), brune=('#74503c', '#654536', '#836048', '#5b4136', '#8d6a50'), bardeau=('#8a7a64', '#7a6b58', '#988a74', '#6d5f4e', '#a08e72'), bardeau_brun=('#7a5b40', '#6a4d36', '#8a6a4c', '#5c4431', '#957653'), lauze=('#8f897d', '#7e786e', '#a09888', '#6f6a62', '#a89c86', '#8a7d6b'))
VOLET = dict(gris='#8d8170', brun='#6f5038', noir='#463a31', miel='#99754d', guede='#7f8786', guede_f='#6b7472', ocre='#a3895c', rouge='#855443', mousse='#74745a', sauge='#8c8d77', vin='#6e463c', chaux='#c9bfa8', chene='#80603f', osier='#a88a5a')
# ------------------------------------------------------------------ une recette par maison. Volets : (forme, couleur). pans : le dessin des poutres.
D_ = dict(pierre='melee', gros=1.45, relief=.055, taille='moellon', mortier='#a3957d', enduit='torchis', bois='brun', pans='simple', epais=1.0, cadre='bois', carreaux='croix', volets=('planches', 'gris'), porte=('planches', 'chene', 'bois'), toit=None, mousse=.35, chem='pierre', coiffe='fagots', paille='#a8905c')
def sty(**k): return {**D_, **k}
STY = dict(
 mairie=sty(pierre='blanche', gros=2.1, taille='appareil', relief=.05, mortier='#b7ab94', enduit='chaux', bois='chene', pans='grille', cadre='meneau', carreaux='petits', volets=('cadre', 'chene'), porte=('clous', 'chene', 'arc'), toit='brune', chem='pierre', mousse=.12),
 cirier=sty(pierre='ocre', enduit='ocre', bois='miel', pans='courbe', carreaux='losange', volets=('ruche', 'ocre'), porte=('planches', 'miel', 'bois'), chem='enduit', paille='#b09a62'),
 boulangerie=sty(pierre='melee', gros=1.6, enduit='creme', bois='brun', pans='croix', cadre='pierre', carreaux='petits', volets=('rond', 'brun'), porte=('arrondie', 'miel', 'arc'), toit='rousse', chem='brique', mousse=.18),
 taverne=sty(pierre='schiste', gros=1.9, relief=.07, enduit='ocre_pale', bois='noir', pans='epi', epais=1.2, cadre='bois', carreaux='petits', volets=('douves', 'brun'), porte=('clous', 'brun', 'bois'), chem='grosse', paille='#9c8654', coiffe='torsade'),
 boucherie=sty(pierre='rousse', gros=1.7, enduit='rouge_pale', bois='brun', cadre='pierre', carreaux='barreaux', volets=('z', 'vin'), porte=('coupee', 'brun', 'pierre'), toit='brune', chem='brique', mousse=.2),
 poste=sty(pierre='gres', enduit='chaux_grise', bois='gris', pans='losange', carreaux='croix', volets=('pointe', 'guede_f'), porte=('z', 'gris', 'bois'), chem='enduit', coiffe='lattes'),
 ecurie=sty(pierre='brune', gros=1.9, relief=.075, mortier='#8f7f66', bois='gris', chem='pierre', paille='#978256', mousse=.6, coiffe='fagots'),
 forge=sty(pierre='schiste', gros=2.0, relief=.08, mortier='#6f665a', bois='noir', chem='brique', toit='lauze', mousse=.3),
 couture=sty(pierre='gres', gros=1.2, enduit='rouge_pale', bois='brun', pans='courbe', epais=.9, carreaux='losange', volets=('coeur', 'guede'), porte=('arrondie', 'guede_f', 'bois'), chem='enduit', coiffe='lattes', paille='#ad955e'),
 potier=sty(pierre='ocre', gros=1.5, enduit='argile', bois='chene', cadre='pierre', carreaux='croix', volets=('trou', 'ocre'), porte=('planches', 'brun', 'mosaique'), toit='rousse', chem='ronde', mousse=.22),
 herboristerie=sty(pierre='galet', gros=1.1, enduit='chaux', bois='gris', pans='simple', carreaux='petits', volets=('feuille', 'sauge'), porte=('ronde', 'mousse', 'bois'), chem='pierre', coiffe='iris', mousse=.8, paille='#9a8a58'),
 ecole=sty(pierre='gres', gros=1.7, taille='plat', enduit='chaux', bois='chene', cadre='pierre', carreaux='petits', volets=('planches', 'ocre'), porte=('double', 'chene', 'arc'), chem='pierre', coiffe='lattes', paille='#aa935e'),
 odette=sty(pierre='galet', gros=1.3, enduit='rouge', bois='brun', pans='croix', epais=.95, carreaux='losange', volets=('chat', 'vin'), porte=('chatiere', 'brun', 'pierre'), chem='ronde', coiffe='torsade', mousse=.5),
 tim=sty(pierre='schiste', enduit='gris', bois='noir', pans='tordu', carreaux='croix', volets=('depareille', 'gris'), porte=('rapiecee', 'gris', 'bois'), chem='penchee', coiffe='fagots', mousse=.4, paille='#94845e'),
 basile=sty(pierre='brune', gros=1.8, enduit='brun', bois='chene', pans='simple', epais=1.15, carreaux='papier', volets=('claie', 'osier'), porte=('coupee', 'gris', 'bois'), chem='enduit', coiffe='fagots', mousse=.7, paille='#9c8a58'),
 bastien=sty(pierre='rousse', enduit='torchis', bois='gris', pans='grille', carreaux='croix', volets=('roue', 'miel'), porte=('rapiecee', 'chene', 'bois'), chem='penchee', toit='bardeau', mousse=.35),
 silas=sty(pierre='gres', gros=1.6, taille='plat', enduit='ocre_pale', bois='brun', pans='arches', carreaux='croix', volets=('cadre', 'brun'), porte=('z', 'chene', 'pierre'), chem='pierre', coiffe='lattes'),
 voisin=sty(pierre='melee', enduit='creme', bois='chene', pans='losange', epais=.85, carreaux='petits', volets=('lune', 'mousse'), porte=('judas', 'chene', 'bois'), chem='pierre', coiffe='torsade', paille='#a5935f'),
 barde=sty(pierre='ocre', enduit='ocre', bois='brun', pans='courbe', carreaux='losange', volets=('arrondi', 'rouge'), porte=('ronde', 'miel', 'bois'), chem='ronde', coiffe='torsade', paille='#ae975f'),
 sage=sty(pierre='schiste', gros=1.6, enduit='gris', bois='gris', cadre='pierre', carreaux='losange', volets=('lune', 'guede_f'), porte=('clous', 'gris', 'arc'), chem='pierre', coiffe='lattes', mousse=.7, toit_tour='bardeau', paille='#948762'),
 alchimiste=sty(pierre='brune', enduit='fume', bois='noir', carreaux='croix', volets=('trou', 'noir'), porte=('clous', 'noir', 'bois'), chem='penchee', toit='bardeau_brun', mousse=.45),
 pisteur=sty(pierre='galet', gros=1.9, bois='chene', carreaux='papier', volets=('rondins', 'brun'), porte=('rondins', 'brun', 'bois'), chem='ronde', toit='bardeau', mousse=.7),
 bois=sty(bois='gris', toit='bardeau', mousse=.6), halle=sty(bois='chene', pierre='gres', epais=1.2, paille='#a28c58', mousse=.4, coiffe='fagots'), scierie=sty(bois='miel', pierre='brune', toit='bardeau_brun', mousse=.3), citerne=sty(pierre='galet', gros=1.7, bois='gris', toit='bardeau', mousse=.8),
 moulin=sty(pierre='schiste', gros=1.8, relief=.07, bois='gris', planches='gris', cadre='bois', carreaux='petits', volets=('z', 'gris'), porte=('coupee', 'miel', 'arc'), chem='pierre', coiffe='fagots', mousse=.6, paille='#998652'),
 tannerie=sty(pierre='rousse', gros=1.8, mortier='#8a765c', enduit='argile', bois='brun', cadre='bois', carreaux='papier', volets=('peau', 'brun'), porte=('cuir', 'brun', 'bois'), chem='grosse', coiffe='fagots', mousse=.45, paille='#95814f'),
 ferme=sty(pierre='brune', gros=1.7, enduit='ocre_pale', bois='gris', pans='epi', carreaux='croix', volets=('z', 'mousse'), porte=('coupee', 'miel', 'bois'), chem='grosse', coiffe='iris', mousse=.5, paille='#a38d57'),
 grange=sty(pierre='brune', gros=2.0, bois='gris', planches='brun', chem='pierre', coiffe='fagots', mousse=.6, paille='#9a8450'),
 eglise=sty(pierre='gres', gros=1.7, relief=.06, mortier='#a89c86', enduit='chaux_grise', bois='chene', cadre='pierre', carreaux='petits', porte=('eglise', 'chene', 'pierre'), toit='lauze', mousse=.35),
 m1=sty(pierre='galet', enduit='ocre', bois='brun', pans='croix', carreaux='croix', volets=('arrondi', 'ocre'), porte=('planches', 'rouge', 'bois'), chem='penchee', coiffe='torsade', paille='#ab945c'),
 m2=sty(pierre='galet', gros=1.0, enduit='gris', bois='gris', pans='grille', epais=.9, carreaux='croix', volets=('barque', 'guede'), porte=('hublot', 'gris', 'bois'), chem='enduit', coiffe='lattes', toit='bardeau', mousse=.3),
 m3=sty(pierre='melee', gros=1.9, relief=.08, enduit='brun', bois='brun', cadre='bois', carreaux='papier', volets=('champignon', 'rouge'), porte=('ronde', 'brun', 'pierre'), chem='ronde', coiffe='iris', mousse=1.0, paille='#8d8152'),
 m4=sty(pierre='gres', gros=1.6, taille='plat', enduit='rouge_pale', bois='brun', pans='croix', cadre='pierre', carreaux='croix', volets=('trou', 'brun'), porte=('double', 'chene', 'pierre'), chem='pierre', coiffe='fagots'),
 m5=sty(pierre='schiste', gros=1.8, enduit='chaux', bois='noir', pans='rondins', epais=1.3, carreaux='croix', volets=('planches', 'noir'), porte=('clous', 'miel', 'bois'), chem='grosse', coiffe='fagots', mousse=.6, paille='#93845a'),
 m6=sty(pierre='ocre', enduit='fume', bois='fume', pans='simple', carreaux='petits', volets=('papillon', 'gris'), porte=('judas', 'fume', 'bois'), chem='enduit', coiffe='lattes', mousse=.5, paille='#998a60'))
def poser(b, *formes):
    """à partir d'ici, ces formes se dessinent avec la recette de la maison"""
    s = STY.get(b['id'])
    for F in formes:
        if F is not None and s: F.sty = s; F.peint = F.terre = True
    return s
# ------------------------------------------------------------------ le bois
def pan(s, a, b, l=.19, e=.17, c=None, tord=1.0, K=8, y_=None):
    """un bois de charpente vu de loin : il ploie, il enfle, il a été équarri à la hache"""
    a, b = Vector(a), Vector(b); d = b-a; L = d.length
    if L < .06: return
    z = d/L; up = Vector((0, 1, 0)) if abs(z.y) < .9 else Vector((0, 0, 1)); x = up.cross(z).normalized(); y = z.cross(x); r = s.r; o = Vector((r.random()*90, r.random()*90, 0)); n = max(2, min(9, round(L/.42))); f = min(.085, L*.017)*tord*r.choice((-1, 1)); k = nu(s, BOIS.get(c or s.sty['bois'], c or '#6a4a33'), .78, 1.12); vs, lo = [], []
    for i in range(n+1):
        t = i/n; g = (1+.16*tord*ns(o.x+t*L*1.1, 5))*(.93 if i in (0, n) else 1); cx = f*math.sin(math.pi*t)+.03*tord*ns(o.x+t*L*.9, 9)*(0 < i < n)
        for j in range(K):
            w = (j+.5)/K*tau; cc, ss = math.cos(w), math.sin(w); q = 1/((abs(cc)**5+abs(ss)**5)**.2)*(1+.05*ns(o.x+cc, ss, t*L*2)); v = Vector((cc*q*l/2*g+cx, ss*q*e/2*g, t*L)); lo.append(v); vs.append(a+x*v.x+y*v.y+z*v.z)
    f_ = [[i*K+j, i*K+(j+1) % K, (i+1)*K+(j+1) % K, (i+1)*K+j] for i in range(n) for j in range(K)]+[list(range(K))[::-1], [n*K+j for j in range(K)]]; s.ajoute(vs, f_, B, k, True, s.uv_bloc(lo, f_, (l, e, L)))
def planche_b(s, x, z, w, h, c, y=-.03, e=.04, rot=0):
    """une planche debout, un peu de travers, aux bouts mangés"""
    s.bloc((x, y+s.us(.004), z), (w, e, h), B, .012, (0, rot+s.us(.008), 0), ton=nu(s, c, .76, 1.14), main=.9)
# ------------------------------------------------------------------ la pierre
def empiler(r, x0, x1, z0, z1, pas, choix, libre):
    """un mur bien rempli : on pose les pierres une à une dans le premier creux, en bas à gauche, jusqu'à ce qu'il n'y ait plus de vide.
    choix() -> (largeur, hauteur) en cases ; libre(x, z) dit si l'endroit est du mur. Rend des rectangles (xa, xb, za, zb) qui se touchent tous."""
    nx, nz = max(1, round((x1-x0)/pas)), max(1, round((z1-z0)/pas)); dx, dz = (x1-x0)/nx, (z1-z0)/nz; G = [[not libre(x0+(i+.5)*dx, z0+(j+.5)*dz) for i in range(nx)] for j in range(nz)]; L = []
    for j in range(nz):
        for i in range(nx):
            if G[j][i]: continue
            w, h = choix(); lm = 0
            while i+lm < nx and lm < w+2 and not G[j][i+lm]: lm += 1
            w = lm if lm <= w+1 else w                              # pas de petit bout qui reste tout seul
            hm = 0
            while j+hm < nz and hm < h+1 and not any(G[j+hm][i:i+w]): hm += 1
            h = hm if hm <= h else h; w = min(w, max(2, round(h*4.2)))
            for q in range(j, j+h): G[q][i:i+w] = [True]*w
            L.append((x0+i*dx, x0+(i+w)*dx, z0+j*dz, z0+(j+h)*dz))
    return L
def au_milieu(libre, xa, xb, za, zb, x0, x1, z0, z1, e=.06):
    xm, zm = (xa+xb)/2, (za+zb)/2; return xa > x0+e and xb < x1-e and za > z0+e and zb < z1-e and all(libre(x, z) for x, z in ((xa-e, za), (xa-e, zm), (xa-e, zb), (xb+e, za), (xb+e, zm), (xb+e, zb), (xm, za-e), (xm, zb+e)))
def une_pierre(s, xa, xb, za, zb, y, c, e, o, onde=.02, rond=.36, joint=.003, simple=False, bout=None, mat=None, dedans=False):
    """une pierre qui remplit sa place : le bord ondule comme celui de sa voisine (donc le joint reste fin), les coins sont ronds, le dessus est bombé"""
    r = s.r; w, h = xb-xa, zb-za; k = min(w, h)*rond*r.uniform(.75, 1.2); k = min(k, w*.48, h*.48); P0 = []; cx, cz = (xa+xb)/2, (za+zb)/2; jw = joint*r.uniform(.6, 1.7); fin = not simple and min(w, h) > .125 and w*h > .026          # les petites pierres et celles de derrière : moins de facettes
    def cote(p, q):
        n = max(1, round(math.dist(p, q)/(.15 if fin else .24))); return [(p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n) for i in range(n)]
    A, B_, D, E = (xa, za), (xb, za), (xb, zb), (xa, zb)
    for (p, q, t) in ((A, B_, E), (B_, D, A), (D, E, B_), (E, A, D)):          # le bord droit, puis le coin arrondi
        L = math.dist(p, q); ux, uz = (q[0]-p[0])/L, (q[1]-p[1])/L; k1 = min(k, L*.45); P0 += cote((p[0]+ux*k1, p[1]+uz*k1), (q[0]-ux*k1, q[1]-uz*k1)); P0.append((q[0]-ux*k1, q[1]-uz*k1)); vx, vz = -uz, ux; fin and P0.append((q[0]-ux*k1*.3+vx*k1*.3, q[1]-uz*k1*.3+vz*k1*.3))
    O = []
    for x, z in P0:
        X = x+ns(x*3.1+o, z*3.1, 1)*onde*1.6+ns(x*8+o, z*8, 4)*onde*.6; Z = z+ns(x*3.1+o, z*3.1, 9)*onde*1.6+ns(x*8+o, z*8, 6)*onde*.6; d = math.hypot(x-cx, z-cz)+1e-6; X -= (x-cx)/d*jw; Z -= (z-cz)/d*jw
        if bout: Z = min(Z, bout(X))
        O.append((X, Z))
    n = len(O); gx, gz = r.uniform(-.18, .18), r.uniform(-.22, .22); g = r.uniform(0, 50); an = [(e*.5, 1.0), (-e*.22, 1.0), (-e*.7, .94), (-e*.92, .74)] if fin else [(e*.5, 1.0), (-e*.5, .97), (-e*.9, .76)]; V_, F_, T_ = [], [], []; an = an[1:] if dedans else an          # au milieu du mur, le côté de la pierre ne se voit pas : on ne le garde pas
    for i, (dy, q) in enumerate(an):
        for x, z in O: X, Z = cx+(x-cx)*q, cz+(z-cz)*q; V_.append((X, y+dy*(1 if i == 0 and not dedans else 1+gx*(X-cx)/w+gz*(Z-cz)/h)-(ns(X*9+g, Z*9)*.006 if i > (0 if dedans else 1) else 0), Z))
    d = tuple(v*.8 for v in c)
    for i in range(len(an)-1): F_ += [[i*n+a, i*n+(a+1) % n, (i+1)*n+(a+1) % n, (i+1)*n+a] for a in range(n)]; T_ += [d if i == 0 and not dedans else c]*n
    V_.append((cx, y-e*1.06, cz)); m = len(V_)-1; F_ += [[(len(an)-1)*n+a, (len(an)-1)*n+(a+1) % n, m] for a in range(n)]; T_ += [c]*n; s.ajoute(V_, F_, mat or P, T_, True)
def moellons(s, x0, x1, z0, z1, trous=(), haut=None, k_=1.0, y=.0, noms='#pierres', simple=False):
    """un mur de pierres serrées, de toutes les tailles, joint fin (Romain, 24 décembre : « tu as laissé beaucoup de vide entre les cailloux ») ; trous = [(x0, x1, z0, z1)] ; haut(x) = le dessus du mur"""
    r = s.r; S = s.sty; pal = PIERRES[S['pierre']]; ta = 'galet' if S['pierre'] == 'galet' else S['taille']; re = S['relief']; mo = S['mousse']; g = (.62+.26*S['gros'])*(.75+.25*k_)*(1.25 if simple else 1); o = r.uniform(0, 90)
    pas, W_, H_, onde, rond = dict(moellon=(.05, (3, 4, 5, 6, 6, 7, 8, 9), (2, 3, 3, 4, 4, 5), .021, .3), plat=(.042, (5, 6, 8, 9, 11, 13), (1, 2, 2, 3), .012, .36), appareil=(.062, (5, 6, 7, 8), (3, 4, 4), .005, .13), galet=(.05, (3, 3, 4, 4, 5, 6), (2, 3, 3, 4, 4), .019, .46))[ta]
    libre = lambda x, z: all(not (t[0] < x < t[1] and t[2] < z < t[3]) for t in trous) and (not haut or haut(x) > z-.02)
    def choix(): w, h = r.choice(W_), r.choice(H_); return (w, h) if ta != 'galet' else (max(w, h-1), h)
    with s.obj(noms):
        for xa, xb, za, zb in empiler(r, x0, x1, z0, z1, pas*g, choix, libre):
            c = C[r.choice(pal)]; q = r.uniform(.8, 1.1)*(r.uniform(.5, .74) if r.random() < .15 else 1); c = tuple(min(1, v*q) for v in c); zc = (za+zb)/2; bas = max(0, 1-(zc-z0)/.8)*(z0 < .8); c = mel(c, '#66704a', min(.6, mo*bas*r.uniform(0, 1.0))) if mo and bas else c
            une_pierre(s, xa, xb, za, zb, y, c, re*r.uniform(.45, .95)*(.6+.4*min(1, (zb-za)/.18)), o, onde, rond, .0028, simple or zc > 2.5, haut, None, au_milieu(libre, xa, xb, za, zb, x0, x1, z0, z1))
def coin(s, x, y, z0, z1, qx, qy, haut=1.0):
    """les grosses pierres d'angle, posées une fois en long, une fois en large"""
    r = s.r; pal = PIERRES[s.sty['pierre']]; z = z0; k = r.random() < .5
    while z < z1-.06:
        h = min(r.uniform(.17, .3)*haut, z1-z); h = z1-z if z1-z-h < .1 else h; a, b = (r.uniform(.36, .52), r.uniform(.22, .3)) if k else (r.uniform(.22, .3), r.uniform(.36, .52)); k = not k; e = r.uniform(.035, .055); s.bloc((x-qx*(a/2-e), y-qy*(b/2-e), z+h/2), (a, b, h-.007), P, .05, (s.us(.012), s.us(.012), s.us(.02)), ton=nu(s, r.choice(pal), .8, 1.12)); z += h
def _pierres(s, w, d, z0, z1, y0=0, cotes='avgd', plein=.55, gros=.5, trous={}):
    k = gros/.5 if gros != .5 else 1.0
    for c in cotes:
        L = w if c in 'av' else d; tr = [(t[0]-t[2]/2-(.17 if t[1] < .2 else .1), t[0]+t[2]/2+(.17 if t[1] < .2 else .1), t[1]-.12, t[1]+t[3]+.13) for t in trous.get(c, ())]
        with s.dans(s.face(c, w, d, y0)): moellons(s, -L/2+.1, L/2-.1, z0, z1, tr, k_=k*(1.15 if c == 'v' else 1), simple=c == 'v')
    with s.dans(T((0, y0, 0))):
        for qx, qy, a, b in ((-1, -1, 'a', 'g'), (1, -1, 'a', 'd'), (-1, 1, 'v', 'g'), (1, 1, 'v', 'd')):
            if a in cotes and b in cotes: coin(s, qx*w/2, qy*d/2, z0, z1, qx, qy)
            elif a in cotes: coin(s, qx*w/2, qy*d/2, z0, z1, 0, qy)
def _pierres_pignon(s, L, z1, pente, plein=.82, trous=()):
    tr = [(t[0]-t[2]/2-.12, t[0]+t[2]/2+.12, t[1]-.12, t[1]+t[3]+.14) for t in trous]+[(-.42, .42, z1+.48, z1+1.36)]*(pente > 3)
    moellons(s, -L/2+.1, L/2-.1, z1-.2, z1+pente-.25, tr, haut=lambda x: z1+pente*(1-abs(x)/(L/2))-.12)
# ------------------------------------------------------------------ le torchis : bosselé, coulé, usé, par endroits tombé
def crepi(s, L, z0, z1, trous=(), haut=None, y=0, noms='#torchis'):
    S = s.sty; c = C[ENDUIT[S['enduit']]]; r = s.r; o = r.uniform(0, 90); p = .3; tr = [(t[0]-t[2]/2-.03, t[0]+t[2]/2+.03, t[1]-.03, t[1]+t[3]+.03) for t in trous]
    def axe(a, b, arr, fin_=(), p=p):
        X = [a+(b-a)*i/max(1, round((b-a)/p)) for i in range(max(1, round((b-a)/p))+1)]; X = [x for x in X if all(abs(x-q) > .36*p or x in (a, b) for q in arr)]+[q for q in arr if a+.02 < q < b-.02]; X += [q for q in fin_ if a+.05 < q < b-.05 and all(abs(q-x) > .055 for x in X)] if fin_ else []; return sorted(X)
    X, Z = axe(-L/2+.02, L/2-.02, sorted({round(q, 3) for t in tr for q in t[:2]}), [t[0]-.08+(t[1]-t[0]+.16)*i/9 for t in tr if t[2] > .4 for i in range(10)], .15), axe(z0, z1, sorted({round(q, 3) for t in tr for q in t[2:]}), [t[2]-q for t in tr if t[2] > .4 for q in (.07, .16, .28, .43, .62, .85)]+[z1-.07, z1-.17, z0+.1, z0+.22])          # plus fin sous les fenêtres et sous les poutres, pour les coulures
    if haut: X = sorted(set(X) | {0.0})
    nx, nz = len(X), len(Z); G = {}; vs, tn, fs, tf = [], [], [], []
    trou_ = [(r.uniform(-L/2+.5, L/2-.5), z0+(z1-z0)*r.uniform(.12, .6), r.uniform(.22, .4)) for _ in range(int(L*(z1-z0)/16+r.random()))]; trou_ = [q for q in trou_ if all(q[0]+q[2] < t[0]-.15 or q[0]-q[2] > t[1]+.15 or q[1]+q[2] < t[2]-.15 or q[1]-q[2] > t[3]+.15 for t in tr) and (not haut or haut(q[0]) > q[1]+q[2]+.3)]
    def g(i, j):
        if (i, j) not in G:
            x, z = X[i], Z[j]; lib = 0 < i < nx-1 and 0 < j < nz-1 and all(min(abs(x-t[0]), abs(x-t[1])) > .02 and min(abs(z-t[2]), abs(z-t[3])) > .02 for t in tr); jx, jz = (min(.06, .28*min(X[i]-X[i-1], X[i+1]-X[i])), min(.06, .28*min(Z[j]-Z[j-1], Z[j+1]-Z[j]))) if lib else (0, 0); xx, zz = (x+r.uniform(-jx, jx), z+r.uniform(-jz, jz)) if lib else (x, z); zz = min(zz, haut(xx)) if haut else zz
            e = .016+.03*(.5+ns(xx*1.3+o, zz*1.3)*.9)+.014*(.5+ns(xx*4+o, zz*4, 3)); k = .93+.16*ns(xx*.9+o, zz*.9, 7)+.1*ns(xx*3+o, zz*3, 2); q = tuple(min(1, v*k) for v in c); bas = max(0, 1-(zz-z0)/.7); q = mel(q, '#8a775c', .42*bas*(.6+.8*ns(xx*2+o, 4))) if bas else q
            for t in tr:                # la pluie coule sous les fenêtres
                if t[2] > .4 and t[0]-.1 < xx < t[1]+.1 and zz < t[2]: q = mel(q, '#9b8a6e', .3*max(0, 1-(t[2]-zz)/.9))
            G[i, j] = len(vs); vs.append((xx, y-max(.008, e), zz)); tn.append(q)
        return G[i, j]
    for i in range(nx-1):
        for j in range(nz-1):
            xm, zm = (X[i]+X[i+1])/2, (Z[j]+Z[j+1])/2
            if any(t[0] < xm < t[1] and t[2] < zm < t[3] for t in tr) or (haut and max(haut(X[i]), haut(X[i+1])) < Z[j]+.03): continue
            f = [g(i, j), g(i+1, j), g(i+1, j+1), g(i, j+1)]
            if haut:
                q = []; [q.append(v) for v in f if all((Vector(vs[v])-Vector(vs[w])).length > .004 for w in q)]; f = q
                if len(f) < 3: continue
            fs.append(f); tf.append([tn[v] for v in f])
    with s.obj(noms):
        s.ajoute(vs, fs, EN, tf, True)
        for x, z, q in trou_:         # là où le torchis est tombé : on voit les lattes et les pierres du mur
            n = 11; b = [(x+math.cos(a)*q*w*1.25, z+math.sin(a)*q*w*.9) for a, w in [(i/n*tau, r.uniform(.75, 1.1)) for i in range(n)]]; s.ajoute([(px, y-.068, pz) for px, pz in b], [list(range(n))], EN, tuple(v*.55 for v in c)); m = 5
            [pan(s, (x+q*.95*(i/(m-1)*2-1), y-.075, z-q*.62), (x+q*.95*(i/(m-1)*2-1)+u(s, .03), y-.075, z+q*.62), .035, .02, 'chene', 1.4, 6) for i in range(m)]; [pan(s, (x-q*1.02, y-.088, z+q*.66*(i/3*2-1)+u(s, .02)), (x+q*1.02, y-.088, z+q*.66*(i/3*2-1)+u(s, .02)), .03, .02, 'miel', 1.6, 6) for i in range(4)]
            for a in [i/16*tau for i in range(16)]: w = r.uniform(.9, 1.06); s.boule((x+math.cos(a)*q*1.27*w, y-.06, z+math.sin(a)*q*.92*w), (r.uniform(.07, .12), .035, r.uniform(.05, .09)), EN, 1, .15, ton=tuple(v*r.uniform(.86, 1.02) for v in c))
def _patine(s, L, z0, z1, trous=(), n=None): crepi(s, L, z0, z1, trous)
# ------------------------------------------------------------------ les pans de bois
def _colombage(s, L, z0, z1, trous=(), pignon=0, croix=True):
    S = s.sty; r = s.r; k = S['epais']; o = -.04; M = S['pans']; e = .16; g = lambda x: all(abs(x-t[0]) > t[2]/2+(.34 if t[1] < 0 else .26) for t in trous); c = S['bois']
    if pignon: crepi(s, L, z1-.04, z1+pignon-.05, [(0, z1+.6, .55, .65)] if pignon > 3 and not (s.sty.get('_sansoeil')) else [], haut=lambda x: z1+pignon*(1-abs(x)/(L/2))-.04)
    def traverse(z, l):
        x = -L/2+.02
        for t in sorted(t for t in trous if t[1] < z+l/2 and t[1]+t[3] > z-l/2)+[(L/2-.02, 0, 0, 0)]:
            m = 0 if not t[2] else .2 if t[1] < 0 else .13
            if t[0]-t[2]/2-m-x > .15: pan(s, (x, o, z+u(s, .025)), (t[0]-t[2]/2-m, o, z+u(s, .025)), l*k*r.uniform(.9, 1.15), e, c, .8)
            x = t[0]+t[2]/2+m
    traverse(z0+.1, .23)
    if z1-z0 > .5: traverse(z1-.1, .24)
    n = max(1, round(L/(1.5 if M != 'grille' else 1.25))); xs = [-L/2+i*L/n for i in range(n+1)]; ps = []
    for i, x in enumerate(xs):
        bord = i in (0, n); x = max(-L/2+.12, min(L/2-.12, x+(0 if bord else u(s, .12))))
        if bord or g(x): ps.append(x); d_ = 0 if bord else u(s, .07)*(2.4 if M == 'tordu' else 1); pan(s, (x, o-.012, z0-.02), (max(-L/2+.12, min(L/2-.12, x+d_)), o-.012, z1), (.27 if bord else .2)*k*r.uniform(.88, 1.15), e+.03, c, 1.0 if M != 'tordu' else 1.8)
    for t in trous:                    # deux poteaux serrés de part et d'autre de chaque fenêtre
        if t[1] > .3:
            for q in (-1, 1):
                x = t[0]+q*(t[2]/2+.17)
                if abs(x) < L/2-.2 and all(abs(x-p) > .2 for p in ps) and all(v is t or abs(x-v[0]) > v[2]/2+.12 for v in trous): ps.append(x); pan(s, (x, o, z0+.05), (x+u(s, .03), o, z1-.05), .15*k, e, c, .8)
    ps.sort(); a0, b0 = z0+.2, z1-.2
    for i, (a, b) in enumerate(zip(ps, ps[1:])):
        a, b = a+.12, b-.12; m = (a+b)/2; f = [t for t in trous if t[0]+t[2]/2 > a-.05 and t[0]-t[2]/2 < b+.05]
        if b-a < .3: continue
        if f:                          # sous la fenêtre
            t = f[0]
            if t[1] < .3 or t[1]-.2-a0 < .3: continue
            zt = t[1]-.16
            if M in ('croix', 'losange', 'arches') and b-a < 1.7: pan(s, (a, o+.012, a0), (b, o+.012, zt), .13*k, e-.05, c); pan(s, (b, o+.02, a0), (a, o+.02, zt), .13*k, e-.05, c)
            elif M in ('epi', 'courbe'): pan(s, (m, o+.01, a0), (a, o+.01, zt), .13*k, e-.04, c); pan(s, (m, o+.01, a0), (b, o+.01, zt), .13*k, e-.04, c)
            else: [pan(s, (a+(b-a)*q, o+.01, a0), (a+(b-a)*q+u(s, .04), o+.01, zt), .13*k, e-.04, c) for q in ((.5,) if b-a < 1.2 else (.33, .67))]
            continue
        z = b0-a0; q_ = (i+(L > 8)) % 2
        if M == 'croix' and b-a > .5: pan(s, (a, o+.012, a0), (b, o+.012, b0), .16*k, e-.04, c, 1.3); pan(s, (b, o+.02, a0), (a, o+.02, b0), .16*k, e-.05, c, 1.3)
        elif M == 'epi':
            for j in range(3): zz = a0+z*(j+.1)/3; pan(s, (a, o+.01, zz), (m, o+.01, min(b0, zz+(b-a)*.55)), .13*k, e-.04, c); pan(s, (b, o+.01, zz), (m, o+.01, min(b0, zz+(b-a)*.55)), .13*k, e-.04, c)
        elif M == 'losange' and b-a > .5: zm = (a0+b0)/2; [pan(s, (x_, o+.012, zm), (m, o+.012, y_), .14*k, e-.04, c) for x_ in (a, b) for y_ in (a0, b0)]
        elif M == 'courbe':
            sg = 1 if q_ else -1; x0, x1 = (a, b) if sg > 0 else (b, a); p = [(x0+(x1-x0)*t, o+.01, a0+z*(1-(1-t)**2.1)**.8 if t < 1 else b0) for t in (0, .28, .62, 1)]; [pan(s, p[j], p[j+1], (.17-.01*j)*k, e-.03, c, .5) for j in range(3)]
            s.boule((x0+(x1-x0)*.28, o-.06, p[1][2]), (.07, .03, .07), B, 1, ton=nu(s, BOIS[c], .7, .9))
        elif M == 'arches': n_ = 6; p = [(m+(b-a)/2*math.cos(math.pi*(1-t/n_)), o+.01, a0+z*.42+min(z*.5, (b-a)*.5)*math.sin(math.pi*t/n_)) for t in range(n_+1)]; [pan(s, p[j], p[j+1], .13*k, e-.04, c, .4) for j in range(n_)]; pan(s, (a, o+.01, a0+z*.42), (b, o+.01, a0+z*.42), .14*k, e-.03, c)
        elif M == 'grille': [pan(s, (a, o+.012, a0+z*q+u(s, .05)), (b, o+.012, a0+z*q+u(s, .05)), .13*k, e-.04, c) for q in (.33, .67)]; pan(s, (m, o+.015, a0), (m+u(s, .05), o+.015, a0+z*.33), .12*k, e-.05, c) if b-a > .7 else None
        elif M == 'tordu': pan(s, (a, o+.01, a0+z*.1) if q_ else (b, o+.01, a0+z*.05), (b, o+.01, a0+z*.8) if q_ else (a, o+.01, a0+z*.72), .17*k, e-.03, c, 3.2)
        elif M == 'rondins': [pan(s, (a-.05, o-.02, a0+z*(j+.5)/7), (b+.05, o-.02, a0+z*(j+.5)/7), z/7*.92, .17, c, .7) for j in range(7)] if i == 0 or i == len(ps)-2 else pan(s, (a, o+.01, a0+z*.5), (b, o+.01, a0+z*.55), .17*k, e-.03, c)
        else:
            zz = a0+z*r.uniform(.42, .58); pan(s, (a, o+.012, zz), (b, o+.012, zz+u(s, .05)), .15*k, e-.04, c)
            if q_ and b-a > .5: pan(s, (a, o+.015, a0), (b, o+.015, zz-.05), .14*k, e-.05, c, 1.4)
    if pignon:
        q = .42; Lp = L/2*(1-q)*.97; pan(s, (-Lp, o, z1+pignon*q), (Lp, o, z1+pignon*q), .19*k, e, c)
        if pignon > 3:         # la petite fenêtre du grenier est au milieu : deux poteaux, puis le poinçon au-dessus
            [pan(s, (x*.42, o-.01, z1), (x*.4, o-.01, z1+pignon*q), .15*k, e, c) for x in (-1, 1)]; pan(s, (0, o-.01, z1+pignon*q), (0, o-.01, z1+pignon*.95), .2*k, e, c)
        else: pan(s, (0, o-.01, z1), (0, o-.01, z1+pignon*.95), .2*k, e, c)
        for x in (-1, 1):
            if M in ('courbe', 'arches', 'losange'): p = [(x*L*t, o+.01, z1+.05+pignon*q*zz) for t, zz in ((.36, 0), (.31, .42), (.2, .78), (.08, 1.0))]; [pan(s, p[j], p[j+1], .15*k, e-.03, c, .5) for j in range(3)]
            elif M == 'epi': [pan(s, (x*L*(.4-.1*j), o+.01, z1+.05), (x*L*(.3-.1*j), o+.01, z1+pignon*q), .13*k, e-.03, c) for j in range(3)]
            else: pan(s, (x*L*.3, o+.01, z1+.05), (x*L*.12, o+.01, z1+pignon*q), .16*k, e-.03, c, 1.4); pan(s, (x*L*.13, o+.01, z1+pignon*q+.1), (x*.08, o+.01, z1+pignon*.78), .13*k, e-.03, c)
            pan(s, (x*(L/2-.05), o-.015, z1+.02), (x*.04, o-.015, z1+pignon-.03), .2*k, e, c, .5)
# ------------------------------------------------------------------ les fenêtres et leurs volets
def carreaux(s, x, z, l, h, y, quoi):
    r = s.r; c = nu(s, BOIS[s.sty['bois']], .7, .9)
    if quoi == 'papier':              # pas de verre chez les pauvres : du parchemin huilé
        s.nappe(lambda a, b: (x+(a-.5)*l, y+.012*math.sin(a*9)*math.sin(b*7), z+b*h), 6, 6, PA, lambda a, b: nu(s, '#c9b182', .86, 1.06)); s.bloc((x, y-.02, z+h/2), (.05, .05, h), B, .01, ton=c); s.bloc((x, y-.02, z+h*.5), (l, .045, .05), B, .01, ton=c); return
    nx, nz = {'croix':(2, 2), 'petits':(3, 4), 'losange':(1, 1), 'barreaux':(2, 2)}.get(quoi, (2, 2))
    for i in range(nx):
        for j in range(nz): t = r.uniform(.72, 1.12); s.bloc((x-l/2+(i+.5)*l/nx, y, z+(j+.5)*h/nz), (l/nx, .012, h/nz), 'Vitre', .0005, (s.us(.02) if nx > 1 else 0, 0, s.us(.02) if nx > 1 else 0), ton=(t*.95, t, t*.92))
    if quoi == 'losange':
        n = 4; q = l/n
        for d in (-1, 1):
            for i in range(-6, 12):     # des plombs en biais
                p0 = (i*q, 0) if d > 0 else (l-i*q, 0); a = [(p0[0]+d*t, t*1.35) for t in (0, h/1.35)]; t0, t1 = 0, h/1.35
                if d > 0: t0, t1 = max(t0, -p0[0]), min(t1, l-p0[0])
                else: t0, t1 = max(t0, p0[0]-l), min(t1, p0[0])
                if t1-t0 > .05: s.poutre((x-l/2+p0[0]+d*t0, y-.012, z+t0*1.35), (x-l/2+p0[0]+d*t1, y-.012, z+t1*1.35), .012, .012, ME, .001, ton=nu(s, '#4b4842'))
        s.bloc((x, y-.01, z+h/2), (.05, .06, h), B, .01, ton=c)
    elif quoi == 'petits':
        [s.bloc((x-l/2+i*l/nx+s.us(.004), y-.01, z+h/2), (.03 if i % 3 else .05, .045, h), B, .006, ton=c) for i in range(1, nx)]; [s.bloc((x, y-.01, z+j*h/nz+s.us(.006)), (l, .04, .03), B, .006, ton=c) for j in range(1, nz)]
    else: s.bloc((x+s.us(.01), y-.015, z+h/2), (.065, .075, h), B, .012, (0, s.us(.012), 0), ton=c); s.bloc((x, y-.012, z+h*.56), (l, .06, .058), B, .012, (0, s.us(.02), 0), ton=c)
    if quoi == 'barreaux': [s.rond((x-l/2+l*(i+.5)/4, y-.11, z-.02), (x-l/2+l*(i+.5)/4, y-.11, z+h+.02), .014, .014, 6, ME, ton=nu(s, '#57524c')) for i in range(4)]
def _trouee(s, pts, y): s.ajoute([(x, y, z) for x, z in pts], [list(range(len(pts)))], B, C['#2c241d'])
def _motif(s, m, x, z, k, y):
    """la petite découpe au milieu du volet"""
    if m == 'coeur': _trouee(s, [(x+k*.062*math.sin(t)**3*1.25, z+k*.0045*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in [i/18*tau for i in range(18)]], y)
    elif m == 'lune': _trouee(s, [(x+k*.07*math.cos(a), z+k*.07*math.sin(a)) for a in [math.radians(-110+220*i/9)+math.pi for i in range(10)]]+[(x+k*(.03+.052*math.cos(a)), z+k*.055*math.sin(a)) for a in [math.radians(110-220*i/9)+math.pi for i in range(1, 9)]], y)
    elif m == 'trou': _trouee(s, [(x, z+k*.09), (x+k*.055, z), (x, z-k*.09), (x-k*.055, z)], y)
    elif m == 'feuille': _trouee(s, [(x, z-k*.11), (x+k*.05, z-k*.03), (x+k*.045, z+k*.045), (x, z+k*.12), (x-k*.045, z+k*.045), (x-k*.05, z-k*.03)], y); s.rond((x, y-.004, z-k*.16), (x, y-.004, z+k*.08), .004, .004, 5, B, ton=C['#9a8a6a'])
    elif m == 'chat': _trouee(s, [(x+a*k, z+b*k) for a, b in ((-.06, -.06), (.06, -.06), (.07, .02), (.062, .1), (.028, .058), (-.028, .058), (-.062, .1), (-.07, .02))], y)
    elif m == 'champignon': _trouee(s, [(x+a*k, z+b*k) for a, b in ((-.02, -.09), (.02, -.09), (.016, 0), (.075, 0), (.055, .055), (0, .08), (-.055, .055), (-.075, 0), (-.016, 0))], y)
    elif m == 'papillon': [_trouee(s, [(x+q*a*k, z+b*k) for a, b in ((.006, -.02), (.05, -.07), (.045, -.01), (.075, .06), (.03, .06), (.006, .01))], y) for q in (-1, 1)]
    elif m == 'ruche': [_trouee(s, [(x+k*(cx+.026*math.cos(a)), z+k*(cz+.026*math.sin(a))) for a in [i/6*tau+math.pi/6 for i in range(6)]], y) for cx, cz in ((0, 0), (.05, 0), (-.05, 0), (.025, .044), (-.025, .044), (.025, -.044), (-.025, -.044))]
def volet(s, q, w, h, forme, coul, k=1.0):
    """un volet : les gonds en x = 0, il s'étend vers q ; centré en hauteur"""
    r = s.r; c = VOLET[coul]; f = lambda z, a, b, H, y=0, e=.045: s.bloc((q*(a+b)/2, y+s.us(.004), z+s.us(.008)), (b-a-.012, e, H), B, .014, (0, s.us(.012), 0), ton=nu(s, c, .74, 1.14))
    ferr = lambda z: (s.bloc((q*w*.4, -.034, z), (w*.84, .014, .045), ME, .005, ton=nu(s, '#57524c')), s.boule((q*w*.8, -.036, z), (.028, .01, .028), ME, 1, ton=nu(s, '#57524c')))
    bar = lambda z, rot=0, L=.92, y=-.036: s.bloc((q*w/2, y, z), (w*L, .028, .085), B, .01, (0, rot, 0), ton=nu(s, c, .6, .85))
    n = 2 if w < .42 else 3; X = [0]+[w*(i+s.us(.14))/n for i in range(1, n)]+[w]
    haut = {'pointe':lambda t: -.13*abs(t-.5)*2, 'rond':lambda t: -.24*(1-math.sqrt(max(0, 1-t**2))), 'arrondi':lambda t: -.17*(2*t-1)**2, 'barque':lambda t: -.2*t**2.2}.get(forme, lambda t: 0)
    if forme == 'claie':
        [s.rond((q*x, 0, -h/2), (q*(x+u(s, .02)), 0, h/2), .016, .014, 6, B, ton=nu(s, '#8a6a48')) for x in (.03, w*.35, w*.67, w-.03)]; m = round(h/.045)
        for j in range(m): z = -h/2+.04+(h-.08)*j/(m-1); s.tube([(q*x, (.018 if (i+j) % 2 else -.018), z+u(s, .006)) for i, x in enumerate((-.01, w*.19, w*.35, w*.5, w*.67, w*.84, w+.01))], .013, OS, nu(s, c, .75, 1.15), 5, 0)
        return
    if forme == 'peau':
        [s.poutre((q*x, 0, -h/2-.03), (q*x, 0, h/2+.03), .035, .035, B, .01, ton=nu(s, '#7a5a40')) for x in (.02, w-.02)]; [s.poutre((-q*.02, 0, z), (q*(w+.02), 0, z), .035, .035, B, .01, ton=nu(s, '#7a5a40')) for z in (-h/2, h/2)]; m = 14
        e = [(q*(w/2+(w/2-.05)*max(-1, min(1, 1.25*math.cos(a)))*r.uniform(.9, 1.0)), (h/2-.06)*max(-1, min(1, 1.25*math.sin(a)))*r.uniform(.93, 1.0)) for a in [i/m*tau for i in range(m)]]; s.ajoute([(x, -.012, z) for x, z in e], [list(range(m))], CU, nu(s, '#a9835a')); [s.tube([(x, -.014, z), (q*(w/2+(x*q-w/2)*1.16), -.02, z*1.1)], .003, CU, C['#6b4a32'], 3) for x, z in e]; return
    if forme == 'rondins':
        m = max(3, round(w/.085)); [s.rond((q*w*(i+.5)/m, s.us(.004), -h/2+u(s, .02)), (q*w*(i+.5)/m, 0, h/2+u(s, .03)), w/m*.5, w/m*.47, 7, B, ton=nu(s, c, .75, 1.15)) for i in range(m)]; [s.poutre((0, -.05, z), (q*w, -.05, z+u(s, .02)), .05, .035, B, .01, ton=nu(s, c, .6, .8)) for z in (-h*.3, h*.3)]; return
    if forme == 'douves':
        m = max(3, round(w/.1)); [s.bloc((q*w*(i+.5)/m, -.02*math.sin((i+.5)/m*math.pi), s.us(.01)), (w/m-.008, .04, h*(.94+.06*math.sin((i+.5)/m*math.pi))), B, .012, (0, 0, -q*.5*((i+.5)/m-.5)), ton=nu(s, c, .74, 1.15)) for i in range(m)]; [s.tube([(q*w*t, -.03-.02*math.sin(t*math.pi), z) for t in (0, .25, .5, .75, 1)], 1, ME, nu(s, '#57524c'), sect=[(-.004, -.02), (.004, -.02), (.004, .02), (-.004, .02)], plat=(0, 0, 1)) for z in (-h*.32, h*.32)]; return
    if forme == 'roue':          # une vieille roue sciée en deux, clouée sur ses planches
        [f(0, a, b, h) for a, b in zip(X, X[1:])]; [s.poutre((0, -.045, z), (q*w*.94, -.045, z*.1), .035, .03, B, .008, ton=nu(s, '#7d5b3f')) for z in (-w*.8, 0, w*.8)]; s.tube([(q*math.cos(a)*w*.94, -.045, math.sin(a)*w*.94) for a in [math.radians(-86+172*i/9) for i in range(10)]], .03, B, nu(s, '#6a4a33'), 8, 3); return
    if forme == 'depareille': c = VOLET[r.choice(('gris', 'brun', 'guede', 'miel', 'ocre'))]; n = r.choice((2, 3)); X = [0]+[w*(i+s.us(.2))/n for i in range(1, n)]+[w]
    for a, b in zip(X, X[1:]): dh = haut((a+b)/2/w); hh = h+dh*h/1.0-s.us1(.03); f(-h/2+hh/2, a, b, hh)
    if forme == 'cadre':
        [s.bloc((q*x, -.03, 0), (.07, .03, h), B, .01, ton=nu(s, c, .85, 1.1)) for x in (.035, w-.035)]; [s.bloc((q*w/2, -.032, z), (w, .03, .08), B, .01, ton=nu(s, c, .85, 1.1)) for z in (-h/2+.04, 0, h/2-.04)]; [(s.bloc((q*w*.36, -.05, z), (w*.7, .012, .035), ME, .004, ton=C['#4d4843'])) for z in (-h*.36, h*.36)]
    elif forme in ('z', 'barque'): bar(-h*.33); bar(h*.25 if forme == 'barque' else h*.33); L = math.hypot(w*.8, h*.58); s.bloc((q*w/2, -.034, -.0 if forme == 'z' else -h*.04), (.07, .026, L), B, .01, (0, q*math.atan2(w*.8, h*.58), 0), ton=nu(s, c, .6, .85))
    elif forme == 'depareille': bar(-h*r.uniform(.2, .36), s.us(.09)); bar(h*r.uniform(.2, .36), s.us(.09)); r.random() < .5 and s.bloc((q*w*.55, -.04, h*u(s, .1)), (w*.5, .02, .2), B, .008, (0, s.us(.2), 0), ton=nu(s, VOLET['miel']))
    elif forme == 'planches' and coul == 'noir': ferr(-h*.32); ferr(h*.32)
    else: bar(-h*.33, s.us(.02)); bar(h*(.24 if forme in ('rond', 'arrondi', 'pointe') else .33), s.us(.02))
    if forme in ('coeur', 'lune', 'trou', 'feuille', 'chat', 'champignon', 'papillon', 'ruche'): _motif(s, forme, q*w/2, h*.06, min(1.35, w/.3), -.052)
    if forme in ('trou',): _motif(s, forme, q*w/2, -h*.12, min(1.1, w/.36), -.052)
def _fenetre(s, x, z, l=.85, h=1, volets='Volet bleu', lum=False, perce=True, ep=.3, place=(True, True)):
    S = s.sty; r = s.r; ca = S['cadre']; b = BOIS[S['bois']]; carreaux(s, x, z, l+.02, h+.02, .1 if perce else -.02, S['carreaux'] if l > .62 else 'croix')
    dos = lambda: [s.bloc((x+q*(l/2+.04), ep+.02, z+h/2), (.12, .08, h+.2), B, .01, ton=nu(s, b)) for q in (-1, 1)]+[s.bloc((x, ep+.03, z+h/2+q*(h/2+.044)), (l+.3, .11 if q > 0 else .22, .1), B, .01, ton=nu(s, b)) for q in (-1, 1)]
    if ca == 'bois' or not perce or l < .6:
        for q in (-1, 1): s.bloc((x+q*(l/2+.035), -.055, z+h/2), (.13*r.uniform(.9, 1.2), .17, h+.12), B, .03, (0, s.us(.02), 0), ton=nu(s, b, .74, 1.1))
        pan(s, (x-l/2-r.uniform(.16, .26), -.07, z+h+.05+u(s, .012)), (x+l/2+r.uniform(.16, .26), -.07, z+h+.05+u(s, .012)), .17, .2, None, 1.3); s.bloc((x+s.us(.02), -.12, z-.075), (l+r.uniform(.28, .42), .28, .1), B, .03, (0, s.us(.018), 0), ton=nu(s, b, .8, 1.1))
    else:
        pal = PIERRES[S['pierre']]
        for q in (-1, 1):
            zz = z-.04; k = r.random() < .5
            while zz < z+h+.02: hh = min(r.uniform(.2, .32), z+h+.03-zz); hh = z+h+.03-zz if z+h+.03-zz-hh < .1 else hh; a = r.uniform(.3, .38) if k else r.uniform(.17, .22); k = not k; s.bloc((x+q*(l/2+a/2-.015), -.02, zz+hh/2), (a, .26, hh-.012), P, .03, (0, s.us(.012), 0), ton=nu(s, r.choice(pal), .92, 1.15)); zz += hh
        if ca == 'meneau':
            s.bloc((x, -.03, z+h+.13), (l+.62, .28, .24), P, .035, ton=nu(s, pal[1], .95, 1.12)); s.bloc((x, -.1, z+h+.285), (l+.78, .4, .09), P, .025, ton=nu(s, pal[1], .95, 1.12)); s.bloc((x, .02, z+h/2), (.12, .2, h), P, .03, ton=nu(s, pal[1], .98, 1.1)); s.bloc((x, .02, z+h*.62), (l, .18, .11), P, .025, ton=nu(s, pal[1], .98, 1.1))
        elif l > 1.05 or r.random() < .45 or S['taille'] == 'appareil': pan(s, (x-l/2-.3, -.05, z+h+.1), (x+l/2+.3, -.05, z+h+.1), .22, .26, None, 1.2)
        else:                          # un petit arc de pierres
            m = 7; [s.bloc((x+math.sin(a)*(l/2+.14)*1.02, -.03, z+h-.2+math.cos(a)*.34), (.17, .26, .2), P, .025, (0, a*.8, 0), ton=nu(s, r.choice(pal), .92, 1.15)) for a in [math.radians(-72+144*i/(m-1)) for i in range(m)]]; [s.ajoute([(x+q*(l/2+.02), -.03, z+h+.03), (x+q*(l/2+.02), -.03, z+h-.14), (x+q*l*.22, -.03, z+h+.03)], [[0, 1, 2]], P, nu(s, pal[0], .8, .95)) for q in (-1, 1)]
        s.bloc((x, -.12, z-.075), (l+.4, .32, .12), P, .035, (0, s.us(.01), 0), ton=nu(s, r.choice(pal), .95, 1.12))
    if perce: dos()
    if not volets or not S.get('volets'): return
    forme, coul = S['volets']
    for q in (-1, 1):
        if not place[q > 0]: continue
        a = r.choice([.03, .05, .12, .26, .42]); w = l*.5*r.uniform(.97, 1.03); hv = h-.02
        with RU.vif(s), s.obj('volet'), s.dans(T((x+q*(l/2+.13), -.205, z+h/2+.015)) @ R(-q*a, 4, 'Z') @ R(s.us(.022), 4, 'Y')): volet(s, q, w, hv, forme, coul)
# ------------------------------------------------------------------ les portes
def _porte(s, x, z=.02, l=1.15, h=2.2, mat='Bois clair', bas=0, ep=.3, ouverte=99, marches=True, sens=1):
    S = s.sty; r = s.r; b = BOIS[S['bois']]; forme, coul, tour = S['porte']; pal = PIERRES[S['pierre']]; s.bloc((x, ep/2-.03, z-.066), (l+.1, ep+.15, .12), P, .03, ton=nu(s, r.choice(pal), .8, 1.0))
    if tour in ('bois', 'mosaique'):
        for q in (-1, 1): pan(s, (x+q*(l/2+.1), ep/2-.05, z-.04), (x+q*(l/2+.1+r.uniform(0, .03)), ep/2-.05, z+h+.06), .23, ep+.2, None, .8)
        pan(s, (x-l/2-r.uniform(.3, .42), ep/2-.08, z+h+.13), (x+l/2+r.uniform(.3, .42), ep/2-.08, z+h+.13+u(s, .03)), .29, ep+.2, None, 1.1)
    else:
        for q in (-1, 1):
            zz = z-.05; k = r.random() < .5
            while zz < z+h+.02: hh = min(r.uniform(.22, .4), z+h+.03-zz); hh = z+h+.03-zz if z+h+.03-zz-hh < .12 else hh; a = r.uniform(.38, .5) if k else r.uniform(.22, .3); k = not k; s.bloc((x+q*(l/2+a/2-.005), ep/2-.06, zz+hh/2), (a, ep+.14, hh-.014), P, .035, (0, s.us(.01), 0), ton=nu(s, r.choice(pal), .92, 1.15)); zz += hh
        if tour == 'arc':          # un vrai arc de décharge, et un tympan de bois dessous
            m = 9; rr = l/2+.24; s.ajoute([(x+math.cos(a)*(rr-.06), -.045, z+h+math.sin(a)*(rr*.62-.05)) for a in [math.pi*i/12 for i in range(13)]], [list(range(13))], B, nu(s, b, .75, .95)); pan(s, (x-l/2-.12, -.06, z+h+.06), (x+l/2+.12, -.06, z+h+.06), .16, .24, None, .5)
            [s.bloc((x+math.cos(a)*(rr+.08), -.03, z+h+.02+math.sin(a)*(rr*.62+.09)), (.26*r.uniform(.9, 1.15), .3, .27), P, .035, (0, math.pi/2-a, 0), ton=nu(s, r.choice(pal), .92, 1.16)) for a in [math.pi*(i+.5)/m for i in range(m)]]
        else: s.bloc((x, ep/2-.07, z+h+.17), (l+.72, ep+.16, .3), P, .05, (0, s.us(.012), 0), ton=nu(s, r.choice(pal), .92, 1.1)) if r.random() < .5 else pan(s, (x-l/2-.4, ep/2-.07, z+h+.14), (x+l/2+.4, ep/2-.07, z+h+.14), .28, ep+.18, None, 1.0)
    if not hasattr(s, 'portes'): s.portes = []
    s.portes.append((s.T @ T((x-sens*l/2, ep*.55, z)) @ R(math.radians(ouverte)*sens, 4, 'Z'), l, h, 'porte:%s:%s' % (forme, coul), sens))
    if marches:
        n = max(1, min(8, math.ceil((bas+.02)/.19))); large = S.get('perron', 0)
        for i in range(n):
            L = l+.5+.08*i+large*(1+.35*i/max(1, n)); k = 2 if L < 2.4 else 3 if L < 3.4 else 5; X = [-L/2]+[-L/2+L*(j+s.us(.16))/k for j in range(1, k)]+[L/2]; s.bloc((x, -.33-.3*i, z-.115-.19*i-.6), (L-.07, .44, 1.2), P, .01, ton=nu(s, pal[0], .5, .6))          # le cœur : pas de jour entre les pierres
            for a, c in zip(X, X[1:]): s.bloc((x+(a+c)/2, -.33-.3*i+s.us(.012), z-.09-.19*i-.6), (c-a-.014, .47, 1.2), P, .045, (0, s.us(.008), s.us(.02)), ton=nu(s, r.choice(pal), .8, 1.06))
def battant(nom, l, h, forme, coul, sens):
    """la porte elle-même ; le pivot est sur les gonds"""
    s = Forme(nom); s.peint = True; r = s.r; l -= .04; h -= .03; c = {**VOLET, **BOIS}[coul]; n = {'clous':5, 'eglise':6, 'double':4, 'rapiecee':4}.get(forme, r.choice((3, 4, 4, 5))); X = [0]+[l*(i+r.uniform(-.17, .17))/n for i in range(1, n)]+[l]; f = '#57524c'
    pl = lambda a, b, z0, z1, y=0, e=.085, k=c: s.bloc((sens*(a+b)/2, y+s.us(.006), (z0+z1)/2+.012), (b-a-.013, e, z1-z0), B, .02, ton=nu(s, k, .74, 1.12))
    if forme == 'rondins': m = 9; [s.rond((sens*l*(i+.5)/m, 0, .012), (sens*l*(i+.5)/m, s.us(.01), h-r.uniform(0, .04)), l/m*.51, l/m*.48, 8, B, ton=nu(s, c, .74, 1.14)) for i in range(m)]; [s.poutre((sens*.03, y, z), (sens*(l-.03), y, z), .1, .05, B, .01, ton=nu(s, c, .6, .8)) for y in (-.085, .085) for z in (h*.2, h*.8)]; return s
    if forme == 'coupee':              # une porte de ferme, en deux moitiés
        for z0, z1 in ((0, h*.47), (h*.48, h)): [pl(a, b, z0, z1-r.uniform(0, .015)) for a, b in zip(X, X[1:])]; [s.bloc((sens*l*.5, y, z0+(z1-z0)*k), (l*.94, .032, .1), B, .01, ton=nu(s, c, .6, .82)) for y in (-.055, .055) for k in (.17, .83)]
    else:
        for i, (a, b) in enumerate(zip(X, X[1:])):
            hh = h-r.uniform(0, .022)
            if forme == 'judas' and a < l*.5 < b: pl(a, b, 0, h*.62); pl(a, b, h*.74, hh); [s.rond((sens*(a+(b-a)*(j+.5)/3), 0, h*.61), (sens*(a+(b-a)*(j+.5)/3), 0, h*.76), .009, .009, 6, ME, ton=C[f]) for j in range(3)]
            elif forme == 'chatiere' and i == n-1: pl(a, b, .3, hh); s.bloc((sens*(a+b)/2, .0, .16), (b-a-.03, .03, .27), CU, .01, ton=nu(s, '#7a5238'))
            else: pl(a, b, 0, hh, k=c if forme != 'rapiecee' or r.random() < .55 else VOLET[r.choice(('gris', 'miel', 'guede', 'brun'))])
        if forme == 'z': [s.bloc((sens*l*.5, y, h*k), (l*.92, .032, .13), B, .012, ton=nu(s, c, .6, .82)) for y in (-.055, .055) for k in (.17, .83)]; [s.poutre((sens*.1, y, h*.24), (sens*l*.9, y, h*.76), .13, .032, B, .012, ton=nu(s, c, .6, .82)) for y in (-.055, .055)]
        elif forme in ('clous', 'eglise'):
            [s.boule((sens*l*(.12+.76*i/3), y*.05, h*(.12+.76*j/5)), (.026, .014, .026), ME, 1, ton=nu(s, f)) for y in (-1, 1) for i in range(4) for j in range(6)]
        elif forme == 'cuir': [s.nappe(lambda a, b, y=y: (sens*l*(.08+.84*a), y*(.052+.008*math.sin(a*9)*math.sin(b*8)), h*(.1+.8*b)), 8, 12, CU, nu(s, '#7a5238')) for y in (-1, 1)]
        elif forme == 'rapiecee': [s.bloc((sens*l*x, -.055, h*z), (l*w, .028, h*k), B, .01, (0, a, 0), ton=nu(s, VOLET[q])) for x, z, w, k, a, q in ((.4, .3, .55, .09, .05, 'miel'), (.55, .62, .7, .08, -.04, 'gris'), (.7, .85, .35, .12, .02, 'brun'))]
        elif forme == 'hublot': [(s.rond((sens*l*.5, y*.045, h*.7), (sens*l*.5, y*.075, h*.7), .17, .165, 14, B, ton=nu(s, '#6a4a33')), s.rond((sens*l*.5, y*.075, h*.7), (sens*l*.5, y*.08, h*.7), .12, .12, 12, 'Vitre')) for y in (-1, 1)]; [s.bloc((sens*l*.5, y, h*k), (l*.92, .032, .1), B, .01, ton=nu(s, c, .6, .82)) for y in (-.055, .055) for k in (.17, .45)]
        elif forme in ('arrondie', 'ronde'): [s.tube([(sens*(l*.5+math.cos(a)*l*.42), y, h*.62+math.sin(a)*h*.28) for a in [math.pi*i/10 for i in range(11)]], .03, B, nu(s, c, .62, .82), 6) for y in (-.052, .052)]; [s.bloc((sens*l*.5, y, h*k), (l*.92, .032, .1), B, .01, ton=nu(s, c, .6, .82)) for y in (-.055, .055) for k in (.17, .6)]
        else: [s.bloc((sens*l*.5, y, h*k), (l*.92, .032, .12), B, .012, (0, s.us(.02), 0), ton=nu(s, c, .6, .82)) for y in (-.055, .055) for k in (.18, .8)]
    if forme in ('clous', 'eglise', 'double', 'arrondie', 'ronde', 'judas', 'planches', 'chatiere', 'coupee'):          # les pentures, forgées
        for y in (-1, 1):
            for k in (.2, .8): s.bloc((sens*l*.4, y*.075, h*k), (l*.8, .014, .055), ME, .005, ton=nu(s, f)); [s.tube([(sens*l*.74, y*.076, h*k), (sens*l*.82, y*.076, h*k+q*.05), (sens*l*.88, y*.076, h*k+q*.035)], .011, ME, nu(s, f), 5, 1) for q in (-1, 1)] if forme in ('clous', 'eglise', 'arrondie', 'ronde') else None
    for y in (-1, 1): s.boule((sens*l*.88, y*.09, h*.47), .042, ME, 1, ton=nu(s, f)) if forme not in ('clous', 'eglise', 'judas') else s.tube([(sens*l*.87+math.cos(a)*.055, y*.085, h*.46+math.sin(a)*.055) for a in [i/12*tau for i in range(12)]], .01, ME, nu(s, f), 6, 0, True)
    return s
# ------------------------------------------------------------------ les toits
def _chaume(s, x0, x1, d, zm, rise, y0=0, o=.55, ep=.42, creux=.18, nb=5, faite=True):
    """un toit de chaume épais et tout rond (Romain, 24 décembre : « des angles un peu plus arrondis ») : le bord du bas et les rives s'enroulent, les rangs sont des vagues douces, des brins dépassent"""
    S = s.sty; r = s.r; g0 = mel(C[S['paille']], '#a8844f', .45); mo = S['mousse']; dy = d/2; k = rise/dy; ey, ez = dy+o, zm-o*k; L = math.hypot(ey, rise+o*k); ty, tz = -ey/L, (rise+o*k)/L; ny, nz = tz, -ty; xm, hl = (x0+x1)/2, (x1-x0)/2; of = r.uniform(0, 80); RB = .3
    ex = [0, .02, .06, .12, .2, .3]; n = max(2, round((x1-x0-.6)/.2)); X = [x0+q for q in ex]+[x0+.3+(x1-x0-.6)*i/n for i in range(1, n)]+[x1-q for q in ex[::-1]]; nx = len(X)
    sg = lambda x: -creux*(1-((x-xm)/hl)**2); bout = lambda x: math.sqrt(max(0, 1-(1-min(1, min(x-x0, x1-x)/RB))**2))          # 0 au bord de la rive, 1 dedans : un quart de rond
    BO = [(math.radians(q), 0) for q in (-90, -60, -30, 0, 28, 55, 78)]; T_ = []
    for i in range(nb):
        for u_ in ((.0, .05, .12, .24, .42, .62, .82, .95) if i else (.1, .24, .42, .62, .82, .95)): T_.append((i+u_)/nb)
    T_.append(1.0); m = len(BO)+len(T_); vs, tn, tc = [], [], []
    def rang(t): u_ = (t*nb) % 1.0; return (.052*math.exp(-u_*2.2)*min(1, u_/.1+.0) if t > .5/nb else 0), u_          # chaque rang : un bourrelet qui s'efface vers le haut
    for x in X:
        q = bout(x); sag = sg(x)
        for c in (-1, 1):
            w0 = .09*ns(x*.6+of, 1, c*3)+.05*ns(x*1.9+of, 2, c)
            for j in range(m):
                if j < len(BO): a = BO[j][0]; h = ep*.5*(1+math.sin(a)); t = (-.09*math.cos(a)+.10*(1-q)+.02*ns(x*2.6+of, c*3))/1.0; tt = t; l = t*1.6/L*1.0; som = .9 if a > 0 else .72
                else:
                    tt = T_[j-len(BO)]; dec = .16/nb*ns(x*1.1+of, round(tt*nb+.45)*7.3, c*3)+.05/nb*ns(x*4+of, round(tt*nb+.45)*3.1, c); e, u_ = rang(tt); l = tt+(dec if 0 < tt < 1 else 0); h = ep+e; som = 1.02 if u_ > .12 else .86 if tt > .5/nb else .98
                bos = (.055*ns(x*.9+of, l*5, c*3)+.028*ns(x*2.7+of, l*12, c*5))*(1 if j > 4 else .5); h = (h+bos)*(.12+.88*q)+(1-q)*.02; dx = 0; yy = y0+c*(ey+ty*L*l+ny*h); zz = ez+tz*L*l+nz*h+sag*(.35+.65*max(0, min(1, l)))+w0*(1-max(0, min(1, l)))*.6; vs.append((x, yy, zz)); tc.append((l, h))
                k_ = som*(1+.2*ns(x*.8+of, l*4, c*7)+.13*ns(x*5+of, l*22, c)); cc = tuple(min(1, v*k_) for v in g0); ve = max(0, ns(x*.5+of, l*3, c*2.2+4)*1.7+.3*(1-l)-.42+(.12 if c > 0 else 0))*mo; cc = mel(cc, '#74803f', min(.55, ve)) if ve > .02 else cc; tn.append(cc)
        vs.append((x, y0, zm+rise+(ep*1.2)*(.12+.88*q)+sag)); tn.append(tuple(v*.95 for v in g0)); tc.append((1, 0)); vs.append((x, y0, zm+rise+sag-.03)); tn.append(tuple(v*.5 for v in g0)); tc.append((1, 0))
    w = 2*m+2; f, uv = [], []; I = lambda i, c, j: i*w+c*m+j; U_ = lambda v: (vs[v][0]+(3.3 if (v % w) >= m else 0), tc[v][0]*L*.55+tc[v][1]*.2)
    for i in range(nx-1):
        for c in (0, 1):
            for j in range(m-1): f.append([I(i, c, j), I(i, c, j+1), I(i+1, c, j+1), I(i+1, c, j)])
            f.append([I(i, c, m-1), i*w+2*m, (i+1)*w+2*m, I(i+1, c, m-1)]); f.append([I(i, c, 0), I(i+1, c, 0), (i+1)*w+2*m+1, i*w+2*m+1])
    uv = [[U_(v) for v in g] for g in f]
    for i in (0, nx-1): e = [I(i, 0, j) for j in range(m)]+[i*w+2*m]+[I(i, 1, j) for j in range(m-1, -1, -1)]+[i*w+2*m+1]; f.append(e if i == 0 else e[::-1]); uv.append([(vs[v][1], vs[v][2]) for v in f[-1]])
    s.ajoute(vs, f, 'Paille', [[tn[v] for v in g] for g in f], True, uv)
    # les brins : au bord du bas et sur chaque rang, des bouts de paille qui dépassent
    V_, F_, T2 = [], [], []
    def brin(x, c, l, h, lo, bas=0):
        q = bout(x); h = h*(.12+.88*q); g = r.uniform(-.05, .05); la = r.uniform(.006, .014); sag = sg(x)*(.35+.65*max(0, min(1, l))); P = lambda l_, h_, x_: (x_, y0+c*(ey+ty*L*l_+ny*h_), ez+tz*L*l_+nz*h_+sag); a = P(l+lo/L, h+.01, x+g); b = P(l, h+r.uniform(.0, .03)-bas, x); k_ = len(V_); V_.extend([(a[0]-la, a[1], a[2]), (a[0]+la, a[1], a[2]), (b[0]+la*.5, b[1], b[2]), (b[0]-la*.5, b[1], b[2])]); F_.append([k_, k_+1, k_+2, k_+3] if c < 0 else [k_+3, k_+2, k_+1, k_]); cl = r.uniform(.8, 1.3); T2.append(tuple(min(1, v*cl) for v in g0))
    for c in (-1, 1):
        for i in range(round((x1-x0)*26)): x = r.uniform(x0+.06, x1-.06); a = r.uniform(-.2, 1.2); brin(x, c, (-.09*math.cos(a)-r.uniform(.0, .03)+.10*(1-bout(x)))*1.6/L, ep*.5*(1+math.sin(a)), r.uniform(.12, .22))
        for b_ in range(1, nb):
            for i in range(round((x1-x0)*13)): x = r.uniform(x0+.1, x1-.1); l = b_/nb+.16/nb*ns(x*1.1+of, b_*7.3, c*3); brin(x, c, l-r.uniform(.0, .035)/1.0, ep+.055, r.uniform(.12, .24), .03)
    s.ajoute(V_, F_, 'Paille', T2, False)
    if faite: _faitage(s, x0, x1, y0, zm+rise+ep*1.2, creux, k, g0, S['coiffe'])
def _faitage(s, x0, x1, y0, zt, creux, k, g0, quoi):
    r = s.r; xm, hl = (x0+x1)/2, (x1-x0)/2; sg = lambda x: -creux*(1-((x-xm)/hl)**2); L = x1-x0; n = max(8, round(L/.14)); de = .78 if quoi != 'iris' else .55; of = r.uniform(0, 50); nn = math.hypot(1, k); by, bz = 1/nn, -k/nn
    feston = {'torsade':lambda t: .1*abs(math.sin(t*math.pi*round(L/1.05))), 'lattes':lambda t: 0, 'fagots':lambda t: .05*ns(t*L*3), 'iris':lambda t: .1*ns(t*L*2)}[quoi]
    vs, tn, f = [], [], []; co = [(1.0, -.05), (1.035, .0), (1.03, .05), (.98, .095), (.88, .125), (.55, .155), (.0, .175)]
    for i in range(n+1):
        x = x0-.03+(L+.06)*i/n; q_ = min(1, min(i, n-i)/n*L/.22); q_ = math.sqrt(max(0, 1-(1-q_)**2)); a = de*(1+feston(i/n))*(.9+.1*q_); p = [(-a*t, -.05+(h+.05)*(.1+.9*q_)) for t, h in co]+[(a*t, -.05+(h+.05)*(.1+.9*q_)) for t, h in co[-2::-1]]
        for y, h in p: vs.append((x, y0+math.copysign(abs(y)*by, y) if y else y0, zt+sg(x)+abs(y)*bz+h+.02*ns(x*2+of, y*3))); q = (1.1 if abs(y) < a*.9 else .85)*(1+.14*ns(x*3+of, y*2)); tn.append(tuple(min(1, v*q) for v in (g0 if quoi != 'iris' else C['#6f6a45'])))
    m = 2*len(co)-1; f = [[i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j] for i in range(n) for j in range(m-1)]+[list(range(m))[::-1], [n*m+j for j in range(m)]]; uv = [[(vs[v][0], vs[v][1]*1.0) for v in g] for g in f]; s.ajoute(vs, f, 'Paille', [[tn[v] for v in g] for g in f], True, uv)
    P_ = lambda x, y, h=.16: (x, y0+y*by, zt+sg(x)+abs(y)*bz+h)
    if quoi == 'torsade':
        for c in (-1, 1): s.tube([P_(x0+L*i/(2*round(L/.7)), c*(.32 if i % 2 else .6), .13) for i in range(2*round(L/.7)+1)], .022, B, nu(s, '#7d5f42'), 5); [s.tube([P_(x0, c*d_, .13), P_(xm, c*d_, .14), P_(x1, c*d_, .13)], .02, B, nu(s, '#7d5f42'), 5, 4) for d_ in (.3, .62)]
    elif quoi == 'lattes': [s.tube([P_(x0, c*d_, .13+.02*u(s, 1)), P_(x0+L*.33, c*d_, .14), P_(x0+L*.67, c*d_, .14), P_(x1, c*d_, .13)], .025, B, nu(s, '#7d5f42'), 6, 3) for c in (-1, 1) for d_ in (.28, .62)]; [s.poutre(P_(x, .66, .15), P_(x, .2, .19), .05, .03, B, .008, ton=nu(s, '#7d5f42')) or s.poutre(P_(x, -.66, .15), P_(x, -.2, .19), .05, .03, B, .008, ton=nu(s, '#7d5f42')) for x in [x0+L*(i+.5)/round(L/.9) for i in range(round(L/.9))]]
    elif quoi == 'iris':        # le faîte est scellé à la terre, et on y plante des iris pour que les racines tiennent tout
        for i in range(round(L*7)):
            x, y = r.uniform(x0+.1, x1-.1), u(s, .2); z0 = P_(x, y, .15); a = r.uniform(0, tau); h = r.uniform(.18, .4); q = .012; s.ajoute([(z0[0]-q, z0[1], z0[2]), (z0[0]+q, z0[1], z0[2]), (z0[0]+math.cos(a)*h*.3, z0[1]+math.sin(a)*h*.3, z0[2]+h)], [[0, 1, 2]], MA, nu(s, '#6f8048', .7, 1.2))
            if i % 7 == 0: s.boule((z0[0]+.03, z0[1], z0[2]+h+.03), (.035, .035, .05), MA, 1, .2, ton=nu(s, r.choice(('#8a7d9c', '#c9bfa8', '#9b93a8')))); s.rond(z0, (z0[0]+.03, z0[1], z0[2]+h), .005, .004, 4, MA, ton=nu(s, '#6f8048'))
    else:
        for i in range(max(3, round(L/.75))): x = x0+L*(i+.5)/max(3, round(L/.75))+u(s, .1); [s.tube([P_(x+u(s, .05), c*.72, .14), P_(x, c*.1, .2), P_(x+u(s, .06), -c*.24, .42)], [.035, .032, .024], B, nu(s, '#7a6248'), 6) for c in (-1, 1)]
def _ecailles(s, x0, x1, d, zm, rise, mat='Tuile', y0=0, o=.45, tx=.46, ty=.5, ep=.12, creux=.1, cotes=(-1, 1)):
    S = s.sty; r = s.r; q_ = S['toit'] or ('rousse' if mat == 'Tuile' else 'bardeau'); pal = [C[c] for c in TUILES[q_]]; bois = q_.startswith('bardeau'); m_ = B if bois else P; tx, ty = {'lauze':(.52, .46)}.get(q_, (.24, .5) if bois else (.27, .36)); dy = d/2; k = rise/dy; ey, ez = dy+o, zm-o*k; L = math.hypot(ey, rise+o*k); a = math.atan2(rise+o*k, ey); xm, hl = (x0+x1)/2, (x1-x0)/2; of = r.uniform(0, 80); mo = S['mousse']
    if q_ == 'lauze' or x1-x0 > 9: tx, ty = tx*1.2, ty*1.18
    sag = lambda x: -creux*1.6*(1-((x-xm)/hl)**2)+.045*ns(x*.6+of)
    for c in cotes:
        vs = []; X = [x0+.05+(x1-x0-.1)*i/6 for i in range(7)]
        for x in X: sg = sag(x); vs += [(x, y0+c*(ey-.05), ez+.02+sg*.4), (x, y0, zm+rise+.02+sg), (x, y0, zm+rise+ep+sg), (x, y0+c*(ey-.05), ez+ep+sg*.4)]
        s.ajoute(vs, [[0, 1, 2, 3], [27, 26, 25, 24]]+[[4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j] for i in range(6) for j in range(4)], B, nu(s, '#4f3f31'))
        nr = max(2, round(L/ty)); wy = L/nr
        for j in range(nr):
            x = x0-r.uniform(0, tx*.5)*(j % 2)
            while x < x1-.05:
                w = tx*r.uniform(.72, 1.3) if bois or q_ == 'lauze' else tx*r.uniform(.92, 1.08); xa, xb = max(x, x0-.03), min(x+w, x1+.03); x += w
                if xb-xa < .07: continue
                xc = (xa+xb)/2; q = (j+.42)*wy+u(s, .03); t = q/L; M = T((xc, y0+c*(ey-math.cos(a)*q), ez+math.sin(a)*q+ep+.045+sag(xc)*(.4+.6*t)+u(s, .012))) @ R(c*(-a+.09+u(s, .03))*-1*-1, 4, 'X') @ R(u(s, .05 if bois else .035), 4, 'Z') @ R(u(s, .035), 4, 'Y')
                e = {'lauze':r.uniform(.05, .095)}.get(q_, .038 if bois else .045); g = r.choice(pal); b_ = r.uniform(.76, 1.14); g = tuple(min(1, v*b_) for v in g); ve = max(0, ns(xc*.5+of, t*3, c*3)*1.6+.35*(1-t)-.3+.1*(c > 0))*mo; g = mel(g, '#6c7046', min(.75, ve*r.uniform(.6, 1.3))) if ve > .02 else g; tuile(s, M, (xb-xa)*.965, wy*1.22+u(s, .04), e, m_, g, c, 'ronde' if q_ in ('rousse', 'brune') else 'brute')
    if len(cotes) == 2:
        n = max(3, round((x1-x0)/.42)); mm = B if bois else P
        for i in range(n): x = x0+(x1-x0)*(i+.5)/n; s.bloc((x, y0+u(s, .015), zm+rise+ep+.1+sag(x)), ((x1-x0)/n*1.08, .4, .2), mm, .07, (0, u(s, .05), u(s, .03)), haut=(1, .42), ton=nu(s, r.choice(pal), .78, 1.08))
def pente_(s_, a, p):
    """le repère d'une tuile sur un pan qui descend vers s_ (à gauche ou à droite) ; p = sa place"""
    M = Matrix(((0, -s_*math.cos(a), s_*math.sin(a), p[0]), (s_, 0, 0, p[1]), (0, math.sin(a), math.cos(a), p[2]), (0, 0, 0, 1))); return M
def tuile(s, M, l, w, e, mat, g, c, forme):
    """le bas est du côté de c ; une tuile a le bout rond, un bardeau ou une lauze l'ont cassé n'importe comment"""
    r = s.r; b = c*w/2; h = -c*w/2; x = l/2; j = lambda a: r.uniform(-a, a)
    if forme == 'ronde': p = [(-x, h), (x, h), (x, b*.62), (x*.55, b*.94), (0, b*1.02), (-x*.55, b*.94), (-x, b*.62)]
    else: p = [(-x+j(.015), h), (x+j(.015), h), (x+j(.02), b*.9+j(.03)), (x*.2+j(l*.2), b+j(.035)), (-x+j(.02), b*.9+j(.03))]
    n = len(p); vs = [M @ Vector((a, y, z)) for z in (e/2, -e/2) for a, y in p]; s.ajoute(vs, [list(range(n))]+[[i, n+i, n+(i+1) % n, (i+1) % n] for i in range(1, n)], mat, g, False, [[(q[0], q[1]) for q in p]]+[[(0, 0), (0, e), (.1, e), (.1, 0)]]*(n-1))
def _cone(s, c, r_, h, mat, n0=None, ty=.5, dx=0, r1=.02, creux=None):
    S = s.sty; r = s.r; q_ = S.get('toit_tour') or S['toit'] or 'bardeau'; pal = [C[x] for x in TUILES[q_]]; bois = q_.startswith('bardeau'); mo = S['mousse']; of = r.uniform(0, 80)
    if creux is None: s.tour([(r_*.97, 0), (r1*.9, h*.97)], 16, B, c, ton=C['#4f3f31'], dx=dx*.97)
    else:
        for i in range(32):
            a0, a1 = i/32*tau, (i+1)/32*tau; q = lambda a_, rr, z_, d_: (c[0]+math.cos(a_)*rr+d_, c[1]+math.sin(a_)*rr, c[2]+z_)
            s.ajoute([q(a0, r_*.97, 0, 0), q(a1, r_*.97, 0, 0), q(a1, r1*.9, h*.97, dx*.97), q(a0, r1*.9, h*.97, dx*.97), q(a0, creux, 0, 0), q(a1, creux, 0, 0)], [[0, 1, 2, 3], [4, 5, 1, 0]], B, C['#4f3f31'])
    ty *= .8; L = math.hypot(r_-r1, h); nr = max(2, round(L/ty)); a = math.atan2(h, r_-r1)
    for k in range(nr):
        q = (k+.42)/nr; rr = r_+(r1-r_)*q; n = max(5, round(tau*(r_+(r1-r_)*k/nr)/.3)); w = tau*(r_+(r1-r_)*max(0, (k-.05)/nr))/n
        for i in range(n):
            t = (i+(k % 2)*.5+u(s, .1))/n*tau; M = T((c[0]+dx*q, c[1], c[2])) @ R(t, 4, 'Z') @ T((0, -rr-.05, h*q+.05+u(s, .015))) @ R(a-.08+u(s, .03), 4, 'X') @ R(u(s, .05), 4, 'Z'); g = r.choice(pal); b_ = r.uniform(.76, 1.14); g = tuple(min(1, v*b_) for v in g); ve = max(0, ns(math.cos(t)*2+of, math.sin(t)*2, q*4)*1.5+.3*(1-q)-.3)*mo; g = mel(g, '#6c7046', min(.75, ve*r.uniform(.6, 1.3))) if ve > .02 else g; tuile(s, M, w*r.uniform(.9, 1.06), L/nr*1.24, .042 if bois else .05, B if bois else P, g, -1, 'brute')
    s.boule((c[0]+dx, c[1], c[2]+h+.08), .16+r1, ME, 1, ton=nu(s, '#6a655c'))
def _cheminee(s, x, y, z0, z1, l=.85, e=.75):
    S = s.sty; r = s.r; q = S['chem']; pal = PIERRES[S['pierre']]; pen = u(s, .05) if q != 'penchee' else r.choice((-1, 1))*.13; k = 1.25 if q == 'grosse' else 1.0; l, e = l*k, e*k; X = lambda z: x+pen*(z-z0)*(z > z0); br = ('#94604a', '#83523f', '#a36f55', '#77493a', '#ab7f62')
    if q == 'ronde':
        z = z0
        while z < z1: h = min(r.uniform(.15, .24), z1-z+.02); n = r.choice((7, 8, 9)); o = r.random(); rr = l*.5*(1-.1*(z-z0)/(z1-z0)); [s.bloc((X(z)+math.cos(a)*rr, y+math.sin(a)*rr, z+h/2), (.26, tau*rr/n*1.02, h*.97), P, .05, (0, 0, a), ton=nu(s, r.choice(pal), .8, 1.14)) for a in [(i+o)/n*tau for i in range(n)]]; z += h
        s.tour([(l*.42, 0), (l*.42, z1-z0)], 9, P, (x, y, z0), ton=C['#4a4138'], dx=pen*(z1-z0))
    elif q == 'enduit':
        s.tour([(l*.6, 0), (l*.55, (z1-z0)*.5), (l*.5, (z1-z0)*.93), (l*.56, z1-z0)], 8, EN, (x, y, z0), ton=nu(s, ENDUIT[S['enduit']], .86, .98), dx=pen*(z1-z0), ang=math.pi/8); [s.bloc((X(z)+math.cos(a)*l*.52, y+math.sin(a)*l*.52, z), (.09, .26, .16), P, .03, (0, 0, a), ton=nu(s, r.choice(pal))) for a, z in [(r.uniform(0, tau), r.uniform(z0+.2, z1-.2)) for _ in range(9)]]
    else:
        z = z0; bq = q == 'brique'; s.bloc(((x+X(z1))/2, y, (z0+z1)/2), (l*.86, e*.86, z1-z0), P, .02, (0, pen, 0), ton=C['#6d5f4e'])
        while z < z1-.03:
            h = min(.105 if bq else r.uniform(.17, .32), z1-z); f = 1-.14*(z-z0)/(z1-z0); L_, E_ = l*f, e*f; o = r.random() < .5
            for c in (-1, 1):
                for ax in (0, 1):
                    LL = L_ if ax == 0 else E_; n = max(2, round(LL/(.24 if bq else r.uniform(.28, .46)))); b_ = [-LL/2]+[-LL/2+LL*(i+(.5 if bq and o else 0)*(i < n)+u(s, .12))/n for i in range(1, n)]+[LL/2]
                    for a, d_ in zip(b_, b_[1:]):
                        if d_-a < .06: continue
                        w = d_-a-.012; t = .13 if not bq else .11; p = ((a+d_)/2, c*(E_/2-t/2+.02+u(s, .012))) if ax == 0 else (c*(L_/2-t/2+.02+u(s, .012)), (a+d_)/2); s.bloc((X(z)+p[0], y+p[1], z+h/2), (w, t, h-.012) if ax == 0 else (t, w, h-.012), P, .022 if bq else .035, (0, 0, u(s, .03)), ton=nu(s, r.choice(br if bq else pal), .8, 1.14))
            z += h
    xh = X(z1); g = nu(s, pal[0], .8, .95); s.bloc((xh, y, z1+.05), (l*1.14, e*1.14, .12), P, .04, (u(s, .02), u(s, .02), u(s, .04)), ton=g); s.bloc((xh, y, z1+.115), (l*.5, e*.5, .02), P, .004, ton=C['#1f1a16'])
    t = r.choice(('mitre', 'pot', 'dalle')) if q != 'grosse' else 'dalle'
    if t == 'mitre': [s.bloc((xh+c*l*.2, y, z1+.32), (.07, e*.95, .5), P, .02, (0, -c*.62, 0), ton=nu(s, pal[1], .8, 1.0)) for c in (-1, 1)]
    elif t == 'pot': s.tour([(.2, 0), (.24, .06), (.17, .16), (.15, .4), (.19, .46), (.15, .46), (.12, .2)], 11, P, (xh, y, z1+.1), ton=nu(s, '#9a6248', .85, 1.05))
    else: [s.bloc((xh+a*l*.38, y+c*e*.36, z1+.22), (.15, .15, .26), P, .03, ton=nu(s, r.choice(pal), .8, 1.1)) for a in (-1, 1) for c in (-1, 1)]; s.bloc((xh, y, z1+.39), (l*1.2, e*1.25, .1), P, .04, (u(s, .04), u(s, .04), u(s, .06)), ton=nu(s, r.choice(pal), .8, 1.0))
# ------------------------------------------------------------------ le branchement
def _brancher():
    G = globals()
    def lier(nom):
        vieux, neuf = getattr(Forme, nom), G['_'+nom]
        def h(s, *a, **k):
            if getattr(s, 'sty', None) is None: return vieux(s, *a, **k)
            if s.dedansobj: return neuf(s, *a, **k)
            with s.obj('#'+nom): return neuf(s, *a, **k)
        setattr(Forme, nom, h)
    for n in ('pierres', 'pierres_pignon', 'patine', 'colombage', 'fenetre', 'porte', 'chaume', 'ecailles', 'cone', 'cheminee'): lier(n)
    for nom in ('paroi', 'pignon'):         # le corps du mur : la couleur du mortier ou de la terre
        def f(s, *a, _v=getattr(Forme, nom), _i=3, _t={'paroi':6, 'pignon':5}[nom], **k):
            S = getattr(s, 'sty', None)
            if S and len(a) > _i and a[_i] in ('Torchis', 'Pierre', 'Bois clair', 'Bois'):
                a = list(a); c = {'Torchis':lambda: tuple(v*.86 for v in C[ENDUIT[S['enduit']]]), 'Pierre':lambda: C[S['mortier']]}.get(a[_i], lambda: tuple(v*.7 for v in C[BOIS[S.get('planches') or S['bois']]]))(); a[_i] = EN if a[_i] in ('Torchis', 'Pierre') else B; k['ton'] = c
                if len(a) > _t: a[_t] = c; k.pop('ton')
            return _v(s, *a, **k)
        setattr(Forme, nom, f)
    vb = Forme.battant
    Forme.battant = staticmethod(lambda nom, l, h, mat, sens, peint=False: battant(nom, l, h, *mat.split(':')[1:3], sens) if str(mat).startswith('porte:') else vb(nom, l, h, mat, sens, peint))
_brancher()
