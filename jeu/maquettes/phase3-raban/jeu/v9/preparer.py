# (v10, R 8 déc. 1 h 07 : « digne d'Hollywood… n'hésite pas à générer des vidéos… le corbeau dessiné, enlève ce truc ») — les vidéos Seedance 2.5 de la v10 :
#  - les 4 piqués du corbeau (21:9, 1080p, 8 s, faites sur la peinture : première et dernière image = la salle ; origine/videos/v10/corbeau-<n>.mp4) :
#    calage contrôlé sur la peinture (zone-lanterne-m-ref.jpg, la même image de départ ; écart < 1 px : rien à corriger),
#    réduites en 1920 × 824 (une image clé par seconde), leur première image (référence : on ne montre que ce qui change), leurs temps
#    (la frappe : le plus grand saut de la part de l'image qui change ; la fin : quand presque plus rien ne change) ;
#  - (v11) le cristal et le cadre du prisonnier : plus ici, voir v9/detourer.py (détourés sur fond vert).
# Tout est écrit dans v9/videos.json (lu par src/monde.js à la construction).
import cv2, numpy as np, subprocess, json, os
ICI = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(ICI, '..', '..', 'origine', 'videos', 'v10'); SITE = os.path.join(ICI, '..', 'site')
NOMS = ['lanterne', 'statue', 'fontaine', 'arbre']
def lire(chemin, taille=None):
    cap = cv2.VideoCapture(chemin); FR = []
    while True:
        ok, f = cap.read()
        if not ok: break
        FR.append(cv2.resize(f, taille, interpolation=cv2.INTER_AREA) if taille else f)
    return FR
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
CT = {'piques': {}, 'cristal': {}}
for n, nom in enumerate(NOMS):
    src = os.path.join(O, f'corbeau-{n}.mp4'); FR = lire(src, (1103, 473)); r0 = cv2.GaussianBlur(FR[0], (0, 0), 1.5).astype(np.int16)
    cov = np.array([float((np.abs(cv2.GaussianBlur(f, (0, 0), 1.5).astype(np.int16) - r0).max(axis=2) > 30).mean()) for f in FR])
    saut = np.array([cov[i] - cov[max(0, i - 3)] for i in range(len(cov))]); fr = int(np.argmax(saut))
    while fr > 0 and cov[fr - 1] < cov[fr] and saut[fr - 1] > 0.3 * saut[fr]: fr -= 1   # (le début du saut : l'instant où ça frappe)
    mx = cov.max(); fin = fr + int(np.argmax(cov[fr:] < 0.06 * mx)); duree = min(len(FR) / 24, fin / 24 + 0.35)
    # on ne garde que la fin (le jeu n'en montre rien avant 0,55 s avant la frappe : on ne voit pas le corbeau arriver) ;
    # la référence reste la toute première image (la salle sans rien)
    d0 = max(0.0, round((fr / 24 - 1.0) * 24) / 24)
    CT['piques'][nom] = {'frappe': round(fr / 24 - d0, 3), 'duree': round(duree - d0, 3), 'coupe': round(d0, 3)}
    print(nom, CT['piques'][nom], 'couverture max', round(float(mx), 2))
    out = os.path.join(SITE, f'corbeau-{nom}.mp4')
    ff('-i', src, '-an', '-vf', f"trim=start={d0:.4f}:end={duree + 0.1:.3f},setpts=PTS-STARTPTS,scale=1920:824:flags=lanczos", '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-g', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out)
    ff('-i', src, '-vf', 'select=eq(n\\,0),scale=1920:824:flags=lanczos', '-vframes', '1', '-q:v', '3', os.path.join(SITE, f'corbeau-{nom}-ref.jpg'))
# le cristal : où il est dans l'image (la lumière au-dessus du noir), quand il pousse, quand il est fermé
def boite(f, seuil=38):   # (les bords : 3 % et 97 % des points allumés, pour ne pas compter le halo et les reflets au sol)
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); m = g > seuil
    if m.sum() < 50: return None, 0.0
    ys, xs = np.where(m); q = lambda a, p: float(np.percentile(a, p))
    return (q(xs, 3) / g.shape[1], q(ys, 2) / g.shape[0], q(xs, 97) / g.shape[1], q(ys, 97) / g.shape[0]), float(m.mean())
# (v11) le cristal et le cadre ne sont plus préparés ici : ils sont DÉTOURÉS (v9/detourer.py, sur fond vert) ; on garde ce que detourer.py a écrit
ancien = os.path.join(ICI, 'videos.json')
if os.path.exists(ancien): CT['cristal'] = json.load(open(ancien)).get('cristal', {})
json.dump(CT, open(os.path.join(ICI, 'videos.json'), 'w'), indent=1)
print({f: os.path.getsize(os.path.join(SITE, f)) for f in sorted(os.listdir(SITE)) if f.startswith(('corbeau-', 'cristal-'))})
