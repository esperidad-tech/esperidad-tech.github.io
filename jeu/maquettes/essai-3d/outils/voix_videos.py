# voix_videos.py <dossier des vidéos> <repliques.json> <dossier de sortie> [mots.json] : les cris de Grosbec tirés des vidéos Seedance (7 déc., après-midi).
# Romain, 15 h 29 : « les voix, là, c'est catastrophe. Moi, je veux vraiment une voix de papy, une voix de papy qui crie […] Si vraiment tu n'y
# arrives pas, génère une vidéo […] Genre avec Seedance […] il faut qu'il y ait du jeu d'acteur ». Chaque vidéo (12 s, Seedance 2.0, genre
# « comédie », l'image de Grosbec et la voix de la première vidéo en référence) dit trois répliques ; on en garde le son seul, coupé aux deux
# plus grands silences : trois fichiers voix-<nom>.mp3. Un fondu au début et à la fin, la même force pour toutes ; pas d'autre effet
# (la voix de la vidéo crie déjà, dans sa pièce).
import sys, os, json, subprocess, numpy as np
SR = 44100
import unicodedata, difflib
def norm(m): return ''.join(c for c in unicodedata.normalize('NFD', m.lower()) if c.isalnum() and not unicodedata.combining(c))
MOTS = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
def par_mots(L, mots, morceaux):
    # 1) chaque mot reconnu reçoit sa réplique : d'abord les mots identiques au texte attendu (dans l'ordre), puis les mots mal
    #    reconnus, s'ils ressemblent à un mot attendu pas encore pris (« brûler » pour « brûlez ») ; le reste (une phrase improvisée
    #    par la vidéo) est jeté s'il est à plus de 0,35 s de la réplique voisine.
    attendus = []; lab = []
    for n, (_, texte, _) in enumerate(L):
        for m in texte.replace("'", ' ').replace('’', ' ').split():
            if norm(m): attendus.append(norm(m)); lab.append(n)
    dits = [norm(m[2].replace("'", '')) for m in mots]
    eti = [None] * len(mots); pris = [False] * len(attendus)
    for bl in difflib.SequenceMatcher(None, attendus, dits, autojunk=False).get_matching_blocks():
        for i in range(bl.size): eti[bl.b + i] = lab[bl.a + i]; pris[bl.a + i] = True
    for i, e in enumerate(eti):
        if e is not None or not dits[i]: continue
        av = next((eti[j] for j in range(i - 1, -1, -1) if isinstance(eti[j], int)), 0)
        ap = next((eti[j] for j in range(i + 1, len(eti)) if isinstance(eti[j], int)), len(L) - 1)
        best = (0.55, None)
        for k, w in enumerate(attendus):
            if not pris[k] and av <= lab[k] <= ap:
                r = difflib.SequenceMatcher(None, w, dits[i]).ratio()
                if r > best[0]: best = (r, k)
        if best[1] is not None: eti[i] = lab[best[1]]; pris[best[1]] = True
        elif av == ap: eti[i] = av
    i = 0
    while i < len(eti):
        if eti[i] is None:
            j = i
            while j < len(eti) and eti[j] is None: j += 1
            g = (mots[i][0] - mots[i - 1][1]) if i > 0 else 9; d = (mots[j][0] - mots[j - 1][1]) if j < len(eti) else 9
            for k in range(i, j): eti[k] = (eti[i - 1] if g <= d and g <= 0.35 else eti[j] if d <= 0.35 else 'jeter')
            i = j
        else: i += 1
    # 2) chaque réplique va du morceau de voix de son premier mot à celui de son dernier ; un morceau sans mot juste après (un rire,
    #    un soupir, à moins de 0,4 s) en fait partie.
    def morceau(t, sens):
        f = t / 0.02
        for k, (a, b) in enumerate(morceaux):
            if a - 3 <= f <= b + 3: return k
        if sens > 0: return next((k for k, (a, b) in enumerate(morceaux) if a > f), len(morceaux) - 1)
        return next((k for k in range(len(morceaux) - 1, -1, -1) if morceaux[k][1] < f), 0)
    occupe = {}
    for (t0, t1, _), e in zip(mots, eti): occupe.setdefault(morceau((t0 + t1) / 2, 1), set()).add(e)
    bornes = []; dernier = -1
    for n in range(len(L)):
        ws = [m for m, e in zip(mots, eti) if e == n]
        if not ws: print('  *** pas de mot reconnu pour la réplique', n + 1); bornes += [0, 1]; continue
        k0 = morceau(ws[0][0] + 0.05, 1); k1 = morceau(ws[-1][1] - 0.05, -1)
        if bornes and n > 0: k0 = max(k0, dernier + 1)     # jamais dans le morceau de la réplique d'avant (les mots datés se trompent parfois)
        k0 = min(k0, len(morceaux) - 1)
        if k1 < k0: k1 = k0
        while k1 + 1 < len(morceaux) and morceaux[k1 + 1][0] - morceaux[k1][1] <= 20 and not occupe.get(k1 + 1): k1 += 1
        bornes += [morceaux[k0][0], morceaux[k1][1]]; dernier = k1
    jetes = [(m[2], m[0]) for m, e in zip(mots, eti) if e == 'jeter']
    if jetes: print('  mots jetés :', ' '.join('%s[%.1f]' % j for j in jetes))
    return bornes
