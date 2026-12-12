# Essai « Street View » : la vue k est peinte À PARTIR de la vue k-1, reportée en 3D sur le nouveau point de vue (cohérence spatiale).
# python3 chaine.py <k> [prepare|peindre|tout] [--essai N]
#   prepare : fabrique entree/vue_k_report.png (la peinture k-1 vue depuis k, trous en magenta) et les mesures ;
#   peindre : envoie à Nano Banana 3 (clé : /home/claude/.cle_google, jamais dans le dépôt), recale le résultat, écrit peint/vue_k.png.
import sys, os, json, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils_sv import *
os.chdir(HERE)
k = int(sys.argv[1]); quoi = sys.argv[2] if len(sys.argv) > 2 else 'tout'
essai = sys.argv[sys.argv.index('--essai') + 1] if '--essai' in sys.argv else '1'
TAILLE = (2720, 1530); GMAX = 2.2; MAGENTA = np.array([255, 0, 255], np.uint8)
C = cameras('blocs'); foc = C['focale']; st = {s['i']: s for s in C['stations']}
os.makedirs('entree', exist_ok=True); os.makedirs('peint', exist_ok=True)
def rgb_lire(p): return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
def rgb_ecrire(p, a, q=None): cv2.imwrite(p, cv2.cvtColor(a, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q] if q else [])
REFS = ['references/0 ville de reference (hf_20261127_171728).jpg', 'references/1 grand laboratoire des alchimistes.jpg',
        'references/2 tour des guetteurs.jpg', 'references/3 observatoire.jpg', 'references/4 horloge des deux roues.jpg']
OU = {1: "on the long straight stairway, a few metres below the belvedere, going down",
      2: "halfway down the long straight stairway, going down",
      3: "on the lower part of the long stairway, going down",
      4: "on the landing at the bottom of the long stairway; the paved way goes on ahead towards the round kiosk",
      5: "at the top of the last flight of steps that goes down towards the round kiosk",
      6: "on the last flight of steps, just before the round kiosk square",
      7: "entering the round kiosk square above the water, between the columns of the kiosk",
      8: "standing in the middle of the round kiosk, under its dome, looking towards the next stairway that climbs ahead"}
rgb_k, pos_k = lire_exr(f'blocs/vue_{k:02d}.exr'); blocs = vers_srgb(rgb_k); rgb_ecrire(f'blocs/vue_{k:02d}_blocs.png', blocs)
if quoi in ('prepare', 'tout'):
    _, pos_p = lire_exr(f'blocs/vue_{k - 1:02d}.exr')
    mu, mv, vis, z = cartes_report(pos_k, pos_p, st[k - 1], foc)
    pp_ = f'peint/vue_{k - 1:02d}.png'                  # (dans le dépôt : seulement le .jpg ; le .png est celui de la session)
    peint_p = rgb_lire(pp_ if os.path.exists(pp_) else pp_.replace('.png', '.jpg'))
    img, trous = reporter_grand(peint_p, mu, mv, vis, TAILLE)
    g = grossissement(mu, mv, vis)
    # ce qui est agrandi plus de GMAX fois serait flou (et le flou s'additionne d'un pas à l'autre) : on le fait repeindre comme un trou
    flou = cv2.resize(((g > GMAX) & vis).astype(np.uint8), TAILLE, interpolation=cv2.INTER_NEAREST) > 0
    flou = cv2.dilate(flou.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    print(f'vue {k} : repeint car trop agrandi {flou.mean() * 100:.1f} %')
    trous = trous | flou
    print(f'vue {k} : trous {trous.mean() * 100:.1f} % ; agrandi plus de 2 fois : {(g > 2).mean() * 100:.1f} %, plus de 3 fois : {(g > 3).mean() * 100:.1f} %')
    entree = img.copy(); entree[trous] = MAGENTA
    rgb_ecrire(f'entree/vue_{k:02d}_report.png', entree); rgb_ecrire(f'entree/vue_{k:02d}_report_sans_trous.png', img)
    cv2.imwrite(f'entree/vue_{k:02d}_trous.png', trous.astype(np.uint8) * 255)
    np.savez_compressed(f'entree/vue_{k:02d}_cartes.npz', mu=mu, mv=mv, vis=vis)
if quoi in ('peindre', 'tout'):
    texte = open('textes/modele_suite.txt').read().replace('{OU}', OU[k]).replace('{M}', str(round(C['pas'], 1)))
    open(f'textes/vue_{k:02d}.txt', 'w').write(texte)
    sortie = f'peint/vue_{k:02d}_essai{essai}.png'
    r = subprocess.run(['python3', '../essais-peinture/peindre_google.py', '--cle', '/home/claude/.cle_google', '--texte', f'textes/vue_{k:02d}.txt',
                        '--sortie', sortie, '--taille', '2K', '--format', '16:9', '--largeur-max', '2720',
                        f'entree/vue_{k:02d}_report.png', f'blocs/vue_{k:02d}_blocs.png'] + REFS, capture_output=True, text=True)
    print(r.stdout[-1500:], r.stderr[-800:])
    if not os.path.exists(sortie): sys.exit(1)
    out = rgb_lire(sortie)
    if out.shape[:2] != (TAILLE[1], TAILLE[0]): out = cv2.resize(out, TAILLE, interpolation=cv2.INTER_LANCZOS4)
    # recalage sur le report (là où il n'y a pas de trou) : le dessin doit se superposer au pixel près
    ref = rgb_lire(f'entree/vue_{k:02d}_report_sans_trous.png'); tr = cv2.imread(f'entree/vue_{k:02d}_trous.png', 0) > 0
    bl = cv2.resize(blocs, TAILLE, interpolation=cv2.INTER_CUBIC); ref[tr] = bl[tr]
    cal, w = caler(out, ref, echelle=0.25); print('recalage', np.round(w, 4).tolist())
    rgb_ecrire(sortie.replace('.png', '_cale.png'), cal)
    # écart avec le report, là où il était net (pas de trou, pas trop agrandi) : si c'est grand, il a changé des choses
    cartes = np.load(f'entree/vue_{k:02d}_cartes.npz'); g = grossissement(cartes['mu'], cartes['mv'], cartes['vis'])
    net = cv2.resize(((g > 0) & (g < 1.6)).astype(np.uint8), TAILLE, interpolation=cv2.INTER_NEAREST) > 0
    a = cv2.GaussianBlur(cal, (0, 0), 6).astype(np.float32); b = cv2.GaussianBlur(ref, (0, 0), 6).astype(np.float32)
    d = np.abs(a - b).mean(2); print(f'écart moyen avec le report (zones nettes, {net.mean() * 100:.0f} % de l image) : {d[net].mean():.1f} / 255')
