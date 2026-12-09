# adoucir_sons.py — (Romain, 9 déc., 1 h 40, à la voix) « j'aimerais que tu me refasses les sons de la phase 2. J'aimerais que tu me relèves
# un petit peu tout ce qui est strident, tout ce qui est pas logique. Par exemple, le saut. Quand on fait le saut, tu mets un bruit de machine
# […] Et après, tu le fais retomber sur ses pieds. Là, c'est bien. C'est des petits tic-tic de pieds. Ça, c'est propre. Est-ce que tu connais
# l'ASMR ? […] remplace-moi tout ce qui est strident par des sons un petit peu ASMR […] des sons agréables à écouter. Je veux que ce combat il
# soit agréable. Il y a des petits sons qui vont bien, les craquements des cristaux qui tombent, ça c'est pas mal. Le feu quand il arrive […]
# c'est correct. Mais le reste, il faut que les sons ils soient agréables. »
#
# L'ASMR, ce sont des sons doux, proches, avec du grain : tapotements, froissements, frottements, chuchotements ; rien de perçant. Donc ici :
#   - « grave »   : les sons faits presque que d'aigus (étincelles, carillons, sifflements, grésillements) descendent de quelques demi-tons (le
#                   même son, plus chaud, plus rond), puis un filtre doux enlève le haut perçant ;
#   - « velours » : les sons trop brillants (cliquetis métalliques, électricité, verre, glace) gardent leur hauteur, mais perdent leurs
#                   aigus perçants (au-dessus de 3,5 à 5 kHz) et un peu de la « présence » (2–5 kHz, là où l'oreille a mal) ;
#   - pour tous les deux : l'attaque est adoucie (les claquements secs perdent jusqu'à 6 dB dans leurs 10 premières millisecondes), et
#     le son arrive un peu moins fort (à force perçue égale, moins 2 ou 3 dB : la courbe A, comme l'oreille) ;
#   - « refait » : les sons pas logiques sont refaits ici, sans banque : le SAUT (un froissement d'habit et un petit souffle d'air, plus de
#     bruit de machine), les SIFFLEMENTS des cristaux qui tombent (un souffle d'air qui descend, plus de sifflet), les TIC des petits dégâts
#     qui durent (un petit tapotement de doigt sur du bois, deux fois : « tic-tic », pas un grésillement).
#   - Pas touchés (Romain les aime, ou ils ne sont pas stridents) : l'atterrissage, les cristaux (chute, craquements, éclats), le feu (la
#     vague, les anneaux, la danse), les coups sourds, les voix, la musique.
# Les originaux sont gardés dans origine/sons-avant-asmr/ (pour revenir en arrière : les recopier dans site/sons/).
#   python3 outils/adoucir_sons.py            (refait tout depuis origine/sons-avant-asmr/ ; la première fois, il y range les originaux)
import os, sys, json, shutil, subprocess, numpy as np, librosa
from scipy import signal
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SONS = os.path.join(ICI, 'site', 'sons'); AVANT = os.path.join(ICI, 'origine', 'sons-avant-asmr')

GRAVE = {   # nom : (demi-tons vers le bas, coupure du filtre en Hz, dB en moins[, baisse la plus forte du haut, en dB])
  'soin': (7, 4500, 3, -14), 'sageSoin': (7, 5000, 3, -14), 'releve': (12, 5000, 2), 'orbePrise': (12, 4500, 3), 'repare': (12, 4500, 3),
  'repare2': (7, 4500, 3, -14), 'repare3': (7, 4500, 3, -12), 'cristauxAppel': (12, 5000, 2), 'alchChargeGlace': (5, 4500, 2, -14),
  'sageChargeGlace': (12, 4500, 3), 'reparateurCasse': (5, 4000, 3, -14), 'rayonCoupe': (9, 3800, 3), 'reparateurRayon': (7, 3500, 3, -10)}
