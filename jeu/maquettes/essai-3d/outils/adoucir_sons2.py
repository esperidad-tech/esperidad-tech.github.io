#!/usr/bin/env python3
# adoucir_sons2.py — le deuxième tour (Romain, 9 déc., 2 h 01, après le premier tour d'adoucir_sons.py) :
#   « Non, il y a encore trop de sons aigus. Par exemple, les robots qui réparent, le sort du Sage, là, avec son sort de glace. Essaie de
#     repérer tous les autres, parce qu'il en manque plein, il y en a plein. Des sorts de Grosbec qui sont stridents, aigus. Allez,
#     remplace-moi tout ça. Et tous les autres bruits stridents. Va les chercher. Cherche. »
#
# Mesuré avant (outils de ce dossier ; part de ce que l'oreille entend au-dessus de 3 kHz) : après le premier tour, il restait des sons
# presque tout en aigu (la bulle touchée 93 %, la soudure du réparateur 83 %, le soin 68 %, le robot cassé 68 %, la prise d'orbe 57 %,
# les doigts d'énergie, le sol brûlant, le sort de feu qui part, la fiole de glace, le héros touché, le contre, le réparateur…) et des
# carillons fins vers 2 à 2,5 kHz (la rune de glace du Sage, la relève, l'appel des cristaux, le rayon). Le premier tour coupait en
# pente douce (12 dB par octave, au-dessus de 3,5 à 5 kHz) : pas assez.
#
# Ce tour-ci, pour TOUS les bruitages (sauf ce que Romain aime ou qui a été refait doux : les cristaux qui craquent, tombent, se brisent,
# les rochers, l'atterrissage, la vague de lave et son feu, le saut, les chutes, le tic ; et les voix, la musique) :
#   1. trop aigu → le son descend (même durée, il garde son rythme) jusqu'à ce que son « centre » soit vers 1 250 Hz : un carillon fin
#      devient une clochette ronde, un grésillement devient un froissement ; au plus 14 demi-tons (un peu plus d'une octave), 19 pour
#      ceux qui étaient presque tout en aigu (leur centre au-dessus de 6 000 Hz : le soin, la relève, la soudure…) ; et une clochette ou
#      un sifflet qui chante encore au-dessus de 1 300 Hz descend jusqu'à ce que sa note soit vers 900 Hz (26 demi-tons au plus) ;
#   1 bis. cinq scintillements qui restaient brillants même descendus de deux octaves sont REFAITS ici (lames de kalimba douces, souffle
#      d'air ; même durée, même plus fort moment) : le soin, le soin du Sage, la relève, la prise d'orbe, l'appel des cristaux ;
#   2. un vrai filtre : rien au-dessus de 2 400 Hz ne passe vraiment (24 dB par octave ; 3 000 Hz pour les gros coups, qui gardent
#      leur claquement) ;
#   3. les attaques sèches arrondies (les claquements perdent leur pointe) ;
#   4. la même force qu'avant, moins 4 dB (jamais plus de 6 dB de plus pour compenser).
# Les originaux (ceux d'avant le PREMIER tour) sont dans origine/sons-avant-asmr/ ; ce script repart toujours d'eux.
#   python3 outils/adoucir_sons2.py          → site/sons/ réécrit, relevé dans adoucis2.json
# Pour revenir au premier tour : python3 outils/adoucir_sons.py (il a besoin de librosa) ; aux originaux : recopier origine/sons-avant-asmr/.
import os, sys, json, shutil, subprocess, numpy as np
from scipy import signal

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SONS = os.path.join(ICI, 'site', 'sons'); AVANT = os.path.join(ICI, 'origine', 'sons-avant-asmr')
GARDER = {'cristalCraque', 'cristalCraque2', 'cristalCraque3', 'cristalCraque4', 'cristalChute', 'cristalChute2', 'cristalChute3',
          'cristalBrise', 'cristalBrise2', 'cristalBrise3', 'cristalBrise4', 'rocheImpact', 'rocheImpact2', 'rocheImpact3', 'rocheImpact4',
          'atterrir', 'vague', 'feuBoucle', 'saut', 'chuteSiffle', 'chuteSiffle2', 'chuteSiffle3', 'tic', 'combat', 'victoire'}
