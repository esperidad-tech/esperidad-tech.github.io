# asmr_kit.py — les briques des bruitages « ASMR » de la phase 2 (Romain, 9 déc., 8 h 38 : « tu as tout rendu sourd […] Moi, je veux des
# sons ASMR, des sons agréables. Va regarder des listes de sons ASMR. Et mets-moi ce genre de son »).
#
# Les sons qu'on trouve dans les listes ASMR : souffle doux, tapotements sur du bois ou du verre, gouttes d'eau et bulles, feu de
# cheminée qui crépite, froissement (papier, neige), ronronnement / moteur qui bourdonne, tic-tac, battement de cœur, eau versée,
# bouchon qui saute, gorgées, brosse. Ici on les FABRIQUE (rien ne vient d'une banque : pas de droits) — des modèles physiques simples :
#   souffle()      un souffle d'air dont la couleur (sa « hauteur ») suit une courbe : les whoosh, le vent, le gaz qui s'allume ;
#   bois(), bambou(), kalimba(), bol(), glacon(), gong()   des objets frappés DOUCEMENT (attaque de 2 à 10 ms : jamais de claquement) ;
#   goutte(), pop(), bouchon(), glou()   l'eau : bulles qui montent, gouttes, bouchon, gorgées ;
#   crepitement()  un feu de cheminée (petits craquements + braises + le souffle grave du feu) ;
#   froissement()  du papier, de la neige qui crisse, du givre ;
#   gravier()      des petits cailloux qui roulent (les débris, doux) ;
#   ronron()       un ronronnement (les petits moteurs des réparateurs) ;
#   bourdon()      un « mmm » chaud et grave (les rayons, la coque) ;
#   thump(), whoomp(), coeur()   les coups : un coussin, une grosse bouffée, un cœur ;
#   grince()       un frottement grave (l'armure qui force) ;
#   salle()        un peu d'écho, pour que rien ne s'arrête sec.
# Règle de timbre : aucune NOTE au-dessus d'environ 1 600 Hz (c'est la note qui siffle) ; le brillant n'existe que dans des textures douces
# (crépitement, froissement, souffle), et faibles.
import numpy as np
from scipy import signal

SR = 44100
RNG = np.random.default_rng(1)

def graine(s):
    global RNG
    RNG = np.random.default_rng(s)

def n_(d): return max(1, int(round(d * SR)))
def temps(d): return np.arange(n_(d)) / SR

# ---------- les bruits et les filtres ----------
def blanc(n): return RNG.standard_normal(n)
def colore(n, pente):
    """Bruit dont la force baisse de `pente` dB par octave (3 : rose, 6 : brun)."""
    X = np.fft.rfft(RNG.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); f[0] = f[1]
    X *= (f / 1000.0) ** (-pente / 6.02); x = np.fft.irfft(X, n); return x / (x.std() + 1e-12)
def rose(n): return colore(n, 3)
def brun(n): return colore(n, 6)
def _sos(kind, f, o): return signal.butter(o, f, kind, fs=SR, output='sos')
def bas(x, fc, o=2): return signal.sosfiltfilt(_sos('low', min(fc, SR * 0.45), o), x) if len(x) > 30 else x
def haut(x, fc, o=2): return signal.sosfiltfilt(_sos('high', fc, o), x) if len(x) > 30 else x
def bande(x, lo, hi, o=2): return signal.sosfiltfilt(_sos('band', [lo, min(hi, SR * 0.45)], o), x) if len(x) > 30 else x

# ---------- les courbes ----------
def courbe(d, pts, n=None):
    """Une enveloppe lisse : pts = [(t, valeur), …] en secondes ; entre deux points, une courbe en S (pas d'angle)."""
    n = n or n_(d); t = np.arange(n) / SR; pts = sorted(pts); T = np.array([p[0] for p in pts]); V = np.array([p[1] for p in pts], float)
    i = np.clip(np.searchsorted(T, t, side='right') - 1, 0, len(T) - 1); j = np.clip(i + 1, 0, len(T) - 1)
    span = np.where(T[j] > T[i], T[j] - T[i], 1.0); u = np.clip((t - T[i]) / span, 0, 1); u = u * u * (3 - 2 * u)
    return V[i] + (V[j] - V[i]) * u
def expo(d, tau, n=None):
    t = np.arange(n or n_(d)) / SR; return np.exp(-t / tau)

