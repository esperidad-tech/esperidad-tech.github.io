# ANIMER UN GOLEM À PARTIR DE SON IMAGE (5 déc. au soir — plus de crédits Higgsfield pour les vidéos)
# Romain (22 h 43) : « c'est toi qui vas te retaper tous les golems… tu les fais comme il faut en version animée ».
#
# Le principe (une « déformation douce », pas un pantin découpé) :
#   - l'image peinte (fond vert) est détourée ;
#   - on lui pose un SQUELETTE : des os (bassin, torse, tête, bras, jambes, et ce qu'il porte), chacun avec son pivot ;
#   - chaque point de l'image suit les os dont il est proche (proche EN PASSANT PAR LE GOLEM, pas à vol d'oiseau : une main qui
#     pend près d'une cuisse ne suit pas la cuisse) : entre deux os, ça se mélange → l'image PLIE, sans couture ni morceau qui tourne ;
#   - les pieds sont posés au sol : c'est la jambe qui s'étire ou se tasse entre la hanche et le pied (comme un genou qui plie,
#     vu de face) ; les ressorts du Sauteur, pareil ;
#   - un geste = pour chaque image, un angle, un glissement, un étirement par os.
# Sortie : sortie/<type>.npz (les images à la taille de la planche + les mesures) → planches.py en fait la planche du jeu.
# usage : python3 outils/golems/anime.py [type …]        (depuis combat-alchimiste/ ; sans rien : tous)
import os, sys, json, math, cv2, numpy as np
from scipy import ndimage as ndi
from skimage.graph import MCP_Geometric

ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.normpath(os.path.join(ICI, '..', '..'))
SRC = os.path.join(RAC, 'outils', 'films', 'golems'); OUT = os.path.join(ICI, 'sortie'); DBG = os.path.join(OUT, 'controle')
os.makedirs(DBG, exist_ok=True)
NUIT = dict(haut=0.9, bas=0.66, gamma=1.1, teinte=[0.9, 0.92, 1.0])   # la lumière du temple : la même que les films du Barde
TRAVAIL = 520      # la hauteur du golem pendant le travail (points)
NET = 3.0          # la planche : 3 fois la hauteur du jeu… 2,4 fois pour les grands (la mémoire des téléphones)
def net(h_jeu): return 2.4 if h_jeu >= 80 else NET


# ---------- l'image : détourer le vert (repris de combat-barde/outils/films/films.py) ----------
def detourer(im):
    f = im.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    bord = np.concatenate([f[:12].reshape(-1, 3), f[:, :12].reshape(-1, 3), f[:, -12:].reshape(-1, 3)])
    fond = float(np.median(bord[:, 1] - np.maximum(bord[:, 0], bord[:, 2])))
    vert = g - np.maximum(r, b)
    a = np.clip((fond * 0.62 - vert) / (fond * 0.42), 0, 1); a_vu = a.copy()
    m = a > 0.5; l, n = ndi.label(m); t = np.bincount(l.ravel()); t[0] = 0
    if n: m = np.isin(l, np.where(t > max(400, t.max() * 0.01))[0])
    m = ndi.binary_fill_holes(m); d = ndi.distance_transform_edt(~m); a = np.where(d > 3, 0, a)
    fondc = np.median(bord, axis=0); aa = a_vu[..., None]
    pur = np.where(aa > 0.04, (f - (1 - aa) * fondc) / np.maximum(aa, 0.04), f)
    pur = np.where(aa < 0.98, pur, f).clip(0, 255); b, g, r = pur[..., 0], pur[..., 1], pur[..., 2]
    g2 = np.minimum(g, np.maximum(r, b) * 1.02 + 2)
    return np.dstack([b, g2, r]).clip(0, 255).astype(np.uint8), (a * 255).astype(np.uint8)


def nuit(rgb, a, k=NUIT, y0=None, y1=None):
    f = rgb.astype(np.float32) / 255; h = f.shape[0]
    if y0 is None: ys = np.where(a.max(1) > 20)[0]; y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, h)
    t = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    lum = k['haut'] * (1 - t) + k['bas'] * t
    f = f ** k['gamma'] * lum * np.array(k['teinte'])[None, None, ::-1]
    return (f.clip(0, 1) * 255).astype(np.uint8)


