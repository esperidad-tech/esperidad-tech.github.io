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


# ---------- (9 déc., 19 h 53) le tapis et les chaussons ----------
# Romain : « en fonction de là où il marche […] soit c'est de la pierre, soit c'est un tapis. Est-ce que tu peux faire en sorte que […] ces bruits
# de pieds, ils changent de bruit quand ils marchent sur le tapis ? […] quand il est en mode furtif, qu'il ait un bruit de chaussons. Tu sais, un
# bruit vraiment tout étouffé, un tout petit bruit. »   De vrais pas, toujours :
#   pas-t1…4.mp3 : quatre pas sur un tapis — « Footsteps on carpet » de theshuggie (Freesound, CC0, l'écoute de la page :
#                  https://freesound.org/people/theshuggie/sounds/371017/), ses quatre pas découpés un par un ;
#   pas-c1…4.mp3 : quatre pas en tissu — « Footsteps Leather, Cloth, Armor » de bart (OpenGameArt, CC0 ou OGA-BY 3.0 au choix : CC0 pris ;
#                  https://opengameart.org/content/footsteps-leather-cloth-armor), les quatre « cloth » : les chaussons du mode furtif.
# Même force que les pas sur la pierre : c'est src/pas.js qui règle le niveau de chacun.
def ecrire(nom, y):
    a = int(0.004 * SR); y = y.copy(); y[:a] *= np.linspace(0, 1, a); f = min(len(y), int(0.06 * SR)); y[-f:] *= np.linspace(1, 0, f) ** 2
    y *= FORCE / max(np.sqrt((y ** 2).mean()), 1e-9); m = np.abs(y); T = 0.6; y = np.where(m > T, np.sign(y) * (T + (0.95 - T) * np.tanh((m - T) / (0.95 - T))), y)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', os.path.join(OUT, nom)], input=(np.clip(y, -1, 1) * 32767).astype('<i2').tobytes(), check=True)
    print('%s : force %.3f, pointe %.2f, %.2f s' % (nom, np.sqrt((y ** 2).mean()), np.abs(y).max(), len(y) / SR))
def brut(nom): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(BRUT, nom + '.flac'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)
x = brut('theshuggie-footsteps-carpet')
for k, t in enumerate((1.16, 2.23, 3.37, 4.17)):   # (les quatre pas de l'enregistrement, repérés à leur plus fort moment)
    i = int((t - 0.07) * SR); ecrire('pas-t%d.mp3' % (k + 1), x[i:i + int(0.3 * SR)])
for k in range(1, 5):
    x = brut('bart-step-cloth-%d' % k); d = max(0, int(np.argmax(np.abs(x) > 0.05 * np.abs(x).max())) - int(0.006 * SR)); ecrire('pas-c%d.mp3' % k, x[d:d + int(0.22 * SR)])
