#!/usr/bin/env python3
# pas_pisteur.py — les bruits de pas du Pisteur (Romain, 9 déc., 12 h 57 : « tu mets aussi la phase 1 du pisteur, la phase 2 du pisteur. Tu mets
# aussi les bruits de pas pour lui, tu lui fabriques ses bruits de pas à lui »).
#   python3 outils/pas_pisteur.py        → sons/pas-1.mp3 … pas-4.mp3   (recopiés dans site/sons/ par construire.py, ici et dans phase2-pisteur)
# De VRAIS pas enregistrés, rien de fabriqué : le lot « RPG sounds » de Kenney (CC0 : https://opengameart.org/content/50-rpg-sound-effects),
# gardé dans essai-3d/origine/sons-banque/brut/kenney-footstepNN.flac. Les trois héros de devant ont les pas 05, 07, 08 et 02 (essai-3d/site/sons/
# pas*.mp3) ; le Pisteur a les siens : 04, 09, 06 et 00 — les plus feutrés du lot (les plus graves, à l'attaque la plus douce : un pisteur a le
# pied léger). Même préparation que ceux des héros : 0,2 s à partir du pas, un fondu à la fin, la même force (mesurée sur tout le son).
import os, subprocess, numpy as np
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRUT = os.path.join(ici, '..', 'essai-3d', 'origine', 'sons-banque', 'brut'); OUT = os.path.join(ici, 'sons'); os.makedirs(OUT, exist_ok=True)
SR = 44100; CHOIX = ['04', '09', '06', '00']; DUREE = 0.2; FORCE = 0.125   # (la force des pas des héros : 0,115 à 0,142)
for k, n in enumerate(CHOIX):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(BRUT, 'kenney-footstep%s.flac' % n), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    debut = max(0, int(np.argmax(np.abs(x) > 0.05 * np.abs(x).max())) - int(0.006 * SR))   # six millièmes avant le pas
    y = x[debut:debut + int(DUREE * SR)]; y = np.concatenate([y, np.zeros(int(DUREE * SR) - len(y))])
    a = int(0.004 * SR); y[:a] *= np.linspace(0, 1, a); f = int(0.05 * SR); y[-f:] *= np.linspace(1, 0, f) ** 2
    y *= FORCE / max(np.sqrt((y ** 2).mean()), 1e-9)
    m = np.abs(y); T = 0.6; y = np.where(m > T, np.sign(y) * (T + (0.95 - T) * np.tanh((m - T) / (0.95 - T))), y)   # (les pointes arrondies, comme outils/banque_sons.py)
    pcm = (np.clip(y, -1, 1) * 32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', os.path.join(OUT, 'pas-%d.mp3' % (k + 1))], input=pcm, check=True)
    print('pas-%d.mp3 : le pas %s de Kenney ; force %.3f, pointe %.2f' % (k + 1, n, np.sqrt((y ** 2).mean()), np.abs(y).max()))
