# Prépare la salle du Pisteur (la peinture de Romain, de nuit, redressée) pour l'essai 3D -> site/pisteur/
# Les découpes sont CELLES DE ROMAIN (Photoshop, origine/salle-pisteur/detourages/) ; le reste est mesuré à la main (trace.py).
#   fond.jpg   : la peinture (origine/salle-pisteur/nuit2-droite.png), 4096 px de large ;
#   prof.png   : même taille. Rouge + vert : la profondeur de ce qui est peint (16 bits, de D0 à D1 pas ; 0 = rien) ;
#                bleu : 255 là où l'on voit le sol de la salle (le jeu calcule sa profondeur lui-même).
#                La profondeur d'un pixel découpé = là où le rayon de la caméra touche la forme simple de son objet
#                (boîte ou cylindre posé au sol, mesuré à la main) : la même forme sert aux obstacles, aux ombres et au saut ;
#   anim.png   : 2048 px de large. Rouge : les flammes (dessinées par-dessus le Pisteur, en transparence) ; vert : l'eau des fontaines ;
#   portes.png : le dessin des deux portes ;
#   salle.json : caméra, cases du sol (libres, à sauter, hauteur de ce qu'on saute), escalier, formes (obstacles et ombres),
#                lumières, animations, portes, départ.
# À lancer depuis outils/salle-pisteur.
import cv2, numpy as np, json, base64, os
from matplotlib.path import Path
from camera import *
import trace as T
ORI = '../../origine/salle-pisteur/'
OUT = '../../site/pisteur/'; os.makedirs(OUT, exist_ok=True)
N = cv2.imread(ORI + T.PEINTURE); assert N.shape[:2] == (H, W)   # (5 décembre : la peinture sans le tas de pierres du haut, retirer_tas.py)
TW = 4096; TEX = TW / W; TH = round(H * TEX)
cv2.imwrite(OUT + 'fond.jpg', cv2.resize(N, (TW, TH), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 86])
D0, D1, BIAIS = 30.0, 75.0, 0.15

def masque(pts):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array(pts)).astype(np.int32)], 1); return m > 0
def boite_img(u0, u1, v, ep):
    D = D_sol(v); return ((u0 - CX) * D / F + XOFF, (u1 - CX) * D / F + XOFF, DMAX - D - ep, DMAX - D)

# ---------- 0. les découpes de Romain ----------
DET = ORI + 'detourages/'
CALQ = {c: cv2.imread(DET + c + '.png', 0) > 127 for c in list(T.DETOURAGES) + list(T.JARDINIERES)}
DE_OBJET = {o: c for c, l in T.DETOURAGES.items() for o in l if o in T.OBJETS}
def haut_vraie(m, ua, ub, Dfond):
    """la hauteur d'un objet : le haut de sa découpe (médiane des colonnes du milieu) est le bord du fond de son dessus"""
    w = ub - ua; tops = [np.nonzero(m[:, u])[0].min() for u in range(int(ua + 0.2 * w), int(ub - 0.2 * w) + 1) if m[:, u].any()]
    return CH - (np.median(tops) - CY) * Dfond / F

# ---------- 1. les formes simples des objets (en pas du jeu) ----------
FORMES = []          # {nom, boites:[(x0,x1,y0,y1)], rond:(x,y,r) | None, h, muret (= on le saute), contour}
for n, o in T.OBJETS.items():
    b, rond = [], None
    if 'rond_img' in o:
        u, v, hw = o['rond_img']; D = D_sol(v); r = hw * D / F
        rond = ((u - CX) * D / F + XOFF, DMAX - D - r, r)
    if 'boite_img' in o: b.append(boite_img(*o['boite_img']))
    for bi in o.get('boites_img', []): b.append(boite_img(*bi))
    if 'boite' in o: b.append(tuple(o['boite']))
    b += [tuple(x) for x in o.get('boites', [])]
    p = np.array(o['contour']); vtop = p[:, 1].min()
    # la hauteur : du pied avant jusqu'au haut du contour, à la profondeur du pied
    vpied = o['rond_img'][1] if rond else max(bi[2] for bi in o.get('boites_img', [o.get('boite_img', (0, 0, p[:, 1].max(), 0))]))
    if 'h' in o: h = o['h']
    elif n in T.NON_SAUTABLES: h = (vpied - vtop) * D_sol(vpied) / F      # (piliers, pans : du pied avant au haut du contour)
    elif rond:
        u, v, hw = o['rond_img']; D = D_sol(v); h = haut_vraie(CALQ[DE_OBJET[n]], u - hw, u + hw, D + rond[2])
    else:
        x0, x1, y0, y1 = b[0]; Dv, Df = DMAX - y1, DMAX - y0
        h = haut_vraie(CALQ[DE_OBJET[n]], (x0 - XOFF) * F / Dv + CX, (x1 - XOFF) * F / Dv + CX, Df)
    FORMES.append(dict(nom=n, boites=b, rond=rond, h=round(float(h), 3), muret=n not in T.NON_SAUTABLES, contour=o['contour']))

