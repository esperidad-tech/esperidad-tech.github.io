#!/usr/bin/env python3
# assembler.py <plan.json> <squelette.json> <dossier de sortie> [--vite] [--fin N]
#
# L'ARMURE DE GROSBEC EN PIÈCES RIGIDES (Romain, 2 décembre, 0 h 44 : « Commence le travail de l'armure » ; avant : « elle s'étire »,
# « chaque élément séparé », « le bug sur les animations de Grosbec »).
#
# Avant : l'armure était une seule peau souple, tirée par plusieurs os à la fois : dès qu'un bras se levait, l'épaulière s'étirait comme
# du chewing-gum. Maintenant : chaque pièce (casque, cuirasse, épaulière, brassard, gantelet, jupe, cuissard, genouillère, jambière) est un
# objet à part, fait d'après la planche éclatée, et suit UN SEUL os : elle ne se déforme plus jamais.
#
# Ce que fait l'outil, d'après le plan (plan.json) :
#  1. il charge chaque pièce, la tourne, la met à sa taille et à sa place sur le squelette au repos ;
#  2. il l'allège (moins de triangles) et refait ses arêtes vives ;
#  3. il déplie toutes les pièces sur UNE image, proprement (les images d'origine sont en mille miettes), et y recopie leurs couleurs ;
#     il en tire la carte des lueurs (verre des lanternes, disque de la poitrine, yeux, fissures) et celle du métal (l'or brille) ;
#  4. il coupe les pièces qui plient (gantelet : avant-bras et poing ; botte : tibia, pied, bout du pied ; cuirasse : poitrine et ventre ;
#     jupe : ceinture et lamelles), refait à droite ce qui est à gauche (miroir), ajoute un corps sombre sous les plaques ;
#  5. il écrit une seule peau où chaque sommet suit un seul os (peau.json, peau.bin, images) ; monter.mjs en fait le fichier 3D.
#
# --vite : sans alléger ni refaire l'image (les pièces telles quelles, chacune avec son image) : pour régler les places.
# --fin N : l'image est calculée N fois plus fine puis réduite (2 par défaut : plus net).
import sys, json, os, math, struct
import numpy as np, trimesh, cv2
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith('--')]
VITE = '--vite' in sys.argv
FIN = int(sys.argv[sys.argv.index('--fin') + 1]) if '--fin' in sys.argv else 2
fplan, fsq, sortie = args[:3]
plan = json.load(open(fplan)); dossier = os.path.dirname(os.path.abspath(fplan)); os.makedirs(sortie, exist_ok=True)
SQ = json.load(open(fsq))['os']
OS = {o['nom']: np.array(o['monde'], float).reshape(4, 4).T for o in SQ}   # (matrices de repos, dans le modèle)
NOMS = [o['nom'] for o in SQ] + [s['nom'] for s in plan.get('suiveurs', [])]
for s in plan.get('suiveurs', []): OS[s['nom']] = OS[s['suit']]   # (un suiveur est au repos là où est l'os qu'il suit)

def point(a): return OS[a][:3, 3].copy() if isinstance(a, str) else np.array(a, float)
def miroir_nom(n): return 'Right' + n[4:] if n.startswith('Left') else 'Left' + n[5:] if n.startswith('Right') else n
def unite(v): return v / max(np.linalg.norm(v), 1e-12)
def rot(axe, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axe])
def euler_yxz(x, y, z): return rot('y', y) @ rot('x', x) @ rot('z', z)   # (comme three.js, ordre YXZ)

# ---------- charger une pièce ----------
def charger(f):
    sc = trimesh.load(f, process=False)
    if isinstance(sc, trimesh.Scene):
        ms = []
        for n in sc.graph.nodes_geometry:
            T, g = sc.graph[n]; m = sc.geometry[g].copy(); m.apply_transform(T); ms.append(m)
        m = ms[0] if len(ms) == 1 else trimesh.util.concatenate(ms)
    else: m = sc
    V = np.asarray(m.vertices, float); F = np.asarray(m.faces, np.int64); UV = np.asarray(m.visual.uv, float)
    tex = np.asarray(m.visual.material.baseColorTexture.convert('RGB'))
    N = np.asarray(m.vertex_normals, float)
    return V, F, UV, tex, N