BOUCLES = {'givreBoucle', 'pierreBoucle', 'rayonBoucle', 'feuBoucle'}
GROS_COUPS = {'coupImpact', 'coupBoum', 'coupBoum2', 'pasRobot', 'mort', 'fin', 'coqueExplose', 'tiers2', 'tiers3', 'crevasses', 'doigtsBoum',
              'impulsion', 'coupFissures', 'anneaux', 'anneaux2', 'anneaux3', 'eclateFeu', 'eclateGlace', 'coqueCasse'}
CENTRE = 1250.0; COUPE = 2400.0; COUPE_GROS = 3000.0; MOINS_DB = 4.0; PLUS_MAX = 6.0; DEMI_MAX = 14

def lire(f):
    sr = 22050 if f.endswith('.wav') else 44100
    b = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, dtype=np.float32).astype(np.float64), sr
def ecrire(y, sr, f):
    y = np.clip(y, -1, 1).astype(np.float32)
    enc = ['-c:a', 'pcm_s16le'] if f.endswith('.wav') else ['-c:a', 'libmp3lame', '-b:a', '96k']
    subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-'] + enc + [f], input=y.tobytes(), check=True)

def ponderation_A(fr):   # ce que l'oreille entend le plus (la courbe A)
    f2 = np.maximum(fr, 1e-6) ** 2
    ra = (12194 ** 2 * f2 * f2) / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))
    return 10 ** ((20 * np.log10(ra) + 2.0) / 10)
def spectreA(y, sr):
    fr, _, Z = signal.stft(y, fs=sr, nperseg=2048, noverlap=1536, boundary=None)
    return fr, (np.abs(Z) ** 2) * ponderation_A(fr)[:, None]
def mesure(y, sr):
    fr, SA = spectreA(y, sr); tot = SA.sum() + 1e-20; e = SA.sum(0)
    top = e > np.percentile(e, 70) if e.size else e
    pire = float((SA[fr > 2500][:, top].sum(0) / (SA[:, top].sum(0) + 1e-20)).max()) if e.size and top.any() else 0.0
    ee = e[e > e.max() * 1e-4] if e.size and e.max() > 0 else e
    return dict(centre=round(float((SA.sum(1) * fr).sum() / tot)), p2=round(float(SA[fr > 2000].sum() / tot), 3),
                p3=round(float(SA[fr > 3000].sum() / tot), 3), pire=round(pire, 3), force=round(float(10 * np.log10(ee.mean() + 1e-20)), 2))

def etirer(y, r, n=2048, hop=256):
    """Le son r fois plus long (r < 1 : plus court), sans changer sa hauteur (vocodeur de phase)."""
    _, _, Z = signal.stft(y, nperseg=n, noverlap=n - hop, boundary='zeros', padded=True)
    nb = Z.shape[1]; pas = np.arange(0, nb - 1, 1.0 / r)
    om = 2 * np.pi * hop * np.arange(Z.shape[0]) / n; ph = np.angle(Z[:, 0]); out = np.zeros((Z.shape[0], len(pas)), complex)
    for k, t in enumerate(pas):
        i = int(t); a = t - i; mag = (1 - a) * np.abs(Z[:, i]) + a * np.abs(Z[:, i + 1])
        out[:, k] = mag * np.exp(1j * ph)
        d = np.angle(Z[:, i + 1]) - np.angle(Z[:, i]) - om; d -= 2 * np.pi * np.round(d / (2 * np.pi)); ph = ph + om + d
    _, z = signal.istft(out, nperseg=n, noverlap=n - hop, boundary=True)
    return z