# ---------- 2. LE PLAN VERT DE ROMAIN (calque 28) : le sol où il marche, AU PIXEL PRÈS ----------
# Ce qui est vert : il y marche. Les trous dans le vert : la place au sol de chaque objet (il les saute, sauf les piliers et
# les grands murs). Ce qui touche le bord du vert : les murs et ce qui est contre (ni marcher, ni sauter).
from scipy.ndimage import binary_fill_holes, label, distance_transform_edt
VERT = cv2.imread(DET + 'sol_marche.png', 0) > 127
for c_ in T.SOL_REBOUCHE:                                        # (un objet enlevé de la salle : son trou dans le vert redevient du sol)
    m_ = cv2.imread(DET + c_ + '.png', 0) > 127; L0, n0 = label(binary_fill_holes(VERT) & ~VERT)
    for k_ in range(1, n0 + 1):
        t_ = L0 == k_
        if (t_ & m_).sum() > 0.5 * t_.sum(): VERT |= t_; print('rebouché :', c_, int(t_.sum()), 'px')
# Le bas des deux murs (le 4 décembre) : le vert de Romain déborde d'une bande de ~27 pixels sur le haut du muret (sa découpe
# « mur_bas » dit que c'est du mur, et le Pisteur y marchait « carrément sur le mur »). Sa découpe du mur a le dernier mot :
# entre les blocs, le sol s'arrête au haut de sa découpe ; derrière un bloc (caché), à la même ligne, prise de part et d'autre.
CHEVAL = np.zeros((H, W), bool)                                 # (le vert retiré, pour l'aperçu)
AUTRES = np.zeros((H, W), bool)                                 # (les autres objets : une caisse posée contre le mur n'est pas le muret)
for c_ in CALQ:
    if not c_.startswith('mur_bas'): AUTRES |= CALQ[c_]
for c in [c_ for c_ in CALQ if c_.startswith('mur_bas')]:
    m = CALQ[c]; cols = np.nonzero(m.any(0))[0]; L = {}
    for u in cols:
        r = np.nonzero(m[:, u])[0]; t = r.min(); g = np.nonzero(VERT[:, u])[0]
        if len(g) and 0 <= g.max() - t < 40 and VERT[t:g.max() + 1, u].all() and not AUTRES[t:g.max() + 1, u].any(): L[int(u)] = int(t)
    # (la bande : un bord droit, sur au moins 40 colonnes de suite ; on prend sa ligne médiane — une petite caisse
    #  contre le mur ou le coin d'une baignoire ne comptent pas)
    ks = sorted(L); runs = []; s_ = p_ = ks[0]
    for k in ks[1:] + [10 ** 9]:
        if k != p_ + 1: runs.append((s_, p_)); s_ = k
        p_ = k
    L2 = {}
    for a_, b_ in runs:
        if b_ - a_ + 1 >= 40:
            med = int(np.median([L[u] for u in range(a_, b_ + 1)]))
            for u in range(a_, b_ + 1): L2[u] = med
    L = L2; ku = np.array(sorted(L)); kt = np.array([L[k] for k in ku])
    for u in cols:
        if u in L: lim = L[u]
        else:
            i = np.searchsorted(ku, u)
            if i == 0 or i == len(ku) or ku[i] - ku[i - 1] > 700:      # (pas de bande des deux côtés : au bout d'une bande, sa ligne sur 150 px)
                j = [k for k in (i - 1, i) if 0 <= k < len(ku) and abs(int(ku[k]) - int(u)) <= 150]
                if not j: continue
                lim = int(kt[j[0]])
            else: lim = int(round(kt[i - 1] + (kt[i] - kt[i - 1]) * (u - ku[i - 1]) / (ku[i] - ku[i - 1])))
        sel = np.zeros(H, bool); sel[lim:] = True; sel &= m[:, u] & VERT[:, u]
        CHEVAL[sel, u] = True; VERT[sel, u] = False
print('vert retiré sur le haut des murets :', int(CHEVAL.sum()), 'px')
TROUS_L, NT = label(binary_fill_holes(VERT) & ~VERT)
taille = np.bincount(TROUS_L.ravel())
for k in range(1, NT + 1):
    if taille[k] < 50: VERT[TROUS_L == k] = True; TROUS_L[TROUS_L == k] = 0        # (deux points de pinceau oubliés : 4 px)
vv, uu = np.mgrid[0:H, 0:W].astype(np.float32)
with np.errstate(divide='ignore'): Ds = np.where(vv > CY + 1, CH * F / (vv - CY), np.inf)
xs, ys = (uu - CX) * Ds / F + XOFF, DMAX - Ds                   # (le point du sol vu par chaque pixel)
# chaque trou -> le calque de Romain qu'il touche le plus (le pied de l'objet)
TROU = {}                                                       # n° du trou -> nom du calque
for k in range(1, NT + 1):
    m = TROUS_L == k
    if not m.any(): continue
    c = max(CALQ, key=lambda c_: int((m & CALQ[c_]).sum()) if not c_.startswith('mur_bas') else -1)
    TROU[k] = c
