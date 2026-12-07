# choisir_sons.py <dossier des sons bruts> <choix.json> : quand un son a été fait en deux versions, garder la meilleure — sans l'écouter,
# en mesurant ce qu'on attend de lui :
#  - une montée (le poing qui s'arme, les fissures, l'appel des cristaux, le sifflement, le craquement…) doit GRANDIR : plus forte à la fin
#    qu'au début, et au plus fort tard ;
#  - une nappe (la lave, le givre, la pierre, la place la nuit, l'armure) doit être ÉGALE : pas de trou, pas de coup plus fort qu'un autre ;
#  - un son qui finit (un choc, une explosion…) doit S'ÉTEINDRE : sa dernière demi-seconde la plus basse possible, et il ne doit pas être
#    presque vide.
import sys, os, glob, json, subprocess, numpy as np
SR = 22050
MONTEES = {'coupAnnonce', 'coupFissures', 'cristauxAppel', 'cristalSiffle', 'doigts', 'coqueAnnonce'}
FORCES = {'coupFissures': 2, 'cristalCraque': 1}   # (choisies à l'œil sur leur courbe, 7 déc. : les fissures v1 sont muettes 2,2 s puis d'un coup fortes ; le craquement v1 craque net puis s'apaise — v2 est un bruit égal)
BOUCLES = {'feuBoucle', 'givreBoucle', 'pierreBoucle', 'ambiance', 'armureRonron'}
def lire(f):
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def rms(x, w): w = int(w * SR); return np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'valid') + 1e-12)
def note(nom, x):
    if nom in BOUCLES:
        r = 20 * np.log10(rms(x[int(0.5 * SR):-int(0.3 * SR)], 0.5)); return -float(np.std(r)), 'écart %.1f dB' % np.std(r)
    if nom in MONTEES:
        n = len(x) // 3; a = np.sqrt((x[:n] ** 2).mean()); b = np.sqrt((x[-n:] ** 2).mean()); r = rms(x, 0.15); p = np.argmax(r) / len(r)
        return float(20 * np.log10(b / (a + 1e-9)) + 10 * p), 'monte de %.1f dB, au plus fort à %d %%' % (20 * np.log10(b / (a + 1e-9)), p * 100)
    r = rms(x, 0.1); fin = 20 * np.log10(np.sqrt((x[-int(0.5 * SR):] ** 2).mean()) / r.max()); plein = (r > 0.1 * r.max()).mean()
    return float(-fin + (0 if plein > 0.15 else -20)), 'fin à %.1f dB, plein %d %%' % (fin, plein * 100)
src, sortie = sys.argv[1], sys.argv[2]; choix = {}
noms = sorted({os.path.basename(f).rsplit('-', 1)[0] for f in glob.glob(os.path.join(src, '*.mp3'))})
for nom in noms:
    vs = sorted(glob.glob(os.path.join(src, nom + '-*.mp3')))
    if len(vs) < 2: continue
    notes = [(note(nom, lire(v)), int(v.rsplit('-', 1)[1][:-4])) for v in vs]
    best = max(notes, key=lambda z: z[0][0]); choix[nom] = FORCES.get(nom, best[1])
    print('%-16s %s  →  version %d' % (nom, '   '.join('v%d : %s' % (k, n[1]) for n, k in notes), choix[nom]))
json.dump(choix, open(sortie, 'w'), indent=1)