# ---------- le souffle ----------
CLAIR = 1.6   # (9 déc., 9 h : les souffles plus clairs — mesuré sur les sons que Romain aime, le saut, les chutes, la vague : centre vers 1,6 à 1,8 kHz)
def souffle(d, centre, largeur=1.0, air=0.5):
    """Un souffle d'air de d secondes. centre : Hz, ou fonction de u (0→1 le long du son) donnant les Hz ; largeur : en octaves.
    air : le souffle clair qui s'ajoute (l'air qui passe ; 0 à 1)."""
    n = n_(d); x = blanc(n + 4096); nper = 1024
    f, t, Z = signal.stft(x, fs=SR, nperseg=nper, noverlap=nper - 256)
    u = np.clip(t / max(d, 1e-6), 0, 1); c = (centre(u) if callable(centre) else np.full_like(u, float(centre))) * CLAIR
    w = largeur(u) if callable(largeur) else np.full_like(u, float(largeur))
    lf = np.log2(np.maximum(f, 30)[:, None] / c[None, :]); M = np.exp(-0.5 * (lf / w[None, :]) ** 2)
    if air > 0: M = M + air * np.exp(-0.5 * (np.log2(np.maximum(f, 30)[:, None] / (c[None, :] * 2.8)) / 1.3) ** 2)
    M *= (f[:, None] < 9000) * 1.0 + (f[:, None] >= 9000) * np.exp(-(f[:, None] - 9000) / 2500)
    _, y = signal.istft(Z * M, fs=SR, nperseg=nper, noverlap=nper - 256); y = y[2048:2048 + n]
    return y / (y.std() + 1e-12) * 0.25

# ---------- les objets frappés (modes) ----------
def modal(f0, rapports, decs, amps, attaque=0.003, dur=None, battement=0.0):
    dur = dur or min(8.0, max(decs) * 6 + 0.02); t = temps(dur); y = np.zeros_like(t)
    for r, dc, a in zip(rapports, decs, amps):
        f = f0 * r
        if f > SR * 0.42 or a == 0: continue
        if f > 3500: a *= (3500 / f) ** 2   # (les harmoniques qui chantent tout en haut : adoucies — c'est elles qui piquent)
        y += a * np.sin(2 * np.pi * f * t + RNG.uniform(0, 6.28)) * np.exp(-t / dc)
        if battement: y += a * 0.8 * np.sin(2 * np.pi * f * (1 + battement) * t + RNG.uniform(0, 6.28)) * np.exp(-t / dc)
    return y * (1 - np.exp(-t / attaque))
def contact(dur=0.004, lo=600, hi=3500, g=0.12):
    """Le tout petit bruit du contact (doigt, maillet feutré)."""
    n = n_(dur); return bande(blanc(n), lo, hi) * np.hanning(n) * g
def bois(f0, dur=None, sec=1.0):
    """Un tapotement sur du bois (« toc »)."""
    y = modal(f0, [1, 2.57, 4.2, 6.1], [0.08 * sec, 0.035 * sec, 0.018 * sec, 0.01 * sec], [1, 0.5, 0.3, 0.15], attaque=0.0015, dur=dur)
    c = contact(0.004, 900, 5000, 0.4); y[:len(c)] += c; return y
def bambou(f0, dur=None):
    """Un carillon en bambou : un « tok » creux et chantant."""
    y = modal(f0, [1, 2.32, 4.25], [0.28, 0.08, 0.03], [1, 0.35, 0.15], attaque=0.002, dur=dur)
    c = contact(0.003, 900, 4500, 0.2); y[:len(c)] += c; return y
def kalimba(f0, dur=None, long=1.0):
    """Une lame de kalimba pincée doucement."""
    y = modal(f0, [1, 2.0, 3.0, 5.95], [1.3 * long, 0.5, 0.25, 0.15], [1, 0.06, 0.05, 0.36], attaque=0.003, dur=dur)
    c = contact(0.005, 600, 3500, 0.12); y[:len(c)] += c; return y
def bol(f0, dur=None, long=1.0):
    """Un bol chantant frappé au maillet feutré : un son long qui ondule."""
    return modal(f0, [1, 2.71, 5.15], [4.5 * long, 2.2 * long, 0.9 * long], [0.7, 0.32, 0.08], attaque=0.008, dur=dur or 4.0 * long, battement=0.0035)
