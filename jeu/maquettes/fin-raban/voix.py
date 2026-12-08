# voix.py : les répliques de Raban « dans la tête » (8 décembre, maquette de la fin, Bible § 18.42).
# Entrée : brut/<id>.wav (Seed Audio de Higgsfield, voix clonée sur la sienne du combat). Sortie : site/v-<id>.mp3.
# Le traitement : la voix tout près (pas de grande salle comme dans le combat), plus grave et plus lourde par une deuxième voix
# une octave dessous très discrète, un souffle (la même voix rejouée sur du bruit : un chuchotement collé à la voix), un peu de grain,
# une petite réverbération sombre qui traîne derrière (on est dans une tête, pas dans un temple).
# Les villageois (« Ne l'écoutez pas ! ») : au loin (filtrés, plus de réverbération), sans traitement de voix.
import os, sys, json, numpy as np, librosa, soundfile as sf, subprocess
from scipy import signal
ICI = os.path.dirname(os.path.abspath(__file__)); SR = 44100
BRUT = os.path.join(ICI, 'brut'); SORTIE = os.path.join(ICI, 'site')

def db(x): return 10 ** (x / 20)

def rogner(x, seuil=-42):
    """enlève le silence du début et de la fin (au-dessus de seuil dB sous la crête), garde 40 ms avant et 250 ms après"""
    e = np.abs(x); c = e.max() + 1e-9
    i = np.where(e > c * db(seuil))[0]
    if len(i) == 0: return x
    a = max(0, i[0] - int(0.04 * SR)); b = min(len(x), i[-1] + int(0.25 * SR))
    return x[a:b]

def souffle(x):
    """la même voix, mais sur du bruit : l'enveloppe de chaque fréquence garde les mots, la hauteur disparaît (un chuchotement)"""
    f, t, Z = signal.stft(x, SR, nperseg=1024)
    ph = np.exp(2j * np.pi * np.random.default_rng(7).random(Z.shape))
    _, y = signal.istft(np.abs(Z) * ph, SR, nperseg=1024)
    y = y[:len(x)]
    y = signal.sosfilt(signal.butter(2, 1800, 'highpass', fs=SR, output='sos'), y)
    return y / (np.abs(y).max() + 1e-9)

def reverb(x, duree=1.8, sombre=3500, part=0.22):
    n = int(duree * SR); rng = np.random.default_rng(3)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
    ir = signal.sosfilt(signal.butter(2, sombre, 'lowpass', fs=SR, output='sos'), ir); ir /= np.abs(ir).sum() ** 0.5 * 8
    y = np.concatenate([x, np.zeros(n)])
    w = signal.fftconvolve(x, ir)[:len(y)]
    w = np.pad(w, (0, len(y) - len(w)))
    return y * (1 - part) + w * part * 6

def raban(x, chuchote=False):
    x = rogner(x - np.mean(x)); x = x / (np.abs(x).max() + 1e-9)
    sub = librosa.effects.pitch_shift(x.astype(np.float32), sr=SR, n_steps=-12)
    sub = signal.sosfilt(signal.butter(4, 600, 'lowpass', fs=SR, output='sos'), sub)
    y = x + sub * db(-20)
    s = souffle(x)
    y = y * (0.55 if chuchote else 1.0) + s * (0.55 if chuchote else 0.22)
    y = signal.sosfilt(signal.butter(2, 70, 'highpass', fs=SR, output='sos'), y)
    g = 1.3; y = np.tanh(y / (np.abs(y).max() + 1e-9) * g) / np.tanh(g)
    y = reverb(y, 1.6 if not chuchote else 2.2, 3200, 0.2 if not chuchote else 0.3)
    return y

def loin(x):
    x = rogner(x - np.mean(x)); x = x / (np.abs(x).max() + 1e-9)
    x = signal.sosfilt(signal.butter(2, [250, 3200], 'bandpass', fs=SR, output='sos'), x)
    return reverb(x, 2.6, 2500, 0.45)

def finir(y, crete=-2.0, fin=0.35):
    n = len(y); fo = min(int(fin * SR), n // 3); fi = int(0.006 * SR)
    y[:fi] *= np.linspace(0, 1, fi); y[n - fo:] *= np.linspace(1, 0, fo) ** 1.5
    return y / (np.abs(y).max() + 1e-9) * db(crete)

def ecrire(nom, y):
    os.makedirs(SORTIE, exist_ok=True)
    w = os.path.join(SORTIE, nom + '.wav'); m = os.path.join(SORTIE, nom + '.mp3')
    sf.write(w, y.astype(np.float32), SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-ac', '1', '-b:a', '96k', m], check=True); os.remove(w)
    return len(y) / SR

if __name__ == '__main__':
    quoi = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(BRUT) if f.endswith('.wav'))
    durees = {}
    p = os.path.join(SORTIE, 'durees.json')
    if os.path.exists(p): durees = json.load(open(p))
    quoi = [q for q in quoi if q != 'vil1']   # (vil1 : une voix qui ne parle pas français, écartée)
    for nom in quoi:
        x, _ = librosa.load(os.path.join(BRUT, nom + '.wav'), sr=SR, mono=True)
        if nom.startswith('vil'):
            # deux vraies voix (un homme, une femme) ; deux autres faites en les montant ou descendant un peu : quatre villageois
            for k, pas in ((nom, 0), (nom + 'b', -3 if nom == 'vil3' else 2)):
                z = librosa.effects.pitch_shift(x.astype(np.float32), sr=SR, n_steps=pas) if pas else x
                d = ecrire('v-' + k, finir(loin(z), -4)); durees[k] = round(d, 2); print(f'{k:10s} {d:5.2f} s', flush=True)
            continue
        else: y = finir(raban(x, chuchote=nom.startswith('c')), -2 if not nom.startswith('c') else -5)
        d = ecrire('v-' + nom, y); durees[nom] = round(d, 2)
        print(f'{nom:10s} {d:5.2f} s', flush=True)
    json.dump(durees, open(p, 'w'), indent=1, sort_keys=True)
