# une démo à écouter d'un coup (sons/demo.mp3) : les moments du combat, mixés comme dans le jeu (la voix de Raban baisse le reste)
import numpy as np, subprocess, os
import fabriquer as F
SR = F.SR; SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
def s(n): return F.lire(os.path.join(SITE, 'son-' + n + '.mp3'))
SC = []   # (temps, son, gain, voix?)
t = 0.5
def scene(liste, duree):
    global t
    for dt, n, g in liste: SC.append((t + dt, n, g))
    t += duree
scene([(0, 'v-zone-1', 1.0), (0, 'zone-lanterne', 0.9)], 12)
scene([(0, 'v-boule-1', 1.0), (0, 'boule', 0.9), (5.0, 'explosion', 1.0)], 8.5)
scene([(0, 'sort', 0.85), (3.4, 'touche-1', 0.9), (3.6, 'v-touche-4', 1.0)], 8)
scene([(0, 'eclair-1', 0.5), (0.1, 'aie', 0.7), (2.0, 'eclair-3', 0.5), (4.0, 'eclair-2', 0.25)], 5.5)
scene([(0, 'v-zone-3', 1.0), (0, 'zone-statue', 0.9)], 12)
scene([(0, 'bouclier', 0.8), (0.6, 'v-boule-3', 1.0), (0.6, 'boule', 0.9), (5.6, 'bouclier-impact', 1.0)], 9.5)
scene([(0, 'sort', 0.85), (3.4, 'rebond-1', 0.8), (3.6, 'v-rebond', 1.0)], 7.5)
scene([(0, 'v-zone-4', 1.0), (0, 'zone-fontaine', 0.9), (6.5, 'zone-touche', 0.9), (6.6, 'mort', 0.9), (7.5, 'v-rire', 1.0)], 13.5)
scene([(0, 'releve', 0.8), (2.5, 'soin', 0.9)], 7)
scene([(0, 'v-defaite', 1.0), (1.9, 'victoire', 0.9)], 7)
out = np.zeros((int((t + 1) * SR), 2), np.float32)
amb = s('ambiance'); n = len(out); r = np.tile(amb, (n // len(amb) + 1, 1))[:n] * 0.3
voix = np.zeros(n, np.float32)
for tt, nom, g in SC:
    x = s(nom) * g; i = int(tt * SR); j = min(n, i + len(x))
    if nom.startswith('v-'): voix[i:i + int(max(1, len(x) / SR - 2.2) * SR)] = 1
    out[i:j] += x[:j - i] if not nom.startswith('v-') else 0
duck = np.convolve(voix, np.ones(int(0.3 * SR)) / int(0.3 * SR), 'same'); g = 1 - 0.5 * duck
out = (out + r) * g[:, None]
for tt, nom, gg in SC:
    if nom.startswith('v-'): x = s(nom) * gg; i = int(tt * SR); j = min(n, i + len(x)); out[i:j] += x[:j - i]
out = (F.finir(out, -1.0) + np.random.default_rng(1).standard_normal(out.shape) * 1e-5).astype(np.float32)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Demo sons combat Raban.mp3')], input=out.tobytes(), check=True)
print(round(t, 1), 's')
