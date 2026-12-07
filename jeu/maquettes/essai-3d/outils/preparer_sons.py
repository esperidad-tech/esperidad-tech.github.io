# preparer_sons.py <dossier des sons bruts> <dossier de sortie> [choix.json] : les vrais sons du combat (Higgsfield, Mirelo), prêts pour le jeu.
# Romain, 7 décembre, 11 h 02 : « c'est pas des sons assez réalistes […] je veux des sons un peu épiques […] des sons pour tout […] Le son, c'est
# très très important. » Puis, à 13 h 56 : « les sons, ils se coupent de façon comme ça, d'un coup net […] il faut que les sons, ils s'arrêtent
# doucement […] Ça s'arrête jamais net. C'est toujours en fondu. »
# (La cause, mesurée : les premiers sons étaient demandés trop courts — Mirelo rend pile la durée demandée, et la plupart étaient encore à
#  pleine force à leur dernière image ; on les fondait en 80 ms. Ils sont refaits plus longs, avec une fin qui s'éteint, et la fin est fondue
#  ici sur au moins une demi-seconde.)
# Pour chaque son : la version choisie (choix.json, fait par choisir_sons.py ; sinon la première), en mono ;
#  - les chocs commencent au choc (pour tomber pile au moment du jeu), les autres au premier bruit ;
#  - les montées (MONTEES : le bruit qui grandit jusqu'à un moment du jeu) : on note le dernier moment où elles sont au plus fort (« pic ») : le jeu les fait
#    partir pour que ce pic tombe pile sur le moment (le poing qui touche, le cristal qui tombe, l'explosion) ;
#  - la fin : le silence d'après enlevé (sous -60 dB), puis un fondu en cosinus sur le dernier tiers (au moins 0,5 s) ;
#  - tous à la même force (la force moyenne de leur moment le plus fort), sans dépasser ; en MP3 (96 kbit/s) ;
#  - les nappes (BOUCLES : la lave qui brûle, le sol qui gèle, la pierre brûlante, la place la nuit, l'armure qui ronronne, le laser) :
#    rebouclées sans à-coup (la fin fondue dans le début), en WAV (un MP3 ajoute un petit blanc au début : la boucle claquerait).
# Écrit aussi <sortie>/sons.json : pour chaque son, sa durée et son pic (le jeu s'en sert pour caler les montées).
# Les voix de Grosbec (voix-*.mp3, faites par outils/voix_grosbec.py) sont déjà prêtes : on ne les touche pas ici.
import sys, os, glob, json, subprocess, numpy as np, wave
SR = 44100
CHOCS = {'impactGlace', 'impactFeu', 'impactBulle', 'impactCristal', 'alchImpactGlace', 'alchImpactFeu', 'cristalChute', 'cristalBrise', 'coupImpact',
         'coupBoum', 'pasRobot', 'doigtsBoum', 'orbeMauvaise', 'reparateurCasse', 'eclateGlace', 'eclateFeu', 'coqueCasse', 'coqueExplose', 'anneaux',
         'impulsion', 'atterrir', 'blesse', 'contre', 'rayonCoupe', 'coqueBat', 'tiers3', 'fin', 'combat', 'rocheImpact'}   # (tiers2 : son armure qui gémit avant de céder — on le garde depuis le début)
MONTEES = {'coupAnnonce', 'coupFissures', 'cristauxAppel', 'chuteSiffle', 'coqueAnnonce'}   # (doigts : sa montée est faite dans le jeu)
BOUCLES = {'feuBoucle': 22050, 'givreBoucle': 22050, 'pierreBoucle': 22050, 'rayonBoucle': 22050}   # (7 déc., 15 h 29 : plus de fond de place ni de ronron d'armure — « pas de son d'ambiance »)
import re
base = lambda nom: re.sub(r'[0-9]+$', '', nom)   # (cristalBrise3, rocheImpact2… : les autres versions d'un son, que le jeu tire au hasard, suivent les règles du son)
def lire(f):
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def enveloppe(x, w=0.01): n = max(1, int(SR * w)); return np.convolve(np.abs(x), np.ones(n) / n, 'same')
GRAVES = {'coupImpact', 'coqueExplose', 'coqueBat', 'fin', 'combat', 'tiers3', 'bulle', 'coque', 'coqueAnnonce', 'rocheImpact', 'impulsion', 'doigtsBoum', 'mort', 'coupBoum'}
def nettoyer_grave(x):   # (8 déc. : les sons refaits passent dans un filtre qui ôte le bourdon très grave — sous 110 Hz — que Mirelo laisse souvent sous un son clair)
    from scipy.signal import butter, sosfiltfilt
    return sosfiltfilt(butter(2, 110, 'highpass', fs=SR, output='sos'), x)