# (12 demi-tons = une octave : ceux qui sifflaient, une note fine et très aiguë, descendent d'une octave et deviennent une clochette ;
#  −14 : ceux qui pétillaient comme un grésillement, sans note, perdent plus de leur haut)
VELOURS = {   # nom : (coupure du filtre en Hz, dB en moins)
  'doigts': (3200, 3), 'impactCristal': (4000, 3), 'reparateur': (3500, 2), 'sagePartGlace': (4000, 2), 'impactBulle': (4000, 2),
  'partGlace': (4000, 2), 'alchImpactGlace': (4000, 2), 'impactGlace': (4000, 2), 'eclateGlace': (4500, 1), 'tiers2': (4000, 2), 'alchChargeFeu': (4500, 2),
  'soinArmure': (4000, 2), 'coupFissures': (4500, 1), 'mainGlace': (4500, 1), 'orbeBonne': (4500, 2), 'impulsion': (2800, 3), 'orbeMauvaise': (3500, 3),
  'coqueCasse': (4500, 2), 'coupAnnonce': (3500, 2), 'servo': (3500, 2), 'tiers3': (4500, 1), 'doigtsBoum': (4000, 2), 'alchImpactFeu': (5000, 1),
  'givreBoucle': (3500, 2), 'pierreBoucle': (2800, 3), 'rayonBoucle': (2500, 3)}
REFAITS = ('saut', 'chuteSiffle', 'chuteSiffle2', 'chuteSiffle3', 'tic')
BOUCLES = {'givreBoucle', 'pierreBoucle', 'rayonBoucle', 'feuBoucle'}

def lire(f):
    sr = 22050 if f.endswith('.wav') else 44100
    y, _ = librosa.load(f, sr=sr, mono=True); return y.astype(np.float64), sr
def ecrire(y, sr, f):
    y = np.clip(y, -1, 1).astype(np.float32)
    if f.endswith('.wav'): subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', f], input=y.tobytes(), check=True)
    else: subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', f], input=y.tobytes(), check=True)

def fort_A(y, sr):   # la force entendue (pondérée A, comme l'oreille), en dB
    S = np.abs(librosa.stft(y.astype(np.float32), n_fft=2048, hop_length=512)) ** 2
    w = 10 ** (librosa.A_weighting(librosa.fft_frequencies(sr=sr, n_fft=2048)) / 10)
    e = (S * w[:, None]).sum(0); e = e[e > e.max() * 1e-4] if e.max() > 0 else e
    return 10 * np.log10(e.mean() + 1e-20)

def centroide(y, sr):
    S = np.abs(librosa.stft(y.astype(np.float32), n_fft=2048, hop_length=512)) ** 2; f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    return float((S.sum(1) * f).sum() / (S.sum() + 1e-20))
def filtrer(y, sr, fc, boucle, cible=2500, gmin=-12.0):
    """Adoucir sans étouffer : le haut perçant (au-dessus de fc) part en pente douce (12 dB par octave), puis tout ce qui est au-dessus de
    1,8 kHz baisse (de `gmin` dB au plus) pour que le « centre » du son tombe vers `cible` Hz : un son plus chaud, mais qui garde son
    grain (l'ASMR n'est pas sourd : un tapotement, un froissement gardent leur détail ; ce qui fait mal, ce sont les sifflets et les
    pointes, pas le grain). Un premier essai, plus raide, rendait des sons sourds et laissait le bas (un ronron) prendre toute la place.
    Un creux de 3 dB vers 3 kHz (la « présence », là où un son fait mal) ; un peu de chaleur vers 220 Hz."""
    def passe(x, G):
        sos = [signal.butter(2, min(fc, sr * 0.45), 'low', fs=sr, output='sos'), signal.tf2sos(*etagere_haute(sr, 1800, G)),
               signal.tf2sos(*pic(sr, 3000, -3.0, 0.9)), signal.tf2sos(*etagere_basse(sr, 220, 1.5))]
        S = np.vstack(sos)
        if boucle:   # une boucle reste une boucle : on filtre trois tours et on garde celui du milieu
            n = len(x); return signal.sosfilt(S, np.tile(x, 3))[n:2 * n]
        return signal.sosfilt(S, x)
    G = 0.0; z = passe(y, G)
    if centroide(z, sr) > cible:   # (le gain de l'étagère, cherché par dichotomie entre 0 et gmin)
        lo, hi = gmin, 0.0
        for _ in range(7):
            G = (lo + hi) / 2; z = passe(y, G)
            if centroide(z, sr) > cible: hi = G
            else: lo = G
        z = passe(y, (lo + hi) / 2)
    return z
