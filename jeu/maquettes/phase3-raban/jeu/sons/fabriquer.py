# (R, 7 déc. 23 h 31 : « tu peux commencer à faire les sons… dignes d'Hollywood… toute la durée du sort… bien en rapport avec ce qui se
# passe… toujours des transitions douces, des fondus comme il faut… des jolis sons bien travaillés »)
# Le montage des sons du combat contre Raban : des prises professionnelles (Epidemic Sound, sons/sources.txt) superposées, recalées sur
# les temps exacts du jeu (les vidéos des zones, la boule, le bouclier), avec des couches faites ici (grondements graves, coups sourds),
# de l'écho de grande salle, et des fondus partout. Sortie : site/son-*.mp3 (+ sons/demo.mp3 : tout à la suite, pour écouter).
import os, subprocess, numpy as np
from scipy import signal
from analyse import lire, SR

ICI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(ICI, 'brut'); SITE = os.path.join(ICI, '..', 'site')
_cache = {}
def src(nom, a=0.0, b=None):
    if nom not in _cache: _cache[nom] = lire(os.path.join(B, nom + '.mp3'))
    x = _cache[nom]; i = int(a * SR); j = len(x) if b is None else min(len(x), int(b * SR)); return x[i:j].copy()
def db(g): return 10 ** (g / 20)
def fondu(x, fi=0.01, fo=0.05):   # fondus en cosinus (jamais de coupure sèche)
    n = len(x); x = x.copy()
    a = min(n, int(fi * SR)); b = min(n, int(fo * SR))
    if a > 0: x[:a] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a)))[:, None]
    if b > 0: x[n - b:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b)))[:, None]
    return x