src, rep, out = sys.argv[1:4]; R = json.load(open(rep)); os.makedirs(out, exist_ok=True)
def lire(f):
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
for groupe, L in R.items():
    f = os.path.join(src, groupe + '.mp4')
    if not os.path.exists(f): f = os.path.join(src, 'video-' + groupe + '.mp3')   # (dans origine/voix-grosbec : le son seul des vidéos)
    if not os.path.exists(f): print('manque', groupe); continue
    x = lire(f); hop = int(0.02 * SR); e = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
    seuil = max(0.012, 0.08 * np.percentile(e, 95)); voix = e > seuil
    # Les morceaux de voix (séparés par au moins 0,12 s de silence). Si un fichier de mots datés existe (outils/transcrire.py, la
    # reconnaissance vocale « faster-whisper »), chaque morceau va à la réplique dont il porte les mots ; un morceau dont les mots ne
    # sont dans aucune réplique (la vidéo improvise parfois une phrase en plus) est jeté. Sinon, l'ancienne règle : on coupe aux
    # silences qui donnent à chaque morceau une durée à proportion de son texte.
    ix = np.where(voix)[0]; deb, fin = ix[0], ix[-1]; trous = []; k = deb
    while k < fin:
        if not voix[k]:
            j = k
            while j < fin and not voix[j]: j += 1
            if (j - k) * 0.02 >= 0.12: trous.append((k, j))
            k = j
        else: k += 1
    morceaux = []; d0 = deb
    for t0, t1 in trous: morceaux.append([d0, t0]); d0 = t1
    morceaux.append([d0, fin])
    mots = MOTS.get(groupe + '.wav')
    if mots:
        bornes = par_mots(L, mots, morceaux)
    else:
        import itertools
        lg = [len(t) + 8 for _, t, _ in L]; mieux = None
        for cs in itertools.combinations(trous, len(L) - 1):
            b = [deb] + [c for t in cs for c in t] + [fin]; durs = [b[2 * i + 1] - b[2 * i] for i in range(len(L))]
            if min(durs) <= 0: continue
            att = [l / sum(lg) * sum(durs) for l in lg]
            sc = sum(np.log(d / a) ** 2 for d, a in zip(durs, att)) - 0.04 * sum((t[1] - t[0]) for t in cs)
            if mieux is None or sc < mieux[0]: mieux = (sc, b)
        bornes = mieux[1] if mieux else [deb, fin]
    for n, (nom, texte, jeu) in enumerate(L):
        if 2 * n + 1 >= len(bornes): print('  ***', groupe, ': pas assez de morceaux pour', nom); continue
        a, b = bornes[2 * n], bornes[2 * n + 1]
        s = x[max(0, a * hop - int(0.05 * SR)):min(len(x), (b + 1) * hop + int(0.25 * SR))].copy()
        n1, n2 = int(0.01 * SR), int(0.2 * SR); s[:n1] *= np.linspace(0, 1, n1); s[-n2:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n2))
        w = int(0.3 * SR); r = np.sqrt(np.convolve(s ** 2, np.ones(w) / w, 'valid').max()) if len(s) > w else np.sqrt((s ** 2).mean()); s *= min(0.17 / r, 0.92 / np.abs(s).max())
        g = os.path.join(out, 'voix-' + nom + '.mp3')
        subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', g], input=np.clip(s, -1, 1).astype(np.float32).tobytes(), check=True)
        print('%-10s %-12s %.2f s  « %s »  (%s)' % (groupe, nom, len(s) / SR, texte, jeu))
