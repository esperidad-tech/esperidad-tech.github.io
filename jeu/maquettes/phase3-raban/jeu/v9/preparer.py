# (v10, R 8 déc. 1 h 07 : « digne d'Hollywood… n'hésite pas à générer des vidéos… le corbeau dessiné, enlève ce truc ») — les vidéos Seedance 2.5 de la v10 :
#  - les 4 piqués du corbeau (21:9, 1080p, 8 s, faites sur la peinture : première et dernière image = la salle ; origine/videos/v10/corbeau-<n>.mp4) :
#    calage contrôlé sur la peinture (zone-lanterne-m-ref.jpg, la même image de départ ; écart < 1 px : rien à corriger),
#    réduites en 1920 × 824 (une image clé par seconde), leur première image (référence : on ne montre que ce qui change), leurs temps
#    (la frappe : le plus grand saut de la part de l'image qui change ; la fin : quand presque plus rien ne change) ;
#  - le cristal qui jaillit et se referme, le cristal qui éclate (1:1, sur fond noir) : réduits en 720 × 720, leurs temps et leur taille dans la salle ;
#  - le cadre de facettes (ce que voit le prisonnier) : cristal-cadre.jpg.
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
# le cristal : ses temps mesurés (la lumière au-dessus du noir) ; sa place dans l'image relevée à l'œil sur la dernière image (le halo et
# les reflets au sol trompent la mesure) : le cristal fermé occupe x 0,13–0,88, y 0,03–0,88 (du haut) ; l'obélisque du début x 0,25–0,78, y 0,09–0,87
FR = lire(os.path.join(O, 'cristal-forme.mp4'), (480, 480)); B = [boite(f, 70) for f in FR]
air = np.array([b[1] for b in B]); debut = int(np.argmax(air > 0.0015))
fin = boite(FR[-1], 70)[0]; haut = np.array([(b[0][3] - b[0][1]) if b[0] else 0 for b in B]); ferme = max(int(np.argmax(haut >= 0.97 * (fin[3] - fin[1]))), debut + 12)
BF = (0.13, 0.03, 0.88, 0.88); taille = 2.05 / (BF[3] - BF[1])   # (le cristal fait 2,05 m de haut : le héros y tient debout)
CT['cristal']['forme'] = {'debut': round(debut / 24, 3), 'ferme': round(ferme / 24, 3), 'bascule': 4.9, 'taille': round(taille, 3), 'y': round((BF[3] - 0.5) * taille + 0.02, 3),
                          'centre': [round((BF[0] + BF[2]) / 2, 3), round(1 - (BF[1] + BF[3]) / 2, 3)], 'duree': round(len(FR) / 24, 3)}
# (le cristal tenu : la fin de la vidéo, de 3,6 s à la fin, puis à l'envers : une boucle sans à-coup ; il y entre à 4,9 s, soit 1,3 s dans la boucle)
CT['cristal']['tenu'] = {'de': 3.6, 'entree': 1.3}
print('forme', CT['cristal']['forme'])
FR = lire(os.path.join(O, 'cristal-casse.mp4'), (480, 480)); B = [boite(f) for f in FR]
air = np.array([b[1] for b in B]); saut = np.array([air[i] - air[max(0, i - 2)] for i in range(len(air))]); ec = int(np.argmax(saut))
while ec > 0 and saut[ec - 1] > 0.25 * saut[ec]: ec -= 1
BO = (0.25, 0.09, 0.78, 0.87); tc = 2.05 / (BO[3] - BO[1])
CT['cristal']['casse'] = {'eclat': round(ec / 24, 3), 'avant': 0.12, 'duree': round(len(FR) / 24, 3), 'taille': round(tc, 3), 'y': round((BO[3] - 0.5) * tc + 0.02, 3), 'centre': [0.5, 0.5]}
print('casse', CT['cristal']['casse'])
ff('-i', os.path.join(O, 'cristal-forme.mp4'), '-an', '-filter_complex', 'trim=start=3.6,setpts=PTS-STARTPTS,scale=720:720:flags=lanczos,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0',
   '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-g', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(SITE, 'cristal-tenu.mp4'))
for nom in ('forme', 'casse'):
    ff('-i', os.path.join(O, f'cristal-{nom}.mp4'), '-an', '-vf', 'scale=720:720:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-g', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(SITE, f'cristal-{nom}.mp4'))
# le cadre : le noir devient transparent (une image dessinée par-dessus le jeu ne peut pas « s'ajouter en lumière » : son noir cachait tout) ;
# la transparence suit la lumière, la couleur est remontée d'autant : sur le fond sombre de la salle, ça ressemble à de la lumière ajoutée
im = cv2.imread(os.path.join(O, 'cadre.png')).astype(np.float32) / 255; im = np.clip((im - 0.04) * 1.04, 0, 1)
a = np.clip(im.max(axis=2) * 1.35, 0, 1); rgb = np.clip(im / np.maximum(a, 1e-3)[..., None], 0, 1)
out = np.dstack([rgb * 255, a * 255]).astype(np.uint8); out = cv2.resize(out, (1120, 480), interpolation=cv2.INTER_AREA)
cv2.imwrite(os.path.join(SITE, 'cristal-cadre.png'), out, [cv2.IMWRITE_PNG_COMPRESSION, 9])
if os.path.exists(os.path.join(SITE, 'cristal-cadre.jpg')): os.remove(os.path.join(SITE, 'cristal-cadre.jpg'))
json.dump(CT, open(os.path.join(ICI, 'videos.json'), 'w'), indent=1)
print({f: os.path.getsize(os.path.join(SITE, f)) for f in sorted(os.listdir(SITE)) if f.startswith(('corbeau-', 'cristal-'))})