def ton(x, r):   # r < 1 : plus grave et plus long (comme une bande ralentie)
    if abs(r - 1) < 1e-3: return x
    p, q = int(round(1000 / r)), 1000; g = np.gcd(p, q); return signal.resample_poly(x, p // g, q // g, axis=0).astype(np.float32)
def filtre(x, kind, f, ordre=4):
    sos = signal.butter(ordre, f, btype=kind, fs=SR, output='sos'); return signal.sosfilt(sos, x, axis=0).astype(np.float32)
_ir = {}
def echo(x, wet=0.25, duree=2.2, sombre=5000):   # la grande salle de pierre : une réverbération faite ici (bruit qui s'éteint, un peu sombre)
    if (duree, sombre) not in _ir:
        rng = np.random.default_rng(7); n = int(duree * SR); t = np.arange(n) / SR
        ir = rng.standard_normal((n, 2)).astype(np.float32) * np.exp(-6.9 * t / duree)[:, None]
        ir[:int(0.012 * SR)] = 0; ir = filtre(ir, 'lowpass', sombre, 2); ir /= np.sqrt((ir ** 2).sum(0))
        _ir[(duree, sombre)] = ir
    ir = _ir[(duree, sombre)]
    w = np.stack([signal.fftconvolve(x[:, c], ir[:, c]) for c in range(2)], 1).astype(np.float32)
    out = np.zeros_like(w); out[:len(x)] = x * (1 - wet * 0.5); return out + w * wet
def coup_sourd(duree=1.4, f0=72, f1=32, g=0.0):   # un coup grave (une sinusoïde qui tombe), fait ici
    t = np.arange(int(duree * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t / 0.12); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t / (duree * 0.35)) * (1 - np.exp(-t / 0.004)); y = np.tanh(y * 1.6) / np.tanh(1.6)
    return np.stack([y, y], 1).astype(np.float32) * db(g)
def grondement(duree, f0, f1, g=0.0, monte=True):   # un grondement grave qui monte (la puissance qui s'accumule), fait ici
    n = int(duree * SR); t = np.arange(n) / SR; k = t / duree
    f = f0 + (f1 - f0) * k ** 1.5; ph = 2 * np.pi * np.cumsum(f) / SR
    y = 0.6 * np.sin(ph) + 0.25 * np.sin(2.01 * ph + 0.3) + 0.15 * np.sin(3.02 * ph + 1.1)
    rng = np.random.default_rng(3); bruit = filtre(rng.standard_normal(n).astype(np.float32)[:, None].repeat(2, 1), 'lowpass', 140, 2)[:, 0]
    y = y + 0.5 * bruit / (np.abs(bruit).max() + 1e-9); env = (k ** 1.8 if monte else np.ones(n)) * (0.85 + 0.15 * np.sin(2 * np.pi * 3.1 * t))
    y = np.tanh(1.4 * y * env) / np.tanh(1.4)
    L = y; R = np.roll(y, int(0.007 * SR)); return np.stack([L, R], 1).astype(np.float32) * db(g)
def poser(out, x, t, g=0.0):
    i = int(round(t * SR)); x = x * db(g)
    if i < 0: x = x[-i:]; i = 0
    j = min(len(out), i + len(x)); out[i:j] += x[:j - i]
def assombrir_fin(x, t0, t1):   # la fin qui s'éloigne : on glisse vers une version plus sourde, puis le silence
    i0, i1 = int(t0 * SR), min(len(x), int(t1 * SR)); sourd = filtre(x, 'lowpass', 900, 2)
    k = np.zeros(len(x)); k[i0:i1] = np.linspace(0, 1, i1 - i0); k[i1:] = 1; k = (0.5 - 0.5 * np.cos(np.pi * k))[:, None]
    y = x * (1 - k) + sourd * k; v = np.ones(len(x)); v[i0:i1] = np.linspace(1, 0, i1 - i0) ** 1.5; v[i1:] = 0; return y * v[:, None]
def finir(x, crete=-1.0):   # la crête à −1 dB, une saturation douce pour la chaleur, une courte montée au début
    p = np.abs(x).max() + 1e-9; x = x / p * db(crete); x = np.tanh(x * 1.25) / np.tanh(1.25) * db(crete) / (np.tanh(1.25 * db(crete)) / np.tanh(1.25))
    return fondu(x, 0.004, 0.03)
def ecrire(nom, x):
    p = os.path.join(SITE, 'son-' + nom + '.mp3')
    x = (x + np.random.default_rng(1).standard_normal(x.shape) * 1e-5).astype(np.float32)   # (un souffle inaudible : l'encodeur MP3 n'aime pas le silence numérique parfait)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', p], input=x.astype(np.float32).tobytes(), check=True)
    return p
def vide(d): return np.zeros((int(d * SR), 2), np.float32)

SONS = {}
# ---------------- les grosses zones : de l'annonce (t = 0, 6,5 s avant la frappe) jusqu'à ce que l'énergie reparte ----------------
# temps des vidéos (src/monde.js, ZONES_T) : la vidéo part à 6,5 − frappe ; le poing de Raban tombe quand l'énergie jaillit
ZT = {'lanterne': (2.17, 3.95, 6.9), 'statue': (2.25, 3.95, 7.0), 'fontaine': (2.04, 3.75, 6.7)}
def zone(lieu):
    er, fr, fi = ZT[lieu]; tv0 = 6.5 - fr; tp = tv0 + er; tfin = tv0 + fi; L = tfin + 1.6
    o = vide(L)
    # 1. il prépare son sort (le même pour les trois : le son ne dit pas où aller) : la puissance monte, monte, jusqu'au coup de poing
    poser(o, fondu(grondement(tp, 38, 62), 1.2, 0.06), 0, -9)
    rc = src('riser-charge', max(0, 5.6 - tp), 5.62); poser(o, fondu(rc, 1.0, 0.08), tp - len(rc) / SR + 0.02, -1)
    rb = src('riser-cloches', max(0, 5.15 - tp), 5.2); poser(o, fondu(echo(rb, 0.3)[:len(rb)], 0.8, 0.06), tp - len(rb) / SR, -3)
    el = src('electricite', 0.3, 0.3 + tp - 1.6); poser(o, fondu(el, 1.2, 0.08), 1.6, -9)
    poser(o, fondu(echo(ton(src('grognement', 0.1, 2.6), 0.8), 0.35), 0.02, 0.4), 0.1, -7)   # Raban gronde en commençant
    # 2. le coup de poing au sol (quand l'énergie jaillit dans la vidéo)
    poser(o, echo(src('boom-profond', 0, 5.5), 0.2), tp - 0.08, -1)
    poser(o, src('boom-shatter', 0, 5.0), tp - 0.18, -6)
    poser(o, coup_sourd(1.6), tp, -2)
    # 3. ce que fait la vidéo de cet endroit
    if lieu == 'lanterne':   # un immense corbeau rouge déploie ses ailes, puis la salle est inondée d'énergie
        poser(o, fondu(echo(ton(src('corbeau', 1.55, 6.7), 0.72), 0.38, 2.6), 0.03, 0.6), tp + 0.25, -2)
        poser(o, fondu(echo(ton(src('cri-demon', 0.35, 1.3), 0.75), 0.3), 0.02, 0.3), tp + 0.3, -13)
        poser(o, fondu(echo(src('ailes', 0.9, 3.6), 0.25), 0.05, 0.6), tp + 0.1, -1)
        poser(o, fondu(echo(src('ailes', 3.8, 6.6), 0.25), 0.05, 0.6), tp + 1.6, -5)
        poser(o, fondu(src('feu-eruption', 0.0, L - tp), 0.6, 0.3), tp + 0.35, -4)
        poser(o, fondu(src('feu-vagues', 4.0, 4.0 + L - tp - 1.2), 0.8, 0.3), tp + 1.2, -9)
    elif lieu == 'statue':   # des piliers de lumière rouge jaillissent, puis une mer de lave aux veines brillantes
        poser(o, fondu(echo(src('colonne-feu', 0, 3.9), 0.2), 0.01, 0.4), tp - 0.3, -3)
        poser(o, fondu(echo(src('rayon-plasma', 0, 6.1), 0.2), 0.01, 0.6), tp + 0.15, -5)
        poser(o, fondu(src('flamme-gerbe', 0, 3.0), 0.02, 0.5), tp + 0.9, -8)
        poser(o, fondu(src('lave', 2.0, 2.0 + L - tp), 1.0, 0.3), tp + 0.8, 4)
        poser(o, fondu(src('feu-vagues', 4.0, 4.0 + L - tp - 1.5), 1.0, 0.3), tp + 1.5, -12)
    else:   # trois tornades rouges, puis une mer qui tourbillonne
        poser(o, fondu(src('feu-vagues', 1.0, 2.6), 0.05, 0.4), tp, -8)
        poser(o, fondu(src('tornade', 0.3, 0.3 + L - tp + 0.2), 0.8, 0.3), tp - 0.2, 5)
        poser(o, fondu(src('vortex', 0.3, 0.3 + L - tp), 0.8, 0.3), tp + 0.4, -4)
        poser(o, fondu(src('feu-vagues', 6.0, 6.0 + L - tp - 1.5), 1.0, 0.3), tp + 1.5, -12)
    o = echo(o, 0.1)[:len(o)]
    o = assombrir_fin(o, tfin - 0.3, tfin + 1.5)
    return finir(o)
for lieu in ZT: SONS['zone-' + lieu] = zone(lieu)

# ---------------- la boule d'énergie : 5 s qu'il la forme (t = 0), il la lance à 4,7 s, elle frappe à 5 s ----------------
def boule():
    o = vide(5.4)
    poser(o, fondu(src('charge-anime', 0, 4.76), 0.3, 0.06), 0, 3)
    poser(o, fondu(src('monte-ascend', 0.0, 4.76), 0.8, 0.06), 0, -3)
    poser(o, fondu(src('electricite', 0.3, 4.46), 1.0, 0.06), 0.3, -5)
    poser(o, fondu(grondement(4.75, 45, 85), 0.8, 0.06), 0, -10)
    poser(o, fondu(src('lancer-meteore', 0.1, 1.8), 0.01, 0.3), 4.4, -1)   # le lancer : elle file
    return finir(assombrir_fin(o, 4.95, 5.4))
SONS['boule'] = boule()
def explosion():   # sans bouclier (t = 0 : l'impact)
    o = vide(3.8)
    poser(o, fondu(src('bombe', 1.15, 5.6), 0.005, 0.8), 0, 0)
    poser(o, fondu(src('feu-embrase', 0.3, 4.5), 0.01, 0.8), 0, -3)
    poser(o, src('boom-profond', 0, 3.8), -0.05, -4)
    poser(o, coup_sourd(1.5, 80, 30), 0, -3)
    o = echo(o, 0.2)[:len(o)]
    return finir(assombrir_fin(o, 2.3, 3.7))
SONS['explosion'] = explosion()
def bouclier_impact():   # avec bouclier : l'énergie s'écrase, il tient (1,45 s), puis il éclate en morceaux de cristal
    o = vide(3.9)
    poser(o, fondu(src('bouclier-impacts', 0.15, 1.5), 0.005, 0.4), 0, 6)
    poser(o, fondu(src('champ-force', 0.6, 2.1), 0.02, 0.4), 0, -6)
    poser(o, fondu(src('electricite', 2.0, 3.45), 0.1, 0.3), 0.1, -7)
    poser(o, coup_sourd(1.0, 90, 40), 0, -6)
    poser(o, fondu(echo(src('cristal-brise', 0.15, 3.8), 0.3), 0.005, 0.8), 1.3, -2)
    poser(o, fondu(src('boom-shatter', 0, 1.6), 0.005, 0.5), 1.35, -10)
    return finir(assombrir_fin(o, 2.8, 3.8))
SONS['bouclier-impact'] = bouclier_impact()

# ---------------- les éclairs de Raban (un toutes les 2 s : courts, variés, pas fatigants) ----------------
def eclair(a, b, r, tonn, gt):
    o = vide(2.4)
    poser(o, fondu(ton(src('eclair-magique', a, b), r), 0.003, 0.5), 0, 0)
    poser(o, fondu(filtre(src('tonnerre', tonn, tonn + 2.0), 'highpass', 120), 0.01, 0.8), 0.06, gt)
    return finir(assombrir_fin(o, 1.4, 2.35), -3)
SONS['eclair-1'] = eclair(0.2, 2.6, 1.0, 0.8, -10)
SONS['eclair-2'] = eclair(3.3, 5.7, 1.0, 1.5, -12)
SONS['eclair-3'] = eclair(6.3, 8.2, 1.0, 2.2, -11)
SONS['eclair-4'] = eclair(0.2, 2.6, 0.88, 1.9, -9)

# ---------------- le héros ----------------
def sort():   # mon attaque : 3 s sur place (la magie se rassemble dans les mains), puis elle part
    o = vide(3.9)
    poser(o, fondu(ton(src('charge-anime', 0.0, 3.6), 1.2), 0.6, 0.08), 0, -9)
    poser(o, fondu(ton(src('monte-ascend', 1.0, 4.6), 1.3), 0.8, 0.08), 0, -12)
    poser(o, fondu(src('sort-lumiere', 0.0, 2.7), 0.003, 0.5), 2.85, -1)
    poser(o, fondu(ton(src('lancer-meteore', 0.1, 1.2), 1.35), 0.01, 0.3), 2.95, -9)
    return finir(assombrir_fin(o, 3.3, 3.85), -2)
SONS['sort'] = sort()
def touche(grogne, a=0.5, b=1.4, r=0.85):   # elle frappe la bonne partie : un impact lourd (et parfois Raban qui grogne)
    o = vide(2.0)
    poser(o, fondu(src('impact-magique', 0, 1.15), 0.002, 0.4), 0, 8)
    poser(o, coup_sourd(0.9, 110, 45), 0, -6)
    if grogne: poser(o, fondu(echo(ton(src('grognement', a, b), r), 0.25), 0.03, 0.3), 0.12, -5)
    else: poser(o, fondu(src('boom-profond', 0, 1.6), 0.005, 0.5), -0.03, -12)
    return finir(assombrir_fin(echo(o, 0.15)[:len(o)], 1.3, 1.95), -2)
SONS['touche-1'] = touche(True); SONS['touche-2'] = touche(True, 1.4, 2.5, 0.92); SONS['touche-3'] = touche(False)
def rebond(a):   # la mauvaise partie : ça ricoche sur l'armure
    o = vide(1.6)
    poser(o, fondu(src('parade-metal', a, a + 1.5), 0.002, 0.5), 0, -3)
    poser(o, fondu(ton(src('impact-magique', 1.15, 2.2), 1.4), 0.003, 0.4), 0.02, 4)
    return finir(echo(o, 0.2)[:len(o)], -3)
SONS['rebond-1'] = rebond(0.05); SONS['rebond-2'] = rebond(2.05)
def aie():   # je suis touché (un éclair, ou mon attaque qui revient)
    o = vide(1.0)
    poser(o, fondu(filtre(src('coup-epique', 0.3, 1.2), 'lowpass', 2500), 0.003, 0.4), 0, -10)
    poser(o, fondu(src('impact-magique', 2.45, 3.0), 0.002, 0.2), 0, 4)
    return finir(o, -4)
SONS['aie'] = aie()
def soin():   # le soin : 2 s qu'il se rassemble, puis il éclot (à 2 s)
    o = vide(4.3)
    poser(o, fondu(ton(src('monte-ascend', 1.0, 3.2), 1.5), 0.6, 0.1), 0.1, -15)
    poser(o, fondu(src('soin', 0, 4.0), 0.02, 0.8), 1.75, 6)
    poser(o, fondu(src('releve', 0.8, 2.2), 0.3, 0.3), 0.4, -6)
    return finir(echo(o, 0.25)[:len(o)], -3)
SONS['soin'] = soin()
def bouclier():   # il se lève (et il bourdonne doucement pendant ses 5 s)
    o = vide(5.3)
    poser(o, fondu(src('bouclier-monte', 0, 2.1), 0.003, 0.4), 0, 5)
    poser(o, fondu(filtre(src('champ-force', 2.5, 8.0), 'lowpass', 2500), 0.5, 0.8), 0.6, -15)
    return finir(assombrir_fin(o, 4.5, 5.25), -3)
SONS['bouclier'] = bouclier()
def mort():
    o = vide(3.6)
    poser(o, fondu(src('coup-epique', 0.2, 3.6), 0.003, 1.2), 0, 0)
    poser(o, coup_sourd(1.8, 70, 28), 0.15, -2)
    return finir(assombrir_fin(echo(o, 0.3)[:len(o)], 1.8, 3.5), -2)
SONS['mort'] = mort()
SONS['releve'] = finir(assombrir_fin(echo(src('releve', 0, 4.2), 0.2)[:int(4.2 * SR)], 3.2, 4.2), -3)
def zone_touche():   # je suis pris dans la grosse zone : un impact brûlant
    o = vide(2.0)
    poser(o, fondu(src('feu-embrase', 0.3, 1.9), 0.003, 0.6), 0, -6)
    poser(o, fondu(src('impact-magique', 0, 0.9), 0.002, 0.3), 0, 6)
    poser(o, coup_sourd(1.0, 90, 35), 0, -4)
    return finir(assombrir_fin(o, 1.2, 1.95), -2)
SONS['zone-touche'] = zone_touche()
SONS['victoire'] = finir(fondu(src('victoire', 0, 4.5), 0.003, 0.6), -2)
# l'ambiance (une boucle de 60 s, fondue sur elle-même : aucun raccord audible)
def ambiance():
    x = src('ambiance', 0, 62.0); r = x[:int(60 * SR)].copy(); n = int(2 * SR); k = np.linspace(0, 1, n)[:, None]
    r[:n] = x[:n] * np.sqrt(k) + x[int(60 * SR):int(60 * SR) + n] * np.sqrt(1 - k)
    p = np.abs(r).max(); return (r / p * db(-1)).astype(np.float32)
SONS['ambiance'] = ambiance()

if __name__ == '__main__':
    demo = []
    for nom, x in SONS.items():
        ecrire(nom, x); print(f'{nom:16s} {len(x) / SR:5.2f} s')
        if nom != 'ambiance': demo += [x, vide(0.8)]
    d = np.concatenate(demo); d = (d + np.random.default_rng(1).standard_normal(d.shape) * 1e-5).astype(np.float32); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', os.path.join(ICI, 'demo.mp3')], input=d.tobytes(), check=True)
    print('demo', round(len(d) / SR, 1), 's')
