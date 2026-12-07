# (R, 7 déc. 23 h 42 : « des voix générées avec Seedance 2.5, en plus basse qualité vidéo… Raban avec une grande voix un peu mystérieuse,
# méchante, un peu démoniaque, assez énervé… qu'on comprenne quand il fait sa grosse attaque ou sa méga attaque… des réactions quand il
# se prend des coups… par rapport à l'histoire »)
# Les répliques : Seedance 2.5 (480p, seulement le son ; sons/voix/*.mp4), vérifiées mot à mot par une reconnaissance de la parole
# (faster-whisper, sons/transcrire.py), découpées, puis rendues « démoniaques » ici : plus grave, une deuxième voix une octave dessous,
# un peu de grain, l'écho de la grande salle de pierre. Sortie : site/son-v-*.mp3.
import os, json, numpy as np, librosa
from scipy import signal
import fabriquer as F
SR = F.SR; ICI = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(ICI, 'voix')
_c = {}
def prise(nom):
    if nom not in _c: _c[nom] = F.lire(os.path.join(V, nom + '.wav') if os.path.exists(os.path.join(V, nom + '.wav')) else os.path.join(V, 'refaites', nom + '.wav')).mean(1)
    return _c[nom]
HAUT = json.load(open(os.path.join(V, 'hauteurs.json')))   # la hauteur moyenne de chaque prise (Hz)
CIBLE = 80.0   # toutes les répliques ramenées à la même voix, grave
def demon(x, prise_nom, octave=-15, grain=1.6, salle=0.22):
    x = x - np.mean(x)
    # 1. plus grave : un peu en ralentissant (plus lourd, au plus 12 %), le reste sans changer le rythme
    r = CIBLE / HAUT[prise_nom]; lent = min(1.0, max(r, 0.85))   # (seulement en ralentissant un peu : décaler la hauteur seule abîmait les mots)
    y = F.ton(np.stack([x, x], 1), lent)[:, 0]
    reste = 12 * np.log2(r / lent)
    # (le reste, on le laisse : la deuxième voix une octave dessous suffit à la rendre énorme)
    # 2. une deuxième voix une octave dessous, sourde, sous la première
    sub = librosa.effects.pitch_shift(y.astype(np.float32), sr=SR, n_steps=-12)
    sub = signal.sosfilt(signal.butter(4, 700, 'lowpass', fs=SR, output='sos'), sub)
    y = y + sub * F.db(octave)
    # 3. un peu de grain (saturation douce), on garde la clarté des mots (2–4 kHz)
    y = signal.sosfilt(signal.butter(2, 75, 'highpass', fs=SR, output='sos'), y)
    y = np.tanh(y / (np.abs(y).max() + 1e-9) * grain) / np.tanh(grain)
    pres = signal.sosfilt(signal.butter(2, [2000, 4500], 'bandpass', fs=SR, output='sos'), y); y = y + 0.35 * pres
    s = np.stack([y, np.roll(y, int(0.004 * SR))], 1).astype(np.float32)
    # 4. la grande salle
    s = F.echo(s, salle, 2.4, 4500)
    return s
def couper(nom, a, b, avant=0.12, apres=0.3):
    x = prise(nom); i = max(0, int((a - avant) * SR)); j = min(len(x), int((b + apres) * SR))
    y = x[i:j].copy()
    # on retire le silence du début (au-dessus de −40 dB sous la crête)
    n = len(y); fi, fo = int(0.015 * SR), int(min(0.18, 0.3 * n / SR) * SR)
    y[:fi] *= np.linspace(0, 1, fi); y[n - fo:] *= np.linspace(1, 0, fo) ** 1.5
    return y
REPLIQUES = {
    # la grosse zone (au début de sa préparation) — rien ne dit où aller
    'v-zone-1': ('A', 0.00, 3.36, 0.9, '« Assez joué ! »'),
    'v-zone-2': ('A', 4.12, 6.28, 0.9, '« Que tout brûle ! »'),
    'v-zone-3': ('A', 7.85, 9.98, 0.9, '« Personne ne m\'échappe ! »'),
    'v-zone-4': ('A', 11.92, 15.18, 0.9, '« Le pouvoir d\'Elyra est à moi ! »'),
    # la boule d'énergie (quand il commence à la former)
    'v-boule-1': ('A', 17.26, 20.94, 0.9, '« Toi ! Tu vas disparaître ! »'),
    'v-boule-2': ('A', 22.44, 24.38, 0.9, '« Prends ça, misérable ! »'),
    'v-boule-3': ('colere', 0.0, 4.5, 0.9, '« Ma colère va t\'écraser ! » (refaite : la première était coupée)'),
    # quand il prend un coup (pas à chaque fois)
    'v-touche-1': ('B', 0.00, 2.85, 0.8, '« Argh ! Misérables ! »'),
    'v-touche-2': ('B', 3.94, 5.75, 0.8, '« Vous osez me frapper ?! »'),
    'v-touche-3': ('B', 16.14, 18.25, 0.8, '« Il ne peut en rester qu\'un ! »'),
    # quand on frappe la mauvaise partie, quand un héros tombe, quand il nargue, quand il est vaincu
    'v-rebond': ('B', 18.64, 20.75, 0.8, '« Ha ! Même pas mal ! »'),
    'v-rire': ('B', 21.16, 24.3, 0.8, '« Ha ha ha ! Un de moins ! »'),
    'v-corbeau': ('B2', 24.80, 26.40, 0.8, '« Méfiez-vous du corbeau… »'),
    'v-defaite': ('defaite', 0.0, 2.5, 0.8, '« Non… NON ! » (refaite ; « pas maintenant » ne se comprenait pas : coupé)'),
    'v-touche-4': ('mille-2', 1.2, 4.9, 0.8, '« Enfermé pendant mille ans… et vous croyez m\'arrêter ?! » (l\'histoire : la prison de cristal)'),
}
if __name__ == '__main__':
    import sys
    sup = json.load(open(os.path.join(V, 'refaites.json'))) if os.path.exists(os.path.join(V, 'refaites.json')) else {}
    REPLIQUES.update({k: tuple(v) for k, v in sup.items()})
    for nom, (p, a, b, g, txt) in REPLIQUES.items():
        doux = nom in ('v-defaite', 'v-rire')   # (ces deux-là restent compréhensibles avec moins de grain et une octave plus discrète)
        x = demon(couper(p, a, b), p, octave=-24 if doux else -15, grain=1.15 if doux else 1.6)
        x = F.finir(F.fondu(x, 0.005, 0.4), -1.5); F.ecrire(nom, x)
        print(f'{nom:12s} {len(x) / SR:4.2f} s  {txt}')