def placer(P, V, Vref=None):
    """La pièce à sa place dans la pose de repos. Renvoie (positions, matrice de rotation).
    Vref : la pièce propre (pour une pièce abîmée, déjà posée sur elle par aligner) : sa taille et sa place servent de mesure."""
    if Vref is None: Vref = V
    if 'long' in P:   # le long d'un membre : le haut de la pièce au point « de », son axe vers « vers »
        L = P['long']; A, B = point(L['de']), point(L['vers']); d = unite(B - A); y = -d
        f = np.array(L.get('face', [0, 0, 1]), float); z = unite(f - f.dot(y) * y); x = np.cross(y, z)
        R = np.stack([x, y, z], axis=1) @ rot('y', L.get('tour', 0)) @ euler_yxz(*L.get('pencher', [0, 0, 0]))
        Rl = rot('y', L.get('tour', 0)) @ euler_yxz(*L.get('pencher', [0, 0, 0])); W = V @ Rl.T   # (dans le repère de la pièce, tournée sur elle-même)
        Wr = Vref @ Rl.T; mn, mx = Wr.min(0), Wr.max(0); t = mx - mn
        k = P['haut'] / t[1] if 'haut' in P else P['large'] / t[0] if 'large' in P else P['profond'] / t[2] if 'profond' in P else 1
        haut0 = np.array([(mn[0] + mx[0]) / 2, mx[1], (mn[2] + mx[2]) / 2]); et = np.array(P.get('etirer', [1, 1, 1]), float)
        base = np.stack([x, y, z], axis=1)
        return ((W - haut0) * k * et) @ base.T + A + d * L.get('debut', 0) + np.array(P.get('decale', [0, 0, 0]), float), R
    R = euler_yxz(*P.get('tourner', [0, 0, 0])); W = V @ R.T; Wr = Vref @ R.T; mn, mx = Wr.min(0), Wr.max(0); t = mx - mn
    k = P['haut'] / t[1] if 'haut' in P else P['large'] / t[0] if 'large' in P else P['profond'] / t[2] if 'profond' in P else 1
    return (W - (mn + mx) / 2) * k * np.array(P.get('etirer', [1, 1, 1]), float) + np.array(P['centre'], float), R