def descendre(y, demi, boucle):
    """Le même son, `demi` demi-tons plus bas, même durée : on le raccourcit d'abord (sans changer sa hauteur), puis on le ralentit."""
    p = 2 ** (-demi / 12.0); L = len(y)
    x = np.tile(y, 3) if boucle else np.concatenate([y, np.zeros(4096)])
    z = etirer(x, p)
    z = signal.resample_poly(z, 1000, int(round(1000 * p)))
    if boucle: return z[L:2 * L] if len(z) >= 2 * L else np.resize(z, L)
    z = z[:L]; return np.pad(z, (0, L - len(z))) if len(z) < L else z
def filtrer(y, sr, fc, boucle):
    sos = signal.butter(4, min(fc, sr * 0.45), 'low', fs=sr, output='sos')
    if boucle: n = len(y); return signal.sosfilt(sos, np.tile(y, 3))[n:2 * n]
    return signal.sosfiltfilt(sos, y) if len(y) > 60 else y   # (dans les deux sens : pas de retard, pas de traîne)
def arrondir(y, sr, maxdb=5.0):
    """Les attaques sèches : l'enveloppe rapide (1 ms) ne dépasse plus l'enveloppe lente (25 ms) de plus de `maxdb`."""
    a = np.abs(y)
    def env(x, tau):
        b, aa = signal.butter(1, 1 / (2 * np.pi * tau), fs=sr); return np.maximum(signal.filtfilt(b, aa, x), 1e-9)
    vite, lent = env(a, 0.001), env(a, 0.025); lim = lent * 10 ** (maxdb / 20)
    g = np.minimum(1.0, lim / vite); g = signal.filtfilt(*signal.butter(1, 200, fs=sr), g)
    return y * np.clip(g, 0.2, 1.0)
def fondus(y, sr, a=0.003, b=0.03, boucle=False):
    if boucle: return y
    na, nb = int(a * sr), int(b * sr); y = y.copy()
    if na: y[:na] *= np.linspace(0, 1, na)
    if nb and len(y) > nb: y[-nb:] *= np.linspace(1, 0, nb)
    return y

def pic_tonal(y, sr):
    """La note la plus forte du son (en Hz) et combien elle dépasse son voisinage (au-dessus de 6 : un sifflet, une clochette)."""
    fr, _, Z = signal.stft(y, fs=sr, nperseg=8192, noverlap=6144, boundary=None)
    m = ((np.abs(Z) ** 2) * ponderation_A(fr)[:, None]).sum(1); i = int(m.argmax())
    loc = np.convolve(m, np.ones(61) / 61, mode='same') + 1e-20
    return float(fr[i]), float(m[i] / loc[i])
# REFAITS en entier (fabriqués ici, sans banque) : les scintillements qui restaient brillants même descendus de deux octaves. Ils
# gardent la durée et le plus fort moment (`pic` de sons.json) de l'original, et sa forme (l'enveloppe de sa force).
def note_douce(t, f, t0, dec=0.9, v=1.0):   # une lame de kalimba : une note ronde, attaque de 6 ms, presque sans harmoniques
    u = t - t0; e = np.where(u >= 0, (1 - np.exp(-np.maximum(u, 0) / 0.006)) * np.exp(-np.maximum(u, 0) / dec), 0.0)
    return v * e * (np.sin(2 * np.pi * f * u) + 0.18 * np.sin(2 * np.pi * 2 * f * u) + 0.05 * np.sin(2 * np.pi * 3 * f * u))