def glacon(f0, dur=None):
    """Un glaçon qui tinte contre un verre (frappé doucement ; f0 entre 600 et 1 200 Hz)."""
    y = modal(f0, [1, 1.47, 2.09, 2.56, 3.2, 4.1], [0.16, 0.11, 0.07, 0.05, 0.035, 0.02], [1, 0.6, 0.4, 0.28, 0.15, 0.08], attaque=0.0012, dur=dur)
    c = contact(0.002, 1800, 7000, 0.25); y[:len(c)] += c; return bas(y, 8500)
def gong(f0, dur=None, long=1.0):
    """Une grosse plaque de métal frappée au maillet de feutre : un « dong » rond (f0 entre 70 et 200 Hz)."""
    return modal(f0, [1, 1.51, 2.0, 2.44, 2.9, 3.6], [2.4 * long, 1.5 * long, 1.1 * long, 0.8 * long, 0.55 * long, 0.35 * long],
                 [1, 0.5, 0.35, 0.25, 0.15, 0.08], attaque=0.012, dur=dur or 3.0 * long, battement=0.002)

# ---------- l'eau ----------
def goutte(f0, montee=1.7, dec=0.06, dur=None):
    """Une bulle / une goutte (« ploc ») : une note qui monte vite et s'éteint."""
    t = temps(dur or dec * 6); f = f0 * (1 + (montee - 1) * (1 - np.exp(-t / (dec * 0.8))))
    ph = 2 * np.pi * np.cumsum(f) / SR; return np.sin(ph) * np.exp(-t / dec) * (1 - np.exp(-t / 0.0008))
def pop(g=1.0):
    """Une bulle de papier bulle qui éclate, tout doucement."""
    y = goutte(230, 1.3, 0.018, 0.08) * 0.6; c = contact(0.003, 700, 3500, 0.5); y[:len(c)] += c; return y * g
def bouchon():
    y = goutte(420, 2.2, 0.035, 0.2) * 0.9; a = souffle(0.12, 900, 1.0) * expo(0.12, 0.025) * 0.8; y[:len(a)] += a; return y
def glou(f0=170):
    """Une gorgée."""
    y = goutte(f0, 1.9, 0.09, 0.4) * 0.8 + goutte(f0 * 1.6, 1.5, 0.04, 0.4) * 0.3
    b = bas(brun(n_(0.4)), 600) * courbe(0.4, [(0, 0), (0.05, 0.25), (0.3, 0)]); return y + b * 0.4

# ---------- les textures ----------
def _trains(d, taux, bandes, dures, poids_bande, gros=0.0, f_gros=(250, 700)):
    """Des petits événements (craquements) tirés au hasard, `taux(u)` par seconde, chacun un éclat de bruit très court passé dans
    une des bandes. `gros` : la part d'éclats plus gros, boisés (des petites branches qui claquent)."""
    n = n_(d); y = np.zeros(n + SR); u = np.arange(n) / n
    lam = (taux(u) if callable(taux) else np.full(n, float(taux))) / SR
    ev = np.nonzero(RNG.random(n) < lam)[0]
    trains = [np.zeros(n + SR) for _ in bandes]
    for i in ev:
        L = int(RNG.uniform(*dures) * SR) + 2; a = np.exp(RNG.normal(0, 0.55)) * (0.6 + 0.4 * RNG.random())
        k = RNG.choice(len(bandes), p=poids_bande); trains[k][i:i + L] += blanc(L) * np.hanning(L) * a
        if gros and RNG.random() < gros:
            b = bois(np.exp(RNG.uniform(np.log(f_gros[0]), np.log(f_gros[1]))), dur=0.06, sec=0.35) * a * 0.5
            y[i:i + len(b)] += b
    for (lo, hi), tr in zip(bandes, trains): y += bande(tr, lo, hi)
    return y[:n]
def crepitement(d, taux, braises=0.35, grave=0.5, clair=0.5):
    """Un feu de cheminée : craquements (taux(u) par seconde), braises, et le souffle grave du feu."""
    pc = np.array([0.2, 0.3, 0.28, 0.22]); pc = pc * np.array([1 + grave, 1, 1, clair]); pc /= pc.sum()
    y = _trains(d, taux, [(600, 1400), (1100, 2600), (2000, 4500), (3500, 7500)], (0.0003, 0.002), pc, gros=0.12)
    n = n_(d); m = bas(blanc(n), 3); m /= m.std() + 1e-12; fond = bas(brun(n), 260) * (1 + 0.3 * m).clip(0.3, 1.6)
    y = y / (np.abs(y).max() + 1e-9) * 0.6
    tx = taux(np.arange(n) / n) if callable(taux) else np.full(n, float(taux)); tx = tx / (tx.max() + 1e-9)
    return y + fond * braises * 0.12 * (0.3 + 0.7 * tx)