def etagere_haute(sr, f0, gdb):   # (RBJ)
    A = 10 ** (gdb / 40); w = 2 * np.pi * f0 / sr; al = np.sin(w) / 2 * np.sqrt(2); c = np.cos(w)
    b = [A * ((A + 1) + (A - 1) * c + 2 * np.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - 2 * np.sqrt(A) * al)]
    a = [(A + 1) - (A - 1) * c + 2 * np.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - 2 * np.sqrt(A) * al]
    return np.array(b) / a[0], np.array(a) / a[0]
def pic(sr, f0, gdb, q):   # (RBJ)
    A = 10 ** (gdb / 40); w = 2 * np.pi * f0 / sr; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]; return np.array(b) / a[0], np.array(a) / a[0]
def etagere_basse(sr, f0, gdb):
    A = 10 ** (gdb / 40); w = 2 * np.pi * f0 / sr; al = np.sin(w) / 2 * np.sqrt(2); c = np.cos(w)
    b = [A * ((A + 1) - (A - 1) * c + 2 * np.sqrt(A) * al), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - 2 * np.sqrt(A) * al)]
    a = [(A + 1) + (A - 1) * c + 2 * np.sqrt(A) * al, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - 2 * np.sqrt(A) * al]
    return np.array(b) / a[0], np.array(a) / a[0]

def desiffler(y, sr, dessus=3500, seuil=8.0, nmax=8):
    """Les sifflets : une note très aiguë toute fine qui dépasse du reste du son (au-dessus de `dessus` Hz : plus bas, une note de clochette
    est agréable, on la garde) est creusée juste à sa place (un filtre très étroit, 12 dB au plus), jusqu'à ne plus dépasser que de 6 dB.
    Le grain autour reste."""
    for _ in range(2):
        S = np.abs(librosa.stft(y.astype(np.float32), n_fft=8192, hop_length=2048)) ** 2; f = librosa.fft_frequencies(sr=sr, n_fft=8192)
        m = 10 * np.log10(S.sum(1) + 1e-20); lisse = signal.medfilt(m, 151)   # (le fond, lissé sur ±400 Hz environ)
        ex = m - lisse; ex[f < dessus] = 0; ex[f > sr * 0.45] = 0; faits = []
        for _ in range(nmax):
            i = int(np.argmax(ex))
            if ex[i] < seuil: break
            f0 = f[i]; ex[max(0, i - 12):i + 13] = 0
            if any(abs(f0 - g) < f0 * 0.03 for g in faits): continue
            faits.append(f0); y = signal.lfilter(*pic(sr, f0, -min(12.0, m[i] - lisse[i] - 6.0), 12.0), y)
        if not faits: break
    return y
def adoucir_attaque(y, sr, maxdb=6):   # les claquements secs : l'enveloppe rapide ne dépasse plus l'enveloppe lente de plus de quelques dB
    def env(x, att, rel):
        a1, r1 = np.exp(-1 / (att * sr)), np.exp(-1 / (rel * sr)); out = np.empty_like(x); v = 0.0
        for i, s in enumerate(x):
            c = a1 if s > v else r1; v = c * v + (1 - c) * s; out[i] = v
        return out
    ab = np.abs(y); vite = env(ab, 0.0005, 0.03); lent = env(ab, 0.012, 0.06)
    g = np.clip((lent * 10 ** (2 / 20) + 1e-9) / (vite + 1e-9), 10 ** (-maxdb / 20), 1.0)
    g = signal.sosfiltfilt(signal.butter(2, 60, 'low', fs=sr, output='sos'), g)
    return y * np.clip(g, 10 ** (-maxdb / 20), 1.0)