# ---------- les matrices ----------
def T(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], np.float64)
def R(deg): c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float64)
def axe(v, sl, sp):
    # étirer de sl le long de v, de sp en travers
    n = math.hypot(v[0], v[1]) or 1; c, s = v[0] / n, v[1] / n
    B = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float64); S = np.diag([sl, sp, 1.0])
    return B @ S @ B.T
def pt(M, p): return (M @ np.array([p[0], p[1], 1.0]))[:2]


class Golem:
    """ os : [(nom, parent, genre, points, zones)]
        genre : 'os' (tourne autour de son pivot, dans le repère de son parent) ; 'pied' (posé dans le monde : il ne suit que ce
        qu'on lui dit) ; 'jambe:<pied>' (tendue entre sa hanche, qui suit le parent, et la cheville du pied)
        points : la ligne de l'os, en points de l'image d'origine (le 1er : le pivot) ; zones : [(cx, cy, rx, ry)] tout à lui """
    def __init__(self, type_, image, os_, tete, sol=None, centre=None, h_jeu=60, sens=1, sigma=0.036, sigmas=None, prepare=None, comme=None, z=None):
        self.type = type_; self.h_jeu = h_jeu; self.sens = sens
        im = cv2.imread(os.path.join(SRC, image)); rgb, a = detourer(im)
        a0 = a.copy()
        if prepare: rgb, a = prepare(rgb, a)      # (une retouche de l'image avant tout : les pieux ôtés, les yeux fermés…)
        ys, xs = np.where(a0 > 128); y_sol = sol if sol is not None else ys.max() - 0.012 * (ys.max() - ys.min())
        self.k = TRAVAIL / (y_sol - tete)                                    # de l'image d'origine au travail
        mg = int(TRAVAIL * 0.42); x0, y0 = xs.min(), ys.min()
        w = int((xs.max() - xs.min()) * self.k) + 2 * mg; h = int((ys.max() - ys.min()) * self.k) + mg * 2
        self.dec = (mg - x0 * self.k, mg - y0 * self.k)
        if comme is not None: self.k, self.dec, w, h = comme.k, comme.dec, comme.W, comme.Hc
        A = np.array([[self.k, 0, self.dec[0]], [0, self.k, self.dec[1]]], np.float32)
        pm = np.dstack([rgb.astype(np.float32) * (a[..., None] / 255.0), a.astype(np.float32)])
        self.pm = cv2.warpAffine(pm, A, (w, h), flags=cv2.INTER_AREA)       # (couleurs × opacité : pas de frange en déformant)
        self.W, self.Hc = w, h; self.H = TRAVAIL
        self.sol = self.P((0, y_sol))[1]; self.tete = self.P((0, tete))[1]
        self.os = {}; self.ordre = []
        for item in os_:
            nom, parent, genre, pts, zones = item[:5]
            P = [self.P(p) for p in pts]
            # (6ᵉ : ses « graines » — les lignes dont on mesure la distance — si ce ne sont pas celles de l'os lui-même)
            gr = [[self.P(p) for p in ligne] for ligne in item[5]] if len(item) > 5 else [P]
            self.os[nom] = dict(parent=parent, genre=genre, a=P[0], b=P[1] if len(item) > 5 else P[-1], pts=P, graines=gr, zones=[(self.P((z[0], z[1])), z[2] * self.k, z[3] * self.k) for z in (zones or [])])
        # l'ordre : les pieds d'abord (posés dans le monde), puis les parents avant les enfants
        reste = [n for n in self.os]; fait = []
        for n in list(reste):
            if self.os[n]['genre'] == 'pied': fait.append(n); reste.remove(n)
        while reste:
            for n in list(reste):
                p = self.os[n]['parent']
                if p is None or p in fait: fait.append(n); reste.remove(n)
        self.ordre = fait
        # l'ordre d'empilement (du fond vers le devant) : les jambes et les pieds, le bassin, puis les os dans l'ordre de la liste ;
        # z={os: rang} pour en décider autrement
        self.z = {n: (0 if (self.os[n]['genre'] != 'os') else 1 if self.os[n]['parent'] is None else 2 + k * 0.01) for k, n in enumerate(self.os)}
        if z: self.z.update(z)
        self.cx = self.P((centre, 0))[0] if centre is not None else self.os[[n for n in self.os if self.os[n]['parent'] is None and self.os[n]['genre'] == 'os'][0]]['a'][0]
        self.poids(sigma, sigmas or {})

    def P(self, p): return np.array([p[0] * self.k + self.dec[0], p[1] * self.k + self.dec[1]])

    def poids(self, sigma, sigmas):
        # la distance de chaque point à chaque os, EN PASSANT PAR LE GOLEM (sortir du golem coûte 14 fois plus cher)
        q = 2; h, w = self.Hc // q, self.W // q
        alpha = cv2.resize(self.pm[..., 3], (w, h), interpolation=cv2.INTER_AREA)
        cout = np.where(alpha > 100, 1.0, 14.0)
        D = []
        for nom in self.os:
            o = self.os[nom]; g = np.zeros((h, w), np.uint8)
            for ligne in o['graines']:
                pts = np.array([[p[0] / q, p[1] / q] for p in ligne], np.int32)
                if len(pts) > 1: cv2.polylines(g, [pts.reshape(-1, 1, 2)], False, 1, 2)
                else: cv2.circle(g, (int(pts[0][0]), int(pts[0][1])), 2, 1, -1)
            for (c, rx, ry) in o['zones']: cv2.ellipse(g, (int(c[0] / q), int(c[1] / q)), (max(1, int(rx / q)), max(1, int(ry / q))), 0, 0, 360, 1, -1)
            ys, xs = np.where(g > 0)
            d, _ = MCP_Geometric(cout).find_costs(list(zip(ys.tolist(), xs.tolist())))
            D.append(d * q / (sigmas.get(nom, sigma) * self.H))
        D = np.stack(D); D -= D.min(0, keepdims=True)
        Wt = np.exp(-D); Wt /= Wt.sum(0, keepdims=True)
        Wt = np.stack([cv2.GaussianBlur(x.astype(np.float32), (0, 0), 2.0) for x in Wt]); Wt /= Wt.sum(0, keepdims=True)
        self.noms = list(self.os); self.Wq = Wt.astype(np.float32); self.q = q
        self.Wf = np.stack([cv2.resize(x, (self.W, self.Hc), interpolation=cv2.INTER_LINEAR) for x in Wt]); self.Wf /= self.Wf.sum(0, keepdims=True)
        # la boîte de chaque os : là où il compte et où il y a de l'image
        self.boites = []
        for i in range(len(self.noms)):
            ys, xs = np.where((self.Wf[i] > 0.06) & (self.pm[..., 3] > 12))
            self.boites.append(None if len(xs) == 0 else (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

    def matrices(self, pose):
        M = {}; H = self.H
        for nom in self.ordre:
            o = self.os[nom]; p = pose.get(nom, {}); a = o['a']
            rot, tx, ty = p.get('rot', 0), p.get('tx', 0) * H, p.get('ty', 0) * H
            s, sl, sp = p.get('s', 1), p.get('sl', 1), p.get('sp', 1)
            v = o['b'] - o['a']
            if o['genre'] == 'pied':
                M[nom] = T(a[0] + tx, a[1] + ty) @ R(rot) @ np.diag([s, s, 1.0]) @ T(-a[0], -a[1])
            elif o['genre'].startswith('jambe:'):
                pied = self.os[o['genre'][6:]]; Mp = M[o['parent']] if o['parent'] else np.eye(3)
                hanche = pt(Mp, a); chev = pt(M[o['genre'][6:]], pied['a']); vr = pied['a'] - a; vw = chev - hanche
                k = (math.hypot(*vw) or 1) / (math.hypot(*vr) or 1)
                ang = math.degrees(math.atan2(vw[1], vw[0]) - math.atan2(vr[1], vr[0]))
                M[nom] = T(hanche[0], hanche[1]) @ R(ang) @ axe(vr, k, (1 + 0.45 * (1 - k)) * sp) @ T(-a[0], -a[1])
            else:
                Mp = M[o['parent']] if o['parent'] else np.eye(3)
                M[nom] = Mp @ T(a[0] + tx, a[1] + ty) @ R(rot) @ axe(v, sl * s, sp * s) @ T(-a[0], -a[1])
        return M

    def rendre(self, pose):
        # L'image déformée. Pour chaque point d'arrivée p, on cherche d'où il vient : q tel que F(q) = p (F : la déformation, le
        # mélange des os). Comme un bras levé peut passer devant le corps, il y a parfois plusieurs réponses : on cherche donc UNE
        # FOIS PAR OS (en partant de là où cet os, tout seul, enverrait le point), dans la zone où cet os arrive, et on empile les
        # réponses du fond vers le devant (self.z). Là où la recherche n'aboutit pas, rien n'est dessiné.
        M = self.matrices(pose); A = np.stack([M[n] for n in self.noms]).astype(np.float32); nb = len(self.noms)
        def F(W, x, y, ech):
            mx, my = (x - (ech - 1) / 2) / ech, (y - (ech - 1) / 2) / ech; fx = np.zeros_like(x); fy = np.zeros_like(y)
            for i in range(nb):
                wi = cv2.remap(W[i], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                fx += wi * (A[i, 0, 0] * x + A[i, 0, 1] * y + A[i, 0, 2]); fy += wi * (A[i, 1, 0] * x + A[i, 1, 1] * y + A[i, 1, 2])
            return fx, fy
        def newton(W, ech, qx, qy, tx, ty):
            fx, fy = F(W, qx, qy, ech); ax, ay = F(W, qx + 1.5, qy, ech); bx, by = F(W, qx, qy + 1.5, ech)
            j11, j21, j12, j22 = (ax - fx) / 1.5, (ay - fy) / 1.5, (bx - fx) / 1.5, (by - fy) / 1.5
            rx, ry = tx - fx, ty - fy; det = j11 * j22 - j12 * j21; ok = np.abs(det) > 0.05; det = np.where(ok, det, 1)
            dx = np.where(ok, (j22 * rx - j12 * ry) / det, rx); dy = np.where(ok, (-j21 * rx + j11 * ry) / det, ry)
            lim = 0.06 * self.H; return np.clip(dx, -lim, lim), np.clip(dy, -lim, lim)
        out = np.zeros_like(self.pm); q = self.q
        for i in sorted(range(nb), key=lambda i: self.z[self.noms[i]]):
            # la zone où cet os arrive : sa boîte au repos, déplacée par sa matrice (avec de la marge)
            b = self.boites[i]
            if b is None: continue
            coins = np.array([[b[0], b[1], 1], [b[2], b[1], 1], [b[0], b[3], 1], [b[2], b[3], 1]], np.float64) @ M[self.noms[i]].T
            mg = 14; x0 = int(max(0, coins[:, 0].min() - mg)) // q * q; y0 = int(max(0, coins[:, 1].min() - mg)) // q * q
            x1 = int(min(self.W, coins[:, 0].max() + mg)); y1 = int(min(self.Hc, coins[:, 1].max() + mg))
            if x1 - x0 < 4 or y1 - y0 < 4: continue
            Ai = np.linalg.inv(M[self.noms[i]])
            gy, gx = np.mgrid[y0:y1:q, x0:x1:q].astype(np.float32); px, py = gx + (q - 1) / 2, gy + (q - 1) / 2
            qx = (Ai[0, 0] * px + Ai[0, 1] * py + Ai[0, 2]).astype(np.float32); qy = (Ai[1, 0] * px + Ai[1, 1] * py + Ai[1, 2]).astype(np.float32)
            for _ in range(5):
                dx, dy = newton(self.Wq, q, qx, qy, px, py); qx += dx; qy += dy
            hh, ww = y1 - y0, x1 - x0
            Qx = cv2.resize(qx, (ww, hh), interpolation=cv2.INTER_LINEAR); Qy = cv2.resize(qy, (ww, hh), interpolation=cv2.INTER_LINEAR)
            gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            dx, dy = newton(self.Wf, 1, Qx, Qy, gx, gy); Qx += dx; Qy += dy
            fx, fy = F(self.Wf, Qx, Qy, 1); r = np.hypot(gx - fx, gy - fy)
            wi = cv2.remap(self.Wf[i], Qx, Qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            m = np.clip(1 - (r - 0.8) / 1.2, 0, 1) * np.clip((wi - 0.08) / 0.2, 0, 1)
            C = cv2.remap(self.pm, Qx, Qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0) * m[..., None]
            out[y0:y1, x0:x1] = C + out[y0:y1, x0:x1] * (1 - C[..., 3:4] / 255.0)
        return out


def vers_bgra(pm):
    a = pm[..., 3:4]; c = np.where(a > 1.0, pm[..., :3] / np.maximum(a / 255.0, 1e-3), 0)
    return np.dstack([c.clip(0, 255), a.clip(0, 255)]).astype(np.uint8)


def finir(G, films, coup=None, extra=None, retouche=None, alias=None, variantes=None, lumiere=None, net_=None):
    # films : {nom: [image de travail (couleurs × opacité)]} → images à la taille de la planche, lumière de nuit, mesures
    nt = net_ or net(G.h_jeu); kf = G.h_jeu * nt / G.H; meta = dict(type=G.type, haut=round(G.h_jeu * nt, 1), sens=G.sens, coup=coup or {}, films={}, extra=dict(extra or {}))
    if alias: meta['extra']['alias'] = alias
    arr = {}
    if variantes:   # (la même animation, repeinte : le Colosse sans armure, le Frileux brûlant)
        films = dict(films)
        for suf, (f, lesquels) in variantes.items():
            for nom, choix in lesquels.items():      # choix : les numéros des images gardées (None : toutes)
                ch = choix or list(range(len(films[nom]))); films[nom + suf] = [('retouche', f, films[nom][j]) for j in ch]
                if coup and nom in coup: coup[nom + suf] = ch.index(coup[nom])
    for nom, L in films.items():
        meta['films'][nom] = []; rang = []
        for j, pm in enumerate(L):
            rt = None
            if isinstance(pm, tuple): _, rt, pm = pm
            im = vers_bgra(pm)
            if rt: im = rt(im)
            if retouche: im = retouche(nom, j, im)
            a = im[..., 3]; ys, xs = np.where(a > 6); x0, y0, x1, y1 = max(0, xs.min() - 2), max(0, ys.min() - 2), xs.max() + 3, ys.max() + 3
            c = im[y0:y1, x0:x1].copy(); c[..., :3] = nuit(c[..., :3], c[..., 3], lumiere or NUIT, y0=G.tete - y0, y1=G.sol - y0)
            f = c.astype(np.float32); al = f[..., 3:4] / 255; f[..., :3] *= al
            w, h = max(1, round((x1 - x0) * kf)), max(1, round((y1 - y0) * kf))
            f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA); al = np.maximum(f[..., 3:4] / 255, 1e-4)
            f[..., :3] = np.where(f[..., 3:4] > 0.5, f[..., :3] / al, 0); c = f.clip(0, 255).astype(np.uint8)
            arr[f'{nom}/{j}'] = c; meta['films'][nom].append([round((x0 - G.cx) * kf, 1), round((y0 - G.sol) * kf, 1)]); rang.append(c)
        # contrôle : toutes les images du film, côte à côte, sur gris
        hm = max(c.shape[0] for c in rang) + 8; cols = []
        for c, (ox, oy) in zip(rang, meta['films'][nom]):
            wv = int(G.W * kf * 0.62); v = np.full((int(G.Hc * kf * 0.78), wv, 3), (62, 54, 50), np.uint8)
            X, Y = int(wv / 2 + ox), int(v.shape[0] - 14 + oy); cv2.line(v, (0, v.shape[0] - 14), (wv, v.shape[0] - 14), (90, 80, 76), 1)
            x0, y0 = max(0, X), max(0, Y); x1, y1 = min(wv, X + c.shape[1]), min(v.shape[0], Y + c.shape[0])
            if x1 > x0 and y1 > y0:
                s = c[y0 - Y:y1 - Y, x0 - X:x1 - X]; al = s[..., 3:4] / 255.0; v[y0:y1, x0:x1] = (s[..., :3] * al + v[y0:y1, x0:x1] * (1 - al)).astype(np.uint8)
            cols.append(v)
        cv2.imwrite(os.path.join(DBG, f'{G.type}-{nom}.jpg'), np.hstack(cols), [cv2.IMWRITE_JPEG_QUALITY, 84])
    np.savez_compressed(os.path.join(OUT, G.type + '.npz'), meta=json.dumps(meta), **arr)
    print(f'{G.type}: ' + ' '.join(f'{n}:{len(L)}' for n, L in films.items()))


# ---------- les gestes ----------
def fusion(*poses):
    # additionner des poses : les angles et les glissements s'ajoutent, les étirements se multiplient
    out = {}
    for p in poses:
        for os_, d in p.items():
            o = out.setdefault(os_, {})
            for k, v in d.items(): o[k] = o.get(k, 1) * v if k in ('s', 'sl', 'sp') else o.get(k, 0) + v
    return out


def dose(pose, x):
    # une pose à x pour cent (0 : rien, 1 : toute)
    return {os_: {k: (1 + (v - 1) * x if k in ('s', 'sl', 'sp') else v * x) for k, v in d.items()} for os_, d in pose.items()}


def marche(G, n=12, lever=0.085, bob=0.02, balance=0.02, roulis=1.6, bras=4.0, G_='G', D_='D', plus=None, tete=0.5, pieds=('pied', 'pied'), brasn=('bras', 'bras')):
    # un pas : le pied gauche (de l'image) se lève pendant la première moitié, le droit pendant la seconde ; le corps passe
    # au-dessus du pied posé, monte un peu, retombe (boum) ; les bras et la tête compensent
    L = []
    for j in range(n):
        u = j / n; ph = 2 * math.pi * u; s = math.sin(ph); lg, ld = max(0, s) ** 0.8, max(0, -s) ** 0.8
        tasse = math.exp(-((u % 0.5) / 0.09) ** 2)                      # juste après que le pied a tapé : il se tasse
        p = {
            'bassin': dict(tx=balance * s, ty=-bob * abs(s) + 0.008 * tasse, rot=roulis * s),
            'torse': dict(rot=-0.55 * roulis * s, ty=0.004 * tasse),
            'tete': dict(rot=-tete * roulis * math.sin(ph - 0.6), ty=0.004 * math.sin(2 * ph + 0.8)),
            brasn[0] + G_: dict(rot=bras * s, sl=1 - 0.035 * s),
            brasn[1] + D_: dict(rot=bras * s, sl=1 + 0.035 * s),
            pieds[0] + G_: dict(ty=-lever * lg, tx=-0.006 * lg, rot=-5 * lg),
            pieds[1] + D_: dict(ty=-lever * ld, tx=0.006 * ld, rot=5 * ld),
        }
        if plus: p = fusion(p, plus(u))
        L.append(G.rendre(p))
    return L


def attaque(G, arme, coup, n=12, c=5, plus=None):
    # il arme (images 0 à c−1 : de plus en plus), frappe (image c), tient, revient
    L = []
    for j in range(n):
        if j < c: w = math.sin((j + 1) / c * math.pi / 2) ** 1.3; k = 0.0
        else: t = (j - c) / (n - 1 - c); w = 0.0; k = 1.0 if t < 0.2 else max(0.0, 1 - (t - 0.2) / 0.8) ** 1.6
        p = fusion(dose(arme, w), dose(coup, k))
        if plus: p = fusion(p, plus(j, w, k))
        L.append(G.rendre(p))
    return L


def boucle(G, f, n=8): return [G.rendre(f(j / n)) for j in range(n)]