def froissement(d, taux, bandes=((600, 1600), (1200, 3200), (2400, 6000)), poids=(0.3, 0.4, 0.3), grappe=(4, 18), dures=(0.0003, 0.0012)):
    """Du papier froissé, de la neige qui crisse, du givre : des grappes de tout petits craquements serrés."""
    n = n_(d); u = np.arange(n) / n; lam = (taux(u) if callable(taux) else np.full(n, float(taux))) / SR
    starts = np.nonzero(RNG.random(n) < lam)[0]; trains = [np.zeros(n + SR) for _ in bandes]
    p = np.array(poids, float) if len(poids) == len(bandes) else np.ones(len(bandes)); p /= p.sum()
    for s in starts:
        k = int(RNG.integers(*grappe)); larg = RNG.uniform(0.015, 0.07); A = np.exp(RNG.normal(0, 0.4))
        for _ in range(k):
            i = s + int(RNG.uniform(0, larg) * SR); L = int(RNG.uniform(*dures) * SR) + 2; b = RNG.choice(len(bandes), p=p)
            trains[b][i:i + L] += blanc(L) * np.hanning(L) * A * np.exp(RNG.normal(0, 0.5))
    y = sum(bande(tr, lo, hi) for (lo, hi), tr in zip(bandes, trains))[:n]
    return y / (np.abs(y).max() + 1e-9) * 0.6
def petillement(d, taux):
    """Le pétillement d'un soda (des toutes petites bulles qui éclatent, très doucement) : le « scintillement » sans aucune note."""
    return froissement(d, taux, ((2000, 4500), (3500, 8000)), (0.6, 0.4), (1, 3), (0.0002, 0.0006))
def gravier(d, taux, f=(450, 1500), sec=1.0):
    """Des petits cailloux qui roulent et retombent (taux(u) par seconde)."""
    n = n_(d); y = np.zeros(n + SR); u = np.arange(n) / n; lam = (taux(u) if callable(taux) else np.full(n, float(taux))) / SR
    for i in np.nonzero(RNG.random(n) < lam)[0]:
        f0 = np.exp(RNG.uniform(np.log(f[0]), np.log(f[1]))); a = np.exp(RNG.normal(0, 0.5))
        b = modal(f0, [1, 2.3, 3.7], [0.018 * sec, 0.01 * sec, 0.006 * sec], [1, 0.45, 0.2], attaque=0.0008, dur=0.09) * a
        c = contact(0.0015, 1500, 6500, 0.35); b[:len(c)] += c; y[i:i + len(b)] += b
    y = bas(y[:n], 9000); return y / (np.abs(y).max() + 1e-9) * 0.6
def ronron(d, fm=26, fc=420, profondeur=0.75):
    """Un ronronnement (un chat, un petit moteur doux) : un bruit grave qui pulse fm fois par seconde."""
    n = n_(d); t = np.arange(n) / SR; fmv = fm(t / d) if callable(fm) else np.full(n, float(fm))
    ph = 2 * np.pi * np.cumsum(fmv) / SR; am = (1 - profondeur) + profondeur * ((1 + np.sin(ph)) / 2) ** 2.5
    x = bas(brun(n), fc, 3) + 0.15 * bande(rose(n), fc, fc * 2.5); return x / (x.std() + 1e-9) * am * 0.25
def bourdon(d, f0, nh=7, coupe=1400, vib=0.0025):
    """Un « mmm » chaud et grave (trois voix un peu désaccordées, un léger vibrato). f0 : Hz ou fonction de u."""
    n = n_(d); t = np.arange(n) / SR; base = f0(t / d) if callable(f0) else np.full(n, float(f0)); y = np.zeros(n)
    for v, det in enumerate((-0.003, 0.0, 0.0035)):
        f = base * (1 + det) * (1 + vib * np.sin(2 * np.pi * (0.23 + 0.07 * v) * t + v)); ph = 2 * np.pi * np.cumsum(f) / SR
        for k in range(1, nh + 1): y += np.sin(k * ph + RNG.uniform(0, 6.28)) / k ** 1.4
    y = bas(y, coupe, 2); return y / (y.std() + 1e-9) * 0.25