print('trous :', {k: TROU[k] for k in sorted(TROU)})
# le trou du pilier du fond à gauche contient aussi la caisse : chaque pixel va au plus proche des deux
FX = {e['nom']: e for e in FORMES}
def dist_forme(e, x, y):
    d = np.full(x.shape, np.inf)
    if e['rond']: xc, yc, r = e['rond']; d = np.minimum(d, np.hypot(x - xc, y - yc) - r)
    for (x0, x1, y0, y1) in e['boites']:
        d = np.minimum(d, np.hypot(np.maximum.reduce([x0 - x, x - x1, 0 * x]), np.maximum.reduce([y0 - y, y - y1, 0 * y])))
    return d
SAUTE = np.zeros((H, W), bool)                                  # (les trous qu'on saute)
for k, c in TROU.items():
    m = TROUS_L == k; noms = T.DETOURAGES.get(c, [])
    if any(n in T.NON_SAUTABLES for n in noms):
        if len(noms) > 1:                                         # (pilier + caisse)
            pil = [n for n in noms if n in T.NON_SAUTABLES][0]; aut = [n for n in noms if n not in T.NON_SAUTABLES]
            d_p = dist_forme(FX[pil], xs[m], ys[m]); d_a = np.min([dist_forme(FX[a], xs[m], ys[m]) for a in aut], 0)
            sub = SAUTE[m]; sub[d_a < d_p] = True; SAUTE[m] = sub
    elif c not in T.MARCHABLES: SAUTE |= m
MARCHE = np.zeros((H, W), bool)                                 # (les trous où l'on marche : les deux jardinières du bas, 5 décembre)
for k, c in TROU.items():
    if c in T.MARCHABLES: MARCHE |= TROUS_L == k

# ---------- 3. les objets posés dans la salle : leur place au sol = leur trou ; leur hauteur, colonne par colonne ----------
# (la hauteur d'une colonne : le haut de la découpe de Romain y est le bord du fond du dessus de l'objet, au fond de son trou)
PAS_S = 0.02; SX0, SY0 = -3.0, -1.0; SNX, SNY = int(38 / PAS_S), int(24 / PAS_S)
SOLT = np.zeros((SNY, SNX), np.int16)                           # (au sol : n° du trou)
for k in TROU:
    vs_, us_ = np.nonzero(TROUS_L == k)
    ix = ((xs[vs_, us_] - SX0) / PAS_S).astype(int); iy = ((ys[vs_, us_] - SY0) / PAS_S).astype(int)
    ok = (ix >= 0) & (ix < SNX) & (iy >= 0) & (iy < SNY); SOLT[iy[ok], ix[ok]] = k
