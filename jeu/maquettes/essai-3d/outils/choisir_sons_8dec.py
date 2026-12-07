# choisir_sons_8dec.py : pour chacun des 70 sons refaits le 8 décembre (2 prises Mirelo par son, 3 de plus pour les 11 sortis en bourdon, origine/sons-higgsfield/8dec/), garde la prise
# qui colle le mieux à ce que le jeu en attend, mesuré sur son enveloppe :
#  - un choc : le choc tout au début, puis ça retombe ; - une montée (charge, annonce) : ça grandit jusqu'à la fin ;
#  - une nappe (boucle) : régulière, sans à-coup ; - le reste : un son qui remplit sa durée (pas de longs blancs), sans pic collé à la fin.
# Écrit origine/sons-higgsfield/8dec/choix.json (le nom → 1 ou 2, et les mesures) et une planche des spectres (captures/sons-8dec/).
import json, os, subprocess, numpy as np, re
SR = 22050
def lire(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
def env(x, w=0.05): n = int(SR * w); return np.sqrt(np.convolve(x ** 2, np.ones(n) / n, 'same') + 1e-12)
base = lambda n: re.sub(r'[0-9]+$', '', n)
CHOCS = {'impactGlace', 'impactFeu', 'impactCristal', 'alchImpactGlace', 'alchImpactFeu', 'cristalChute', 'cristalBrise', 'coupImpact', 'doigtsBoum', 'orbeMauvaise',
         'reparateurCasse', 'coqueCasse', 'coqueExplose', 'anneaux', 'impulsion', 'atterrir', 'rayonCoupe', 'coqueBat', 'tiers3', 'fin', 'combat', 'rocheImpact', 'mort'}
MONTEES = {'coupAnnonce', 'coupFissures', 'cristauxAppel', 'chuteSiffle', 'coqueAnnonce', 'doigts', 'sageChargeGlace', 'sageChargeFeu', 'alchChargeGlace', 'alchChargeFeu', 'reparateurRayon', 'danse'}
BOUCLES = {'givreBoucle', 'pierreBoucle', 'rayonBoucle'}
# (le timbre : beaucoup de prises Mirelo ne sont qu'un bourdon très grave, sans rien d'autre — le centre de leur spectre sous 100 Hz. Un son
#  qui doit briller — des clochettes, de la glace, du verre, des étincelles, un souffle — doit avoir son centre au-dessus de 400 Hz ; un son
#  de feu, de pierre, d'électricité, au-dessus de 200 Hz ; un boum peut être grave.)
GRAVES = {'coupImpact', 'coqueExplose', 'coqueBat', 'fin', 'combat', 'tiers3', 'bulle', 'coque', 'coqueAnnonce', 'rocheImpact', 'impulsion', 'doigtsBoum', 'mort'}
CLAIRS = {'saut', 'atterrir', 'soin', 'releve', 'bardePart', 'partGlace', 'impactGlace', 'impactCristal', 'sageChargeGlace', 'sageSoin', 'sagePartGlace', 'alchChargeGlace',
          'alchSoin', 'alchPart', 'alchImpactGlace', 'cristauxAppel', 'cristalCraque', 'cristalBrise', 'cristalChute', 'mainGlace', 'givreBoucle', 'pierreBoucle', 'rayonCoupe',
          'soinArmure', 'orbe', 'orbePrise', 'orbePose', 'orbeBonne', 'reparateur', 'reparateurRayon', 'reparateurCasse', 'chuteSiffle'}
def centre(x):
    S = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); return float((S * f).sum() / (S.sum() + 1e-12))
T = {r[0]: r for r in json.load(open('origine/sons-higgsfield/textes-8dec.json'))}
T.update({'combat': ['combat', 4, ''], 'victoire': ['victoire', 6, '']})
def note(nom, x):
    e = env(x); mx = e.max(); n = len(e); t = np.arange(n) / SR
    if mx < 1e-3: return -99, {'silence': True}
    fort = e > 0.1 * mx; plein = fort.mean()                           # (la part de la durée où il se passe quelque chose)
    t50 = t[np.argmax(e > 0.5 * mx)]; tmax = t[np.argmax(e)]; d = t[-1]
    a, b = e[: n // 3].mean(), e[-n // 3:].mean()
    m = {'plein': round(float(plein), 2), 't50': round(float(t50), 2), 'tmax': round(float(tmax), 2), 'monte': round(float(b / max(a, 1e-9)), 2)}
    k = base(nom)
    if k in CHOCS: s = -3 * t50 - 1.5 * (tmax / d) + 0.5 * (a / max(b, 1e-9) > 2) + 0.5 * plein
    elif k in MONTEES: s = np.log(b / max(a, 1e-9)) + 2 * (tmax / d) + 0.5 * plein
    elif k in BOUCLES:
        c = e[n // 10: -n // 10]; s = -3 * c.std() / max(c.mean(), 1e-9) + plein
    else: s = 2 * plein - 1.5 * (tmax / d > 0.9) - 0.5 * abs(tmax / d - 0.35)
    c = centre(x); m['centre'] = int(c); seuil = 0 if k in GRAVES else 400 if k in CLAIRS else 200
    if c < seuil: s -= 5 + 5 * (1 - c / seuil)   # (un bourdon grave à la place d'un son clair : écarté)
    return float(s), m
choix = {}
for nom in T:
    notes = []
    for v in (1, 2, 3, 4, 5):
        f = f'origine/sons-higgsfield/8dec/{nom}-{v}.mp3'
        if os.path.exists(f): s, m = note(nom, lire(f)); notes.append((s, v, m))
    notes.sort(reverse=True); choix[nom] = {'v': notes[0][1], 'notes': [(round(s, 2), v, m) for s, v, m in notes]}
    print(f'{nom:16s} → {notes[0][1]}   ' + '   '.join(f'v{v}: {s:+.2f} {m}' for s, v, m in notes))
json.dump(choix, open('origine/sons-higgsfield/8dec/choix.json', 'w'), ensure_ascii=False, indent=0)
# la planche des spectres des prises gardées
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
os.makedirs('captures/sons-8dec', exist_ok=True); noms = list(choix)
for p in range(0, len(noms), 24):
    fig, ax = plt.subplots(6, 4, figsize=(16, 13))
    for i, nom in enumerate(noms[p:p + 24]):
        A = ax[i // 4][i % 4]; x = lire(f"origine/sons-higgsfield/8dec/{nom}-{choix[nom]['v']}.mp3")
        A.specgram(x, NFFT=512, Fs=SR, noverlap=384, cmap='magma', vmin=-110); A.set_title(f"{nom} (v{choix[nom]['v']})", fontsize=9); A.set_xticks([]); A.set_yticks([])
    for j in range(i + 1, 24): ax[j // 4][j % 4].axis('off')
    plt.tight_layout(); plt.savefig(f'captures/sons-8dec/spectres-{p // 24 + 1}.png', dpi=55); plt.close()
