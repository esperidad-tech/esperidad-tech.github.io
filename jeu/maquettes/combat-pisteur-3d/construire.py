#!/usr/bin/env python3
# Fabrique le combat du Pisteur en 3D (2 décembre) dans site/ :
#   - index.html : la page du combat 2D (combat-pisteur/src/page.html), avec en dessous le canevas de la 3D (#jeu3d) ;
#   - les règles du combat validé par Romain, SANS CHANGEMENT (combat-pisteur/src : base, son, pisteur, golems, vagues, ecrans),
#     posées dans sa salle peinte : src/monde3d.js et src/grille3d.js remplacent la salle 2D ; src/vue.js remplace le dessin 2D ;
#     quelques retouches recopiées ici (la taille de la salle, les routes, les portes, le départ) ;
#   - combat3d.js : le moteur de l'essai en vraie 3D (essai-3d/src/main.js, en mode « combat ») + src/rendu3d.js ;
#   - les fichiers : la salle et le Pisteur (essai-3d/site), les golems (combat-barde-3d/site), le frondeur (modeles/frondeur.json).
#   python3 construire.py      (il faut le dossier essai-3d/outils/node_modules : esbuild, three)
import os, re, json, base64, shutil, subprocess
import numpy as np, cv2
ici = os.path.dirname(os.path.abspath(__file__))
MAQ = os.path.join(ici, '..')
C2 = os.path.join(MAQ, 'combat-pisteur', 'src')
E3 = os.path.join(MAQ, 'essai-3d')
SITE = os.path.join(ici, 'site')
os.makedirs(SITE, exist_ok=True)
lire = lambda p: open(p, encoding='utf8').read()

# ---------- la salle peinte : monde.json + les champs (au dixième de pas) ----------
MO = json.load(open(os.path.join(E3, 'site', 'pisteur', 'monde.json')))
ch = cv2.imread(os.path.join(E3, 'site', 'pisteur', 'champs.png'), cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.int32)   # (R, G, B)
assert ch.shape[1] == MO['nx'] and ch.shape[0] == MO['ny']
k = 2; ny, nx = ch.shape[0] // k, ch.shape[1] // k
bl = ch[:ny * k, :nx * k].reshape(ny, k, nx, k, 3).transpose(0, 2, 1, 3, 4).reshape(ny, nx, k * k, 3)
mur = bl[:, :, :, 0].min(2); im = bl[:, :, :, 1].argmin(2); dobs = bl[:, :, :, 1].min(2)
ido = np.take_along_axis(bl[:, :, :, 2], im[:, :, None], 2)[:, :, 0]
b64 = lambda a: base64.b64encode(a.astype(np.uint8).tobytes()).decode()
DATA = {'dx': MO['dx'], 'cpas': MO['pas'] * k, 'cnx': nx, 'cny': ny, 'x0': MO['x0'], 'y0': MO['y0'], 'mur': b64(mur), 'dobs': b64(dobs), 'idobs': b64(ido),
        'obs': MO['obs'], 'rondes': MO['rondes'], 'routes': MO['routes'], 'postes': MO['postes'], 'portes': MO['portes']}
def dmur(x, y):
    i, j = int((x - MO['x0']) / (MO['pas'] * k)), int((y - MO['y0']) / (MO['pas'] * k)); return mur[j, i] / 100
for (px_, py_) in MO['portes']:
    print('porte', px_, py_, ': devant elle (2,8 pas), le mur est à', dmur(px_, py_ + 2.8), 'pas')
SJ = json.load(open(os.path.join(E3, 'site', 'pisteur', 'salle.json')))
DEP = (round(SJ['depart']['x'] + MO['dx'], 2), round(SJ['depart']['y'], 2))

# ---------- les règles du combat, recopiées, avec leurs retouches ----------
def rep(t, a, b, n=1):
    assert t.count(a) == n, (a[:80], t.count(a)); return t.replace(a, b)
def couper(t, debut, fin):   # enlève de « debut » jusqu'à « fin » (exclu)
    i = t.index(debut); j = t.index(fin, i); return t[:i] + t[j:]
base = rep(lire(os.path.join(C2, 'base.js')), 'RW=26,RD=18,Y0=1.3', 'RW=37.8,RD=22.6,Y0=0.25')   # (la salle peinte : 37,8 × 22,6 pas)
golems = lire(os.path.join(C2, 'golems.js'))
golems = couper(golems, 'function margeEcran(x,y){', 'function voitBrut(g){')                      # (src/vue.js : avec la caméra 3D)
golems = couper(golems, 'function porteeRegard(x,y,a,max){', 'let dernierVuT=-9;')                                 # (src/vue.js : la salle n'est plus un rectangle)
assert 'function porteeRegard' not in golems and 'function margeEcran' not in golems
vagues = lire(os.path.join(C2, 'vagues.js'))
i = vagues.index('const ROUTES={'); j = vagues.index('};', i) + 2
vagues = vagues[:i] + 'const ROUTES=MO.routes;   /* (combat en 3D : les rondes de la salle 2D, posées dans la salle peinte : monde.json) */' + vagues[j:]
vagues, n = re.subn(r"poste:\[(\d+(?:\.\d+)?),(\d+(?:\.\d+)?)\]", lambda m: "poste:MO.postes['%s,%s']" % (m.group(1), m.group(2)), vagues)
assert n == len(MO['postes']), n
vagues = rep(vagues, "else{const px0=ou==='p1'?8:18;x=px0+rnd(-0.3,0.3);y=0.2;tx=px0+(i%3-1)*0.9;ty=3.0+Math.floor(i/3)*0.7;",
             "else{const pt=MO.portes[ou==='p1'?0:1],px0=pt[0];x=px0+rnd(-0.3,0.3);y=pt[1];tx=px0+(i%3-1)*0.9;ty=pt[1]+2.8+Math.floor(i/3)*0.7;")   # (les deux portes peintes)