def fondus(y, sr, a=0.004, b=0.04):
    n1, n2 = int(a * sr), int(b * sr); y = y.copy()
    if n1: y[:n1] *= np.sin(np.linspace(0, np.pi / 2, n1)) ** 2
    if n2: y[-n2:] *= np.cos(np.linspace(0, np.pi / 2, n2)) ** 2
    return y

# ---------- les sons refaits ----------
R = np.random.default_rng(7)
def bande(x, sr, f1, f2, ordre=2): return signal.sosfilt(signal.butter(ordre, [f1, f2], 'band', fs=sr, output='sos'), x)
def balayage(x, sr, fs, q, n):   # un filtre passe-bande qui se déplace (fs : fréquence centrale, une par échantillon)
    y = np.zeros(n); z = np.zeros(2); x1 = x2 = y1 = y2 = 0.0
    for i in range(n):
        w = 2 * np.pi * fs[i] / sr; al = np.sin(w) / (2 * q); c = np.cos(w); a0 = 1 + al
        b0, b2, a1, a2 = al / a0, -al / a0, -2 * c / a0, (1 - al) / a0
        v = b0 * x[i] + b2 * x2 - a1 * y1 - a2 * y2; x2, x1 = x1, x[i]; y2, y1 = y1, v; y[i] = v
    return y
def saut(sr=44100):   # un petit froissement d'habit, puis un souffle d'air qui part (plus de machine)
    d = 0.55; n = int(d * sr); t = np.arange(n) / sr; b = R.standard_normal(n)
    env = np.where(t < 0.07, np.sin(np.pi / 2 * t / 0.07) ** 2, np.exp(-(t - 0.07) / 0.11))
    souffle = balayage(b, sr, 650 + 900 * np.clip(t / 0.25, 0, 1), 0.7, n) * env
    grains = np.zeros(n)   # le froissement : de petits grains d'étoffe, au tout début
    for k in range(14):
        c = int(R.uniform(0.0, 0.16) * sr); L = int(R.uniform(0.004, 0.012) * sr)
        if c + L < n: grains[c:c + L] += np.hanning(L) * R.uniform(0.3, 1.0) * R.standard_normal(L)
    grains = bande(grains, sr, 900, 3200)
    corps = np.sin(2 * np.pi * 120 * t) * np.exp(-t / 0.03) * 0.25   # (la poussée, à peine)
    y = souffle * 1.0 + grains * 0.55 + corps
    y = signal.sosfilt(signal.butter(2, 2600, 'low', fs=sr, output='sos'), y)   # (le souffle sans chuintement aigu)
    return fondus(y / np.abs(y).max() * 0.5, sr, 0.002, 0.08)
def chute(d=0.8, pic=0.645, sr=44100):   # un objet qui tombe : un souffle d'air qui descend et grossit, sans sifflet
    n = int(d * sr); t = np.arange(n) / sr; b = R.standard_normal(n)
    k = np.clip(t / pic, 0, 1); env = k ** 2.2 * np.where(t > pic, np.exp(-(t - pic) / 0.05), 1.0)
    y = balayage(b, sr, 1500 - 1000 * k, 1.1, n) * env + bande(b, sr, 150, 500) * env * 0.35
    return fondus(y / np.abs(y).max() * 0.5, sr, 0.01, 0.03)
