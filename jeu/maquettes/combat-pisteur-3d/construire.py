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
# le vert du Pisteur, avec la place de son corps (4 décembre, Romain : « bloqué par les murs, mais son corps passe à travers ») :
# la distance au bord du vert (pisteur/sol.png lu comme le moteur : la caméra de la peinture, l'escalier marche par marche), au dixième de pas
SJ0 = json.load(open(os.path.join(E3, 'site', 'pisteur', 'salle.json')))
SOLV = cv2.imread(os.path.join(E3, 'site', 'pisteur', 'sol.png'))[:, :, ::-1]
fin = 0.025; kf = int(round(MO['pas'] * k / fin))
xs = MO['x0'] - MO['dx'] + (np.arange(nx * kf) + 0.5) * fin; ys = MO['y0'] + (np.arange(ny * kf) + 0.5) * fin
XX, YY = np.meshgrid(xs, ys); ES = SJ0['salle']['escalier']
uu = np.clip((YY - ES['haut']) / (ES['bas'] - ES['haut']), 0, 1) * ES['marches']; kk = np.floor(uu); ff = np.clip((uu - kk - 0.75) / 0.25, 0, 1)
ZZ = np.where((XX >= ES['x0']) & (XX <= ES['x1']) & (YY > ES['haut']), ES['fond'] * (kk + ff * ff * (3 - 2 * ff)) / ES['marches'], 0.0)
DD = SJ0['dmax'] - YY; okd = DD > 0.5; DDs = np.where(okd, DD, 1)
UU = np.floor(((XX - SJ0['xoff']) * SJ0['f'] / DDs + SJ0['cx']) * SOLV.shape[1] / SJ0['image'][0]).astype(int)
VV = np.floor((SJ0['cy'] + (SJ0['camH'] - ZZ) * SJ0['f'] / DDs) * SOLV.shape[0] / SJ0['image'][1]).astype(int)
okp = okd & (UU >= 0) & (VV >= 0) & (UU < SOLV.shape[1]) & (VV < SOLV.shape[0])
VERT = np.zeros(XX.shape, bool); VERT[okp] = SOLV[VV[okp], UU[okp], 0] > 127
from scipy import ndimage
dv = ndimage.distance_transform_edt(VERT) * fin
dv = dv.reshape(ny, kf, nx, kf).min(axis=(1, 3))
vert = np.clip(np.round(dv * 100), 0, 255)
DATA = {'dx': MO['dx'], 'cpas': MO['pas'] * k, 'cnx': nx, 'cny': ny, 'x0': MO['x0'], 'y0': MO['y0'], 'mur': b64(mur), 'dobs': b64(dobs), 'idobs': b64(ido), 'vert': b64(vert),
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
golems = couper(golems, 'function porteeRegard(x,y,a,max){', 'let dernierVuT=-9;')
# (6 décembre : le colosse en 3D fait 5,1 de haut et marche à grands pas — 0,34 × 5,1 = 1,73 pas du jeu pour deux pas de géant : le son de
#  ses pas, qui se règle sur cette longueur, tombe quand son pied se pose)
golems = rep(golems, "colosse:{nom:'colosse',hp:250,r:1.05,vit:1.5,tour:1.6,h:2.6,cone:1.0,reac:1.1,m:'gros',sc:0.86,pas:1.6}", "colosse:{nom:'colosse',hp:250,r:1.05,vit:1.5,tour:1.6,h:2.6,cone:1.0,reac:1.1,m:'gros',sc:0.86,pas:1.734}")
golems = rep(golems, 'function allerBut(g,x,y,v,dt,tol){', 'function allerBut(g,x,y,v,dt,tol){grilleDe(g);try{return allerBut0(g,x,y,v,dt,tol);}finally{bloque=GRILLES[0];}}   /* (src/grille3d.js : sa grille, à sa carrure) */\nfunction allerBut0(g,x,y,v,dt,tol){')
golems = rep(golems, 'function versLeP(g,v,dt){allerVers(g,P.x,P.y,v,dt);}', 'function versLeP(g,v,dt){suivreP(g,v,dt);}   /* (src/grille3d.js : il contourne les caisses) */')                                 # (src/vue.js : la salle n'est plus un rectangle)
assert 'function porteeRegard' not in golems and 'function margeEcran' not in golems
# (4 décembre, Romain : « les rôdeurs étaient censés passer derrière les caisses et me suivre à la trace ») : un rôdeur qui a vu le Pisteur
# et le perd derrière un objet suit ses traces depuis l'endroit où il l'a perdu, au lieu de s'arrêter là où il l'a vu en dernier.
# Dans l'ombre, il perd la trace (la meute en colère, elle, flaire toujours : règles inchangées).
golems = rep(golems, "function chasseSansVue(g,dt){\n  g.regC=g.fa;\n",
  "function suivreTrace(g,dt){\n"
  "  const fin=pisteBase+piste.length-1;if(g.pi==null||g.pi<pisteBase||g.pi>fin)return false;\n"
  "  let c=piste[g.pi-pisteBase];\n"
  "  while(g.pi<fin&&(hyp(g.x-c.x,g.y-c.y)<0.6||bloque[cel(c.x,c.y)]||tReel-g.piT>3)){g.pi++;c=piste[g.pi-pisteBase];g.piT=tReel;}\n"
  "  if(g.pi>=fin&&hyp(g.x-c.x,g.y-c.y)<0.6)return false;   /* au bout de la trace : il cherche là */\n"
  "  g.su.x=c.x;g.su.y=c.y;allerBut(g,c.x,c.y,g.vit*fV(g),dt,0.3);g.regC=g.fa+Math.sin(tReel*3+g.id*7)*0.3;\n"
  "  return true;\n}\n"
  "function chasseSansVue(g,dt){\n  g.regC=g.fa;\n"
  "  if(g.type==='chien'&&!P.ombre&&!g.bruit&&tReel-g.suT<12&&suivreTrace(g,dt))return;   /* (3D : le rôdeur suit la trace) */\n")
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
# (Romain, 6 décembre, après avoir joué en 3D : « quand tu appuies sur embuscade, ça te téléporte de plus loin. Ce sera plus facile, pareil pour
#  l'assommer. Tu augmentes de 50 % la distance. » 2,2 → 3,3 pas ; la même distance sert aux deux gestes. Le combat 2D n'est pas touché.)
pisteur = rep(pisteur, "embuscade:{dmg:30,portee:2.2,", "embuscade:{dmg:30,portee:3.3,")
ecrans = lire(os.path.join(C2, 'ecrans.js'))
ecrans = rep(ecrans, "  dessiner(dt);\n}", "  dessiner(dt);\n  if(window.V3TICK)window.V3TICK();   /* (la 3D : la salle, le Pisteur, les golems, juste après les règles) */\n}")
monde2 = lire(os.path.join(C2, 'monde.js')); monde2 = monde2[monde2.index('function cel(x,y)'):]   # (le chemin des golems)
monde2 = rep(monde2, "return [((best%GW)+0.5)*CEL,(((best/GW)|0)+0.5)*CEL];", "return ptCel(best);   /* (src/grille3d.js : le point libre de la case) */")
# (4 décembre) quand le Pisteur est collé à une caisse, sa case est « trop près » : on part de la case libre la plus proche EN Y ALLANT
# (sans traverser la caisse), et non plus à vol d'oiseau (qui pouvait être de l'autre côté : les golems allaient du mauvais côté)
monde2 = rep(monde2, "if(bloque[s]){let bd=1e9,bs=s;",
  "if(bloque[s]){const vu=new Uint8Array(GW*GH),fi=[s];vu[s]=1;let tr=-1;for(let q=0;q<fi.length&&tr<0&&q<4000;q++){const n=fi[q],i=n%GW,j=(n/GW)|0;for(const [di,dj] of DIRS){const ni=i+di,nj=j+dj;if(ni<0||nj<0||ni>=GW||nj>=GH)continue;const m=nj*GW+ni;if(vu[m]||dur[m])continue;vu[m]=1;if(!bloque[m]){tr=m;break;}fi.push(m);}}if(tr>=0)s=tr;}\n  if(bloque[s]){let bd=1e9,bs=s;")
V = lambda f: lire(os.path.join(ici, 'src', f))
# (9 déc.) les bruits de pas du Pisteur (src/pas.js) passent par le moteur des sons du combat : il leur prête son contexte et son moteur
SON_POUR = ("return {initSon,son,sonColere,majSon,musique,couperSon};", "return {initSon,son,sonColere,majSon,musique,couperSon,pour:()=>({AC,A})};   /* (pour : src/pas.js, les bruits de pas) */")
morceaux = [('base', base), ('son', rep(lire(os.path.join(C2, 'son.js')), *SON_POUR)), ('monde3d', 'const MONDE_DATA=' + json.dumps(DATA, separators=(',', ':')) + ';\n' + V('monde3d.js')),
            ('grille3d', V('grille3d.js')), ('monde (le chemin)', monde2), ('pisteur', pisteur), ('golems', golems), ('vagues', vagues), ('vue', V('vue.js')), ('ecrans', ecrans), ('les pas du Pisteur', V('pas.js'))]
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
       "window.ANIMS = { marche: 'p-marche.json', course: 'p-course.json', furtif: 'p-furtif.json', guet: 'p-guet.json', saut: 'p-saut.json', d1: 'p-coup1.json', d2: 'p-coup2.json', d3: 'p-coup3.json', emb: 'p-embuscade.json', assomme: 'p-assomme.json' };   /* (5 décembre : les nouveaux coups, src/rendu3d.js COUPS3) */\n"
       '</script>\n<script src="jeu.js"></script>\n<script src="combat3d.js"></script>\n</body>\n</html>\n')
