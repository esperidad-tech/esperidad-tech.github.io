# (v10, R 8 déc. 1 h 13 : « des cris où il se fait toucher… tu coupes, tu fais des fondus au son et tu les mets quand il se prend des dégâts ;
# ça rendra le truc plus vivant ») — les cris de douleur de Raban, sans paroles : deux prises Seedance 2.5 de 15 s (480p, seulement le son),
# avec sa propre voix en référence (le début de la prise B) et son visage : origine/sons/voix/cris/cris-1.mp3, cris-2.mp3.
# Ici : on trouve chaque cri (l'énergie de la voix, 200–3000 Hz), on écarte ce qui n'est pas une voix (trop « plat » : un bruit), on coupe
# avec un fondu au début et à la fin, puis on le rend démoniaque comme ses répliques (sons/voix.py : plus grave, une deuxième voix une octave
# dessous, du grain, l'écho de la salle). Sortie : site/son-v-aie-<n>.mp3 (et la liste dans sons/cris.json).
import os, json, subprocess, numpy as np, librosa
from scipy import signal
ICI = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(ICI, '..', 'site'); O = os.path.join(ICI, '..', '..', 'origine', 'sons', 'voix', 'cris')
SR = 48000
def lire(f):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).copy()
def db(g): return 10 ** (g / 20)
def bp(x, a, b): return signal.sosfilt(signal.butter(4, [a, b], 'bandpass', fs=SR, output='sos'), x)
def echo(x, wet, duree=2.4, sombre=4500):   # (la même grande salle que ses répliques)
    rng = np.random.default_rng(7); n = int(duree * SR); t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)).astype(np.float32) * np.exp(-6.9 * t / duree)[:, None]; ir[:int(0.012 * SR)] = 0
    ir = signal.sosfilt(signal.butter(2, sombre, 'lowpass', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    w = np.stack([signal.fftconvolve(x[:, c], ir[:, c]) for c in range(2)], 1).astype(np.float32)
    out = np.zeros_like(w); out[:len(x)] = x * (1 - wet * 0.5); return out + w * wet
def demon(x, f0, octave=-15, grain=1.6, salle=0.18):   # (repris de sons/voix.py ; l'écho plus court : il crie souvent)
    x = x - np.mean(x); r = 80.0 / f0; lent = min(1.0, max(r, 0.85))
    if abs(lent - 1) > 1e-3: p, q = int(round(1000 / lent)), 1000; g = np.gcd(p, q); y = signal.resample_poly(x, p // g, q // g).astype(np.float32)
    else: y = x
    sub = librosa.effects.pitch_shift(y.astype(np.float32), sr=SR, n_steps=-12)
    sub = signal.sosfilt(signal.butter(4, 700, 'lowpass', fs=SR, output='sos'), sub); y = y + sub * db(octave)
    y = signal.sosfilt(signal.butter(2, 75, 'highpass', fs=SR, output='sos'), y)
    y = np.tanh(y / (np.abs(y).max() + 1e-9) * grain) / np.tanh(grain)
    y = y + 0.35 * bp(y, 2000, 4500)
    s = np.stack([y, np.roll(y, int(0.004 * SR))], 1).astype(np.float32); return echo(s, salle, 1.5)
def fondu(x, fi, fo):
    n = len(x); x = x.copy(); a = min(n, int(fi * SR)); b = min(n, int(fo * SR))
    if a: x[:a] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a)))[:, None]
    if b: x[n - b:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b)))[:, None]
    return x
def ecrire(nom, x):
    p = os.path.join(SITE, 'son-' + nom + '.mp3'); x = (x + np.random.default_rng(1).standard_normal(x.shape) * 1e-5).astype(np.float32)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '160k', p], input=x.tobytes(), check=True)
cris = []
for prise in ('cris-1', 'cris-2'):
    x = lire(os.path.join(O, prise + '.mp3')); v = bp(x, 200, 3000); h = int(0.01 * SR)
    env = np.sqrt(np.convolve(v ** 2, np.ones(5 * h) / (5 * h), 'same'))[::h]; d = 20 * np.log10(env + 1e-9); seuil = d.max() - 20
    on = d > seuil; i = 0
    while i < len(on):
        if not on[i]: i += 1; continue
        j = i
        while j < len(on) and (on[j] or on[j:j + 15].any()): j += 1   # (un trou de moins de 0,15 s : le même cri)
        a, b = i * 0.01, j * 0.01; i = j
        if b - a < 0.2 or b - a > 1.9: continue
        seg = x[int(max(0, a - 0.04) * SR):int(min(len(x) / SR, b + 0.22) * SR)]
        plat = float(np.median(librosa.feature.spectral_flatness(y=seg, n_fft=2048, hop_length=512)))
        f0, vo, _ = librosa.pyin(seg, fmin=60, fmax=600, sr=SR, frame_length=4096); f0m = float(np.nanmedian(f0[vo])) if vo.any() else 0.0; voix = float(vo.mean())
        cris.append({'prise': prise, 'de': round(a, 2), 'a': round(b, 2), 'plat': round(plat, 3), 'f0': round(f0m, 1), 'voix': round(voix, 2), 'fort': round(float(d[int(a * 100):int(b * 100)].max()), 1), 'seg': seg})
print(len(cris), 'cris trouvés')
for c in cris: print({k: v for k, v in c.items() if k != 'seg'})
bons = [c for c in cris if c['plat'] < 0.12 and c['voix'] >= 0.25 and c['f0'] > 0]
bons.sort(key=lambda c: -c['fort']); bons = bons[:12]; bons.sort(key=lambda c: (c['prise'], c['de']))
liste = []
for n, c in enumerate(bons, 1):
    y = demon(c['seg'], c['f0']); y = y[:int((len(c['seg']) / SR + 0.8) * SR)]; y = fondu(y, 0.01, 0.45)   # (la queue de l'écho : 0,8 s au plus, en fondu)
    p = np.abs(y).max() + 1e-9; y = y / p * db(-1.5); nom = f'v-aie-{n}'; ecrire(nom, y)
    liste.append({'nom': nom, **{k: v for k, v in c.items() if k != 'seg'}, 'duree': round(len(y) / SR, 2)})
json.dump(liste, open(os.path.join(ICI, 'cris.json'), 'w'), indent=1, ensure_ascii=False)
print(len(liste), 'gardés :', [(l['nom'], l['prise'], l['de'], l['duree']) for l in liste])
