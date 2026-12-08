# voix_c1.py — les trois répliques du premier combat (Romain, 8 déc., 19 h 52, pour l'enquête 10 en vrai : « il manque des dialogues
# de Raban. Genre, qu'est-ce que vous voulez ? Vous êtes fragiles. Vous ne pouvez rien contre moi […] juste avant de s'énerver contre nous
# et de nous tuer, il faut qu'il dise je vais vous montrer ma réelle puissance »).
# Prises : Seed Audio 1.0 de Higgsfield (0,2 crédit chacune), la voix de Raban clonée par la conversation de la fin (jeu/maquettes/fin-raban :
# média 07806fb2, vitesse −20) → origine/sons/voix-c1/*.wav, vérifiées mot à mot (faster-whisper). Ici, rendues « démoniaques » comme
# les autres (la même recette que voix.py : plus grave, une deuxième voix une octave dessous, du grain, la grande salle) → site/son-v-*.mp3.
#   python3 sons/voix_c1.py
import os, sys, types, numpy as np, librosa
from scipy import signal
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
# (les outils de fabriquer.py — fondus, écho, écriture — sans lancer son montage, qui demande les prises brutes de la banque de sons)
_src = open(os.path.join(ICI, 'fabriquer.py'), encoding='utf8').read(); _src = _src[:_src.index('def vide(d)')]
_ns = {'__file__': os.path.join(ICI, 'fabriquer.py')}; exec(compile(_src, 'fabriquer.py', 'exec'), _ns); F = types.SimpleNamespace(**_ns)
SR = F.SR
BRUT = os.path.join(ICI, '..', '..', 'origine', 'sons', 'voix-c1')
CIBLE = 80.0
PRISES = {   # nom : (prise, début, fin, texte)
    'v-quoi': ('quoi-a', 0.0, 2.3, '« Qu\'est-ce que vous voulez ? »'),
    'v-fragiles': ('fragiles-b', 0.0, 5.25, '« Vous êtes fragiles. Vous ne pouvez rien contre moi. »'),
    'v-puissance': ('puissance-b', 0.0, 3.8, '« Je vais vous montrer ma réelle puissance. »'),
}
def hauteur(x):
    f0, v, _ = librosa.pyin(x.astype(np.float32), fmin=55, fmax=400, sr=SR)
    f0 = f0[~np.isnan(f0)]; return float(np.median(f0)) if len(f0) else 110.0
def demon(x, h, octave=-15, grain=1.6, salle=0.22):
    x = x - np.mean(x)
    r = CIBLE / h; lent = min(1.0, max(r, 0.85))
    y = F.ton(np.stack([x, x], 1), lent)[:, 0]
    sub = librosa.effects.pitch_shift(y.astype(np.float32), sr=SR, n_steps=-12)
    sub = signal.sosfilt(signal.butter(4, 700, 'lowpass', fs=SR, output='sos'), sub)
    y = y + sub * F.db(octave)
    y = signal.sosfilt(signal.butter(2, 75, 'highpass', fs=SR, output='sos'), y)
    y = np.tanh(y / (np.abs(y).max() + 1e-9) * grain) / np.tanh(grain)
    pres = signal.sosfilt(signal.butter(2, [2000, 4500], 'bandpass', fs=SR, output='sos'), y); y = y + 0.35 * pres
    s = np.stack([y, np.roll(y, int(0.004 * SR))], 1).astype(np.float32)
    return F.echo(s, salle, 2.4, 4500)
if __name__ == '__main__':
    for nom, (p, a, b, txt) in PRISES.items():
        x, _ = librosa.load(os.path.join(BRUT, p + '.wav'), sr=SR, mono=True)
        x = x[int(a * SR):int((b + 0.25) * SR)]
        n = len(x); fo = int(0.18 * SR); x[n - fo:] *= np.linspace(1, 0, fo) ** 1.5
        h = hauteur(x); y = demon(x, h)
        y = F.finir(F.fondu(y, 0.005, 0.4), -1.5); F.ecrire(nom, y)
        print(f'{nom:13s} {len(y) / SR:4.2f} s  (hauteur {h:.0f} Hz)  {txt}')
