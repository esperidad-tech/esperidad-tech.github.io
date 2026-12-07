# onomatopees.py : les cris de Grosbec (8 déc., 23 h 29, Romain : « relancer des onomatopées de Grosbec pour caler des endroits où il n'y a
# plus du tout de voix […] des rires, beaucoup de rires différents, des énervements, et tout un tas d'autres onomatopées »).
# Sept vidéos Seedance 2.5 (origine/voix-grosbec/onomatopees/<groupe>.mp4 : sa voix et son image, comme ses répliques) ; chaque vidéo : six ou
# sept cris séparés par un silence. On coupe aux silences, on écoute chaque morceau avec la reconnaissance vocale (faster-whisper) pour jeter
# ceux qui ne sont qu'un numéro lu (« un », « deux »…) ou trop courts, et on garde les autres : voix-<groupe><k>.mp3 dans site/sons/.
# Un fondu au début et à la fin, la même force que ses répliques. Groupes : rire (rire1 + rire2), rireFort, enerve, aie, effort, moque.
import sys, os, json, subprocess, re, numpy as np
from faster_whisper import WhisperModel
SR = 44100; D = 'origine/voix-grosbec/onomatopees'; OUT = 'site/sons'
def lire(f, sr=SR): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
def morceaux(x):
    hop = int(0.01 * SR); w = int(0.03 * SR); e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same'))[::hop]
    seuil = max(0.012, np.percentile(e, 95) * 0.06); on = e > seuil; S = []; i = 0
    while i < len(on):
        if not on[i]: i += 1; continue
        j = i
        while j < len(on) and on[j:j + 30].any(): j += 1   # (un trou de moins de 0,3 s ne coupe pas)
        S.append((i * hop, j * hop)); i = j
    # (un rire qui s'enchaîne sans vrai silence : un morceau de plus de 3,5 s est recoupé là où il est le plus bas, au milieu, jusqu'à ce
    #  qu'aucun ne dépasse 3,5 s)
    R = []
    while S:
        a, b = S.pop(0)
        if (b - a) / SR <= 3.5: R.append((a, b)); continue
        n = (b - a) // hop; ea = e[a // hop:a // hop + n]; w2 = 15; m = np.convolve(ea, np.ones(w2) / w2, 'same'); lo, hi = int(n * 0.2), int(n * 0.8)
        c = a + (lo + int(np.argmin(m[lo:hi]))) * hop; S[0:0] = [(a, c), (c, b)]
    return R
NUMEROS = {'un', 'une', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', '1', '2', '3', '4', '5', '6', '7', 'premier', 'numero'}
m = WhisperModel('small', device='cpu', compute_type='int8')
# (8 déc. : vérifié sur les spectres — captures/cris-8dec/spectres-tous.png — un seul morceau n'est pas une voix : on le saute, les autres gardent leur numéro)
RETIRES = {'voix-rire6': 'un bourdonnement continu, pas une voix (spectre plat)'}
GROUPES = {'rire': ['rire1', 'rire2'], 'rireFort': ['rireFort'], 'enerve': ['enerve'], 'aie': ['aie'], 'effort': ['effort'], 'moque': ['moque']}
for f in [g for g in os.listdir(OUT) if re.match(r'voix-(rire|rireFort|enerve|aie|effort|moque)[0-9]+\.mp3$', g)]: os.remove(os.path.join(OUT, f))
rapport = {}
for groupe, videos in GROUPES.items():
    k = 0
    for v in videos:
        x = lire(f'{D}/video-{v}.mp3')
        for a, b in morceaux(x):
            d = (b - a) / SR
            if d < 0.25: continue
            s16 = x[a:b][::max(1, SR // 16000)].astype(np.float32)
            txt = ' '.join(seg.text.strip() for seg in m.transcribe(s16, language='fr', vad_filter=False)[0]).strip()
            mots = [w for w in re.split(r'[^\wàâéèêëîïôûùç]+', txt.lower()) if w]
            if mots and all(w in NUMEROS for w in mots): print(f'  {v} {a / SR:5.2f}-{b / SR:5.2f} s jeté (numéro) : « {txt} »'); continue
            s = x[max(0, a - int(0.04 * SR)):min(len(x), b + int(0.2 * SR))].copy()
            n1, n2 = int(0.012 * SR), int(0.18 * SR); s[:n1] *= np.linspace(0, 1, n1); s[-n2:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n2))
            w = int(0.3 * SR); r = np.sqrt(np.convolve(s ** 2, np.ones(w) / w, 'valid').max()) if len(s) > w else np.sqrt((s ** 2).mean()); s *= min(0.17 / r, 0.92 / np.abs(s).max())
            k += 1; nom = f'voix-{groupe}{k}'
            if nom in RETIRES: rapport[nom] = {'video': v, 'de': round(a / SR, 2), 'a': round(b / SR, 2), 'entendu': txt, 'retire': RETIRES[nom]}; print(f'{nom:16s} retiré : {RETIRES[nom]}'); continue
            subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', f'{OUT}/{nom}.mp3'], input=np.clip(s, -1, 1).astype(np.float32).tobytes(), check=True)
            rapport[nom] = {'video': v, 'de': round(a / SR, 2), 'a': round(b / SR, 2), 'entendu': txt}
            print(f'{nom:16s} {len(s) / SR:4.2f} s  ({v} {a / SR:5.2f} s)  « {txt} »', flush=True)
json.dump(rapport, open(f'{D}/morceaux.json', 'w'), ensure_ascii=False, indent=0)