open(os.path.join(SITE, 'index.html'), 'w', encoding='utf8').write(s + fin)

# ---------- la 3D ----------
out = os.path.join(E3, 'outils')
subprocess.run(['npx', 'esbuild', os.path.join(ici, 'src', 'entree.js'), '--bundle', '--format=iife', '--minify', '--outfile=' + os.path.join(SITE, 'combat3d.js')],
               cwd=out, env=dict(os.environ, NODE_PATH=os.path.join(out, 'node_modules')), check=True)

# ---------- les fichiers ----------
# (5 décembre au soir, Romain, iPhone 16 Pro : « moins de 20 images par seconde ») : un golem fait 60 à 120 points de haut à l'écran ; ses
# 30 000 triangles étaient bien plus petits qu'un point. Les modèles du combat sont ramenés à ce nombre de triangles (les sommets gardés
# gardent leurs os : les mouvements ne changent pas ; essai-3d/outils/alleger-anime.mjs). Les modèles d'origine ne sont pas touchés.
LEGER = {'pisteur.json': 14000, 'rodeur.json': 10000, 'g-porte-dalle.json': 10000, 'g-faucheur.json': 10000, 'g-javelot.json': 10000, 'g-belier.json': 10000, 'g-mortier.json': 10000, 'g-cuirasse.json': 10000, 'g-boule.json': 5000, 'g-colosse.json': 12000, 'g-reparateur.json': 10000,
         'dalle.json': 2000}