def tic(sr=44100):   # « tic-tic » : deux petits tapotements de doigt sur du bois (un classique de l'ASMR), doux et ronds
    d = 0.42; n = int(d * sr); y = np.zeros(n)
    for c0, g in ((0.0, 1.0), (0.13, 0.7)):
        c = int(c0 * sr); L = int(0.09 * sr); t = np.arange(L) / sr
        corps = (np.sin(2 * np.pi * 620 * t) + 0.5 * np.sin(2 * np.pi * 1130 * t) + 0.3 * np.sin(2 * np.pi * 1890 * t)) * np.exp(-t / 0.018)
        clic = bande(R.standard_normal(L), sr, 800, 2600) * np.exp(-t / 0.004) * 0.6
        y[c:c + L] += (corps + clic) * g
    return fondus(y / np.abs(y).max() * 0.5, sr, 0.001, 0.05)

def main():
    os.makedirs(AVANT, exist_ok=True)
    infos = json.load(open(os.path.join(SONS, 'sons.json')))
    noms = list(GRAVE) + list(VELOURS) + list(REFAITS)
    for n in noms:   # les originaux, une fois pour toutes
        f = n + ('.wav' if n in BOUCLES else '.mp3')
        if not os.path.exists(os.path.join(AVANT, f)): shutil.copy2(os.path.join(SONS, f), os.path.join(AVANT, f))
    rapport = {}
    for n in noms:
        f = n + ('.wav' if n in BOUCLES else '.mp3'); src = os.path.join(AVANT, f); dst = os.path.join(SONS, f)
        y, sr = lire(src); L0 = fort_A(y, sr)
        if n in REFAITS:
            z = saut() if n == 'saut' else tic() if n == 'tic' else chute(infos.get(n, {}).get('d', 0.8), infos.get(n, {}).get('pic', 0.645))
            sr = 44100; moins = 3 if n == 'tic' else 2
        elif n in GRAVE:
            st, fc, moins = GRAVE[n][:3]; gmin = GRAVE[n][3] if len(GRAVE[n]) > 3 else -8.0
            z = librosa.effects.pitch_shift(y.astype(np.float32), sr=sr, n_steps=-st).astype(np.float64)
            z = filtrer(z, sr, fc, False, 2200, gmin); z = desiffler(z, sr); z = adoucir_attaque(z, sr)   # (déjà descendus : on les arrondit un peu moins)
        else:
            fc, moins = VELOURS[n]
            z = filtrer(y, sr, fc, n in BOUCLES)
            if n not in BOUCLES: z = adoucir_attaque(desiffler(z, sr), sr)
        z = np.nan_to_num(z)
        L1 = fort_A(z, sr); z = z * 10 ** ((L0 - moins - L1) / 20)
        pk = np.abs(z).max()
        if pk > 0.95:   # trop fort au plus haut : un limiteur doux (les pointes arrondies), sans tout baisser
            z = z * min(1.0, 1.9 / pk); z = 0.95 * np.tanh(z / 0.95)
        if n not in BOUCLES: z = fondus(z, sr, 0.002, 0.03)
        ecrire(z, sr, dst)
        rapport[n] = {'facon': 'refait' if n in REFAITS else 'grave' if n in GRAVE else 'velours', 'avant_dBA': round(L0, 1), 'apres_dBA': round(fort_A(z, sr), 1)}
        if n in REFAITS:   # sa durée et son plus fort moment, pour le jeu (sons.json)
            e = np.abs(z); infos[n] = dict(infos.get(n, {}), d=round(len(z) / sr, 3), pic=round(float(np.argmax(signal.medfilt(e, 101)) / sr), 3))
        print('%-16s %-8s %6.1f → %6.1f dB(A)' % (n, rapport[n]['facon'], rapport[n]['avant_dBA'], rapport[n]['apres_dBA']), flush=True)
    json.dump(infos, open(os.path.join(SONS, 'sons.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
    json.dump(rapport, open(os.path.join(AVANT, 'adoucis.json'), 'w'), indent=1, ensure_ascii=False)

if __name__ == '__main__': main()
