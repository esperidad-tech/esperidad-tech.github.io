# ambiance.py : les sons de fond de la fin (8 décembre ; Bible § 18.42), fabriqués ici (aucune banque de sons).
# - le grave : une nappe très basse, SANS RYTHME (les quatre tablettes sont décalées d'une demi-seconde : rien qui tape), en boucle sans
#   couture ; chaque tablette la joue un peu plus haut ou plus bas, les quatre se mélangent ;
# - le cœur : un battement lent (deux coups sourds), joué par la page aux heures écrites ;
# - le souffle : une montée de bruit sombre quand son visage arrive ;
# - le craquement : un cristal qui craque, au loin (repris de la phase 3 : son-cristal-casse.mp3, adouci et éloigné).
import os, numpy as np, soundfile as sf, subprocess
from scipy import signal
SR = 44100; ICI = os.path.dirname(os.path.abspath(__file__)); SORTIE = os.path.join(ICI, 'site')
rng = np.random.default_rng(11)
def db(x): return 10 ** (x / 20)
def ecrire(nom, y, br='128k'):
    w = os.path.join(SORTIE, nom + '.wav'); m = os.path.join(SORTIE, nom + '.mp3')
    y = y / (np.abs(y).max() + 1e-9) * db(-3)
    sf.write(w, y.astype(np.float32), SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-b:a', br, m], check=True); os.remove(w)
    print(nom, round(len(y) / SR, 2), 's')

def grave(duree=40.0):
    n = int(duree * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    # des notes très basses qui battent lentement entre elles (pas de rythme : des battements lents et irréguliers)
    for f, a in ((41.2, 1.0), (41.9, 0.8), (61.7, 0.35), (82.4, 0.25), (123.5, 0.08)):
        lfo = 1 + 0.25 * np.sin(2 * np.pi * (1 / duree) * rng.integers(1, 4) * t + rng.random() * 6)
        y += a * lfo * np.sin(2 * np.pi * f * t + rng.random() * 6)
    # un souffle sombre (bruit filtré très bas) qui respire lentement
    b = signal.sosfilt(signal.butter(2, [60, 380], 'bandpass', fs=SR, output='sos'), rng.standard_normal(n))
    b *= 0.5 + 0.5 * np.sin(2 * np.pi * (2 / duree) * t + 1.3)
    y = y / np.abs(y).max() + b / np.abs(b).max() * 0.45
    # boucle sans couture : on fond la fin dans le début
    k = int(3.0 * SR); r = np.linspace(0, 1, k)
    y[:k] = y[:k] * r + y[-k:] * (1 - r); y = y[:-k]
    return np.stack([y, np.roll(y, int(0.013 * SR))], 1)

def coeur():
    n = int(1.4 * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for t0, a in ((0.0, 1.0), (0.28, 0.7)):
        tt = t - t0; m = tt >= 0
        env = np.where(m, np.exp(-np.maximum(tt, 0) * 14) * (1 - np.exp(-np.maximum(tt, 0) * 400)), 0)
        y += a * env * np.sin(2 * np.pi * (48 + 30 * np.exp(-np.maximum(tt, 0) * 30)) * np.maximum(tt, 0))
    y = signal.sosfilt(signal.butter(2, 180, 'lowpass', fs=SR, output='sos'), y)
    return np.stack([y, y], 1)

def souffle(duree=4.0):
    n = int(duree * SR); t = np.arange(n) / SR
    b = rng.standard_normal(n)
    # un filtre qui s'ouvre lentement (sombre puis un peu plus clair), puis se referme
    y = np.zeros(n); pas = 2048
    for i in range(0, n, pas):
        p = i / n; fc = 200 + 1400 * np.sin(np.pi * p) ** 2
        sos = signal.butter(2, fc, 'lowpass', fs=SR, output='sos'); y[i:i + pas] = signal.sosfilt(sos, b[i:i + pas])
    y *= np.sin(np.pi * np.clip(t / duree, 0, 1)) ** 1.5
    return np.stack([y, np.roll(y, 300)], 1)

def craquement():
    src = os.path.join(ICI, '..', 'phase3-raban', 'jeu', 'site', 'son-cristal-casse.mp3')
    w = os.path.join(SORTIE, '_c.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '2', '-ar', str(SR), w], check=True)
    x, _ = sf.read(w); os.remove(w)
    x = signal.sosfilt(signal.butter(2, 2600, 'lowpass', fs=SR, output='sos'), x, axis=0)
    n = int(2.2 * SR); ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 6, n)); ir /= np.abs(ir).sum() ** 0.5 * 10
    dry = np.vstack([x, np.zeros((n, 2))])
    wet = np.stack([np.pad(signal.fftconvolve(x[:, c], ir), (0, n))[:len(dry)] for c in range(2)], 1)
    return dry * 0.45 + wet * 2.2

if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True)
    ecrire('s-grave', grave()); ecrire('s-coeur', coeur(), '96k'); ecrire('s-souffle', souffle(), '96k'); ecrire('s-craque', craquement(), '96k')