def souffle(t, sr, f1, f2, montee, d, v=1.0, graine=1):   # un souffle d'air (bruit dans une bande qui glisse de f1 à f2), qui monte jusqu'à `montee`
    rng = np.random.default_rng(graine); x = rng.standard_normal(len(t)); y = np.zeros_like(x); n = len(t); bloc = 512
    for i in range(0, n, bloc):
        k = min(1.0, t[i] / max(montee, 1e-3)); fc = f1 + (f2 - f1) * k
        sos = signal.butter(2, [fc * 0.7, fc * 1.4], 'band', fs=sr, output='sos'); y[i:i + bloc] = signal.sosfilt(sos, x[max(0, i - 2048):i + bloc])[-min(bloc, n - i):]
    env = np.clip(t / max(montee, 1e-3), 0, 1) ** 1.8 * np.exp(-np.maximum(t - montee, 0) / max(d, 1e-3))
    return v * y * env / (np.abs(y).max() + 1e-9)
DO4, MI4, SOL4, DO5, MI5, SOL5 = 261.6, 329.6, 392.0, 523.3, 659.3, 784.0
def fab_soin(d, pic, sr):   # un héros est soigné : quatre lames qui montent doucement jusqu'au plus fort moment, et un souffle chaud
    t = np.arange(int(d * sr)) / sr; y = sum(note_douce(t, f, pic - 0.18 * (3 - i), 0.8) for i, f in enumerate((SOL4, DO5, MI5, SOL5)))
    return y + 0.5 * souffle(t, sr, 350, 900, pic, 0.4)
def fab_sageSoin(d, pic, sr):   # le Sage soigne : un accord doux, à peine égrené, qui tient
    t = np.arange(int(d * sr)) / sr; y = sum(note_douce(t, f, pic + 0.035 * i, 1.3, 0.8) for i, f in enumerate((DO5, MI5, SOL5)))
    return y + note_douce(t, DO4, pic, 1.6, 0.5) + 0.35 * souffle(t, sr, 400, 700, pic, 0.6, graine=2)
def fab_releve(d, pic, sr):   # le héros se relève : cinq lames qui montent, du grave vers le moins grave, et un souffle qui monte avec
    t = np.arange(int(d * sr)) / sr; ns = (DO4, MI4, SOL4, DO5, MI5)
    y = sum(note_douce(t, f, pic - 0.22 * (len(ns) - 1 - i), 0.7, 0.7 + 0.08 * i) for i, f in enumerate(ns))
    return y + 0.6 * souffle(t, sr, 250, 1100, pic, 0.35, graine=3)
def fab_orbePrise(d, pic, sr):   # le héros ramasse une orbe : un petit « bloup » rond qui descend un peu, et une deuxième note plus douce
    t = np.arange(int(d * sr)) / sr; u = t - pic; f = 640 * np.exp(-np.maximum(u, 0) * 1.2)
    ph = 2 * np.pi * np.cumsum(f) / sr; e = np.where(u >= 0, (1 - np.exp(-np.maximum(u, 0) / 0.008)) * np.exp(-np.maximum(u, 0) / 0.35), 0)
    return e * np.sin(ph) + note_douce(t, MI5 / 2 * 1.5, pic + 0.12, 0.5, 0.45)
def fab_cristauxAppel(d, pic, sr):   # Grosbec appelle les cristaux : un souffle qui monte et grossit jusqu'à ses mains en haut, un bourdon grave dessous
    t = np.arange(int(d * sr)) / sr; k = np.clip(t / pic, 0, 1)
    bourdon = (np.sin(2 * np.pi * 110 * t) + 0.4 * np.sin(2 * np.pi * 165 * t)) * k ** 2 * np.exp(-np.maximum(t - pic, 0) / 0.5)
    return 0.9 * souffle(t, sr, 220, 1300, pic, 0.45, graine=4) + 0.35 * bourdon + note_douce(t, SOL4, pic, 1.0, 0.35)
FABRIQUES = {'soin': fab_soin, 'sageSoin': fab_sageSoin, 'releve': fab_releve, 'orbePrise': fab_orbePrise, 'cristauxAppel': fab_cristauxAppel}