SOLT = np.where(cv2.morphologyEx((SOLT > 0).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0,
                cv2.dilate(SOLT.astype(np.uint16), np.ones((3, 3), np.uint8)).astype(np.int16), 0)
CALQ_TROU = {}                                                  # calque -> ses trous
for k, c in TROU.items(): CALQ_TROU.setdefault(c, []).append(k)
for fl in T.JARDINIERES:                                        # (la jardinière : ses fleurs + son trou)
    for k in CALQ_TROU.get(fl, []): CALQ[fl] = CALQ[fl] | (TROUS_L == k)
HAUT_TROU = {}
def hauteurs(m, trous):
    """la hauteur de l'objet dans chaque colonne (u0, tableau)"""
    t = np.isin(TROUS_L, trous); cols = np.nonzero(m.any(0) | t.any(0))[0]; u0, u1 = cols.min(), cols.max() + 1
    hh = np.full(u1 - u0, np.nan)
    for u in range(u0, u1):
        a, b = np.nonzero(m[:, u])[0], np.nonzero(t[:, u])[0]
        if len(a) and len(b):
            h_fond = CH - (a.min() - CY) * D_sol(b.min()) / F                     # (le haut de la découpe = le bord du fond du dessus)
            h_devant = (b.max() - a.min()) * D_sol(b.max()) / F                   # (mesurée au pied avant : trop haute pour une caisse)
            hh[u - u0] = max(h_fond, 0.5 * h_devant)                             # (un tas de pierres, une jardinière : le trou couvre tout l'objet)
    ok = ~np.isnan(hh); hh = np.interp(np.arange(len(hh)), np.nonzero(ok)[0], hh[ok]) if ok.any() else np.full(len(hh), 1.0)
    return u0, np.maximum(hh, 0.2)

# ---------- 4. la profondeur de chaque pixel découpé ----------
def remplir_dessous(Mb, Db):
    """un pixel que le rayon ne touche pas (pointe, fleurs) : la profondeur du pixel touché juste en dessous de lui"""
    out = Db.copy(); carry = np.full(Mb.shape[1], np.inf)
    for r_ in range(Mb.shape[0] - 1, -1, -1):
        hit = Mb[r_] & np.isfinite(Db[r_]); carry = np.where(hit, Db[r_], carry)
        mq = Mb[r_] & ~hit; out[r_, mq] = carry[mq]
    return out
def pied_colonne(Mb, v0):
    """chaque morceau de colonne prend la profondeur de son pied (son pixel le plus bas, posé au sol)"""
    out = np.full(Mb.shape, np.inf); bas = np.full(Mb.shape[1], -1)
    for r_ in range(Mb.shape[0] - 1, -1, -1):
        deb = Mb[r_] & ((r_ == Mb.shape[0] - 1) | ~Mb[min(r_ + 1, Mb.shape[0] - 1)])   # (le bas d'un morceau)
        bas = np.where(deb, r_, np.where(Mb[r_], bas, -1))
        ok = Mb[r_] & (bas >= 0)
        out[r_, ok] = CH * F / np.maximum(bas[ok] + v0 - CY, 1)
    return out
DM = np.full((H, W), np.inf, np.float32)
for c in list(T.DETOURAGES) + list(T.JARDINIERES):
    m = CALQ[c].copy()
    trous = CALQ_TROU.get(c, [])
    # (le bas des deux murs : toute la découpe de Romain est du mur, même là où son vert passe dessous ; avant le 4 décembre,
    #  on en retirait le haut des colonnes vertes : le haut du muret et un morceau des blocs n'avaient plus de profondeur)
    vv_, uu_ = np.nonzero(m); v0, v1, u0, u1 = vv_.min(), vv_.max() + 1, uu_.min(), uu_.max() + 1
    Mb = m[v0:v1, u0:u1]
    if trous:
        hu0, hh = hauteurs(m, trous); HAUT_TROU.update({k: float(np.median(hh)) for k in trous})
        vs, us = np.nonzero(Mb); us_g, vs_g = (us + u0).astype(np.float32), (vs + v0).astype(np.float32)
        hcol = hh[np.clip(us_g.astype(int) - hu0, 0, len(hh) - 1)] + 0.03
        t = np.isin(TROUS_L, trous); tv = np.nonzero(t.any(1))[0]
        Da, Db_ = D_sol(tv.max()) - 0.1, D_sol(tv.min()) + 0.1
        a = (us_g - CX) / F; cc = (vs_g - CY) / F; best = np.full(len(us), np.inf, np.float32); reste = np.ones(len(us), bool)
        for D in np.arange(Da, Db_, PAS_S):
            x = a * D + XOFF; y = DMAX - D; z = CH - cc * D
            ix = ((x - SX0) / PAS_S).astype(int); iy = int((y - SY0) / PAS_S)
            ok = reste & (ix >= 0) & (ix < SNX) & (z <= hcol)
            lab = np.zeros(len(us), np.int16); lab[ok] = SOLT[iy, ix[ok]]
            hit = ok & np.isin(lab, trous); best[hit] = D; reste &= ~hit
        Dd = np.full(Mb.shape, np.inf); Dd[vs, us] = best
        Dd = remplir_dessous(Mb, Dd)
        pc = pied_colonne(Mb, v0); Dd = np.where(np.isfinite(Dd), Dd, pc)
        print(f'{c:20s} {len(us):7d} px, touchés {np.isfinite(best).mean():5.1%}, trous {trous}')
    else:
        Dd = pied_colonne(Mb, v0); print(f'{c:20s} {int(Mb.sum()):7d} px, au pied de chaque colonne')
    sub = DM[v0:v1, u0:u1]; sub[Mb] = np.minimum(sub[Mb], (Dd[Mb] + BIAIS).astype(np.float32))
fi = np.isfinite(DM); print('profondeurs', DM[fi].min(), DM[fi].max())

# ---------- 5. les cases (pour le reste du jeu) et sol.png (pour le Pisteur, au pixel près) ----------
S = T.SALLE; E = S['escalier']
def pix(x, y, z=0.0):
    D = DMAX - y; return (x - XOFF) * F / D + CX, CY + (CH - z) * F / D
def z_escalier(x, y):
    if not (E['x0'] <= x <= E['x1'] and y > E['haut']): return 0.0
    u = min(max((y - E['haut']) / (E['bas'] - E['haut']), 0), 1) * E['marches']; k_ = int(u); f = u - k_
    t_ = min(max((f - 0.75) / 0.25, 0), 1); return E['fond'] * (k_ + t_ * t_ * (3 - 2 * t_)) / E['marches']
HT = np.zeros((H, W), np.uint8)                                 # (la hauteur de chaque trou sauté, en vingtièmes de pas)
for k, hk in HAUT_TROU.items(): HT[(TROUS_L == k) & SAUTE] = min(255, round(hk * 20))
SOLPNG = np.zeros((H, W, 3), np.uint8); SOLPNG[..., 2] = (VERT | MARCHE) * 255; SOLPNG[..., 1] = SAUTE * 255; SOLPNG[..., 0] = HT
cv2.imwrite(OUT + 'sol.png', SOLPNG, [cv2.IMWRITE_PNG_COMPRESSION, 9])   # (rouge : il marche ; vert : il saute ; bleu : hauteur)
PAS, X0G, NX, NY = 0.2, -2.0, 180, 108
lib = np.zeros((NY, NX), np.uint8); mur = np.zeros((NY, NX), np.uint8); hau = np.zeros((NY, NX), np.uint8)
for j_ in range(NY):
    for i_ in range(NX):
        x, y = X0G + (i_ + 0.5) * PAS, (j_ + 0.5) * PAS
        u, v = pix(x, y, z_escalier(x, y)); u, v = int(u), int(v)
        if not (0 <= u < W and 0 <= v < H): continue
        if VERT[v, u] or MARCHE[v, u]: lib[j_, i_] = 1
        elif SAUTE[v, u]: lib[j_, i_] = 1; mur[j_, i_] = 1; hau[j_, i_] = HT[v, u]
def bits(a): return base64.b64encode(np.packbits(a.flatten())).decode()
print('cases libres', int(lib.sum()), 'dont à sauter', int(mur.sum()))

# ---------- 6. prof.png (et le sol vu : le vert et les trous, sauf l'escalier qui descend) ----------
sol = (VERT | (TROUS_L > 0)) & ~((xs >= E['x0']) & (xs <= E['x1']) & (ys > E['haut'] - 0.1))
pr = cv2.erode(DM, np.ones((2, 2), np.uint8))
pr = cv2.resize(pr, (TW, TH), interpolation=cv2.INTER_NEAREST)
pr[pr > 1e30] = np.inf                                         # (cv2.erode met « le plus grand nombre » au bord de l'image)
sv = cv2.resize(sol.astype(np.uint8), (TW, TH), interpolation=cv2.INTER_NEAREST)
fin = np.isfinite(pr); v = np.zeros(pr.shape, np.uint32); v[fin] = np.clip(np.round((pr[fin] - D0) / (D1 - D0) * 65534) + 1, 1, 65535)
prof = np.zeros((TH, TW, 3), np.uint8); prof[..., 2] = v >> 8; prof[..., 1] = v & 255; prof[..., 0] = sv * 255
cv2.imwrite(OUT + 'prof.png', prof, [cv2.IMWRITE_PNG_COMPRESSION, 9])
# le tour du sol (pour l'ombre), et la forme au sol de chaque trou
def tour_sol(m, eps=4):
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c_ = max(cs, key=cv2.contourArea)
    c_ = cv2.approxPolyDP(c_, eps, True)[:, 0]
    return [[round(float((u - CX) * D_sol(v) / F + XOFF), 3), round(float(DMAX - D_sol(v)), 3)] for u, v in c_ if v > CY + 50]
TOUR = tour_sol(VERT | (TROUS_L > 0))
POLY = {k: tour_sol(TROUS_L == k, 2) for k in TROU}

# ---------- 7. anim.png : les flammes (rouge, bords adoucis) et l'eau des fontaines (vert) ----------
AW = 2048; AH = round(H * AW / W); k = AW / W
anim = np.zeros((AH, AW, 3), np.uint8)
fl = np.zeros((AH, AW), np.uint8)
for n, pts in T.FLAMMES.items(): cv2.fillPoly(fl, [np.round(np.array(pts) * k).astype(np.int32)], 255)
anim[..., 2] = cv2.GaussianBlur(fl, (0, 0), 1.5)
ea = np.zeros((AH, AW), np.uint8)
for (u, v, a, b) in T.EAUX: cv2.ellipse(ea, (int(u * k), int(v * k)), (int(a * k), int(b * k)), 0, 0, 360, 255, -1)
anim[..., 1] = cv2.GaussianBlur(ea, (0, 0), 2.5)
cv2.imwrite(OUT + 'anim.png', anim)

# ---------- 8. les portes ----------
PM = cv2.imread(ORI + 'portes-masque-droite.png', 0)
PR = (1550, 60, 2800, 620)
cv2.imwrite(OUT + 'portes.png', cv2.resize(PM[PR[1]:PR[3], PR[0]:PR[2]], (625, 280), interpolation=cv2.INTER_AREA))
PORTES = []
for (a, b) in [(PR[0], 2175), (2175, PR[2])]:
    yy, xx = np.nonzero(PM[:, a:b] > 128); uc, vb, vh = a + xx.mean(), yy.max(), yy.min()
    x, y = jeu(uc, vb); Db = D_sol(vb)
    PORTES.append({'x': round(x, 3), 'y': round(y + 0.2, 3), 'u': float(uc), 'v': float(vb), 'haut': round(float(hauteur(vb, vh, Db)), 3), 'larg': round(float((xx.max() - xx.min()) * Db / F), 3)})

# ---------- 9. les lumières ----------
import redresser as R
K = 1.25
def lum_vieille(u, v, z, coul, I, dist, ombre, nom, pied=True):
    u2, v2 = R.point(u, v); x, y = jeu(u2, v2, 0 if pied else z * K)
    return dict(x=round(x, 3), y=round(y, 3), z=round(z * K, 3), coul=coul, I=I, dist=round(dist * K, 2), ombre=ombre, nom=nom)
LUM = []
for (u, v, r, coul), nom in zip(T.CRISTAUX[:4], ['pilier_av_g', 'pilier_fd_g', 'pilier_av_d', 'pilier_fd_d']):
    e = next(f for f in FORMES if f['nom'] == nom); xc, yc, rr = e['rond']; Dc = DMAX - yc
    LUM.append(dict(x=round(xc, 3), y=round(yc, 3), z=round(CH - (v - CY) * Dc / F, 3), coul=coul, I=1, dist=14, ombre=True, nom=nom, type='cristal'))
for a in [(665, 1324, 1.35, 0x9fe8ff, 1, 5.5, False, 'fontaine_g'), (3627, 1313, 1.35, 0x9fe8ff, 1, 5.5, False, 'fontaine_d'),
          (940, 660, 1.7, 0xffb070, 0.6, 5, False, 'bougie_g'), (3356, 660, 1.7, 0xffb070, 0.6, 5, False, 'bougie_d'),
          (1942, 612, 2.0, 0x7fe0ff, 0.6, 5, False, 'applique_g'), (2376, 612, 2.0, 0x7fe0ff, 0.6, 5, False, 'applique_d')]:
    LUM.append(lum_vieille(*a))
FL = []
for n, pts in T.FLAMMES.items():
    p = np.array(pts); u, vf = p[:, 0].mean(), p[:, 1].mean()
    vb = int(p[:, 1].max()) + 8; Dm = float(DM[vb, int(u)]) - BIAIS if np.isfinite(DM[vb, int(u)]) else DMAX - 20.5   # (la profondeur du bol, juste sous la flamme)
    x = (u - CX) * Dm / F + XOFF; z = CH - (vf - CY) * Dm / F
    FL.append(dict(nom=n, u=float(u), v=float(vf), r=float(max(np.ptp(p[:, 0]), np.ptp(p[:, 1])) / 2), x=round(x, 3), y=round(DMAX - Dm - 0.1, 3), z=round(z, 3)))
    grand = n in ('flamme_g', 'flamme_d')
    LUM.append(dict(x=round(x, 3), y=round(DMAX - Dm - 0.3, 3), z=round(z, 3), coul=0xff8a3a, I=1 if grand else 0.6, dist=9 if grand else 5,
                    ombre=grand, nom='torche' + n[6:], type='feu'))
for (u, v, z, coul, nom) in [(622, 553, 2.4, 0xa060ff, 'mur_g_violet_1'), (473, 839, 2.2, 0x3fe0c8, 'mur_g_vert'), (412, 1262, 2.0, 0xa060ff, 'mur_g_violet_2'),
        (3685, 553, 2.4, 0x7aa8ff, 'mur_d_bleu'), (3845, 839, 2.2, 0x3fe0c8, 'mur_d_vert'), (4115, 1433, 2.0, 0xa060ff, 'mur_d_violet')]:
    LUM.append(lum_vieille(u, v, z, coul, 0.8, 6, False, nom, pied=False))
CR = []
for (u, v, r, coul), nom in zip(T.CRISTAUX, ['pilier_av_g', 'pilier_fd_g', 'pilier_av_d', 'pilier_fd_d', 'fontaine_g', 'fontaine_d']):
    e = next(f for f in FORMES if f['nom'] == nom); xc, yc, rr = e['rond']; Dc = DMAX - yc
    CR.append(dict(u=u, v=v, r=r, coul=coul, x=round(xc, 3), y=round(yc, 3), z=round(CH - (v - CY) * Dc / F, 3), larg=round(r * Dc / F, 3)))

# ---------- 10. salle.json ----------
# les formes (pour l'ombre) : chaque trou du plan de Romain (sa forme au sol, sa hauteur) ; les piliers en cylindres ;
# ce qui n'a pas de trou (contre un mur) : sa forme mesurée à la main
avec_trou = {o for k, c in TROU.items() for o in T.DETOURAGES.get(c, [])}
FORMES_J = []
for k, c in TROU.items():
    noms = T.DETOURAGES.get(c, [c])
    if any(n in T.NON_SAUTABLES and FX[n]['rond'] for n in noms): continue
    FORMES_J.append({'nom': c, 'boites': [], 'rond': None, 'poly': POLY[k], 'h': round(HAUT_TROU.get(k, 1.0), 3), 'muret': c not in ('pan_g', 'pan_d')})
for e in FORMES:
    if e['rond'] and e['nom'] in T.NON_SAUTABLES or e['nom'] not in avec_trou or e['nom'] == 'caisse_fd':
        FORMES_J.append({'nom': e['nom'], 'boites': [[round(c, 3) for c in b] for b in e['boites']], 'rond': [round(c, 3) for c in e['rond']] if e['rond'] else None,
                         'h': e['h'], 'muret': e['muret']})
print('formes :', [f['nom'] for f in FORMES_J])
mx, my = jeu(2178, 1140)
dx, dy = 15.4, 18.6
while not lib[int(dy / PAS), int((dx - X0G) / PAS)]: dy -= 0.2
J = {
  'image': [W, H], 'tex': TEX, 'f': F, 'cx': CX, 'cy': CY, 'phi': 0.0, 'camH': CH, 'xoff': XOFF, 'dmax': DMAX,
  'prof': {'d0': D0, 'd1': D1},
  'grille': {'pas': PAS, 'x0': X0G, 'nx': NX, 'ny': NY, 'libre': bits(lib), 'muret': bits(mur),
              'haut': base64.b64encode(hau.tobytes()).decode()},          # (la hauteur de ce qu'on saute, en vingtièmes de pas)
  'salle': {k_: v_ for k_, v_ in S.items()},
  'formes': FORMES_J,
  'contreMur': {n: list(b) for n, b in T.CONTRE_MUR.items()},
  'murBas': {'y0': T.MUR_Y[0], 'y1': T.MUR_Y[1], 'x': []},     # (plus de mur du bas : le sol va jusqu'au rebord, plan de Romain)
  'solTour': TOUR,
  'lumieres': LUM, 'flammes': FL, 'cristaux': CR, 'eaux': [list(e) for e in T.EAUX],
  'portes': PORTES, 'portesRect': list(PR),
  'mannequin': {'x': round(mx, 3), 'y': round(my, 3)}, 'depart': {'x': round(dx, 3), 'y': round(dy, 3)},
  'ambiance': 'nuit2-droite',
}
json.dump(J, open(OUT + 'salle.json', 'w'), separators=(',', ':'), default=float)

# ---------- 10 bis. le monde du COMBAT (jeu/maquettes/combat-pisteur-3d) : obstacles, murs, routes, au sol ----------
# Le jeu du combat garde ses règles (combat-pisteur/src) ; ses coordonnées : X = x + 2 (la salle commence à 0,2), Y = y.
# champs.png (au sol, cases de 0,05 pas, X de 0 à 38, Y de -1 à 23) : rouge = la distance au mur (au bord de la salle : vert + trous
# de Romain, escalier compris), vert = la distance au plus proche obstacle (un trou), bleu = son numéro + 1 ; en centièmes de pas.
DXL, CP, CX0, CY0 = 2.0, 0.05, 0.0, -1.0
CNX, CNY = int(38 / CP), int(24 / CP)
gx, gy = np.meshgrid(CX0 + (np.arange(CNX) + 0.5) * CP - DXL, CY0 + (np.arange(CNY) + 0.5) * CP)   # (en x, y de la salle)
ze = np.where((gx >= E['x0']) & (gx <= E['x1']) & (gy > E['haut']), np.array([[0.0]]), 0.0)
for jj in range(CNY):                                                              # (l'escalier descend : on lit le pixel sous ses pieds)
    for ii in np.nonzero((gx[jj] >= E['x0']) & (gx[jj] <= E['x1']) & (gy[jj] > E['haut']))[0]: ze[jj, ii] = z_escalier(gx[jj, ii], gy[jj, ii])
Dg = DMAX - gy; okD = Dg > 1
uu_ = np.where(okD, (gx - XOFF) * F / np.maximum(Dg, 1) + CX, -1).astype(int); vv_ = np.where(okD, CY + (CH - ze) * F / np.maximum(Dg, 1), -1).astype(int)
dans = okD & (uu_ >= 0) & (uu_ < W) & (vv_ >= 0) & (vv_ < H)
SALLEM = np.zeros((CNY, CNX), bool); TROUG = np.zeros((CNY, CNX), np.int32)
SALLEM[dans] = (VERT | (TROUS_L > 0))[vv_[dans], uu_[dans]]
TROUG[dans] = TROUS_L[vv_[dans], uu_[dans]]
# les obstacles du jeu : un par trou ; le trou du pilier du fond à gauche est coupé en deux (le pilier, la caisse)
OBSJ = []; LAB = np.zeros((CNY, CNX), np.int32)
GENRE = {'pilier': 'pilier', 'pan': 'pan', 'muret': 'muret', 'tonneaux': 'tonneaux', 'chariot': 'chariot', 'caisse': 'caisse', 'gravats': 'gravats',
         'fontaine': 'fontaine', 'fleurs_jardiniere': 'jardiniere'}
def genre(c): return next((v for k, v in GENRE.items() if c.startswith(k)), 'objet')
def poser(m, nom, k, rond):
    i = len(OBSJ); LAB[m] = i + 1; ys_, xs_ = np.nonzero(m)
    X = CX0 + (xs_ + 0.5) * CP; Y = CY0 + (ys_ + 0.5) * CP
    o = {'i': i, 'nom': nom, 'k': k, 'x': round(float(X.mean()), 3), 'y': round(float(Y.mean()), 3),
         'w': round(float(X.max() - X.min() + CP), 3), 'd': round(float(Y.max() - Y.min() + CP), 3),
         'h': round(HAUT_TROU.get(TK, 1.0), 3), 'haut': int(nom in T.NON_SAUTABLES or k in ('pilier', 'pan')), 'champ': 1}
    if rond: o['c'] = 1; o['r'] = round(float(max(o['w'], o['d']) / 2), 3)
    OBSJ.append(o)
for TK, c in TROU.items():
    m = TROUG == TK
    if not m.any() or c in T.MARCHABLES: continue                # (on marche dans les jardinières : pas un obstacle)
    if c == 'pilier_fd_g_caisse':
        sp = SAUTE[vv_.clip(0, H - 1), uu_.clip(0, W - 1)] & m
        poser(m & ~sp, 'pilier_fd_g', 'pilier', True); poser(sp, 'caisse_fd', 'caisse', False)
    else:
        nom = c if c not in ('fleurs_jardiniere_g', 'fleurs_jardiniere_d') else c.replace('fleurs_', '')
        poser(m, nom, genre(c), c.startswith('pilier') or c.startswith('fontaine'))
from scipy.ndimage import distance_transform_edt as edt
dmur = edt(SALLEM) * CP                                          # (dans la salle : la distance au bord)
dobs, (iy_, ix_) = edt(LAB == 0, return_indices=True); dobs = dobs * CP; idobs = LAB[iy_, ix_]
CH_ = np.zeros((CNY, CNX, 3), np.uint8)
CH_[..., 2] = np.clip(np.round(dmur * 100), 0, 255); CH_[..., 1] = np.clip(np.round(dobs * 100), 0, 255); CH_[..., 0] = np.where(dobs < 2.55, idobs, 0)
cv2.imwrite(OUT + 'champs.png', CH_)
# les routes, les rondes, les postes : ceux du jeu 2D (salle de 26 × 18), portés dans cette salle (Romain a peint sa salle sur
# l'image de la salle du jeu : mêmes places, un peu plus grande) puis posés sur la case libre la plus proche
def libreJ(X, Y, m=0.45):
    ii = int((X - CX0) / CP); jj = int((Y - CY0) / CP)
    return 0 <= ii < CNX and 0 <= jj < CNY and dmur[jj, ii] >= m and dobs[jj, ii] >= m
def porter(x2, y2):
    X, Y = 1.053 * x2 + 1.69 + DXL, 1.136 * y2 + 0.83
    if libreJ(X, Y): return [round(X, 2), round(Y, 2)]
    for r in np.arange(0.2, 4, 0.2):
        for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
            if libreJ(X + r * np.cos(a), Y + r * np.sin(a)): return [round(X + r * np.cos(a), 2), round(Y + r * np.sin(a), 2)]
    return [round(X, 2), round(Y, 2)]
ROUTES2 = {'A': [[3, 3.6], [7.2, 6.2], [6.6, 10.6], [3, 12.2], [2.6, 7]], 'B': [[23, 3.6], [19, 8.6], [23.6, 11], [23, 15.8], [18.2, 13.4]],
  'C': [[13, 5.6], [10.6, 6.6], [13, 9.8], [15.4, 8.6]], 'D': [[7.2, 11.8], [11.6, 14.6], [12, 16.8], [5, 16.9], [3.4, 14.6]],
  'E': [[16.8, 16.8], [22.8, 16.6], [23, 12.6], [18, 12.9]], 'F': [[13, 9.8], [19, 8.6], [23.6, 11], [18, 12.9], [13, 12.6], [7.2, 11.8], [6.6, 10]]}
RONDES2 = [[3, 3.4], [23, 3.4], [2.6, 16.2], [23.4, 16.2], [13, 7.6], [13, 16.6], [7, 10.6], [19, 7.6], [12.2, 12.4], [17.4, 13.4], [8, 4.6], [18.4, 4.2], [24, 11], [2.4, 12.4]]
POSTES2 = [[11.6, 5.8], [14.2, 5.6], [12.9, 7.6], [11.3, 9.9], [14.5, 9.9], [22.6, 3.6]]
MONDE = {'dx': DXL, 'pas': CP, 'x0': CX0, 'y0': CY0, 'nx': CNX, 'ny': CNY, 'RW': 37.8, 'RD': 22.6, 'Y0': 0.25,
         'obs': OBSJ, 'portes': [[round(p['x'] + DXL, 2), round(p['y'], 2)] for p in PORTES],
         'routes': {k: [porter(*q) for q in v] for k, v in ROUTES2.items()}, 'rondes': [porter(*q) for q in RONDES2],
         'postes': {f'{a},{b}': porter(a, b) for a, b in POSTES2}}
json.dump(MONDE, open(OUT + 'monde.json', 'w'), separators=(',', ':'))
print('combat :', len(OBSJ), 'obstacles ;', 'portes', MONDE['portes'])

# ---------- 11. aperçus ----------
V = N.copy().astype(np.float32)
V[VERT] = V[VERT] * 0.55 + np.array([80, 220, 80]) * 0.45
V[SAUTE] = V[SAUTE] * 0.55 + np.array([60, 200, 255]) * 0.45
ns = (TROUS_L > 0) & ~SAUTE; V[ns] = V[ns] * 0.55 + np.array([60, 60, 255]) * 0.45
V = V.astype(np.uint8)
for c, m in CALQ.items():
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(V, cs, -1, (255, 128, 0), 2)
cv2.imwrite('/tmp/sp/apercu_cases.jpg', cv2.resize(V, (2192, 936)))
pv = np.where(np.isfinite(DM), (DM - D0) / (D1 - D0) * 255, 0).astype(np.uint8)
cv2.imwrite('/tmp/sp/apercu_prof.jpg', cv2.resize(cv2.applyColorMap(pv, cv2.COLORMAP_JET) * (pv > 0)[..., None] + (sol[..., None] * np.array([60, 20, 0], np.uint8)), (2192, 936)))
print('ok : formes', len(FORMES), 'lumières', len(LUM), 'flammes', len(FL))