def preparer(nom, x):
    if CHOIX.get(nom) == 8 and base(nom) not in GRAVES: x = nettoyer_grave(x)
    e = enveloppe(x); mx = e.max()
    if base(nom) in CHOCS: i0 = max(0, int(np.argmax(e > 0.5 * mx)) - int(0.03 * SR))      # (le choc : 30 ms avant qu'il soit à moitié de sa force)
    else: i0 = max(0, int(np.argmax(np.abs(x) > 0.02 * np.abs(x).max())) - int(0.005 * SR))
    x = x[i0:].copy(); e = enveloppe(x, 0.05)
    fin = len(x) - int(np.argmax(e[::-1] > 0.001 * e.max())); x = x[:max(fin + int(0.05 * SR), int(0.2 * SR))]   # (-60 dB : le silence d'après)
    n1 = int(0.004 * SR); x[:n1] *= np.linspace(0, 1, n1)
    n2 = min(len(x) - n1, max(int(0.5 * SR), len(x) // 3))
    if base(nom) in MONTEES: n2 = min(n2, int(0.25 * SR))   # (une montée finit sur son moment : le jeu la fond lui-même dans ce qui suit)
    x[-n2:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n2))
    w = int(0.4 * SR); r = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'valid').max()) if len(x) > w else np.sqrt((x ** 2).mean())
    k = min(0.16 / max(r, 1e-6), 0.95 / max(np.abs(x).max(), 1e-6))   # (même force : -16 dB sur leur moment le plus fort ; jamais au-delà de 0,95)
    e8 = enveloppe(x, 0.08); pic = float(np.where(e8 >= e8.max() * 0.708)[0][-1] / SR)   # (le pic d'une montée : le DERNIER moment où elle est presque au plus fort, à 3 dB près — Mirelo fait souvent monter puis tenir)
    return x * k, i0 / SR, pic
def boucle(x, sr):   # une nappe : le milieu du son, la fin fondue dans le début (1 s, à puissance égale), puis rééchantillonnée
    a, b = int(0.5 * SR), len(x) - int(0.3 * SR); x = x[a:b].copy(); c = int(1.0 * SR); t = np.linspace(0, np.pi / 2, c)
    tete = x[:c].copy(); x = x[c:]; x[-c:] = x[-c:] * np.cos(t) + tete * np.sin(t)
    r = np.sqrt((x ** 2).mean()); x = x * min(0.12 / max(r, 1e-6), 0.9 / np.abs(x).max())
    return x[::SR // sr] if SR % sr == 0 else np.interp(np.arange(0, len(x), SR / sr), np.arange(len(x)), x)
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
CHOIX = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
# (7 déc., 23 h 08 : les sons que Romain a marqués « à refaire » sont ENLEVÉS du jeu — il les refait lui-même : <bruts>/enleves.json ;
#  sons.json les garde avec « enleve » : le jeu se tait à leur place, sans rejouer les anciens sons fabriqués)
ENLEVES = set(json.load(open(os.path.join(src, 'enleves.json')))['enleves']) if os.path.exists(os.path.join(src, 'enleves.json')) else set()
noms = sorted({os.path.basename(f).rsplit('-', 1)[0] for f in glob.glob(os.path.join(src, '*.mp3'))}); total = 0; infos = {}
for nom in noms:
    if nom in ENLEVES: infos[nom] = {'enleve': True}; continue
    f = os.path.join(src, f"{nom}-{CHOIX.get(nom, 1)}.mp3"); x = lire(f)
    if nom in BOUCLES:
        sr = BOUCLES[nom]; y = boucle(x, sr); g = os.path.join(out, nom + '.wav'); s = (np.clip(y, -1, 1) * 32767).astype(np.int16)
        with wave.open(g, 'wb') as W: W.setnchannels(1); W.setsampwidth(2); W.setframerate(sr); W.writeframes(s.tobytes())
        infos[nom] = {'d': round(len(y) / sr, 3), 'boucle': True}; d = len(y) / sr; coupe = 0
    else:
        y, coupe, pic = preparer(nom, x); g = os.path.join(out, nom + '.mp3')
        subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', g], input=np.clip(y, -1, 1).astype(np.float32).tobytes(), check=True)
        d = len(y) / SR; infos[nom] = {'d': round(d, 3), 'pic': round(pic, 3)}
    total += os.path.getsize(g); print(f"{nom:18s} {d:5.2f} s  {os.path.getsize(g) // 1024:4d} ko" + (f"  (début coupé de {coupe:.2f} s)" if coupe > 0.05 else '') + (f"  pic à {infos[nom]['pic']:.2f} s" if base(nom) in MONTEES else ''))
for n in ENLEVES:   # (les sons et les répliques enlevés : le jeu se tait à leur place)
    if n not in infos: infos[n] = {'enleve': True}
for v in sorted(glob.glob(os.path.join(out, 'voix-*.mp3'))):   # (les voix : leur durée, pour qu'elles ne se marchent pas dessus)
    n = os.path.basename(v)[:-4]; d = float(subprocess.run(['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
    infos[n] = {'d': round(d, 3), 'voix': True}; total += os.path.getsize(v)
json.dump(infos, open(os.path.join(out, 'sons.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(infos), 'sons,', total // 1024, 'ko en tout')