def traiter(nom, y, sr):
    boucle = nom in BOUCLES; avant = mesure(y, sr); fc = COUPE_GROS if nom in GROS_COUPS else COUPE
    if nom in FABRIQUES:
        info = INFOS.get(nom, {}); z = FABRIQUES[nom](info.get('d', len(y) / sr), info.get('pic', 0.3), sr)
        z = filtrer(fondus(z, sr), sr, COUPE, False)
        g = np.clip(avant['force'] - MOINS_DB - mesure(z, sr)['force'], -30, 12); z = z * 10 ** (g / 20); pk = np.abs(z).max()
        return (z * 0.89 / pk if pk > 0.89 else z), avant, -1
    demi = int(np.clip(round(12 * np.log2(max(avant['centre'], 1) / CENTRE)), 0, 19 if avant['centre'] > 6000 else DEMI_MAX))
    z = descendre(y, demi, boucle) if demi >= 2 else y.copy()
    z = filtrer(z, sr, fc, boucle)
    # une clochette ou un sifflet qui chante encore au-dessus de 1 300 Hz : on le descend encore, jusqu'à ce que sa note soit vers
    # 900 Hz (au plus 26 demi-tons en tout) — c'est la note qui fait « aigu », pas seulement le brillant
    f0, ton = pic_tonal(z, sr)
    if ton > 6 and f0 > 1300:
        demi = int(min(26, demi + round(12 * np.log2(f0 / 900))))
        z = filtrer(descendre(y, demi, boucle), sr, fc, boucle)
    z = fondus(arrondir(z, sr), sr, boucle=boucle)
    # la force : comme avant moins 4 dB (pas plus de 6 dB ajoutés pour compenser les aigus partis), jamais plus haut que −1 dB
    apres = mesure(z, sr); g = np.clip(avant['force'] - MOINS_DB - apres['force'], -20, PLUS_MAX)
    z = z * 10 ** (g / 20); pk = np.abs(z).max()
    if pk > 0.89: z *= 0.89 / pk
    return z, avant, demi

INFOS = {}
def main():
    global INFOS
    os.makedirs(AVANT, exist_ok=True); rel = {}; INFOS = json.load(open(os.path.join(SONS, 'sons.json')))
    for f in sorted(os.listdir(SONS)):
        nom, ext = os.path.splitext(f)
        if ext not in ('.mp3', '.wav') or nom.startswith('voix-') or nom in GARDER: continue
        orig = os.path.join(AVANT, f); neuf = not os.path.exists(orig)
        y, sr = lire(orig if not neuf else os.path.join(SONS, f))
        if len(y) < 64: continue
        m = mesure(y, sr)
        if nom not in FABRIQUES and m['p3'] <= 0.05 and m['pire'] <= 0.25 and m['p2'] <= 0.5:   # (pas strident : on n'y touche pas)
            print(f'{nom:18s} pas strident, gardé tel quel'); continue
        if neuf: shutil.copy2(os.path.join(SONS, f), orig)   # (la première fois qu'on le change : on garde l'original)
        z, avant, demi = traiter(nom, y, sr); ecrire(z, sr, os.path.join(SONS, f))
        y2, _ = lire(os.path.join(SONS, f)); apres = mesure(y2, sr)
        rel[nom] = dict(avant=avant, apres=apres, demi_tons=demi if demi >= 0 else 'refait', coupe=COUPE_GROS if nom in GROS_COUPS else COUPE)
        print(f"{nom:18s} " + ("refait (fabriqué)    " if demi < 0 else f"descendu de {demi:2d} demi-tons") + f" ; au-dessus de 3 kHz {avant['p3']:.2f} → {apres['p3']:.2f} ; "
              f"pire instant {avant['pire']:.2f} → {apres['pire']:.2f} ; centre {avant['centre']} → {apres['centre']} Hz", flush=True)
    json.dump(rel, open(os.path.join(ICI, 'adoucis2.json'), 'w'), indent=1, ensure_ascii=False)
    print(len(rel), 'sons refaits')

if __name__ == '__main__': main()