def aligner(V, Vref, nom=''):
    """GROSBEC ABÎMÉ (Romain, 6 déc., 18 h 36 : « le deuxième un peu détruit, le troisième très très abîmé ») : une pièce abîmée (refaite par
    Higgsfield d'après la propre) est posée sur la pièce propre — même taille, même place —, pour reprendre ensuite tels quels les réglages
    de la propre (os, place, coupes, miroir). Meshy rend chaque objet à la même hauteur : une pièce qui a perdu un morceau (le casque sans sa
    crête) serait grossie. Ici : une échelle et un décalage (pas de rotation : les deux sont vues de face pareil), trouvés en rapprochant
    les deux surfaces, où seuls les 60 % de points les mieux appariés comptent (ce qui est arraché ne tire pas) ; plusieurs départs, on garde
    celui où les deux surfaces se couvrent le mieux l'une l'autre."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(1)
    A = V[rng.choice(len(V), min(len(V), 15000), replace=False)]; B = Vref[rng.choice(len(Vref), min(len(Vref), 15000), replace=False)]
    tA, tB = cKDTree(A), cKDTree(B); amn, amx, bmn, bmx = A.min(0), A.max(0), B.min(0), B.max(0)
    def score(s, t, q=0.6):
        d1, _ = tB.query(A * s + t); d2, _ = tA.query((B - t) / s); return np.sort(d1)[:int(len(d1) * q)].mean() + np.sort(d2)[:int(len(d2) * q)].mean() * s
    meilleur = None
    for s0 in np.linspace(0.6, 1.25, 14):
        for ancre in ('bas', 'milieu', 'haut'):
            ca = np.array([(amn[0] + amx[0]) / 2, {'bas': amn[1], 'milieu': (amn[1] + amx[1]) / 2, 'haut': amx[1]}[ancre], (amn[2] + amx[2]) / 2])
            cb = np.array([(bmn[0] + bmx[0]) / 2, {'bas': bmn[1], 'milieu': (bmn[1] + bmx[1]) / 2, 'haut': bmx[1]}[ancre], (bmn[2] + bmx[2]) / 2])
            s, t = s0, cb - s0 * ca
            for _ in range(30):
                P = A * s + t; d, j = tB.query(P); k = d <= np.quantile(d, 0.6); p, q = A[k], B[j[k]]
                pm, qm = p.mean(0), q.mean(0); s = max(0.4, min(1.6, ((p - pm) * (q - qm)).sum() / max(((p - pm) ** 2).sum(), 1e-12))); t = qm - s * pm
            e = score(s, t)
            if meilleur is None or e < meilleur[0]: meilleur = (e, s, t, s0, ancre)
    e, s, t, s0, ancre = meilleur
    print(f"  {nom} posée sur la propre : échelle {s:.3f}, décalage {np.round(t, 3)} (écart {e:.4f} ; départ {s0:.2f}, {ancre})")
    return V * s + t

def alleger(V, F, n):
    import pyfqmr
    m = trimesh.Trimesh(V, F, process=False); m.merge_vertices(merge_tex=True, merge_norm=True)
    v, f = np.asarray(m.vertices, float), np.asarray(m.faces, np.int64)
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f = f[ok]
    if n and len(f) > n * 1.05:
        s = pyfqmr.Simplify(); s.setMesh(v, f); s.simplify_mesh(target_count=int(n), aggressiveness=6, preserve_border=True, verbose=False)
        v, f, _ = s.getMesh(); v = np.asarray(v, float); f = np.asarray(f, np.int64)
    a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); f = f[a > 1e-10]
    return v, f

def aretes_vives(V, F, angle=38.0):
    """Des normales lisses sur les surfaces courbes, cassées sur les arêtes vives (les sommets y sont dédoublés)."""
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); aire = np.linalg.norm(fn, axis=1); fu = fn / np.maximum(aire, 1e-12)[:, None]
    nf = len(F); cf = np.repeat(np.arange(nf), 3); cv = F.reshape(-1); ordre = np.argsort(cv, kind='stable'); cf_s, cv_s = cf[ordre], cv[ordre]
    nb = np.bincount(cv_s, minlength=len(V)); deb = np.concatenate([[0], np.cumsum(nb)[:-1]])
    k = nb[cv_s]; i = np.repeat(np.arange(len(cv_s)), k); pas = np.arange(len(i)) - np.repeat(np.cumsum(k) - k, k); j = deb[cv_s][i] + pas
    garde = (fu[cf_s[i]] * fu[cf_s[j]]).sum(1) > math.cos(math.radians(angle))
    acc = np.zeros((len(cv_s), 3)); np.add.at(acc, i[garde], fn[cf_s[j[garde]]])
    cn = np.zeros((nf * 3, 3)); cn[ordre] = acc / np.maximum(np.linalg.norm(acc, axis=1), 1e-12)[:, None]
    cle = np.concatenate([cv[:, None].astype(np.int64), np.round(cn * 50).astype(np.int64)], axis=1)
    _, prem, inv = np.unique(cle, axis=0, return_index=True, return_inverse=True)
    return V[cv[prem]], cn[prem], inv.reshape(-1, 3).astype(np.int64)

def couper(V, A, F, n, o):
    """Coupe par un plan (point o, direction n). Renvoie (V, A, F du côté de n), (V, A, F de l'autre côté). A : ce que porte chaque sommet."""
    n = unite(np.array(n, float)); d = (V - np.array(o, float)) @ n; cote = d > 0; nbp = cote[F].sum(1)
    Vn, An = [V], [A]; base = len(V); plus = [F[nbp == 3]]; moins = [F[nbp == 0]]; nouv_v, nouv_a = [], []
    for f in F[(nbp == 1) | (nbp == 2)]:
        c = cote[f]; seul = c.sum() == 1; ia = int(np.where(c == seul)[0][0])   # (le sommet seul de son côté)
        a, b, cc = f[ia], f[(ia + 1) % 3], f[(ia + 2) % 3]
        def inter(p, q):
            t = d[p] / (d[p] - d[q]); nouv_v.append(V[p] + t * (V[q] - V[p])); nouv_a.append(A[p] + t * (A[q] - A[p])); return base + len(nouv_v) - 1
        pab, pac = inter(a, b), inter(a, cc)
        un, deux = np.array([[a, pab, pac]]), np.array([[pab, b, cc], [pab, cc, pac]])
        (plus if seul else moins).append(un); (moins if seul else plus).append(deux)
    if nouv_v: Vn.append(np.array(nouv_v)); An.append(np.array(nouv_a))
    V2, A2 = np.concatenate(Vn), np.concatenate(An)
    def compacter(Fs):
        Fs = np.concatenate(Fs) if len(Fs) else np.zeros((0, 3), np.int64)
        if not len(Fs): return np.zeros((0, 3)), np.zeros((0, A.shape[1])), Fs
        u, inv = np.unique(Fs.reshape(-1), return_inverse=True); return V2[u], A2[u], inv.reshape(-1, 3)
    return compacter(plus), compacter(moins)

# ---------- formes du corps sombre ----------
def tube(A, B, ra, rb, n=10):
    A, B = np.array(A, float), np.array(B, float); d = unite(B - A); u = unite(np.cross(d, [0.3, 0.2, 0.93])); w = np.cross(d, u)
    ang = np.arange(n) * 2 * math.pi / n; c = np.cos(ang)[:, None] * u + np.sin(ang)[:, None] * w
    V = np.concatenate([A + c * ra, B + c * rb, [A], [B]]); N = np.concatenate([c, c, [-d], [d]]); F = []
    for i in range(n):
        j = (i + 1) % n; F += [[i, j, n + j], [i, n + j, n + i], [2 * n, j, i], [2 * n + 1, n + i, n + j]]
    return V, N, np.array(F, np.int64)
def boule(C, r, n=10, m=7):
    V, F = [], []
    for a in range(m + 1):
        t = math.pi * a / m
        for b in range(n): p = 2 * math.pi * b / n; V.append([math.sin(t) * math.cos(p), math.cos(t), math.sin(t) * math.sin(p)])
    for a in range(m):
        for b in range(n):
            i, j = a * n + b, a * n + (b + 1) % n; F += [[i, j, i + n], [j, j + n, i + n]]
    V = np.array(V); return V * r + np.array(C, float), V, np.array(F, np.int64)

def harmoniser(tex, cible):
    """Les plaques bleu nuit de toutes les pièces à la même teinte (chaque pièce a été peinte à part : l'une sort plus claire, l'autre presque noire)."""
    t = tex.astype(np.float32); mx = t.max(-1); bleu = (t[..., 2] >= t[..., 0]) & (mx > 12)
    g = np.array(cible, np.float32) / np.maximum(np.median(t[bleu][::7], axis=0), 1)
    m = np.clip((t[..., 2] * 1.25 - t[..., 0]) / np.maximum(t[..., 2] * 0.25, 1), 0, 1)[..., None]
    return np.clip(t * (1 + (g - 1) * m), 0, 255).astype(np.uint8)

# ---------- 1. les pièces à leur place ----------
pieces = []
for P in plan['pieces']:
    if P.get('sauter'): continue
    V, F, UV, tex, N = charger(os.path.join(dossier, P['fichier']))
    Vref = None
    if 'comme' in P:   # (une pièce abîmée : posée sur la propre, voir aligner)
        Vref = charger(os.path.join(dossier, P['comme']))[0]; V = aligner(V, Vref, P['nom'])
    for E in P.get('oter', []):   # (une boule de matière à retirer de la pièce d'origine, dans ses mesures à elle : le bouchon orange du gantelet)
        c = V[F].mean(1); F = F[np.linalg.norm(c - np.array(E['centre'], float), axis=1) > E['rayon']]
    if plan.get('plaques') and not P.get('garder_couleur'): tex = harmoniser(tex, plan['plaques'])
    for E in P.get('peindre', []):   # (repeindre une coque de boule de la pièce d'origine : le bouchon orange du gantelet devient la boule sombre du coude)
        c = V[F].mean(1); d = np.linalg.norm(c - np.array(E['boule'][0], float), axis=1); sel = (np.abs(d - E['boule'][1]) < E.get('marge', 0.03)) & (c[:, 1] > E.get('au_dessus', -9))
        th, tw = tex.shape[:2]; uvc = UV[F].mean(1); col = tex[np.clip(((1 - uvc[:, 1]) * th).astype(int), 0, th - 1), np.clip((uvc[:, 0] * tw).astype(int), 0, tw - 1)].astype(int)
        sel &= (col[:, 0] > 170) & (col[:, 2] < E.get('bleu_max', 52)) & (col[:, 1] > 80); tex = np.ascontiguousarray(tex)   # (orange vif seulement : l'or, plus pâle, a plus de bleu)
        px = np.stack([UV[:, 0] * tw - 0.5, (1 - UV[:, 1]) * th - 0.5], axis=1)
        if 'devant' in E: sel &= c[:, 2] < E['devant']
        masque = np.zeros((th, tw), np.uint8)
        for f in F[sel]: cv2.fillConvexPoly(masque, np.round(px[f] * 16).astype(np.int32), 1, lineType=cv2.LINE_8, shift=4)
        large = cv2.dilate(masque, np.ones((7, 7), np.uint8)) > 0; ti = tex.astype(int)   # (les coutures : on déborde de 3 points, mais seulement sur de l'orange vif)
        tex[(masque > 0) | (large & (ti[..., 0] > 150) & (ti[..., 2] < 70) & (ti[..., 0] - ti[..., 2] > 110))] = E['couleur']
        print('  repeint :', int(sel.sum()), 'triangles')
    Vp, R = placer(P, V, Vref); Np = N @ R.T
    for E in P.get('enlever', []):   # (une boule de matière à retirer : centre et rayon, dans le modèle)
        c = Vp[F].mean(1); F = F[np.linalg.norm(c - np.array(E['centre'], float), axis=1) > E['rayon']]
    pieces.append(dict(P=P, nom=P['nom'], Vh=Vp, Fh=F, UVh=UV, Nh=Np, tex=tex))
    t = Vp.max(0) - Vp.min(0); print(f"{P['nom']:12s} {len(F):6d} triangles ; taille {t[0]:.2f} × {t[1]:.2f} × {t[2]:.2f} ; de {np.round(Vp.min(0), 2)} à {np.round(Vp.max(0), 2)}")

prims = []   # ce qui sera écrit : des morceaux (positions, normales, uv, os), groupés par image
def morceau(image, V, N, UV, F, os_nom, miroir):
    # (miroir : vrai → la pièce et sa copie de l'autre côté ; une liste → seulement ces côtés : [1] la pièce telle que faite, [-1] sa copie seule —
    #  pour l'armure détruite du 7 décembre : plus de bras droit, plus de jambe gauche)
    for cote in (miroir if isinstance(miroir, list) else [1, -1] if miroir else [1]):
        v, n, f = V.copy(), N.copy(), F.copy(); o = os_nom
        if cote < 0: v[:, 0] *= -1; n[:, 0] *= -1; f = f[:, [0, 2, 1]]; o = miroir_nom(os_nom)
        if o not in NOMS: raise SystemExit('os inconnu : ' + o)
        prims.append(dict(image=image, V=v, N=n, UV=UV, F=f, os=NOMS.index(o)))
def plan_de(C):   # le plan d'une coupe : un point et une direction, ou « à telle distance le long de tel membre »
    if 'long' in C: A, B = point(C['long'][0]), point(C['long'][1]); d = unite(B - A); return d, A + d * C['long'][2]
    return np.array(C['vers'], float), np.array(C['point'], float)
def decouper_et_poser(image, P, V, N, UV, F):
    def faire(D, reste):   # (ce qui est du côté « vers » du plan part sur l'os de la coupe — et peut être recoupé ; le reste continue)
        for C in D.get('coupes', []):
            n, o = plan_de(C); part, reste = couper(*reste, n, o)
            if len(part[2]): faire(C, part)
        v, a, f = reste
        if len(f): morceau(image, v, a[:, :3] / np.maximum(np.linalg.norm(a[:, :3], axis=1), 1e-12)[:, None], a[:, 3:], f, D['os'], P.get('cotes') or P.get('miroir'))
    faire(P, (V, np.concatenate([N, UV], axis=1), F))

corps = plan.get('corps'); COUL_CORPS = (np.array(corps.get('couleur', [0.05, 0.05, 0.07])) * 255).astype(np.uint8) if corps else None
def formes_corps():
    L = []
    for T in corps.get('tubes', []):
        v, n, f = tube(point(T['de']), point(T['vers']), T['r'][0], T['r'][1]); L.append((v, n, f, T['os'], T.get('cotes') or T.get('miroir')))
    for B in corps.get('boules', []):
        v, n, f = boule(point(B['en']), B['r']); L.append((v, n, f, B['os'], B.get('cotes') or B.get('miroir')))
    return L

images = {}   # nom → dict(couleur=fichier, lueurs=fichier ou None, metal=fichier ou None)
if VITE:
    for p in pieces:
        f = p['nom'] + '.jpg'; Image.fromarray(p['tex']).resize((1024, 1024), Image.LANCZOS).save(os.path.join(sortie, f), quality=88); images[p['nom']] = dict(couleur=f)
        uv = np.stack([p['UVh'][:, 0], 1 - p['UVh'][:, 1]], axis=1); decouper_et_poser(p['nom'], p['P'], p['Vh'], p['Nh'], uv, p['Fh'])
    if corps:
        Image.fromarray(np.tile(COUL_CORPS, (4, 4, 1))).save(os.path.join(sortie, 'corps.png')); images['corps'] = dict(couleur='corps.png')
        for v, n, f, o, mi in formes_corps(): morceau('corps', v, n, np.full((len(v), 2), 0.5), f, o, mi)
else:
    import xatlas, igl
    from scipy import ndimage
    # ---------- 2. alléger, arêtes vives ----------
    for p in pieces:
        v, f = alleger(p['Vh'], p['Fh'], p['P'].get('triangles')); p['V'], p['N'], p['F'] = aretes_vives(v, f, p['P'].get('arete', 38.0))
        print(f"{p['nom']:12s} allégée : {len(p['Fh'])} → {len(p['F'])} triangles, {len(p['V'])} sommets")
    # ---------- 3. un seul dépliage, une seule image ----------
    S = plan.get('image', 2048); atlas = xatlas.Atlas()
    for p in pieces: atlas.add_mesh((p['V'] * p['P'].get('densite', 1.0)).astype(np.float32), p['F'].astype(np.uint32), p['N'].astype(np.float32))
    if corps: atlas.add_mesh(np.array([[0, 0, 0], [0.06, 0, 0], [0.06, 0.06, 0], [0, 0.06, 0]], np.float32), np.array([[0, 1, 2], [0, 2, 3]], np.uint32))
    co = xatlas.ChartOptions(); po = xatlas.PackOptions(); po.resolution = S; po.padding = 3; po.bilinear = True; po.create_image = False
    atlas.generate(chart_options=co, pack_options=po); Wd, Hd = atlas.width, atlas.height
    print('dépliage :', atlas.chart_count, 'morceaux sur une image', Wd, '×', Hd, f'(remplie à {atlas.utilization * 100:.0f} %)' if hasattr(atlas, 'utilization') else '')
    for i, p in enumerate(pieces):
        vm, ind, uv = atlas[i]; p['V'], p['N'], p['F'], p['UV'] = p['V'][vm], p['N'][vm], ind.astype(np.int64), uv.astype(float)
    def carte(K):   # pour chaque point de l'image : quelle pièce, quel triangle, où dans le triangle
        W, H = Wd * K, Hd * K; ids = np.zeros((H, W, 3), np.uint8); dec = []; tot = 0
        for p in pieces:
            px = p['UV'] * [W, H] - 0.5; pts = np.round(px[p['F']] * 16).astype(np.int32); dec.append(tot)
            for i in range(len(pts)):
                c = tot + i + 1; cv2.fillConvexPoly(ids, pts[i], (c & 255, (c >> 8) & 255, (c >> 16) & 255), lineType=cv2.LINE_8, shift=4)
            tot += len(pts)
        idm = ids[..., 0].astype(np.int64) | (ids[..., 1].astype(np.int64) << 8) | (ids[..., 2].astype(np.int64) << 16)
        ys, xs = np.nonzero(idm); fid = idm[ys, xs] - 1; piece = np.searchsorted(np.array(dec), fid, side='right') - 1
        pos = np.zeros((len(ys), 3)); nor = np.zeros((len(ys), 3))
        for k, p in enumerate(pieces):
            s = piece == k
            if not s.any(): continue
            f = p['F'][fid[s] - dec[k]]; px = p['UV'] * [W, H] - 0.5; a, b, c = px[f[:, 0]], px[f[:, 1]], px[f[:, 2]]; q = np.stack([xs[s], ys[s]], axis=1).astype(float)
            v0, v1, v2 = b - a, c - a, q - a; den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]; den = np.where(np.abs(den) < 1e-9, 1e-9, den)
            w1 = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den; w2 = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
            bar = np.clip(np.stack([1 - w1 - w2, w1, w2], axis=1), 0, 1); bar /= bar.sum(1, keepdims=True)
            pos[s] = (p['V'][f] * bar[:, :, None]).sum(1); nn = (p['N'][f] * bar[:, :, None]).sum(1); nor[s] = nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]
        return W, H, ys, xs, piece, pos, nor
    W, H, ys, xs, piece, pos, nor = carte(FIN)
    coul = np.zeros((H, W, 3), np.float32); plein = np.zeros((H, W), bool); plein[ys, xs] = True
    for k, p in enumerate(pieces):   # la couleur : au point le plus proche de la pièce d'origine (un peu décollé vers l'extérieur)
        s = piece == k
        if not s.any(): continue
        Q = np.ascontiguousarray(pos[s] + nor[s] * p['P'].get('decolle', 0.004)); Vh = np.ascontiguousarray(p['Vh']); Fh = np.ascontiguousarray(p['Fh'].astype(np.int64))
        _, I, C = igl.point_mesh_squared_distance(Q, Vh, Fh); f = Fh[I]; a, b, c = Vh[f[:, 0]], Vh[f[:, 1]], Vh[f[:, 2]]
        v0, v1, v2 = b - a, c - a, C - a; d00 = (v0 * v0).sum(1); d01 = (v0 * v1).sum(1); d11 = (v1 * v1).sum(1); d20 = (v2 * v0).sum(1); d21 = (v2 * v1).sum(1)
        den = d00 * d11 - d01 * d01; den = np.where(np.abs(den) < 1e-18, 1e-18, den); w1 = (d11 * d20 - d01 * d21) / den; w2 = (d00 * d21 - d01 * d20) / den
        bar = np.clip(np.stack([1 - w1 - w2, w1, w2], axis=1), 0, 1); bar /= bar.sum(1, keepdims=True)
        uv = (p['UVh'][f] * bar[:, :, None]).sum(1); th, tw = p['tex'].shape[:2]
        n = len(uv); L = 4096; plus = (-n) % L   # (la couleur lue dans l'image d'origine, entre quatre points voisins ; rangée en lignes de 4096 pour l'outil de lecture)
        mx = np.pad((uv[:, 0] * tw - 0.5).astype(np.float32), (0, plus)).reshape(-1, L); my = np.pad(((1 - uv[:, 1]) * th - 0.5).astype(np.float32), (0, plus)).reshape(-1, L)
        coul[ys[s], xs[s]] = cv2.remap(p['tex'], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3)[:n]
    if corps:   # (le corps sombre : un petit carré uni de l'image, tous ses sommets y pointent)
        vm, ind, uvc = atlas[len(pieces)]; px = uvc * [W, H] - 0.5; cv2.fillConvexPoly(coul, np.round(px[[0, 1, 2, 3]]).astype(np.int32), tuple(float(x) for x in COUL_CORPS)); m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.round(px[[0, 1, 2, 3]]).astype(np.int32), 1); plein |= m > 0
        UV_CORPS = uvc.mean(0)
    # (les bords : chaque point vide prend la couleur du point plein le plus proche, pour que rien ne bave aux coutures)
    _, (iy, ix) = ndimage.distance_transform_edt(~plein, return_indices=True); coul = coul[iy, ix]
    coul = cv2.resize(coul, (S, S), interpolation=cv2.INTER_AREA) if (W, H) != (S, S) else coul
    Image.fromarray(np.clip(coul + 0.5, 0, 255).astype(np.uint8)).save(os.path.join(sortie, 'couleur.png'))
    # ---------- les lueurs et le métal, d'après la couleur et la place dans le modèle ----------
    W1, H1, ys1, xs1, piece1, pos1, _ = carte(1); c = cv2.resize(coul, (W1, H1), interpolation=cv2.INTER_AREA)[ys1, xs1] / 255.0
    mxc, mnc = c.max(1), c.min(1); sat = (mxc - mnc) / np.maximum(mxc, 1e-6); dlt = np.maximum(mxc - mnc, 1e-6)
    hue = np.where(mxc == c[:, 0], ((c[:, 1] - c[:, 2]) / dlt) % 6, np.where(mxc == c[:, 1], (c[:, 2] - c[:, 0]) / dlt + 2, (c[:, 0] - c[:, 1]) / dlt + 4)) * 60; hue = np.where(hue > 300, hue - 360, hue)
    def lisse(x, a, b): t = np.clip((x - a) / max(b - a, 1e-6), 0, 1); return t * t * (3 - 2 * t)
    E = np.zeros_like(c); noms = [p['nom'] for p in pieces]
    for Rg in plan.get('lueurs', []):
        m = np.ones(len(c))
        if Rg.get('piece', '*') != '*': m *= np.isin(piece1, [i for i, n in enumerate(noms) if n in Rg['piece'].split(',')])
        if 'teinte' in Rg: h0, h1 = Rg['teinte']; m *= lisse(hue, h0 - 4, h0) * (1 - lisse(hue, h1, h1 + 4))
        if 'sat' in Rg: m *= lisse(sat, Rg['sat'] - 0.08, Rg['sat'] + 0.08)
        if 'clair' in Rg: m *= lisse(mxc, Rg['clair'] - 0.1, Rg['clair'] + 0.1)
        if 'boite' in Rg: b0, b1 = np.array(Rg['boite'][0]), np.array(Rg['boite'][1]); m *= np.all((pos1 >= b0) & (pos1 <= b1), axis=1)
        if 'boule' in Rg: m *= np.linalg.norm(pos1 - np.array(Rg['boule'][0]), axis=1) < Rg['boule'][1]
        E = np.maximum(E, c * (m * Rg.get('force', 1.0))[:, None])
    lue = np.zeros((H1, W1, 3), np.float32); lue[ys1, xs1] = E; Sl = plan.get('imageLueurs', 1024)
    Image.fromarray(np.clip(cv2.resize(cv2.GaussianBlur(lue, (0, 0), 0.7), (Sl, Sl), interpolation=cv2.INTER_AREA) * 255 + 0.5, 0, 255).astype(np.uint8)).save(os.path.join(sortie, 'lueurs.png'))
    M = plan.get('metal', {}); h0, h1 = M.get('teinte', [26, 50])   # l'or : métal poli ; le reste : acier peint, plus mat ; le tissu rouge : mat
    orr = lisse(hue, h0 - 4, h0) * (1 - lisse(hue, h1, h1 + 4)) * lisse(sat, 0.35, 0.5) * lisse(mxc, 0.35, 0.55)
    rouge = (1 - lisse(hue, 8, 14)) * lisse(sat, 0.5, 0.65)
    met = orr * M.get('or', 0.9) + (1 - orr) * (1 - rouge) * M.get('acier', 0.25); rug = orr * M.get('rugueuxOr', 0.32) + (1 - orr) * (rouge * 0.85 + (1 - rouge) * M.get('rugueuxAcier', 0.5))
    mr = np.zeros((H1, W1, 3), np.float32); mr[..., 0] = 1; mr[..., 1] = M.get('rugueuxAcier', 0.5); mr[..., 2] = M.get('acier', 0.25); mr[ys1, xs1, 1] = rug; mr[ys1, xs1, 2] = met
    Sm = plan.get('imageMetal', 1024); Image.fromarray(np.clip(cv2.resize(mr, (Sm, Sm), interpolation=cv2.INTER_AREA) * 255 + 0.5, 0, 255).astype(np.uint8)).save(os.path.join(sortie, 'metal.png'))
    images['armure'] = dict(couleur='couleur.png', lueurs='lueurs.png', metal='metal.png')
    # ---------- 4. couper, miroir, corps ----------
    for p in pieces: decouper_et_poser('armure', p['P'], p['V'], p['N'], p['UV'], p['F'])
    if corps:
        for v, n, f, o, mi in formes_corps(): morceau('armure', v, n, np.tile(UV_CORPS, (len(v), 1)), f, o, mi)