def copie(a, b):
    n = LEGER.get(os.path.basename(b))
    if n:
        marque = '%d %d %d' % (os.path.getmtime(a), os.path.getsize(a), n); fm = os.path.join(SITE, os.path.basename(b)[:-5] + '.leger')
        if os.path.exists(b) and os.path.exists(fm) and open(fm).read() == marque: return
        subprocess.run(['node', os.path.join(out, 'alleger-anime.mjs'), a, b, str(n)], check=True); open(fm, 'w').write(marque); return
    if not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(a) or os.path.getsize(a) != os.path.getsize(b): shutil.copy2(a, b)
os.makedirs(os.path.join(SITE, 'pisteur'), exist_ok=True)
os.makedirs(os.path.join(SITE, 'sons'), exist_ok=True)   # (9 déc.) ses quatre vrais pas (outils/pas_pisteur.py)
for p in ('pas-', 'pas-t', 'pas-c'):   # (les pas sur la pierre, sur le tapis, et les chaussons du mode furtif)
    for i in range(1, 5): shutil.copy2(os.path.join(ici, 'sons', '%s%d.mp3' % (p, i)), os.path.join(SITE, 'sons', '%s%d.mp3' % (p, i)))
for f in ['fond.jpg', 'prof.png', 'anim.png', 'portes.png', 'sol.png']: copie(os.path.join(E3, 'site', 'pisteur', f), os.path.join(SITE, 'pisteur', f))
for f in os.listdir(os.path.join(E3, 'site')):
    if f == 'pisteur.json' or re.match(r'p-.*\.json$', f): copie(os.path.join(E3, 'site', f), os.path.join(SITE, f))
B3 = os.path.join(MAQ, 'combat-barde-3d', 'site')
for f in os.listdir(B3):
    if f == 'dalle.json': copie(os.path.join(B3, f), os.path.join(SITE, f))   # (la dalle plantée dans le sol ; 6 décembre : les golems du combat du Barde — faucheur, bélier, colosse, la faux — ne sont plus pris : ceux de Tripo les remplacent tous)
copie(os.path.join(ici, 'modeles', 'rodeur.json'), os.path.join(SITE, 'rodeur.json'))
for g_ in ('g-porte-dalle', 'g-faucheur', 'g-javelot', 'g-belier', 'g-mortier', 'g-cuirasse', 'g-boule', 'g-colosse', 'g-reparateur'):   # (5 décembre : les golems debout refaits en pièces dures ; essai-3d/outils/golems)
    if os.path.exists(os.path.join(ici, 'modeles', g_ + '.json')): copie(os.path.join(ici, 'modeles', g_ + '.json'), os.path.join(SITE, g_ + '.json'))   # (5 décembre : le rôdeur de Tripo, en pièces dures, ses mouvements dedans ; essai-3d/outils/rodeur)
copie(os.path.join(E3, 'site', 'reparateur.json'), os.path.join(SITE, 'g-reparateur.json'))   # (6 décembre : le réparateur animé par la conversation de l'essai en vraie 3D — essai-3d/outils/reparateur ; on prend son fichier tel quel, allégé)
for f in os.listdir(SITE):
    if re.match(r'(rodeur-[a-z]+|(faucheur|belier|colosse)(-[a-z]+)?|faux|frondeur)\.(json|leger)$', f): os.remove(os.path.join(SITE, f))   # (les anciens golems et leurs mouvements : plus utilisés)
tot = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(SITE) for f in fs)
print('site :', len(jeu) // 1024, 'Ko de règles ;', tot // 1024 // 1024, 'Mo en tout')
