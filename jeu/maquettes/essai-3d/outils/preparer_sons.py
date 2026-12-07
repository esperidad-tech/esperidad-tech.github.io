# preparer_sons.py <dossier des sons bruts> <dossier de sortie> : les vrais sons du combat (Higgsfield, Mirelo), prêts pour le jeu.
# Romain, 7 décembre, 11 h 02 : « c'est pas des sons assez réalistes […] des petits sons un peu ridicules […] je veux des sons un peu épiques […]
# des sons pour tout […] Le son, c'est très très important. »
# Pour chaque son : la version choisie (CHOIX ; sinon la première), en mono ; les chocs commencent au choc (on coupe ce qui précède, pour
# qu'il tombe pile au moment du jeu), les autres au premier bruit ; un fondu très court au début et à la fin ; tous à la même force
# (la force moyenne de leur moment le plus fort), sans dépasser ; en MP3 (96 kbit/s). Le bourdon du laser : rebouclé sans à-coup, en WAV
# (un MP3 ajoute un petit blanc au début : la boucle claquerait).
import sys, os, glob, subprocess, numpy as np, wave
SR = 44100
CHOIX = {'impactFeu': 1, 'impactCristal': 2, 'cristalChute': 2, 'cristalBrise': 2, 'vague': 2, 'crevasses': 1, 'orbeMauvaise': 2, 'rayonBoucle': 1}
CHOCS = {'impactGlace', 'impactFeu', 'impactBulle', 'impactCristal', 'alchImpactGlace', 'alchImpactFeu', 'cristalChute', 'cristalBrise', 'coupImpact',
         'doigtsBoum', 'orbeMauvaise', 'reparateurCasse', 'eclateGlace', 'eclateFeu', 'coqueCasse', 'coqueExplose', 'anneaux', 'impulsion', 'atterrir',
         'blesse', 'contre', 'rayonCoupe', 'coqueBat', 'tiers2', 'tiers3'}
def lire(f):
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def enveloppe(x, w=0.01): n = max(1, int(SR * w)); return np.convolve(np.abs(x), np.ones(n) / n, 'same')
def preparer(nom, x):
    e = enveloppe(x); mx = e.max()
    if nom in CHOCS: i0 = max(0, int(np.argmax(e > 0.5 * mx)) - int(0.03 * SR))      # (le choc : 30 ms avant qu'il soit à moitié de sa force)
    else: i0 = max(0, int(np.argmax(np.abs(x) > 0.02 * np.abs(x).max())) - int(0.005 * SR))
    x = x[i0:].copy(); fin = len(x) - int(np.argmax(enveloppe(x)[::-1] > 0.004 * mx)); x = x[:max(fin, int(0.1 * SR))]
    n1, n2 = int(0.004 * SR), min(int(0.08 * SR), len(x) // 3); x[:n1] *= np.linspace(0, 1, n1); x[-n2:] *= np.linspace(1, 0, n2) ** 2
    w = int(0.4 * SR); r = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'valid').max()) if len(x) > w else np.sqrt((x ** 2).mean())
    k = min(0.16 / max(r, 1e-6), 0.95 / max(np.abs(x).max(), 1e-6))   # (même force : -16 dB sur leur moment le plus fort ; jamais au-delà de 0,95)
    return x * k, i0 / SR
def boucle(x):   # le bourdon du laser : 3,3 s prises au milieu, la fin fondue dans le début
    x = x[int(0.15 * SR):int(3.45 * SR)].copy(); c = int(0.4 * SR); a = np.linspace(0, 1, c)
    tete = x[:c].copy(); x = x[c:]; x[-c:] = x[-c:] * np.sqrt(1 - a) + tete * np.sqrt(a)
    r = np.sqrt((x ** 2).mean()); return x * min(0.12 / max(r, 1e-6), 0.9 / np.abs(x).max())
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
noms = sorted({os.path.basename(f).rsplit('-', 1)[0] for f in glob.glob(os.path.join(src, '*.mp3'))}); total = 0
for nom in noms:
    f = os.path.join(src, f"{nom}-{CHOIX.get(nom, 1)}.mp3"); x = lire(f)
    if nom == 'rayonBoucle':
        y = boucle(x); g = os.path.join(out, nom + '.wav'); s = (np.clip(y, -1, 1) * 32767).astype(np.int16)
        y22 = s[::2]   # (22 050 Hz : un bourdon n'a pas besoin de plus)
        with wave.open(g, 'wb') as W: W.setnchannels(1); W.setsampwidth(2); W.setframerate(SR // 2); W.writeframes(y22.tobytes())
    else:
        y, coupe = preparer(nom, x); g = os.path.join(out, nom + '.mp3')
        subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', g], input=np.clip(y, -1, 1).astype(np.float32).tobytes(), check=True)
    total += os.path.getsize(g); print(f"{nom:18s} {len(y) / (SR // 2 if nom == 'rayonBoucle' else SR) if nom != 'rayonBoucle' else len(y) / SR:4.2f} s  {os.path.getsize(g) // 1024:3d} ko" + (f"  (coupé {coupe:.2f} s au début)" if nom != 'rayonBoucle' and coupe > 0.05 else ''))
print(len(noms), 'sons,', total // 1024, 'ko en tout')
