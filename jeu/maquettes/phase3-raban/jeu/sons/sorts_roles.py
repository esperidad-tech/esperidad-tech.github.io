#!/usr/bin/env python3
# sorts_roles.py — le son du sort et du soin de CHAQUE héros dans le combat contre Raban (9 déc., 19 h 53).
# Romain : « dans le combat de Raban […] est-ce que tu peux mettre le soin de chacun ? Et le pisteur, tu lui fais le son de ses bandages. Ensuite,
# pour le tir du pisteur, tu fais un bruit d'arc avec une corde qui se tend et quand il fait son attaque. […] pour le barde, tu mets toujours […]
# le petit son de son petit banjo. Tu le mets par rapport à la bonne durée […] pour l'alchimiste, tu mets un glouglou, un peu comme le truc de
# feu, sauf qu'il lance pas du feu. […] tu mets le glouglou puis […] un whoosh. Et pour le sage, tu crées un son de sort. »
#   python3 sons/sorts_roles.py   → site/son-sort-<héros>.mp3 (3 s de préparation — REG.sort.lance —, puis le départ) et
#                                    site/son-soin-<héros>.mp3 (2 s — REG.soin.lance —, puis le soin)
# Rien de fabriqué : de vrais sons de banque (CC0), posés au bon moment ; ceux du Sage et de l'Alchimiste sont ceux de la phase 2 (validés) ;
# le luth du Barde est celui du jeu, ENREGISTRÉ dans la vraie page de la phase 2 pour un lancement de 3 s et de 2 s (sons/roles/*.f32, 44,1 kHz :
# sons/enregistrer_barde.py, à lancer avec essai-3d/site servi sur le port 8767 — son('charge', {d, q}) puis son('part', {q}), q = feu ou soin).
# Les bruts : essai-3d/origine/sons-banque/brut/ (leurs pages : essai-3d/origine/sons-banque/SOURCES.md, § 6).
import os, subprocess, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); JEU = os.path.dirname(ICI); E3 = os.path.join(JEU, '..', '..', 'essai-3d'); BRUT = os.path.join(E3, 'origine', 'sons-banque', 'brut'); P2 = os.path.join(E3, 'site', 'sons'); SR = 44100
def lire(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)
def brut(n, deb=0.0, dur=None, g=1.0):
    x = lire(os.path.join(BRUT, n + '.flac'))[int(deb * SR):]; x = x[:int(dur * SR)] if dur else x; x = x / (np.abs(x).max() + 1e-9) * g; f = min(len(x), int(0.05 * SR)); x = x.copy(); x[-f:] *= np.linspace(1, 0, f); x[:220] *= np.linspace(0, 1, 220); return x
def p2(n, deb=0.0, dur=None, g=1.0):   # (un son de la phase 2, tel qu'il est dans le jeu)
    x = lire(os.path.join(P2, n + '.mp3'))[int(deb * SR):]; x = x[:int(dur * SR)] if dur else x; x = x * g; x = x.copy(); f = min(len(x), int(0.05 * SR)); x[-f:] *= np.linspace(1, 0, f); x[:220] *= np.linspace(0, 1, 220); return x
def monte(x): return x * (0.05 + 0.95 * np.linspace(0, 1, len(x)) ** 1.5)   # (il part de presque rien et monte)
def poser(duree, *morceaux):
    y = np.zeros(int(duree * SR))
    for t, x in morceaux: i = int(t * SR); x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
    return y
def ecrire(nom, y, force):
    y = y * force / max(np.sqrt((y ** 2).mean()), 1e-9); m = np.abs(y); T = 0.6; y = np.where(m > T, np.sign(y) * (T + (0.95 - T) * np.tanh((m - T) / (0.95 - T))), y)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '112k', os.path.join(JEU, 'site', 'son-' + nom + '.mp3')], input=(np.clip(y, -1, 1) * 32767).astype('<i2').tobytes(), check=True)
    print('son-%s.mp3 : %.2f s, force %.3f, pointe %.2f' % (nom, len(y) / SR, np.sqrt((y ** 2).mean()), np.abs(y).max()))
def luth(nom):
    x = np.fromfile(os.path.join(ICI, 'roles', nom + '.f32'), dtype=np.float32).astype(np.float64); d = max(0, int(np.argmax(np.abs(x) > 0.02 * np.abs(x).max())) - int(0.02 * SR)); return x[d:]
S, H = 3.0, 2.0   # (REG.sort.lance, REG.soin.lance)
# LE PISTEUR — le tir : la corde de l'arc qui se tend (un vrai arc qu'on bande, 2,6 s, qui finit quand la flèche part), puis la corde qui claque et
#   la flèche qui siffle ; le soin : des bandages (du tissu qu'on déroule et qu'on serre, quatre gestes)
ecrire('sort-pisteur', poser(S + 0.9, (0.1, brut('jeanliu-quiver-leather-squeeze-02', g=0.35)), (S - 2.45, brut('paveroux-bow-drawn', g=0.8)), (S, brut('saturdaysoundguy-longbow-release', g=1.0)), (S + 0.02, brut('jeanliu-arrow-feathers-01', g=0.35))), 0.09)
ecrire('soin-pisteur', poser(H + 0.5, (0.05, brut('kenney-cloth1', g=0.8)), (0.6, brut('kenney-cloth3', g=0.9)), (1.1, brut('kenney-cloth2', g=0.8)), (1.5, brut('kenney-cloth4', g=0.9)), (H - 0.05, brut('kenney-cloth1', g=1.0))), 0.07)
# LE BARDE — son luth, à la bonne durée : les accords pendant le lancement, le grand accord quand le sort part (enregistré dans le jeu)
ecrire('sort-barde', luth('sort-barde')[:int((S + 2.6) * SR)], 0.07)
ecrire('soin-barde', luth('soin-barde')[:int((H + 2.6) * SR)], 0.07)
# L'ALCHIMISTE — un glouglou (les bulles de ses fioles de la phase 2, et une vraie fiole qu'on remplit), puis un whoosh quand il lance ;
#   le soin : il débouche, il boit (glouglou), le souffle doux du soin de la phase 2
glou = np.concatenate([p2('alchFiole'), p2('alchFiole', 0.2)])[:int(S * SR)]
ecrire('sort-alchimiste', poser(S + 0.6, (0.0, monte(glou) * 1.0), (0.5, brut('jeanliu-water-vial-fill-01', g=0.5)), (S - 0.12, brut('jeanliu-tin-whistle-whoosh-02', g=1.0)), (S, p2('alchLance', g=2.0))), 0.08)
ecrire('soin-alchimiste', poser(H + 1.2, (0.0, brut('jeanliu-vial-glass-uncork-01', g=0.7)), (0.25, brut('jeanliu-water-vial-fill-01', dur=1.7, g=0.7)), (0.0, p2('alchFioleSoin', dur=H, g=1.2)), (H, p2('soinRune', g=1.0))), 0.07)
# LE SAGE — un son de sort : sa rune de feu de la phase 2 (la préparation qui monte, calée pour finir au départ ; puis le feu qui part) ;
#   le soin : son soin de la phase 2 (le souffle de magie qui monte, puis le pétillement)
ecrire('sort-sage', poser(S + 1.0, (S - 2.739, p2('sageFeuCharge')), (S, p2('sageFeuAllume', g=1.3))), 0.08)
ecrire('soin-sage', poser(H + 1.4, (0.0, p2('soinRuneCharge', 0.118)), (H, p2('soinRune', g=1.2))), 0.07)