def grince(d, taux, formants=(190, 430, 760), q=9):
    """Un frottement grave qui force (une corde, une grosse articulation) : des à-coups taux(u) par seconde dans un corps qui résonne."""
    n = n_(d); u = np.arange(n) / n; r = taux(u) if callable(taux) else np.full(n, float(taux))
    ph = np.cumsum(r / SR * (1 + 0.25 * RNG.standard_normal(n).clip(-2, 2))); imp = np.zeros(n)
    idx = np.nonzero(np.diff(np.floor(ph)) > 0)[0]; imp[idx] = np.exp(RNG.normal(0, 0.35, len(idx)))
    y = np.zeros(n)
    for k, f in enumerate(formants):
        b, a = signal.iirpeak(f, q, fs=SR); y += signal.lfilter(b, a, imp) / (k + 1)
    y = bas(y, 2200); return y / (np.abs(y).max() + 1e-9) * 0.6

# ---------- les coups ----------
def thump(f_haut=110, f_bas=48, dur=0.45, bruit=0.25):
    """Un coup sourd et rond (un coussin, un pas lourd)."""
    t = temps(dur); f = f_bas + (f_haut - f_bas) * np.exp(-t / (dur * 0.18)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t / (dur * 0.3)) * (1 - np.exp(-t / 0.003))
    m = n_(0.04); y[:m] += bas(blanc(m), 900) * np.hanning(m) * bruit
    k = n_(0.012); y[:k] += bande(blanc(k), 500, 3500) * np.hanning(k) * bruit * 0.8; return y
def whoomp(dur=1.2, f_haut=75, f_bas=32, couleur=420, air=1.0):
    """Une grosse bouffée ronde (un brûleur à gaz qui s'allume en grand, une onde) : un coup grave + un souffle qui part et retombe."""
    y = thump(f_haut, f_bas, dur, 0.15)
    s = souffle(dur, lambda u: couleur * (1.3 - 0.6 * u), 1.0) * courbe(dur, [(0, 0), (0.035, 1), (dur * 0.35, 0.45), (dur, 0)]) * 2.2 * air
    return y + s
def coeur():
    y = np.zeros(n_(0.7)); a = thump(68, 42, 0.26, 0.05); b = thump(62, 40, 0.24, 0.04) * 0.6
    y[:len(a)] += a; y[n_(0.19):n_(0.19) + len(b)] += b; return bas(y, 220)
def bouffee(dur=0.35, c=800):
    """Une petite bouffée d'air (« pouf »)."""
    return souffle(dur, lambda u: c * (1.2 - 0.5 * u), 1.0) * courbe(dur, [(0, 0), (0.008, 1), (dur * 0.4, 0.35), (dur, 0)]) * 2.4
def brosse(dur=0.35, c=1600):
    """Un coup de brosse douce."""
    s = souffle(dur, lambda u: c * (0.8 + 0.4 * u), 1.2) * courbe(dur, [(0, 0), (dur * 0.25, 1), (dur * 0.7, 0.8), (dur, 0)])
    m = bas(blanc(len(s)), 60); m /= m.std() + 1e-12; return s * np.clip(1 + 0.45 * m, 0.3, 1.8)

# ---------- l'écho ----------
def salle(x, rt=0.9, mix=0.2, sombre=5500, pre=0.012):
    """Un peu d'écho doux (une pièce en pierre, feutrée) ; rien ne s'arrête sec."""
    L = n_(rt * 1.6); t = np.arange(L) / SR; ir = bas(blanc(L), sombre) * np.exp(-6.9 * t / rt); ir[:n_(pre)] = 0
    ir /= np.sqrt((ir ** 2).sum()) + 1e-12; w = signal.fftconvolve(x, ir)[:len(x)]
    return x * (1 - mix * 0.5) + w * mix * 1.4

# ---------- la table de mixage ----------
class Piste:
    def __init__(self, d, queue=0.0):
        self.d = d; self.y = np.zeros(n_(d + queue + 3.0))
    def mettre(self, x, t, g=1.0):
        i = int(round(t * SR))
        if i < 0: x = x[-i:]; i = 0
        j = min(len(self.y), i + len(x)); self.y[i:j] += x[:j - i] * g
    def sous(self, x, t, env_pts, g=1.0):
        """Met x à t en le passant par l'enveloppe env_pts (temps relatifs à t)."""
        e = courbe(len(x) / SR, env_pts, len(x)); self.mettre(x * e, t, g)