vagues = rep(vagues, "son('renfort',pi===0?8:pi===1?18:13,1.3)", "son('renfort',pi>=0?MO.portes[pi][0]:RW/2,1.3)")
pisteur = lire(os.path.join(C2, 'pisteur.js'))
pisteur = rep(pisteur, "Object.assign(P,{x:13,y:16.4,", "Object.assign(P,{x:%s,y:%s," % DEP)
pisteur = rep(pisteur, "lx:13,ly:16.4,", "lx:%s,ly:%s," % DEP)
ecrans = lire(os.path.join(C2, 'ecrans.js'))
ecrans = rep(ecrans, "  dessiner(dt);\n}", "  dessiner(dt);\n  if(window.V3TICK)window.V3TICK();   /* (la 3D : la salle, le Pisteur, les golems, juste après les règles) */\n}")
monde2 = lire(os.path.join(C2, 'monde.js')); monde2 = monde2[monde2.index('function cel(x,y)'):]   # (le chemin des golems : inchangé)
V = lambda f: lire(os.path.join(ici, 'src', f))
morceaux = [('base', base), ('son', lire(os.path.join(C2, 'son.js'))), ('monde3d', 'const MONDE_DATA=' + json.dumps(DATA, separators=(',', ':')) + ';\n' + V('monde3d.js')),
            ('grille3d', V('grille3d.js')), ('monde (le chemin)', monde2), ('pisteur', pisteur), ('golems', golems), ('vagues', vagues), ('vue', V('vue.js')), ('ecrans', ecrans)]
jeu = ''.join('/* ===== ' + n + ' ===== */\n' + t + '\n' for n, t in morceaux)
moteur_sons = lire(os.path.join(MAQ, '..', 'donjon', 'essai', 'sons', 'moteur.js'))
open(os.path.join(SITE, 'jeu.js'), 'w', encoding='utf8').write('/* Atelier des sons : jeu/donjon/essai/sons/moteur.js */\n' + moteur_sons + '\n{\n' + jeu + '\n}\n')

# ---------- la page ----------
s = lire(os.path.join(C2, 'page.html'))
s = rep(s, '<title>Le combat du Pisteur</title>', '<title>Le combat du Pisteur — en 3D</title>')
s = rep(s, '#jeu{position:fixed;inset:0;width:100vw;height:100vh;display:block;touch-action:none}',
        '#jeu3d{position:fixed;inset:0;width:100vw;height:100vh;display:block;background:#030406}\n#jeu{position:fixed;inset:0;width:100vw;height:100vh;display:block;touch-action:none;background:transparent;z-index:1}')
s = rep(s, '<canvas id="jeu"></canvas>', '<canvas id="jeu3d"></canvas>\n<canvas id="jeu"></canvas>')
fin = ('<script>/* la 3D (le moteur de l\'essai en vraie 3D) : le Pisteur et ses mouvements ; le jeu le mène (window.JEU) */\n'
       "window.COMBAT = {}; window.QUI = 'pisteur';\n"
       "window.ANIMS = { marche: 'p-marche.json', course: 'p-course.json', furtif: 'p-furtif.json', guet: 'p-guet.json', saut: 'p-saut.json', d1: 'p-dague1.json', d2: 'p-dague2.json', d3: 'p-dague3.json', assomme: 'p-assomme.json' };\n"
       '</script>\n<script src="jeu.js"></script>\n<script src="combat3d.js"></script>\n</body>\n</html>\n')
open(os.path.join(SITE, 'index.html'), 'w', encoding='utf8').write(s + fin)

# ---------- la 3D ----------
out = os.path.join(E3, 'outils')
subprocess.run(['npx', 'esbuild', os.path.join(ici, 'src', 'entree.js'), '--bundle', '--format=iife', '--minify', '--outfile=' + os.path.join(SITE, 'combat3d.js')],
               cwd=out, env=dict(os.environ, NODE_PATH=os.path.join(out, 'node_modules')), check=True)

# ---------- les fichiers ----------
def copie(a, b):
    if not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(a) or os.path.getsize(a) != os.path.getsize(b): shutil.copy2(a, b)
os.makedirs(os.path.join(SITE, 'pisteur'), exist_ok=True)
for f in ['fond.jpg', 'prof.png', 'anim.png', 'portes.png', 'sol.png']: copie(os.path.join(E3, 'site', 'pisteur', f), os.path.join(SITE, 'pisteur', f))
for f in os.listdir(os.path.join(E3, 'site')):
    if f == 'pisteur.json' or re.match(r'p-.*\.json$', f): copie(os.path.join(E3, 'site', f), os.path.join(SITE, f))
B3 = os.path.join(MAQ, 'combat-barde-3d', 'site')
for f in os.listdir(B3):
    if re.match(r'(rodeur|porte-dalle|faucheur|belier|colosse|dalle|faux)(-[a-z]+)?\.json$', f): copie(os.path.join(B3, f), os.path.join(SITE, f))
copie(os.path.join(ici, 'modeles', 'frondeur.json'), os.path.join(SITE, 'frondeur.json'))
tot = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(SITE) for f in fs)
print('site :', len(jeu) // 1024, 'Ko de règles ;', tot // 1024 // 1024, 'Mo en tout')