# ---------- 5. écrire la peau ----------
bin_ = bytearray(); sortie_prims = []; total = 0
def ecrire(a): d = len(bin_); bin_.extend(np.ascontiguousarray(a).tobytes()); bin_.extend(b'\0' * ((4 - len(bin_) % 4) % 4)); return d
for nom, im in images.items():
    L = [q for q in prims if q['image'] == nom]
    if not L: continue
    dec = np.cumsum([0] + [len(q['V']) for q in L])[:-1]
    V = np.concatenate([q['V'] for q in L]).astype(np.float32); N = np.concatenate([q['N'] for q in L]).astype(np.float32); UV = np.concatenate([q['UV'] for q in L]).astype(np.float32)
    J = np.concatenate([np.full(len(q['V']), q['os']) for q in L]).astype(np.uint16); F = np.concatenate([q['F'] + d for q, d in zip(L, dec)]).astype(np.uint32)
    sortie_prims.append(dict(nom=nom, sommets=len(V), triangles=len(F), pos=ecrire(V), nor=ecrire(N), uv=ecrire(UV), os=ecrire(J), ind=ecrire(F), **im)); total += len(F)
open(os.path.join(sortie, 'peau.bin'), 'wb').write(bin_)
par_os = {}
for q in prims: par_os[NOMS[q['os']]] = par_os.get(NOMS[q['os']], 0) + len(q['F'])
json.dump(dict(os=NOMS, suiveurs=plan.get('suiveurs', []), primitives=sortie_prims, images=dict(couleur=plan.get('image', 2048), lueurs=plan.get('imageLueurs', 1024), metal=plan.get('imageMetal', 1024)),
               matiere=plan.get('matiere', {})), open(os.path.join(sortie, 'peau.json'), 'w'), indent=1)
print('triangles en tout :', total, '; par os :', ', '.join(f'{k} {v}' for k, v in par_os.items()))
